"""入门 02（脚本 1）：最小仿真主循环与时间步长对比。

使用步骤：
  1. 在 ORCA Lab 中打开布局 level-01/layouts/domino-scene.json（或 domino-obstacle-scene.json）。
  2. 点击右上角「运行」，在弹窗中选择「无仿真程序（手动启动）」并启动。
  3. 另开一个终端，在课程仓库根目录运行本脚本：
       uv run python level-01/scripts/01_minimal_loop.py --time-step 0.002
  4. 在 ORCA Lab 中点击「停止」，按第 2 步重新启动，让骨牌回到初始位置，再运行对照步长：
       uv run python level-01/scripts/01_minimal_loop.py --time-step 0.06

脚本把连接那一刻的场景当作初始状态，因此两次运行之间需要重新启动仿真。
"""

from __future__ import annotations

import argparse
import time

import numpy as np
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv


def find_ball_body(env: OrcaGymEulerEnv) -> str:
    """按关键词自动查找小球刚体名，避免硬编码场景前缀。"""
    for name in env.model.get_body_names():
        if "ball" in name.lower() or "sphere" in name.lower():
            return name
    raise RuntimeError("当前场景未找到小球刚体，请先载入骨牌赛道布局。")


def main() -> None:
    parser = argparse.ArgumentParser(description="ORCA Lab 最小仿真主循环")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--time-step", type=float, default=0.002, help="物理步长 Δt（秒）")
    parser.add_argument("--control-freq", type=float, default=50.0, help="目标控制频率（Hz）")
    parser.add_argument("--duration", type=float, default=5.0, help="仿真运行时长（秒）")
    args = parser.parse_args()

    # 每帧推进的子步数：frame_skip × time_step ≈ 1 / control_freq
    frame_skip = max(1, round(1.0 / (args.control_freq * args.time_step)))
    step_dt = args.time_step * frame_skip

    env = OrcaGymEulerEnv(
        frame_skip=frame_skip,
        orcagym_addr=args.addr,
        agent_names=["MinimalLoop"],
        time_step=args.time_step,
        render_mode="human",
    )

    try:
        # 复位物理状态并同步到三维视口
        env.reset_simulation()
        env.mj_forward()
        env.render()

        ball_body = find_ball_body(env)
        ctrl = np.zeros(env.model.nu, dtype=np.float32)
        print(
            f"已连接 {ball_body} | Δt = {args.time_step:.4f} s, "
            f"frame_skip = {frame_skip}, 控制频率 = {1.0 / step_dt:.1f} Hz"
        )

        n_ticks = int(round(args.duration / step_dt))
        wall_start = time.perf_counter()

        for tick in range(1, n_ticks + 1):
            # 1. 推进 frame_skip 个物理步并推送渲染帧
            env.do_simulation(ctrl, frame_skip)
            env.render()

            # 2. 每 0.5 秒打印一次小球实时坐标
            sim_t = float(env.data.time)
            if tick % max(1, round(0.5 / step_dt)) == 0:
                pos = np.asarray(env.data.body_xpos(ball_body)).copy()
                print(
                    f"t_sim = {sim_t:5.2f} s | "
                    f"位置 = ({pos[0]:+6.3f}, {pos[1]:+6.3f}, {pos[2]:+6.3f}) m"
                )

            # 3. 按真实时间节拍休眠，使视口保持 1× 实时速度
            sleep_s = (wall_start + tick * step_dt) - time.perf_counter()
            if sleep_s > 0:
                time.sleep(sleep_s)
    finally:
        env.close()


if __name__ == "__main__":
    main()
