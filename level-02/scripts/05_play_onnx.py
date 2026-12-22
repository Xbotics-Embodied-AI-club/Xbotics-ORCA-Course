"""中级 03（脚本 1）：MicroDuck 多技能 ONNX 策略闭环回放、技能触发与综合赛道自动验收。

同一套 61 维观测 → 14 维动作接口，支持自由切换行走、前滚翻、踢球、坐下/站起与摔倒起身等全部技能：
  1. 交互式方向键遥操 + 一键触发特技（避开 ORCA Lab「鼠标右键 + WASD」视角冲突）：
       uv run python level-02/scripts/05_play_onnx.py
  2. 一键连招演示（平地直行 → 右脚踢球 → 360° 前滚翻 → 坐下站起）：
       uv run python level-02/scripts/05_play_onnx.py --demo-skills
  3. 异常步态 / 自研冒烟策略定速对比：
       uv run python level-02/scripts/05_play_onnx.py --onnx level-02/policies/microduck_walk_bad.onnx --vx 0.30 --duration 6
  4. 中级综合挑战自动验收（斜坡 + 粗糙凸丘 + 低摩擦蓝冰连续稳走 ≥ 10 s）：
       uv run python level-02/scripts/05_play_onnx.py --onnx level-02/policies/microduck_walk_std.onnx --eval-combo

按键说明（交互模式）：
  ↑ / ↓ ：前进 / 后退    ← / → ：原地左转 / 右转    0 ：停止
  F     ：360° 前滚翻（microduck_frontflip.onnx）
  K     ：右脚踢球射门（microduck_kick.onnx）
  S     ：坐下 / 站起切换（microduck_sitstand.onnx）
  G     ：倒地自主起身（microduck_standup.onnx）
  R     ：一键复位至起点    Esc ：退出脚本
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from orca_gym.devices.keyboard import KeyboardInput, KeyboardInputSourceType
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from duck_common import (  # noqa: E402
    CMD_SIZE,
    CONTROL_DT,
    DEFAULT_KD,
    DEFAULT_KP,
    DEFAULT_POSE,
    DEFAULT_TAU_LIMIT,
    FRAME_SKIP,
    JOINT_ORDER,
    TIME_STEP,
    bind_microduck,
    build_policy_obs,
    pd_ctrl_vector,
    read_imu_and_feet,
    reset_duck,
    step_pd_substeps,
)

POLICY_DIR = Path(__file__).resolve().parent.parent / "policies"
DEFAULT_ONNX = POLICY_DIR / "microduck_walk_std.onnx"

SKILL_FILES = {
    "frontflip": ("microduck_frontflip.onnx", "360° 前滚翻"),
    "kick": ("microduck_kick.onnx", "右脚踢球"),
    "sitstand": ("microduck_sitstand.onnx", "坐下 / 站起"),
    "standup": ("microduck_standup.onnx", "倒地起身"),
}

# 一次性动作与交接时序常数（50 Hz 控制节拍）
KICK_STEPS = 85
POST_KICK_LOCK = 15
ROLL_MIN_STEPS = 40
ROLL_MAX_STEPS = 240
SIT_HANDOVER_STEPS = 35
STAND_HANDOVER_STEPS = 95
RECOVER_UPRIGHT_STEPS = 45
RECOVER_MAX_STEPS = 280


def load_onnx_session(onnx_path: Path) -> tuple[ort.InferenceSession, str, str]:
    """加载标准 61→14 MicroDuck ONNX 策略，静默无关日志。"""
    if not onnx_path.is_file():
        raise FileNotFoundError(f"未找到策略文件：{onnx_path}")
    opts = ort.SessionOptions()
    opts.log_severity_level = 2
    sess = ort.InferenceSession(str(onnx_path), opts, providers=["CPUExecutionProvider"])
    return sess, sess.get_inputs()[0].name, sess.get_outputs()[0].name


def load_skill_sessions(walk_onnx: Path) -> dict[str, tuple[ort.InferenceSession, str, str]]:
    """加载主行走策略，并自动加载同目录可用的多技能 ONNX 策略。"""
    sessions: dict[str, tuple[ort.InferenceSession, str, str]] = {"walk": load_onnx_session(walk_onnx)}
    for key, (fname, _) in SKILL_FILES.items():
        cand = walk_onnx.parent / fname
        if not cand.is_file():
            cand = POLICY_DIR / fname
        if cand.is_file():
            sessions[key] = load_onnx_session(cand)
    return sessions


def configure_ice_friction(env: OrcaGymEulerEnv, mu_ice: float, on_ice: bool = False) -> list[str]:
    """按 MuJoCo 接触取大原则同步配置蓝冰区与双足碰撞体摩擦（踏入 x≥2.38 m 蓝冰区后启用低摩擦）。"""
    updates: dict[str, np.ndarray] = {}
    ice_geoms: list[str] = []
    for g in env.model.get_geom_dict():
        gl = g.lower()
        if "visual" in gl:
            continue
        if "ice" in gl:
            ice_geoms.append(g)
            updates[g] = np.array([mu_ice, 0.005, 0.0001], dtype=np.float64)
        elif "foot_collision" in gl:
            mu_f = mu_ice if on_ice else 1.0
            updates[g] = np.array([mu_f, 0.005, 0.0001], dtype=np.float64)
        elif "soccer_ball" in gl:
            updates[g] = np.array([0.35, 0.0005, 0.0001], dtype=np.float64)
    if updates:
        env.set_geom_friction(updates)
    return ice_geoms


def save_telemetry_csv(path: Path, rows: list[list[float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["t_s", "x_m", "y_m", "z_m", "roll_deg", "pitch_deg", "yaw_deg", "left_fz_n", "right_fz_n"])
        for r in rows:
            w.writerow([f"{v:.5f}" for v in r])


class SkillStateMachine:
    """管理行走、踢球、前滚翻、坐站与倒地起身的状态切换，全部共享同一 61→14 观测动作契约。"""

    def __init__(self, sessions: dict[str, tuple[ort.InferenceSession, str, str]]) -> None:
        self.sessions = sessions
        self.mode = "walk"
        self.sit_flag = 0
        self.handover: tuple[str, int] | None = None
        self.kick_steps = 0
        self.post_kick_lock = 0
        self.roll_steps = 0
        self.roll_tipped = False
        self.recover_steps = 0
        self.recover_upright = 0
        self.vx = 0.0
        self.vy = 0.0
        self.wz = 0.0
        self.last_action = np.zeros(len(JOINT_ORDER), dtype=np.float32)

    def reset(self) -> None:
        self.mode = "walk"
        self.sit_flag = 0
        self.handover = None
        self.kick_steps = 0
        self.post_kick_lock = 0
        self.roll_steps = 0
        self.roll_tipped = False
        self.recover_steps = 0
        self.recover_upright = 0
        self.last_action[:] = 0.0

    def trigger(self, skill: str) -> bool:
        if skill not in self.sessions or self.handover is not None:
            return False
        if skill == "frontflip" and self.mode == "walk":
            self.mode = "frontflip"
            self.roll_steps = 0
            self.roll_tipped = False
            self.last_action[:] = 0.0
            self.vx = self.vy = self.wz = 0.0
            print("▶ 触发特技：360° 前滚翻（microduck_frontflip.onnx）")
            return True
        if skill == "kick" and self.mode == "walk" and self.post_kick_lock == 0:
            self.mode = "kick"
            self.kick_steps = 0
            self.last_action[:] = 0.0
            self.vx = self.vy = self.wz = 0.0
            print("▶ 触发特技：右脚踢球（microduck_kick.onnx）")
            return True
        if skill == "sitstand":
            if self.mode == "walk":
                self.mode = "sitstand"
                self.sit_flag = 0
                self.handover = ("sit", SIT_HANDOVER_STEPS)
                self.vx = self.vy = self.wz = 0.0
                print("▶ 触发动作：平滑坐下（microduck_sitstand.onnx）")
                return True
            if self.mode == "sitstand" and self.sit_flag == 1:
                self.sit_flag = 0
                self.handover = ("stand", STAND_HANDOVER_STEPS)
                print("▶ 触发动作：平稳站起（microduck_sitstand.onnx）")
                return True
        if skill == "standup":
            self.mode = "standup"
            self.recover_steps = 0
            self.recover_upright = 0
            self.last_action[:] = 0.0
            self.vx = self.vy = self.wz = 0.0
            print("▶ 触发特技：倒地自主起身（microduck_standup.onnx）")
            return True
        return False

    def command_vector(self) -> np.ndarray:
        cmd = np.zeros(CMD_SIZE, dtype=np.float32)
        if self.mode == "walk":
            if self.post_kick_lock == 0:
                cmd[0], cmd[1], cmd[2] = self.vx, self.vy, self.wz
        elif self.mode == "sitstand":
            cmd[0] = float(self.sit_flag)
        return cmd

    def infer_action(self, obs: np.ndarray) -> np.ndarray:
        sess, in_name, out_name = self.sessions[self.mode]
        action = sess.run([out_name], {in_name: obs[None, :]})[0][0].astype(np.float32)
        self.last_action = action
        return action

    def advance(self, proj_gz: float) -> None:
        if self.post_kick_lock > 0:
            self.post_kick_lock -= 1

        if self.mode == "kick":
            self.kick_steps += 1
            if self.kick_steps >= KICK_STEPS:
                self.kick_steps = 0
                self.mode = "walk"
                self.post_kick_lock = POST_KICK_LOCK
            return

        if self.mode == "frontflip":
            self.roll_steps += 1
            if proj_gz > -0.30:
                self.roll_tipped = True
            upright = proj_gz < -0.85
            if (self.roll_tipped and upright and self.roll_steps >= ROLL_MIN_STEPS) or self.roll_steps >= ROLL_MAX_STEPS:
                self.roll_steps = 0
                self.roll_tipped = False
                if upright or "standup" not in self.sessions:
                    self.mode = "walk"
                    self.last_action[:] = 0.0
                else:
                    self.trigger("standup")
            return

        if self.mode == "standup":
            self.recover_steps += 1
            self.recover_upright = (self.recover_upright + 1) if proj_gz < -0.85 else 0
            if self.recover_upright >= RECOVER_UPRIGHT_STEPS or self.recover_steps >= RECOVER_MAX_STEPS:
                self.mode = "walk"
                self.recover_steps = 0
                self.recover_upright = 0
                self.last_action[:] = 0.0
            return

        if self.handover is not None:
            kind, rem = self.handover
            rem -= 1
            if rem <= 0:
                self.handover = None
                if kind == "sit":
                    self.sit_flag = 1
                else:
                    self.mode = "walk"
                    self.sit_flag = 0
                    self.last_action[:] = 0.0
            else:
                self.handover = (kind, rem)


def main() -> None:
    parser = argparse.ArgumentParser(description="MicroDuck 多技能 ONNX 策略闭环回放与综合挑战验收")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--onnx", type=Path, default=DEFAULT_ONNX, help="主行走 ONNX 策略文件路径")
    parser.add_argument("--vx", type=float, default=None, help="固定前进速度指令 m/s（指定时进入自动定速模式）")
    parser.add_argument("--vy", type=float, default=0.0, help="固定侧向速度指令 m/s")
    parser.add_argument("--wz", type=float, default=0.0, help="固定转向角速度 rad/s")
    parser.add_argument("--duration", type=float, default=15.0, help="自动/验收模式运行时长（秒）")
    parser.add_argument("--eval-combo", action="store_true", help="中级综合挑战自动验收（斜坡+粗糙地面+低摩擦冰面）")
    parser.add_argument("--demo-skills", action="store_true", help="自动演示多技能连招（直行 → 踢球 → 前滚翻 → 坐下站起）")
    parser.add_argument("--skill", choices=["frontflip", "kick", "sitstand", "standup"], default=None, help="自动运行单技能演示")
    parser.add_argument("--ice-mu", type=float, default=0.24, help="蓝冰区滑动摩擦系数 μ（默认 0.24）")
    parser.add_argument("--start-x", type=float, default=0.0, help="起跑点 X 坐标（米）")
    parser.add_argument("--no-realtime", action="store_true", help="关闭实时节流")
    parser.add_argument("--save-csv", type=Path, default=None, help="可选保存闭环遥测 CSV")
    args = parser.parse_args()

    sessions = load_skill_sessions(args.onnx)
    sm = SkillStateMachine(sessions)
    env = OrcaGymEulerEnv(
        frame_skip=1,
        orcagym_addr=args.addr,
        agent_names=["DuckPlayONNX"],
        time_step=TIME_STEP,
        render_mode="human",
    )
    auto_mode = args.eval_combo or args.demo_skills or (args.vx is not None) or (args.skill is not None)
    keyboard = None if auto_mode else KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, args.addr)

    try:
        duck = bind_microduck(env)
        reset_duck(env, duck, root_xyz=(args.start_x, 0.08 if args.eval_combo else 0.0, 0.125))
        on_ice = args.start_x >= 2.38
        ice_geoms = configure_ice_friction(env, args.ice_mu, on_ice=on_ice)
        if ice_geoms:
            print(f"已将蓝冰区 {len(ice_geoms)} 个碰撞面摩擦系数设为 μ = {args.ice_mu:.2f}（踏入蓝冰区自动切换足底摩擦）")

        if args.demo_skills:
            args.duration = max(args.duration, 14.0)
            print("自动多技能演示：直行 → 踢球 → 360° 前滚翻 → 坐下站起")
        elif args.skill:
            print(f"单技能演示模式：{args.skill}（时长 {args.duration:.1f} s）")
        elif auto_mode:
            sm.vx = 0.30 if args.vx is None else float(args.vx)
            sm.vy = float(args.vy)
            sm.wz = float(args.wz)
            print(
                f"自动闭环模式 | 策略={args.onnx.name} | 指令=(vx={sm.vx:+.2f}, vy={sm.vy:+.2f}, wz={sm.wz:+.2f}) | "
                f"时长={args.duration:.1f} s"
            )
        else:
            avail = ", ".join(k for k in sessions if k != "walk")
            print(
                f"多技能遥操模式 | 主策略={args.onnx.name} | 已载入特技: [{avail}]\n"
                "请单击 ORCA Lab 视口：↑/↓/←/→ 移动转向 | F 前滚翻 | K 踢球 | S 坐/站 | G 倒地起身 | R 复位 | Esc 退出"
            )

        rows: list[list[float]] = []
        latches = {k: False for k in ("R", "F", "K", "S", "G")}
        sim_t = 0.0
        survived_s = 0.0
        fallen = False
        max_tilt = 0.0
        min_z = 9.9
        start_x = float(env.data.body_xpos(duck.trunk_body)[0])
        # 多技能脚本时间轴（秒）
        demo_events = [(0.6, "walk_go"), (2.1, "kick"), (4.0, "frontflip"), (9.0, "sit"), (11.2, "stand")] if args.demo_skills else []
        if args.skill == "frontflip":
            demo_events = [(0.8, "frontflip")]
        elif args.skill == "kick":
            demo_events = [(0.6, "kick")]
        elif args.skill == "sitstand":
            demo_events = [(0.6, "sit"), (3.2, "stand")]
        elif args.skill == "standup":
            # 先把鸭子放倒，验证零外部协助自主翻身站起
            reset_duck(env, duck, root_xyz=(args.start_x, 0.0, 0.09))
            qpos = env.data.qpos.copy()
            qpos[duck.root_qpos_adr + 3 : duck.root_qpos_adr + 7] = [0.7071, 0.0, 0.7071, 0.0]  # 前趴 90°
            env.set_joint_qpos(qpos)
            env.mj_forward()
            env.render()
            demo_events = [(0.5, "standup")]
        fired: set[int] = set()

        max_steps = int(round(args.duration / CONTROL_DT)) if auto_mode else 10**9
        for step in range(max_steps):
            t0 = time.perf_counter()

            # 触发脚本化技能时间轴
            for ei, (ev_t, ev_name) in enumerate(demo_events):
                if ei not in fired and sim_t >= ev_t:
                    fired.add(ei)
                    if ev_name == "walk_go":
                        sm.vx = 0.28
                    elif ev_name == "kick":
                        sm.trigger("kick")
                    elif ev_name == "frontflip":
                        sm.trigger("frontflip")
                    elif ev_name in ("sit", "stand"):
                        sm.trigger("sitstand")
                    elif ev_name == "standup":
                        sm.trigger("standup")

            if keyboard is not None:
                keyboard.update()
                keys = keyboard.get_state()
                if keys.get("Esc", 0):
                    print("收到 Esc，退出策略回放。")
                    break
                if keys.get("R", 0):
                    if not latches["R"]:
                        reset_duck(env, duck, root_xyz=(args.start_x, 0.0, 0.125))
                        configure_ice_friction(env, args.ice_mu)
                        sm.reset()
                        sim_t = 0.0
                        print("已一键复位至起点。")
                        latches["R"] = True
                    time.sleep(CONTROL_DT)
                    continue
                latches["R"] = False

                for kch, sk in (("F", "frontflip"), ("K", "kick"), ("S", "sitstand"), ("G", "standup")):
                    pressed = bool(keys.get(kch, 0))
                    if pressed and not latches[kch]:
                        sm.trigger(sk)
                    latches[kch] = pressed

                if sm.mode == "walk":
                    vx = 0.28 * float(keys.get("Up", 0)) - 0.18 * float(keys.get("Down", 0))
                    wz = 0.75 * float(keys.get("Left", 0)) - 0.75 * float(keys.get("Right", 0))
                    if keys.get("0", 0):
                        vx, wz = 0.0, 0.0
                    sm.vx, sm.vy, sm.wz = vx, 0.0, wz
                elif sm.mode == "sitstand" and sm.sit_flag == 1 and (keys.get("Up", 0) or keys.get("Down", 0)):
                    sm.trigger("sitstand")

            # 1. 组装 61 维观测 → ONNX 推理得到 14 维关节偏移
            obs = build_policy_obs(env, duck, sm.last_action, sm.command_vector())
            action = sm.infer_action(obs)

            # 2. 目标关节角 = DEFAULT_POSE + action，按控制模式送入物理引擎
            q_target = DEFAULT_POSE + action.astype(np.float64)
            if sm.mode == "walk":
                ctrl, _ = pd_ctrl_vector(
                    env, duck, q_target, kp=DEFAULT_KP, kd=DEFAULT_KD, tau_limit=DEFAULT_TAU_LIMIT
                )
                for _ in range(FRAME_SKIP):
                    env.do_simulation(ctrl, 1)
                env.render()
            else:
                step_pd_substeps(
                    env, [duck], [q_target], [DEFAULT_KP], [DEFAULT_KD], tau_limit=DEFAULT_TAU_LIMIT
                )
            sim_t += CONTROL_DT

            # 3. 采集 IMU、位置与足底反力；推进技能状态机
            tel = read_imu_and_feet(env, duck)
            pos = tel["pos"]
            proj_gz = float(tel["proj_g"][2])
            sm.advance(proj_gz)
            if ice_geoms:
                now_ice = float(pos[0]) >= 2.38
                if now_ice != on_ice:
                    on_ice = now_ice
                    configure_ice_friction(env, args.ice_mu, on_ice=on_ice)

            tilt = max(abs(float(tel["roll_deg"])), abs(float(tel["pitch_deg"])))
            if not fallen and args.eval_combo:
                if float(pos[2]) < 0.075 or tilt > 50.0:
                    fallen = True
                else:
                    survived_s = sim_t
                    max_tilt = max(max_tilt, tilt)
                    min_z = min(min_z, float(pos[2]))
            elif not fallen and not args.demo_skills and args.skill is None:
                if float(pos[2]) < 0.075 or tilt > 50.0:
                    fallen = True
                else:
                    survived_s = sim_t
                    max_tilt = max(max_tilt, tilt)
                    min_z = min(min_z, float(pos[2]))

            rows.append(
                [
                    sim_t,
                    float(pos[0]),
                    float(pos[1]),
                    float(pos[2]),
                    float(tel["roll_deg"]),
                    float(tel["pitch_deg"]),
                    float(tel["yaw_deg"]),
                    float(tel["left_fz"]),
                    float(tel["right_fz"]),
                ]
            )

            if step % 50 == 0:
                print(
                    f"t={sim_t:5.2f}s [{sm.mode:9s}] | x={pos[0]:+.3f}m y={pos[1]:+.3f}m z={pos[2]*100:5.2f}cm | "
                    f"roll={tel['roll_deg']:+5.1f}° pitch={tel['pitch_deg']:+5.1f}° | "
                    f"Fz(L/R)={tel['left_fz']:4.1f}/{tel['right_fz']:4.1f} N"
                )

            if not args.no_realtime:
                rem = CONTROL_DT - (time.perf_counter() - t0)
                if rem > 0:
                    time.sleep(rem)

        if args.save_csv is not None and rows:
            save_telemetry_csv(args.save_csv, rows)
            print(f"已保存遥测记录：{args.save_csv}")

        if (args.eval_combo or (args.vx is not None)) and rows:
            dx = rows[-1][1] - start_x
            passed = (survived_s >= 10.0) and (not fallen) and (dx >= 1.0)
            status = "PASS（达标）" if passed else "FAIL（未达标）"
            print(
                f"\n=== 闭环评测结果 [{status}] ===\n"
                f"  策略文件：{args.onnx.name}\n"
                f"  连续稳走时长：{survived_s:.2f} s（目标 ≥ 10.0 s）\n"
                f"  累计前进位移：dx = {dx:+.3f} m（终态 y = {rows[-1][2]:+.3f} m）\n"
                f"  最低机身高度：{min_z * 100:.2f} cm | 最大倾角：{max_tilt:.1f}°"
            )
    except KeyboardInterrupt:
        print("\n收到 Ctrl+C，结束回放。")
    finally:
        if keyboard is not None:
            keyboard.close()
        env.close()


if __name__ == "__main__":
    main()
