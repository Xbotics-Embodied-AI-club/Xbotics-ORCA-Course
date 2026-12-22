"""中级 01（脚本 1）：MicroDuck 14 关节 PD 参数对照实验与跟踪曲线绘制。

通过软件 PD 力矩律 τ = clip(Kp*(q* - q) - Kd*dq, -tau_max, +tau_max) 驱动 MicroDuck 在 ORCA Lab
中执行平衡深蹲-起身阶跃轨迹，直观对比三组典型参数：
  - soft      （偏软塌坐）：Kp 过小，重力导致明显下沉与大稳态误差
  - oscillate （欠阻尼抖动）：Kp 过大且 Kd=0，在 50 Hz 零阶保持下出现超调与高频振荡
  - smooth    （平稳跟踪）：刚度与阻尼匹配，动作干脆、无超调、站姿稳定

使用步骤：
  1. 在 ORCA Lab 中打开 level-02/layouts/microduck-flat.json，以「无仿真程序（手动启动）」启动仿真。
  2. 在仓库根目录运行单组实验或一键三组对照出图：
       uv run python level-02/scripts/01_pd_tuning.py --preset smooth
       uv run python level-02/scripts/01_pd_tuning.py --preset soft
       uv run python level-02/scripts/01_pd_tuning.py --preset oscillate
       uv run python level-02/scripts/01_pd_tuning.py --compare-all --save-plot pd_curves.png
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

# 确保直接运行脚本时能找到同目录下的公共模块
sys.path.insert(0, str(Path(__file__).resolve().parent))
from duck_common import (  # noqa: E402
    CONTROL_DT,
    DEFAULT_POSE,
    DEFAULT_TAU_LIMIT,
    FRAME_SKIP,
    JOINT_ORDER,
    TIME_STEP,
    bind_all_microducks,
    bind_microduck,
    pd_ctrl_multi,
    pd_ctrl_vector,
    reset_duck,
    reset_ducks,
)

# 三组经典 PD 预设（经 ORCA Lab 26.11.1 实测标定）
PRESETS: dict[str, dict[str, float | str]] = {
    "soft": {
        "label": "偏软塌坐（Kp=0.25, Kd=0.005）",
        "kp": 0.25,
        "kd": 0.005,
        "tau_limit": DEFAULT_TAU_LIMIT,
    },
    "oscillate": {
        "label": "欠阻尼抖动（Kp=8.50, Kd=0.000）",
        "kp": 8.50,
        "kd": 0.000,
        "tau_limit": DEFAULT_TAU_LIMIT,
    },
    "smooth": {
        "label": "平稳跟踪（Kp=2.40, Kd=0.090）",
        "kp": 2.40,
        "kd": 0.090,
        "tau_limit": DEFAULT_TAU_LIMIT,
    },
}

# 平衡深蹲增量（按运动学雅可比求解：Δq_hip + Δq_ankle = Δq_knee 保证脚底贴平，
# 且 Δq_hip = 0.525·Δq_knee 保持全身质心垂直落在双脚支撑面中央，下蹲约 1.8 cm 不倾倒）
SQUAT_DELTA = np.zeros(len(JOINT_ORDER), dtype=np.float64)
SQUAT_DELTA[JOINT_ORDER.index("left_hip_pitch")] = +0.34
SQUAT_DELTA[JOINT_ORDER.index("left_knee")] = +0.65
SQUAT_DELTA[JOINT_ORDER.index("left_ankle")] = +0.31
SQUAT_DELTA[JOINT_ORDER.index("right_hip_pitch")] = -0.34
SQUAT_DELTA[JOINT_ORDER.index("right_knee")] = -0.65
SQUAT_DELTA[JOINT_ORDER.index("right_ankle")] = -0.31

TRACK_JOINT = "left_knee"
TRACK_IDX = JOINT_ORDER.index(TRACK_JOINT)


def target_pose_at(t: float) -> np.ndarray:
    """生成 6 秒阶跃-保持深蹲目标轨迹：站立 (0–1.2s) → 深蹲 (1.2–3.4s) → 站起 (3.4–6.0s)。"""
    if 1.2 <= t < 3.4:
        return DEFAULT_POSE + SQUAT_DELTA
    return DEFAULT_POSE.copy()


def run_single(
    env: OrcaGymEulerEnv,
    kp: float,
    kd: float,
    tau_limit: float,
    duration: float,
    realtime: bool,
) -> dict[str, np.ndarray]:
    """执行一次闭环 PD 跟踪并记录左膝角度、力矩与机身高度。"""
    duck = bind_microduck(env)
    reset_duck(env, duck)
    # 复位后先用标准站姿稳定 0.24 s，消除初始触地弹跳
    for _ in range(12):
        ctrl, _ = pd_ctrl_vector(env, duck, DEFAULT_POSE, kp=2.4, kd=0.09, tau_limit=tau_limit)
        env.do_simulation(ctrl, FRAME_SKIP)
        env.render()

    steps = int(round(duration / CONTROL_DT))
    ts = np.zeros(steps, dtype=np.float64)
    q_ref_arr = np.zeros(steps, dtype=np.float64)
    q_meas_arr = np.zeros(steps, dtype=np.float64)
    tau_arr = np.zeros(steps, dtype=np.float64)
    trunk_z_arr = np.zeros(steps, dtype=np.float64)

    for k in range(steps):
        t0 = time.perf_counter()
        t = k * CONTROL_DT
        q_target = target_pose_at(t)
        ctrl, tau = pd_ctrl_vector(env, duck, q_target, kp=kp, kd=kd, tau_limit=tau_limit)
        env.do_simulation(ctrl, FRAME_SKIP)
        env.render()

        ts[k] = t
        q_ref_arr[k] = float(q_target[TRACK_IDX])
        q_meas_arr[k] = float(env.data.qpos[duck.qpos_indices[TRACK_IDX]])
        tau_arr[k] = float(tau[TRACK_IDX])
        trunk_z_arr[k] = float(env.data.body_xpos(duck.trunk_body)[2])

        if realtime:
            rem = CONTROL_DT - (time.perf_counter() - t0)
            if rem > 0:
                time.sleep(rem)

    # 统计深蹲稳态段（t ∈ [2.2, 3.2] s）跟踪误差、超调与抖动
    steady = (ts >= 2.2) & (ts <= 3.2)
    step_seg = (ts >= 1.2) & (ts <= 2.2)
    ss_err_deg = float(np.degrees(np.mean(np.abs(q_ref_arr[steady] - q_meas_arr[steady]))))
    peak_overshoot_deg = float(
        np.degrees(np.max(np.maximum(0.0, q_meas_arr[step_seg] - q_ref_arr[step_seg])))
    )
    jitter_deg = float(np.degrees(np.std(np.diff(q_meas_arr[step_seg]))))
    min_z_cm = float(np.min(trunk_z_arr) * 100.0)
    print(
        f"Kp={kp:.2f}, Kd={kd:.3f} | 稳态误差={ss_err_deg:5.2f}° | "
        f"最大下冲/超调={peak_overshoot_deg:5.2f}° | 稳态抖动={jitter_deg:4.2f}° | "
        f"最低机身高度={min_z_cm:5.2f} cm"
    )
    return {
        "t": ts,
        "q_ref": q_ref_arr,
        "q_meas": q_meas_arr,
        "tau": tau_arr,
        "trunk_z": trunk_z_arr,
        "ss_err_deg": np.array([ss_err_deg]),
        "jitter_deg": np.array([jitter_deg]),
        "min_z_cm": np.array([min_z_cm]),
    }


def save_csv(path: Path, data: dict[str, np.ndarray]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["t_s", "q_ref_rad", "q_meas_rad", "tau_nm", "trunk_z_m"])
        for i in range(len(data["t"])):
            w.writerow(
                [
                    f"{data['t'][i]:.4f}",
                    f"{data['q_ref'][i]:.6f}",
                    f"{data['q_meas'][i]:.6f}",
                    f"{data['tau'][i]:.6f}",
                    f"{data['trunk_z'][i]:.6f}",
                ]
            )


def plot_comparison(results: dict[str, dict[str, np.ndarray]], out_path: Path) -> None:
    """绘制出版级三组 PD 对照图：上排为左膝阶跃跟踪角度，下排为机身高度与输出力矩。"""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    import os

    # 自动匹配中文衬线/无衬线字体（兼容 Linux 与 Windows）
    font_candidates = [
        os.environ.get("XBOTICS_FIG_FONT", ""),
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyh.ttc",
    ]
    for fp in font_candidates:
        if fp and Path(fp).is_file():
            font_manager.fontManager.addfont(fp)
            prop = font_manager.FontProperties(fname=fp)
            plt.rcParams["font.family"] = prop.get_name()
            break
    plt.rcParams["axes.unicode_minus"] = False

    colors = {"soft": "#d97706", "oscillate": "#dc2626", "smooth": "#1d4ed8"}
    styles = {"soft": "--", "oscillate": "-", "smooth": "-"}
    widths = {"soft": 2.0, "oscillate": 1.6, "smooth": 2.4}

    fig, axes = plt.subplots(3, 1, figsize=(9.6, 8.0), sharex=True, dpi=180)
    fig.patch.set_facecolor("#ffffff")
    fig.suptitle(
        "MicroDuck 三组 PD 参数闭环阶跃跟踪实测对照（ORCA Lab 26.11.1，50 Hz）",
        fontsize=13,
        fontweight="bold",
        y=0.985,
    )

    ref_t = results["smooth"]["t"]
    ref_deg = np.degrees(results["smooth"]["q_ref"])

    # (a) 左膝关节角阶跃跟踪
    ax = axes[0]
    ax.plot(ref_t, ref_deg, color="#0f172a", lw=2.0, ls=":", label="目标关节角 q*（左膝）", zorder=5)
    for key in ("soft", "oscillate", "smooth"):
        d = results[key]
        ax.plot(
            d["t"],
            np.degrees(d["q_meas"]),
            color=colors[key],
            ls=styles[key],
            lw=widths[key],
            label=str(PRESETS[key]["label"]),
        )
    ax.set_ylabel("左膝关节角 (°)", fontsize=11)
    ax.grid(True, alpha=0.28, linestyle="--")
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.03),
        ncol=2,
        fontsize=9.3,
        frameon=True,
        facecolor="#ffffff",
        edgecolor="#cbd5e1",
    )

    # (b) 机身质心高度（直接体现是否偏软塌坐或弹跳）
    ax = axes[1]
    for key in ("soft", "oscillate", "smooth"):
        d = results[key]
        ax.plot(
            d["t"],
            d["trunk_z"] * 100.0,
            color=colors[key],
            ls=styles[key],
            lw=widths[key],
            label=str(PRESETS[key]["label"]),
        )
    ax.set_ylabel("机身高度 z (cm)", fontsize=11)
    ax.grid(True, alpha=0.28, linestyle="--")

    # (c) 左膝输出力矩（清晰呈现限幅饱和与高频抖振）
    ax = axes[2]
    ax.axhline(+DEFAULT_TAU_LIMIT, color="#64748b", lw=1.0, ls=":")
    ax.axhline(-DEFAULT_TAU_LIMIT, color="#64748b", lw=1.0, ls=":", label=rf"力矩限幅 $\pm {DEFAULT_TAU_LIMIT:.2f}\ \mathrm{{N\cdot m}}$")
    for key in ("soft", "oscillate", "smooth"):
        d = results[key]
        ax.plot(
            d["t"],
            d["tau"],
            color=colors[key],
            ls=styles[key],
            lw=widths[key],
        )
    ax.set_ylabel(r"左膝力矩 $\tau\ (\mathrm{N\cdot m})$", fontsize=11)
    ax.set_xlabel("仿真时间 t (s)", fontsize=11)
    ax.grid(True, alpha=0.28, linestyle="--")
    ax.legend(loc="upper right", fontsize=9.5, frameon=True, facecolor="#ffffff")

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlim(0.0, float(ref_t[-1]))

    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.94])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor="#ffffff")
    plt.close(fig)
    print(f"已保存三组 PD 对照图：{out_path}")


def run_arena(
    env: OrcaGymEulerEnv,
    duration: float,
    realtime: bool,
) -> None:
    """三鸭同屏对照：在 microduck-arena.json 中让左/中/右三只 MicroDuck 同时跑 soft / oscillate / smooth。"""
    ducks = bind_all_microducks(env)
    if len(ducks) < 3:
        raise RuntimeError(f"--arena 需要场景中至少有 3 只 MicroDuck（当前仅找到 {len(ducks)} 只），请载入 level-02/layouts/microduck-arena.json")
    ducks = ducks[:3]
    # 沿 Y 轴一字排开（镜头位于 +X 朝 -X 看：画面左 y=-0.42 为 soft，中 y=0 为 oscillate，右 y=+0.42 为 smooth）
    poses = [((0.0, -0.42, 0.125), 0.0), ((0.0, 0.0, 0.125), 0.0), ((0.0, 0.42, 0.125), 0.0)]
    reset_ducks(env, ducks, poses)
    for _ in range(12):
        ctrl, _ = pd_ctrl_multi(env, ducks, [DEFAULT_POSE] * 3, [2.4, 2.4, 2.4], [0.09, 0.09, 0.09])
        env.do_simulation(ctrl, FRAME_SKIP)
        env.render()

    order = ("soft", "oscillate", "smooth")
    kps = [float(PRESETS[k]["kp"]) for k in order]
    kds = [float(PRESETS[k]["kd"]) for k in order]
    steps = int(round(duration / CONTROL_DT))
    print("三鸭同屏 PD 对照启动：左=soft(Kp=0.25) | 中=oscillate(Kp=8.50, Kd=0) | 右=smooth(Kp=2.40, Kd=0.09)")
    for k in range(steps):
        t0 = time.perf_counter()
        t = k * CONTROL_DT
        q_target = target_pose_at(t)
        ctrl, _ = pd_ctrl_multi(env, ducks, [q_target] * 3, kps, kds, tau_limit=DEFAULT_TAU_LIMIT)
        env.do_simulation(ctrl, FRAME_SKIP)
        env.render()
        if realtime:
            rem = CONTROL_DT - (time.perf_counter() - t0)
            if rem > 0:
                time.sleep(rem)
    for name, duck in zip(order, ducks):
        z_cm = float(env.data.body_xpos(duck.trunk_body)[2]) * 100.0
        print(f"  [{name:9s}] 终态机身高度 z = {z_cm:5.2f} cm")


def main() -> None:
    parser = argparse.ArgumentParser(description="MicroDuck 14 关节 PD 参数调优与曲线记录")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--preset", choices=list(PRESETS.keys()), default="smooth", help="预设参数组")
    parser.add_argument("--kp", type=float, default=None, help="自定义比例刚度 Kp（覆盖预设）")
    parser.add_argument("--kd", type=float, default=None, help="自定义微分阻尼 Kd（覆盖预设）")
    parser.add_argument("--tau-limit", type=float, default=DEFAULT_TAU_LIMIT, help="单关节力矩上限 (N·m)")
    parser.add_argument("--duration", type=float, default=6.0, help="单次实验时长（秒）")
    parser.add_argument("--compare-all", action="store_true", help="连续运行 soft / oscillate / smooth 三组对照")
    parser.add_argument("--arena", action="store_true", help="三只 MicroDuck 同屏并行对比 soft / oscillate / smooth")
    parser.add_argument("--save-csv", type=Path, default=None, help="保存单次实验遥测数据 CSV")
    parser.add_argument("--save-plot", type=Path, default=None, help="保存三组对照曲线图 PNG")
    parser.add_argument("--no-realtime", action="store_true", help="关闭实时节流以最快速度采样")
    args = parser.parse_args()

    env = OrcaGymEulerEnv(
        frame_skip=FRAME_SKIP,
        orcagym_addr=args.addr,
        agent_names=["DuckPDTuning"],
        time_step=TIME_STEP,
        render_mode="human",
    )
    try:
        if args.arena:
            run_arena(env, duration=args.duration, realtime=not args.no_realtime)
        elif args.compare_all:
            results: dict[str, dict[str, np.ndarray]] = {}
            for key in ("soft", "oscillate", "smooth"):
                p = PRESETS[key]
                print(f"\n>>> 运行预设 [{key}] {p['label']}")
                results[key] = run_single(
                    env,
                    kp=float(p["kp"]),
                    kd=float(p["kd"]),
                    tau_limit=float(p["tau_limit"]),
                    duration=args.duration,
                    realtime=not args.no_realtime,
                )
            if args.save_plot is not None:
                plot_comparison(results, args.save_plot)
        else:
            p = PRESETS[args.preset]
            kp = float(p["kp"]) if args.kp is None else args.kp
            kd = float(p["kd"]) if args.kd is None else args.kd
            print(f"运行单组 PD 实验：preset={args.preset}, Kp={kp:.2f}, Kd={kd:.3f}, tau_limit={args.tau_limit:.2f}")
            data = run_single(env, kp=kp, kd=kd, tau_limit=args.tau_limit, duration=args.duration, realtime=not args.no_realtime)
            if args.save_csv is not None:
                save_csv(args.save_csv, data)
                print(f"已保存遥测数据：{args.save_csv}")
    finally:
        env.close()


if __name__ == "__main__":
    main()
