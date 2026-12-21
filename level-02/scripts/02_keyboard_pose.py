"""中级 01（脚本 2）：键盘触发 MicroDuck 14 关节动作编排与平滑插值控制。

按键说明（全部避开 ORCA Lab「鼠标右键 + WASD」视角操作）：
  1：标准站立（回归 DEFAULT_POSE）
  2：点头打招呼（颈部与头部协同俯仰 + 脚踝微补偿，保持重心稳定不前倾）
  3：原地深蹲与左右微晃踏步（髋/膝/踝对称协调周期运动）
  R：一键瞬时复位
  Esc：退出脚本

运行：
  1. 在 ORCA Lab 中打开 level-02/layouts/microduck-flat.json，选择「无仿真程序（手动启动）」启动。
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
    bind_microduck,
    pd_ctrl_vector,
    reset_duck,
)

IDX = {name: i for i, name in enumerate(JOINT_ORDER)}


def compute_pose_target(mode: str, phase_t: float) -> np.ndarray:
    """根据当前动作模式与相位时间，生成平稳平衡的 14 维目标关节角。"""
    q = DEFAULT_POSE.copy()
    if mode == "stand":
        return q

    if mode == "nod":
        # 温和点头 + 左右环顾；抬头低头幅度与踝关节微补偿匹配，保持重心稳定不前倾
        nod = 0.24 * np.sin(2.0 * np.pi * 0.70 * phase_t)
        yaw = 0.42 * np.sin(2.0 * np.pi * 0.35 * phase_t)
        q[IDX["neck_pitch"]] += 0.35 * nod
        q[IDX["head_pitch"]] += 0.85 * nod
        q[IDX["head_yaw"]] += yaw
        return q

    if mode == "step":
        # 原地平衡深蹲 + 左右微倾节律律动（按平衡深蹲雅可比比例同步屈髋/膝/踝）
        s = 0.5 * (1.0 - np.cos(2.0 * np.pi * 0.65 * phase_t))  # [0, 1] 平滑深蹲
        sway = np.sin(2.0 * np.pi * 0.65 * phase_t)
        q[IDX["left_hip_pitch"]] += +0.34 * s
        q[IDX["left_knee"]] += +0.65 * s
        q[IDX["left_ankle"]] += +0.31 * s
        q[IDX["right_hip_pitch"]] += -0.34 * s
        q[IDX["right_knee"]] += -0.65 * s
        q[IDX["right_ankle"]] += -0.31 * s
        q[IDX["left_hip_roll"]] += 0.06 * sway
        q[IDX["right_hip_roll"]] += 0.06 * sway
        q[IDX["head_roll"]] += -0.14 * sway
        return q

    return q


def main() -> None:
    parser = argparse.ArgumentParser(description="MicroDuck 14 关节键盘动作编排")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--kp", type=float, default=2.40, help="比例刚度 Kp")
    parser.add_argument("--kd", type=float, default=0.090, help="微分阻尼 Kd")
    parser.add_argument("--demo-seconds", type=float, default=0.0, help="大于 0 时自动依次演示站立→点头→原地踏步（无需按键）")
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
        duck = bind_microduck(env)
        reset_duck(env, duck)
        print(
            f"已连接 MicroDuck ({duck.prefix}) | Kp={args.kp:.2f}, Kd={args.kd:.3f}\n"
            "请单击 ORCA Lab 视口：1=标准站立  2=点头打招呼  3=原地节律踏步  R=一键复位  Esc=退出"
        )

        mode = "stand"
        mode_start = 0.0
        sim_t = 0.0
        q_smooth = DEFAULT_POSE.copy()
        reset_latch = False

        while True:
            t0 = time.perf_counter()

            if args.demo_seconds > 0.0:
                if sim_t >= args.demo_seconds:
                    break
                seg = args.demo_seconds / 3.0
                new_mode = "stand" if sim_t < seg else ("nod" if sim_t < 2.0 * seg else "step")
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
                        reset_duck(env, duck)
                        q_smooth = DEFAULT_POSE.copy()
                        mode, mode_start = "stand", sim_t
                        print("已一键复位至标准站姿。")
                        reset_latch = True
                    time.sleep(CONTROL_DT)
                    continue
                reset_latch = False

                for kname, target_mode, cn in (("1", "stand", "标准站立"), ("2", "nod", "点头打招呼"), ("3", "step", "原地节律踏步")):
                    if keys.get(kname, 0) and mode != target_mode:
                        mode, mode_start = target_mode, sim_t
                        print(f"[{sim_t:5.2f}s] 切换动作：{cn}")

            # 一阶低通插值，避免模式切换瞬间关节目标阶跃过猛
            q_raw = compute_pose_target(mode, sim_t - mode_start)
            q_smooth = 0.85 * q_smooth + 0.15 * q_raw
            ctrl, _ = pd_ctrl_vector(env, duck, q_smooth, kp=args.kp, kd=args.kd, tau_limit=DEFAULT_TAU_LIMIT)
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
