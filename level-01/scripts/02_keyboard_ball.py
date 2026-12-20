"""入门 02（脚本 2）：实时键盘施力控球绕障与一键复位。

使用步骤：
  1. 在 ORCA Lab 中打开布局 level-01/layouts/domino-obstacle-scene.json。
  2. 点击右上角「运行」，在弹窗中选择「无仿真程序（手动启动）」并启动。
  3. 在终端运行本脚本，然后单击 ORCA Lab 三维视口获取焦点：
       uv run python level-01/scripts/02_keyboard_ball.py
     对比忘记清零外力导致的失控飞出：
       uv run python level-01/scripts/02_keyboard_ball.py --no-clear-force

按键说明：
  W / S（或 ↑ / ↓）：沿 ±y 方向绕开障碍物
  D / A（或 → / ←）：沿 ±x 方向推向或远离骨牌链
  R：清空外力并一键无损复位全场景
  Esc：结束脚本
"""

from __future__ import annotations

import argparse
import time

import numpy as np
from orca_gym.devices.keyboard import KeyboardInput, KeyboardInputSourceType
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

TIME_STEP = 0.002   # 物理步长 Δt = 2 ms（500 Hz 物理求解）
FRAME_SKIP = 10     # 每 10 个物理步采样一次键盘（50 Hz 控制频率）
STEP_DT = TIME_STEP * FRAME_SKIP


def find_ball_body(env: OrcaGymEulerEnv) -> str:
    """按关键词查找小球刚体名。"""
    for name in env.model.get_body_names():
        if "ball" in name.lower() or "sphere" in name.lower():
            return name
    raise RuntimeError("当前场景未找到小球刚体，请先载入障碍物骨牌布局。")


def compute_force(keys: dict[str, int], magnitude: float) -> np.ndarray:
    """将键盘方向状态映射为世界坐标系下的水平外力向量 (Fx, Fy, 0)。"""
    fx = float(keys.get("D", 0) or keys.get("Right", 0)) - float(
        keys.get("A", 0) or keys.get("Left", 0)
    )
    fy = float(keys.get("W", 0) or keys.get("Up", 0)) - float(
        keys.get("S", 0) or keys.get("Down", 0)
    )
    vec = np.array([fx, fy, 0.0], dtype=np.float64)
    norm = float(np.linalg.norm(vec))
    if norm > 0.0:
        vec = vec / norm * magnitude
    return vec


def reset_scene(env: OrcaGymEulerEnv) -> None:
    """清空所有残留外力，并将全部物体瞬时复位到初始位姿。"""
    env.clear_all_forces()
    env.reset_simulation()
    env.mj_forward()
    env.render()


def main() -> None:
    parser = argparse.ArgumentParser(description="ORCA Lab 键盘控球绕障撞骨牌")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--force", type=float, default=6.0, help="水平推力大小（牛顿）")
    parser.add_argument(
        "--no-clear-force",
        action="store_true",
        help="对照实验：松开按键时不调用 clear_body_force，观察外力残留导致的加速失控",
    )
    args = parser.parse_args()

    env = OrcaGymEulerEnv(
        frame_skip=FRAME_SKIP,
        orcagym_addr=args.addr,
        agent_names=["KeyboardBall"],
        time_step=TIME_STEP,
        render_mode="human",
    )
    keyboard = KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, args.addr)
    zero_torque = np.zeros(3, dtype=np.float64)

    try:
        reset_scene(env)
        ball_body = find_ball_body(env)
        ctrl = np.zeros(env.model.nu, dtype=np.float32)

        mode_label = "未清零外力（失控对照）" if args.no_clear_force else "正常清零外力"
        print(
            f"已连接 {ball_body} | 模式：{mode_label} | 推力 {args.force:.1f} N\n"
            "请单击 ORCA Lab 视口：W/A/S/D 控球绕障，R 一键复位，Esc 退出。"
        )

        reset_latch = False
        while True:
            tick_start = time.perf_counter()

            # 1. 读取 ORCA Lab 视口实时键盘状态
            keyboard.update()
            keys = keyboard.get_state()

            if keys.get("Esc", 0):
                print("收到 Esc，退出控制循环。")
                break

            # 2. 按下 R 键触发一次全场景复位（防连按抖动）
            if keys.get("R", 0):
                if not reset_latch:
                    reset_scene(env)
                    print("已一键复位小球与全部骨牌。")
                    reset_latch = True
                time.sleep(STEP_DT)
                continue
            reset_latch = False

            # 3. 计算外力并施加到小球；松开按键时必须显式清零外力
            force = compute_force(keys, args.force)
            if np.any(force != 0.0):
                env.apply_body_force(ball_body, force, zero_torque)
            elif not args.no_clear_force:
                env.clear_body_force(ball_body)

            # 4. 推进物理步并同步视口画面
            env.do_simulation(ctrl, FRAME_SKIP)
            env.render()

            # 5. 对齐 50 Hz 实时节拍
            sleep_s = STEP_DT - (time.perf_counter() - tick_start)
            if sleep_s > 0:
                time.sleep(sleep_s)
    except KeyboardInterrupt:
        print("\n收到 Ctrl+C，结束控制。")
    finally:
        env.clear_all_forces()
        keyboard.close()
        env.close()


if __name__ == "__main__":
    main()
