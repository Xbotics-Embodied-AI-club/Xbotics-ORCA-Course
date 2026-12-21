"""中级 03（脚本 1）：在 ORCA Lab 中闭环回放 61→14 ONNX 行走策略与复杂地形自动验收。

支持三种课堂与竞赛用法：
  1. 方向键实时遥操（避开「鼠标右键 + WASD」视角冲突）：
       uv run python level-02/scripts/05_play_onnx.py --onnx level-02/policies/microduck_walk_std.onnx
  2. 定速自动对比（如对比异常步态 microduck_walk_bad.onnx 与标准步态 microduck_walk_std.onnx）：
       uv run python level-02/scripts/05_play_onnx.py --onnx level-02/policies/microduck_walk_bad.onnx --vx 0.30 --duration 8
  3. 中级综合挑战自动验收（斜坡 + 粗糙地面 + 低摩擦冰面连续稳定行走 ≥ 10 s）：
       uv run python level-02/scripts/05_play_onnx.py --onnx level-02/policies/microduck_walk_std.onnx --eval-combo

按键说明（交互模式）：
  ↑ / ↓ ：前进 / 后退    ← / → ：原地左转 / 右转
  0     ：清空速度指令    R     ：一键复位至起点    Esc ：退出脚本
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
)

DEFAULT_ONNX = Path(__file__).resolve().parent.parent / "policies" / "microduck_walk_std.onnx"


def load_onnx_session(onnx_path: Path) -> tuple[ort.InferenceSession, str, str]:
    """加载标准 61→14 MicroDuck ONNX 策略，静默无关日志。"""
    if not onnx_path.is_file():
        raise FileNotFoundError(f"未找到策略文件：{onnx_path}")
    opts = ort.SessionOptions()
    opts.log_severity_level = 2
    sess = ort.InferenceSession(str(onnx_path), opts, providers=["CPUExecutionProvider"])
    in_name = sess.get_inputs()[0].name
    out_name = sess.get_outputs()[0].name
    return sess, in_name, out_name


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


def main() -> None:
    parser = argparse.ArgumentParser(description="MicroDuck ONNX 策略 ORCA Lab 闭环回放与综合挑战验收")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--onnx", type=Path, default=DEFAULT_ONNX, help="ONNX 策略文件路径")
    parser.add_argument("--vx", type=float, default=None, help="固定前进速度指令 m/s（指定时进入自动定速模式）")
    parser.add_argument("--vy", type=float, default=0.0, help="固定侧向速度指令 m/s")
    parser.add_argument("--wz", type=float, default=0.0, help="固定转向角速度 rad/s")
    parser.add_argument("--duration", type=float, default=15.0, help="自动/验收模式运行时长（秒）")
    parser.add_argument("--eval-combo", action="store_true", help="中级综合挑战自动验收（斜坡+粗糙地面+低摩擦冰面）")
    parser.add_argument("--ice-mu", type=float, default=0.24, help="蓝冰区滑动摩擦系数 μ（默认 0.24）")
    parser.add_argument("--start-x", type=float, default=0.0, help="起跑点 X 坐标（米）")
    parser.add_argument("--no-realtime", action="store_true", help="关闭实时节流")
    parser.add_argument("--save-csv", type=Path, default=None, help="可选保存闭环遥测 CSV")
    args = parser.parse_args()

    sess, in_name, out_name = load_onnx_session(args.onnx)
    env = OrcaGymEulerEnv(
        frame_skip=FRAME_SKIP,
        orcagym_addr=args.addr,
        agent_names=["DuckPlayONNX"],
        time_step=TIME_STEP,
        render_mode="human",
    )
    auto_mode = args.eval_combo or (args.vx is not None)
    keyboard = None if auto_mode else KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, args.addr)

    try:
        duck = bind_microduck(env)
        reset_duck(env, duck, root_xyz=(args.start_x, -0.16 if args.eval_combo else 0.0, 0.125))
        on_ice = args.start_x >= 2.38
        ice_geoms = configure_ice_friction(env, args.ice_mu, on_ice=on_ice)
        if ice_geoms:
            print(f"已将蓝冰区 {len(ice_geoms)} 个碰撞面摩擦系数设为 μ = {args.ice_mu:.2f}（踏入蓝冰区自动切换足底摩擦）")

        cmd = np.zeros(CMD_SIZE, dtype=np.float32)
        if auto_mode:
            cmd[0] = 0.30 if args.vx is None else float(args.vx)
            cmd[1] = float(args.vy)
            cmd[2] = float(args.wz)
            print(
                f"自动闭环模式 | 策略={args.onnx.name} | 指令=(vx={cmd[0]:+.2f}, vy={cmd[1]:+.2f}, wz={cmd[2]:+.2f}) | "
                f"时长={args.duration:.1f} s"
            )
        else:
            print(
                f"交互遥操模式 | 策略={args.onnx.name} | 已连接 {duck.prefix}\n"
                "请单击 ORCA Lab 视口：↑/↓ 前进后退  ←/→ 左右转向  0 停止  R 复位  Esc 退出"
            )

        last_action = np.zeros(len(JOINT_ORDER), dtype=np.float32)
        rows: list[list[float]] = []
        reset_latch = False
        sim_t = 0.0
        survived_s = 0.0
        fallen = False
        max_tilt = 0.0
        min_z = 9.9
        start_x = float(env.data.body_xpos(duck.trunk_body)[0])

        max_steps = int(round(args.duration / CONTROL_DT)) if auto_mode else 10**9
        for step in range(max_steps):
            t0 = time.perf_counter()

            if keyboard is not None:
                keyboard.update()
                keys = keyboard.get_state()
                if keys.get("Esc", 0):
                    print("收到 Esc，退出策略回放。")
                    break
                if keys.get("R", 0):
                    if not reset_latch:
                        reset_duck(env, duck, root_xyz=(args.start_x, 0.0, 0.125))
                        configure_ice_friction(env, args.ice_mu)
                        last_action[:] = 0.0
                        cmd[:3] = 0.0
                        sim_t = 0.0
                        print("已一键复位至起点。")
                        reset_latch = True
                    time.sleep(CONTROL_DT)
                    continue
                reset_latch = False

                vx = 0.28 * float(keys.get("Up", 0)) - 0.18 * float(keys.get("Down", 0))
                wz = 0.75 * float(keys.get("Left", 0)) - 0.75 * float(keys.get("Right", 0))
                if keys.get("0", 0):
                    vx, wz = 0.0, 0.0
                cmd[0], cmd[1], cmd[2] = vx, 0.0, wz

            # 1. 组装 61 维观测 → ONNX 推理得到 14 维关节偏移
            obs = build_policy_obs(env, duck, last_action, cmd)
            action = sess.run([out_name], {in_name: obs[None, :]})[0][0].astype(np.float32)
            last_action = action

            # 2. 目标关节角 = DEFAULT_POSE + action，按标定 PD 刚度写入执行器
            q_target = DEFAULT_POSE + action.astype(np.float64)
            ctrl, _ = pd_ctrl_vector(
                env, duck, q_target, kp=DEFAULT_KP, kd=DEFAULT_KD, tau_limit=DEFAULT_TAU_LIMIT
            )
            env.do_simulation(ctrl, FRAME_SKIP)
            env.render()
            sim_t += CONTROL_DT

            # 3. 采集 IMU、位置与足底反力；踏入/离开蓝冰区时动态切换双足接触摩擦
            tel = read_imu_and_feet(env, duck)
            pos = tel["pos"]
            if ice_geoms:
                now_ice = float(pos[0]) >= 2.38
                if now_ice != on_ice:
                    on_ice = now_ice
                    configure_ice_friction(env, args.ice_mu, on_ice=on_ice)
            tilt = max(abs(float(tel["roll_deg"])), abs(float(tel["pitch_deg"])))
            if not fallen:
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
                    f"t={sim_t:5.2f}s | x={pos[0]:+.3f}m y={pos[1]:+.3f}m z={pos[2]*100:5.2f}cm | "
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

        if auto_mode and rows:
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
