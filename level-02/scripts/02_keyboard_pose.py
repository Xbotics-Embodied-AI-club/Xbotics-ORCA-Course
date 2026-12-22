"""中级 01（脚本 2）：键盘触发 MicroDuck 14 关节动作编排与编队人浪舞。

自动识别场景中是单只 MicroDuck（microduck-flat.json）还是三鸭编队（microduck-arena.json），
用同一份 14 自由度 PD 控制器实现单机动作编排与多机相位接力波浪舞。

按键说明（全部避开 ORCA Lab「鼠标右键 + WASD」视角操作）：
  1：标准站立（回归 DEFAULT_POSE）
  2：点头打招呼与歪头环顾
  3：原地平衡深蹲与节律摆动
  4：鞠躬致谢（颈头与髋膝协调前倾）
  5：编队人浪深蹲舞（多鸭场景按 0.35 s 相位差依次传递深蹲与歪头波浪）
  R：一键瞬时复位
  Esc：退出脚本

运行：
  1. 在 ORCA Lab 中打开 microduck-flat.json 或 microduck-arena.json，选「无仿真程序（手动启动）」启动。
  2. 运行：uv run python level-02/scripts/02_keyboard_pose.py
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
from orca_gym.devices.keyboard import KeyboardInput, KeyboardInputSourceType
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from duck_common import (  # noqa: E402
    CONTROL_DT,
    DEFAULT_POSE,
    DEFAULT_TAU_LIMIT,
    FRAME_SKIP,
    JOINT_ORDER,
    TIME_STEP,
    bind_all_microducks,
    pd_ctrl_multi,
    reset_ducks,
)

IDX = {name: i for i, name in enumerate(JOINT_ORDER)}


def compute_pose_target(mode: str, phase_t: float, duck_idx: int = 0) -> np.ndarray:
    """根据当前动作模式、相位时间与编队序号，生成平稳平衡的 14 维目标关节角。"""
    q = DEFAULT_POSE.copy()
    if mode == "stand":
        return q

    if mode == "nod":
        # 活泼点头 + 左右环顾 + 轻幅歪头卖萌
        nod = 0.28 * np.sin(2.0 * np.pi * 0.85 * phase_t)
        yaw = 0.48 * np.sin(2.0 * np.pi * 0.42 * phase_t)
        roll = 0.18 * np.sin(2.0 * np.pi * 0.42 * phase_t)
        q[IDX["neck_pitch"]] += 0.35 * nod
        q[IDX["head_pitch"]] += 0.85 * nod
        q[IDX["head_yaw"]] += yaw
        q[IDX["head_roll"]] += roll
        return q

    if mode == "step":
        # 原地平衡深蹲 + 左右微倾节律律动（按平衡深蹲雅可比比例同步屈髋/膝/踝）
        s = 0.5 * (1.0 - np.cos(2.0 * np.pi * 0.72 * phase_t))
        sway = np.sin(2.0 * np.pi * 0.72 * phase_t)
        q[IDX["left_hip_pitch"]] += +0.34 * s
        q[IDX["left_knee"]] += +0.65 * s
        q[IDX["left_ankle"]] += +0.31 * s
        q[IDX["right_hip_pitch"]] += -0.34 * s
        q[IDX["right_knee"]] += -0.65 * s
        q[IDX["right_ankle"]] += -0.31 * s
        q[IDX["left_hip_roll"]] += 0.06 * sway
        q[IDX["right_hip_roll"]] += 0.06 * sway
        q[IDX["head_roll"]] += -0.18 * sway
        return q

    if mode == "bow":
        # 礼貌鞠躬致谢：双腿平衡屈膝稳住质心，同时颈头柔和点头致意
        s = 0.5 * (1.0 - np.cos(2.0 * np.pi * 0.55 * phase_t))
        q[IDX["left_hip_pitch"]] += +0.24 * s
        q[IDX["left_knee"]] += +0.46 * s
        q[IDX["left_ankle"]] += +0.22 * s
        q[IDX["right_hip_pitch"]] += -0.24 * s
        q[IDX["right_knee"]] += -0.46 * s
        q[IDX["right_ankle"]] += -0.22 * s
        q[IDX["neck_pitch"]] += +0.16 * s
        q[IDX["head_pitch"]] += +0.24 * s
        return q

    if mode == "wave":
        # 编队人浪舞：每只鸭子滞后 0.32 s 接力深蹲、抬头并协同歪头
        local_t = max(0.0, phase_t - 0.32 * duck_idx)
        s = 0.5 * (1.0 - np.cos(2.0 * np.pi * 0.75 * local_t))
        yaw = 0.40 * np.sin(2.0 * np.pi * 0.75 * local_t)
        q[IDX["left_hip_pitch"]] += +0.34 * s
        q[IDX["left_knee"]] += +0.65 * s
        q[IDX["left_ankle"]] += +0.31 * s
        q[IDX["right_hip_pitch"]] += -0.34 * s
        q[IDX["right_knee"]] += -0.65 * s
        q[IDX["right_ankle"]] += -0.31 * s
        q[IDX["neck_pitch"]] += -0.22 * s
        q[IDX["head_pitch"]] += -0.28 * s
        q[IDX["head_yaw"]] += yaw
        q[IDX["head_roll"]] += 0.22 * np.sin(2.0 * np.pi * 0.75 * local_t)
        return q

    return q


def default_spawn_poses(n: int) -> list[tuple[tuple[float, float, float], float]]:
    if n == 1:
        return [((0.0, 0.0, 0.125), 0.0)]
    spacing = 0.42
    y0 = -0.5 * spacing * (n - 1)
    return [((0.0, y0 + i * spacing, 0.125), 0.0) for i in range(n)]


def main() -> None:
    parser = argparse.ArgumentParser(description="MicroDuck 14 关节键盘动作编排与编队人浪舞")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--kp", type=float, default=2.40, help="比例刚度 Kp")
    parser.add_argument("--kd", type=float, default=0.090, help="微分阻尼 Kd")
    parser.add_argument("--demo-seconds", type=float, default=0.0, help="大于 0 时自动演示整套动作（无需按键）")
    args = parser.parse_args()

    env = OrcaGymEulerEnv(
        frame_skip=FRAME_SKIP,
        orcagym_addr=args.addr,
        agent_names=["DuckKeyboardPose"],
        time_step=TIME_STEP,
        render_mode="human",
    )
    keyboard = KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, args.addr)
    try:
        ducks = bind_all_microducks(env)
        n = len(ducks)
        poses = default_spawn_poses(n)
        reset_ducks(env, ducks, poses)
        names = ", ".join(d.prefix for d in ducks)
        print(
            f"已连接 {n} 只 MicroDuck ({names}) | Kp={args.kp:.2f}, Kd={args.kd:.3f}\n"
            "请单击 ORCA Lab 视口：1=站立  2=点头环顾  3=节律深蹲  4=鞠躬致谢  5=编队人浪舞  R=复位  Esc=退出"
        )

        mode = "stand"
        mode_start = 0.0
        sim_t = 0.0
        q_smooth = [DEFAULT_POSE.copy() for _ in range(n)]
        reset_latch = False
        kps = [args.kp] * n
        kds = [args.kd] * n

        demo_seq = ("wave", "nod", "bow") if n >= 3 else ("stand", "nod", "step")

        while True:
            t0 = time.perf_counter()

            if args.demo_seconds > 0.0:
                if sim_t >= args.demo_seconds:
                    break
                seg = args.demo_seconds / len(demo_seq)
                idx = min(len(demo_seq) - 1, int(sim_t / seg))
                new_mode = demo_seq[idx]
                if new_mode != mode:
                    mode, mode_start = new_mode, sim_t
                    print(f"[{sim_t:5.2f}s] 自动切换动作：{mode}")
            else:
                keyboard.update()
                keys = keyboard.get_state()
                if keys.get("Esc", 0):
                    print("收到 Esc，退出控制。")
                    break
                if keys.get("R", 0):
                    if not reset_latch:
                        reset_ducks(env, ducks, poses)
                        q_smooth = [DEFAULT_POSE.copy() for _ in range(n)]
                        mode, mode_start = "stand", sim_t
                        print("已一键复位至标准站姿。")
                        reset_latch = True
                    time.sleep(CONTROL_DT)
                    continue
                reset_latch = False

                for kname, target_mode, cn in (
                    ("1", "stand", "标准站立"),
                    ("2", "nod", "点头打招呼"),
                    ("3", "step", "原地节律深蹲"),
                    ("4", "bow", "鞠躬致谢"),
                    ("5", "wave", "编队人浪舞"),
                ):
                    if keys.get(kname, 0) and mode != target_mode:
                        mode, mode_start = target_mode, sim_t
                        print(f"[{sim_t:5.2f}s] 切换动作：{cn}")

            for i in range(n):
                q_raw = compute_pose_target(mode, sim_t - mode_start, duck_idx=i)
                q_smooth[i] = 0.85 * q_smooth[i] + 0.15 * q_raw
            ctrl, _ = pd_ctrl_multi(env, ducks, q_smooth, kps, kds, tau_limit=DEFAULT_TAU_LIMIT)
            env.do_simulation(ctrl, FRAME_SKIP)
            env.render()
            sim_t += CONTROL_DT

            rem = CONTROL_DT - (time.perf_counter() - t0)
            if rem > 0:
                time.sleep(rem)
    except KeyboardInterrupt:
        print("\n收到 Ctrl+C，结束控制。")
    finally:
        keyboard.close()
        env.close()


if __name__ == "__main__":
    main()
