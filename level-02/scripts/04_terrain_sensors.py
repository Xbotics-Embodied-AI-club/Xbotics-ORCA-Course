"""中级 02（脚本 2）：组合地形一键切换、头载相机/IMU/足底接触力同步读取与摩擦对照。

在 ORCA Lab 26.11.1 中连接 MicroDuck 组合地形场景（6° 斜坡 + 起伏粗糙面 + 蓝冰低摩擦区，无台阶），
同步读取三类传感器：
  1. 第一视角头载相机（head_camera，640×480 RGB，按安装朝向自动旋正）
  2. 机身 IMU（三轴角速度、线加速度、四元数与机体系投影重力 g_b）
  3. 左右足底垂直接触反力（cfrc_ext 第 5 列 Fz，单位：牛顿）

用法：
  1. 交互式一键切地形 + 实时打印三传感器读数：
       uv run python level-02/scripts/04_terrain_sensors.py
     按键：1=平地  2=6°斜坡  3=粗糙凸丘  4=蓝冰低摩擦(μ=0.15)  5=组合赛道全程  R=复位  Esc=退出
  2. 正常地面 (μ=1.0) vs 蓝冰低摩擦 (μ=0.12) 闭环对照并出图：
       uv run python level-02/scripts/04_terrain_sensors.py --compare-friction --save-plot friction_compare.png
  3. 同步导出第一视角相机帧与传感器序列（用于多屏同帧回放分析）：
       uv run python level-02/scripts/04_terrain_sensors.py --zone combo --duration 14 --dump-dir ./sensor_run
"""

from __future__ import annotations

import argparse
import json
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

# 各测试区的起始坐标（与 level-02/assets/terrains/combo_track.usda 严格对应）
ZONES: dict[str, tuple[str, tuple[float, float, float]]] = {
    "flat": ("平地参考区", (-0.65, 0.0, 0.125)),
    "slope": ("6° 缓坡区", (0.20, -0.10, 0.125)),
    "rough": ("起伏粗糙区", (1.26, -0.10, 0.125)),
    "ice": ("蓝冰低摩擦区 (μ=0.15)", (2.42, -0.05, 0.128)),
    "combo": ("组合赛道全程（平地→斜坡→粗糙→蓝冰）", (0.00, -0.16, 0.125)),
}


def set_friction_for_zone(
    env: OrcaGymEulerEnv,
    mu_floor: float,
    mu_ice: float,
    mu_feet: float | None = None,
) -> None:
    """设置地面、蓝冰区与双足底碰撞体的滑动摩擦系数。

    MuJoCo 默认按接触双方摩擦系数的较大值生效：μ_eff = max(μ_foot, μ_ground)。
    因此要模拟真实冰面打滑，必须同步把双足底碰撞体 (foot_collision) 与冰面摩擦一起调低。
    """
    updates: dict[str, np.ndarray] = {}
    for g in env.model.get_geom_dict():
        gl = g.lower()
        if "visual" in gl:
            continue
        if "ice" in gl:
            updates[g] = np.array([mu_ice, 0.005, 0.0001], dtype=np.float64)
        elif "floor" in gl or "ground" in gl:
            updates[g] = np.array([mu_floor, 0.005, 0.0001], dtype=np.float64)
        elif mu_feet is not None and "foot_collision" in gl:
            updates[g] = np.array([mu_feet, 0.005, 0.0001], dtype=np.float64)
    if updates:
        env.set_geom_friction(updates)


def read_upright_head_camera(env: OrcaGymEulerEnv, rot_k: int = -1) -> np.ndarray | None:
    """从 ORCA Lab 相机流管理器读取最新一帧头载 RGB 图像并旋正为水平视角。"""
    rm = env.get_recorder_manager() if hasattr(env, "get_recorder_manager") else None
    if rm is None:
        return None
    frame = rm.get_last_decoded_frame("head_camera")
    if frame is None:
        return None
    arr = np.asarray(frame, dtype=np.uint8)
    return np.ascontiguousarray(np.rot90(arr, rot_k)) if rot_k % 4 != 0 else arr


def run_segment(
    env: OrcaGymEulerEnv,
    sess: ort.InferenceSession,
    in_name: str,
    out_name: str,
    start_xyz: tuple[float, float, float],
    vx: float,
    duration: float,
    mu_floor: float,
    mu_ice: float,
    realtime: bool,
    capture_cam: bool = False,
    dump_dir: Path | None = None,
    cam_rot_k: int = -1,
) -> dict[str, np.ndarray]:
    """在指定起点与摩擦配置下运行一次闭环行走并记录完整传感器波形。"""
    duck = bind_microduck(env)
    reset_duck(env, duck, root_xyz=start_xyz)
    # 若整段均为低摩擦测试（mu_floor == mu_ice < 0.5），同步调低双足摩擦；组合赛道上进入蓝冰区 (x≥2.38m) 时自动切换
    on_ice = (mu_floor < 0.5) or (start_xyz[0] >= 2.38)
    set_friction_for_zone(env, mu_floor=mu_floor, mu_ice=mu_ice, mu_feet=mu_ice if on_ice else 1.0)

    steps = int(round(duration / CONTROL_DT))
    cmd = np.zeros(CMD_SIZE, dtype=np.float32)
    cmd[0] = float(vx)
    last_action = np.zeros(len(JOINT_ORDER), dtype=np.float32)

    ts = np.zeros(steps)
    xs = np.zeros(steps)
    ys = np.zeros(steps)
    zs = np.zeros(steps)
    rolls = np.zeros(steps)
    pitches = np.zeros(steps)
    yaws = np.zeros(steps)
    lfz = np.zeros(steps)
    rfz = np.zeros(steps)
    pgz = np.zeros(steps)

    frames_dir = None
    if dump_dir is not None:
        frames_dir = dump_dir / "head_frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
    saved_frames = 0

    for k in range(steps):
        t0 = time.perf_counter()
        obs = build_policy_obs(env, duck, last_action, cmd)
        action = sess.run([out_name], {in_name: obs[None, :]})[0][0].astype(np.float32)
        last_action = action
        ctrl, _ = pd_ctrl_vector(
            env, duck, DEFAULT_POSE + action.astype(np.float64),
            kp=DEFAULT_KP, kd=DEFAULT_KD, tau_limit=DEFAULT_TAU_LIMIT,
        )
        env.do_simulation(ctrl, FRAME_SKIP)
        env.render()

        tel = read_imu_and_feet(env, duck)
        ts[k] = k * CONTROL_DT
        xs[k], ys[k], zs[k] = tel["pos"]
        # 组合赛道进入/离开蓝冰区（x ≥ 2.38 m）时动态同步足底接触摩擦
        now_ice = (mu_floor < 0.5) or (xs[k] >= 2.38)
        if now_ice != on_ice:
            on_ice = now_ice
            set_friction_for_zone(env, mu_floor=mu_floor, mu_ice=mu_ice, mu_feet=mu_ice if on_ice else 1.0)
        rolls[k], pitches[k], yaws[k] = tel["roll_deg"], tel["pitch_deg"], tel["yaw_deg"]
        lfz[k], rfz[k] = tel["left_fz"], tel["right_fz"]
        pgz[k] = float(tel["proj_g"][2])

        if capture_cam and frames_dir is not None and k % 2 == 0:
            img = read_upright_head_camera(env, rot_k=cam_rot_k)
            if img is not None:
                from PIL import Image

                Image.fromarray(img).save(frames_dir / f"f_{k:04d}.jpg", quality=88)
                saved_frames += 1

        if realtime:
            rem = CONTROL_DT - (time.perf_counter() - t0)
            if rem > 0:
                time.sleep(rem)

    out = {
        "t": ts, "x": xs, "y": ys, "z": zs,
        "roll": rolls, "pitch": pitches, "yaw": yaws,
        "left_fz": lfz, "right_fz": rfz, "proj_g_z": pgz,
    }
    if dump_dir is not None:
        dump_dir.mkdir(parents=True, exist_ok=True)
        (dump_dir / "telemetry.json").write_text(
            json.dumps({k: v.tolist() for k, v in out.items()}, indent=2), encoding="utf-8"
        )
        print(f"已导出传感器数据与 {saved_frames} 张头载相机帧到 {dump_dir}")
    return out


def plot_friction_compare(
    normal: dict[str, np.ndarray],
    ice: dict[str, np.ndarray],
    mu_ice: float,
    out_path: Path,
) -> None:
    """绘制正常地面 vs 低摩擦冰面四通道传感器对照图（位移、偏航漂移、姿态倾角、左右足底反力）。"""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    import os

    for fp in (
        os.environ.get("XBOTICS_FIG_FONT", ""),
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyh.ttc",
    ):
        if fp and Path(fp).is_file():
            font_manager.fontManager.addfont(fp)
            plt.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
            break
    plt.rcParams["axes.unicode_minus"] = False

    fig, axes = plt.subplots(2, 2, figsize=(10.2, 6.6), sharex=True, dpi=180)
    fig.patch.set_facecolor("#ffffff")
    fig.suptitle(
        rf"MicroDuck 正常地面 ($\mu=1.0$) 与低摩擦冰面 ($\mu={mu_ice:.2f}$) 多传感器实测对照",
        fontsize=12.8,
        fontweight="bold",
        y=0.98,
    )

    c_norm, c_ice = "#1d4ed8", "#0284c7"
    t = normal["t"]

    # (a) 前进位移 Δx
    ax = axes[0, 0]
    ax.plot(t, normal["x"] - normal["x"][0], color=c_norm, lw=2.3, label=r"正常地面 ($\mu=1.0$)")
    ax.plot(t, ice["x"] - ice["x"][0], color="#ea580c", lw=2.1, ls="--", label=rf"低摩擦冰面 ($\mu={mu_ice:.2f}$)")
    ax.set_ylabel("前进位移 Δx (m)", fontsize=10.5)
    ax.set_title("前进推进效率（打滑导致步距缩水）", fontsize=10.8, fontweight="bold")
    ax.grid(True, alpha=0.28, ls="--")
    ax.legend(loc="upper left", fontsize=9.0, frameon=True, facecolor="#ffffff")

    # (b) 航向偏航漂移 yaw（相位解缠，避免跨越 ±180° 出现竖直跳变线）
    ax = axes[0, 1]
    yaw_norm = np.degrees(np.unwrap(np.radians(normal["yaw"])))
    yaw_ice = np.degrees(np.unwrap(np.radians(ice["yaw"])))
    ax.plot(t, yaw_norm - yaw_norm[0], color=c_norm, lw=2.3, label=r"正常地面 ($\mu=1.0$)")
    ax.plot(t, yaw_ice - yaw_ice[0], color="#ea580c", lw=2.1, ls="--", label=rf"低摩擦冰面 ($\mu={mu_ice:.2f}$)")
    ax.axhline(0.0, color="#94a3b8", lw=0.9, ls=":")
    ax.set_ylabel("偏航角漂移 Δyaw (°)", fontsize=10.5)
    ax.set_title("IMU 航向漂移（低摩擦足底侧滑）", fontsize=10.8, fontweight="bold")
    ax.grid(True, alpha=0.28, ls="--")

    # (c) IMU 横滚姿态倾角（同做相位解缠，清晰呈现翻倒过程）
    ax = axes[1, 0]
    roll_norm = np.degrees(np.unwrap(np.radians(normal["roll"])))
    roll_ice = np.degrees(np.unwrap(np.radians(ice["roll"])))
    ax.plot(t, roll_norm, color=c_norm, lw=1.9, label="正常地面 Roll")
    ax.plot(t, roll_ice, color="#ea580c", lw=1.8, ls="--", label="冰面 Roll")
    ax.set_ylabel("机身横滚角 Roll (°)", fontsize=10.5)
    ax.set_xlabel("仿真时间 t (s)", fontsize=10.5)
    ax.set_title("IMU 横滚姿态波动", fontsize=10.8, fontweight="bold")
    ax.grid(True, alpha=0.28, ls="--")
    ax.legend(loc="upper right", fontsize=8.8, frameon=True, facecolor="#ffffff")

    # (d) 正常地面左右足底垂直接触力 Fz（清晰呈现双足交替支撑相位）
    ax = axes[1, 1]
    ax.plot(t, normal["left_fz"], color="#1d4ed8", lw=1.7, label="左脚 Fz（正常地面）")
    ax.plot(t, normal["right_fz"], color="#ea580c", lw=1.7, alpha=0.88, label="右脚 Fz（正常地面）")
    ax.axhline(7.16, color="#64748b", lw=1.0, ls=":", label="整机重力 mg ≈ 7.16 N")
    ax.set_ylabel("足底垂直反力 Fz (N)", fontsize=10.5)
    ax.set_xlabel("仿真时间 t (s)", fontsize=10.5)
    ax.set_title("双足交替着地接触力波形（步频约 2.8 Hz）", fontsize=10.8, fontweight="bold")
    ax.grid(True, alpha=0.28, ls="--")
    ax.legend(loc="upper right", fontsize=8.5, frameon=True, facecolor="#ffffff")

    for row in axes:
        for a in row:
            a.spines["top"].set_visible(False)
            a.spines["right"].set_visible(False)
            a.set_xlim(0.0, float(t[-1]))

    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.94])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor="#ffffff")
    plt.close(fig)
    print(f"已保存摩擦与多传感器对照图：{out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="MicroDuck 组合地形切换与多传感器同步读取")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--onnx", type=Path, default=DEFAULT_ONNX, help="用于地形测试的 ONNX 行走策略")
    parser.add_argument("--zone", choices=list(ZONES.keys()), default=None, help="指定单个区域自动测试")
    parser.add_argument("--duration", type=float, default=6.0, help="自动测试时长（秒）")
    parser.add_argument("--vx", type=float, default=0.30, help="自动行走前进速度指令 m/s")
    parser.add_argument("--ice-mu", type=float, default=0.12, help="低摩擦冰面滑动摩擦系数 μ")
    parser.add_argument("--compare-friction", action="store_true", help="运行正常地面 vs 低摩擦冰面双组对照")
    parser.add_argument("--save-plot", type=Path, default=None, help="保存摩擦与多传感器对照图 PNG")
    parser.add_argument("--dump-dir", type=Path, default=None, help="同步导出头载相机帧与 JSON 遥测")
    parser.add_argument("--cam-rot-k", type=int, default=-1, help="头载相机 90° 逆时针旋转次数（默认 -1 即顺时针 90°）")
    parser.add_argument("--no-realtime", action="store_true", help="关闭实时节流")
    args = parser.parse_args()

    opts = ort.SessionOptions()
    opts.log_severity_level = 2
    sess = ort.InferenceSession(str(args.onnx), opts, providers=["CPUExecutionProvider"])
    in_name, out_name = sess.get_inputs()[0].name, sess.get_outputs()[0].name

    env = OrcaGymEulerEnv(
        frame_skip=FRAME_SKIP,
        orcagym_addr=args.addr,
        agent_names=["DuckTerrainSensors"],
        time_step=TIME_STEP,
        render_mode="human",
    )
    use_cam = args.dump_dir is not None or (not args.compare_friction and args.zone is None)
    if use_cam:
        try:
            env.start_streaming("head_camera", capture_rgb=True)
            time.sleep(1.2)
        except Exception as exc:
            print(f"提示：未启用 head_camera 图像流（{exc}），继续输出 IMU 与足底接触力。")
            use_cam = False

    try:
        if args.compare_friction:
            print(f">>> [1/2] 正常地面行走（μ=1.00，时长 {args.duration:.1f}s）")
            d_norm = run_segment(
                env, sess, in_name, out_name,
                start_xyz=ZONES["flat"][1], vx=args.vx, duration=args.duration,
                mu_floor=1.0, mu_ice=1.0, realtime=not args.no_realtime,
            )
            print(f"    前进 Δx={d_norm['x'][-1]-d_norm['x'][0]:+.3f} m | 末态偏航={d_norm['yaw'][-1]-d_norm['yaw'][0]:+.1f}° | 平均双足合力={np.mean(d_norm['left_fz']+d_norm['right_fz']):.2f} N")
            print(f">>> [2/2] 低摩擦冰面行走（μ={args.ice_mu:.2f}，时长 {args.duration:.1f}s）")
            d_ice = run_segment(
                env, sess, in_name, out_name,
                start_xyz=ZONES["flat"][1], vx=args.vx, duration=args.duration,
                mu_floor=args.ice_mu, mu_ice=args.ice_mu, realtime=not args.no_realtime,
            )
            print(f"    前进 Δx={d_ice['x'][-1]-d_ice['x'][0]:+.3f} m | 末态偏航={d_ice['yaw'][-1]-d_ice['yaw'][0]:+.1f}° | 平均双足合力={np.mean(d_ice['left_fz']+d_ice['right_fz']):.2f} N")
            if args.save_plot is not None:
                plot_friction_compare(d_norm, d_ice, args.ice_mu, args.save_plot)
            return

        if args.zone is not None:
            label, xyz = ZONES[args.zone]
            print(f">>> 自动区域测试：{label} | 起点={xyz} | 冰面 μ={args.ice_mu:.2f} | 时长={args.duration:.1f}s")
            d = run_segment(
                env, sess, in_name, out_name,
                start_xyz=xyz, vx=args.vx, duration=args.duration,
                mu_floor=1.0, mu_ice=args.ice_mu, realtime=not args.no_realtime,
                capture_cam=use_cam, dump_dir=args.dump_dir, cam_rot_k=args.cam_rot_k,
            )
            dx = float(d["x"][-1] - d["x"][0])
            print(
                f"完成：Δx={dx:+.3f} m | z=[{np.min(d['z'])*100:.2f}, {np.max(d['z'])*100:.2f}] cm | "
                f"max|roll|={np.max(np.abs(d['roll'])):.1f}° | max|pitch|={np.max(np.abs(d['pitch'])):.1f}° | "
                f"mean Fz(L+R)={np.mean(d['left_fz']+d['right_fz']):.2f} N"
            )
            return

        # 交互模式：一键切换地形区域并实时打印三传感器读数
        keyboard = KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, args.addr)
        duck = bind_microduck(env)
        cur_zone = "combo"
        reset_duck(env, duck, root_xyz=ZONES[cur_zone][1])
        set_friction_for_zone(env, mu_floor=1.0, mu_ice=args.ice_mu)
        last_action = np.zeros(len(JOINT_ORDER), dtype=np.float32)
        cmd = np.zeros(CMD_SIZE, dtype=np.float32)
        cmd[0] = float(args.vx)
        print(
            "交互式组合地形与多传感观察已启动：\n"
            "  1=平地  2=6°斜坡  3=粗糙凸丘  4=蓝冰区(μ=0.15)  5=组合赛道全程  R=复位  Esc=退出"
        )
        key_map = {"1": "flat", "2": "slope", "3": "rough", "4": "ice", "5": "combo"}
        latch = ""
        step = 0
        try:
            while True:
                t0 = time.perf_counter()
                keyboard.update()
                keys = keyboard.get_state()
                if keys.get("Esc", 0):
                    break
                if keys.get("R", 0):
                    if latch != "R":
                        reset_duck(env, duck, root_xyz=ZONES[cur_zone][1])
                        set_friction_for_zone(env, mu_floor=1.0, mu_ice=args.ice_mu)
                        last_action[:] = 0.0
                        latch = "R"
                        print(f"已复位至当前区：{ZONES[cur_zone][0]}")
                    time.sleep(CONTROL_DT)
                    continue
                switched = False
                for k, zkey in key_map.items():
                    if keys.get(k, 0):
                        if latch != k:
                            cur_zone = zkey
                            reset_duck(env, duck, root_xyz=ZONES[cur_zone][1])
                            set_friction_for_zone(env, mu_floor=1.0, mu_ice=args.ice_mu)
                            last_action[:] = 0.0
                            latch = k
                            print(f"切换至 [{k}] {ZONES[cur_zone][0]}（起点 {ZONES[cur_zone][1]}）")
                        switched = True
                        break
                if not switched:
                    latch = ""

                obs = build_policy_obs(env, duck, last_action, cmd)
                action = sess.run([out_name], {in_name: obs[None, :]})[0][0].astype(np.float32)
                last_action = action
                ctrl, _ = pd_ctrl_vector(
                    env, duck, DEFAULT_POSE + action.astype(np.float64),
                    kp=DEFAULT_KP, kd=DEFAULT_KD, tau_limit=DEFAULT_TAU_LIMIT,
                )
                env.do_simulation(ctrl, FRAME_SKIP)
                env.render()
                step += 1

                if step % 25 == 0:
                    tel = read_imu_and_feet(env, duck)
                    cam_img = read_upright_head_camera(env, rot_k=args.cam_rot_k) if use_cam else None
                    cam_tag = f"{cam_img.shape[1]}×{cam_img.shape[0]} RGB" if cam_img is not None else "待帧"
                    print(
                        f"[{ZONES[cur_zone][0][:5]}] x={tel['pos'][0]:+.2f}m z={tel['pos'][2]*100:5.1f}cm | "
                        f"IMU(r/p)=({tel['roll_deg']:+5.1f}°,{tel['pitch_deg']:+5.1f}°) g_z={tel['proj_g'][2]:+.3f} | "
                        f"足力 L={tel['left_fz']:4.1f}N R={tel['right_fz']:4.1f}N | 相机={cam_tag}"
                    )

                rem = CONTROL_DT - (time.perf_counter() - t0)
                if rem > 0:
                    time.sleep(rem)
        finally:
            keyboard.close()
    finally:
        env.close()


if __name__ == "__main__":
    main()
