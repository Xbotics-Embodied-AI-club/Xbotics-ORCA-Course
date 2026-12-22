"""中级课公共模块：MicroDuck 14 自由度常量、PD 映射、姿态投影与传感器读取。

提供中级 01–03 全部脚本共用的单一接口，避免关节顺序、默认站立角或传感器名在多个脚本中重复定义。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

# MicroDuck 14 个驱动关节的标准顺序（与 ONNX 策略及网页仿真台完全一致）
JOINT_ORDER: tuple[str, ...] = (
    "left_hip_yaw",
    "left_hip_roll",
    "left_hip_pitch",
    "left_knee",
    "left_ankle",
    "neck_pitch",
    "head_pitch",
    "head_yaw",
    "head_roll",
    "right_hip_yaw",
    "right_hip_roll",
    "right_hip_pitch",
    "right_knee",
    "right_ankle",
)

# 14 关节默认站立角度（单位：弧度；左右腿按镜像符号对称）
DEFAULT_POSE = np.array(
    [
        0.0,
        -0.08726646,
        -0.457924,
        -0.004940,
        0.452984,
        0.34906585,
        0.34906585,
        0.0,
        0.0,
        0.0,
        0.08726646,
        0.457924,
        0.004940,
        -0.452984,
    ],
    dtype=np.float64,
)

# 仿真步长与控制频率：200 Hz 物理求解，每 4 步更新一次策略/轨迹（50 Hz 控制）
TIME_STEP = 0.005
FRAME_SKIP = 4
CONTROL_DT = TIME_STEP * FRAME_SKIP

# 执行器默认刚度与力矩上限（对应 MicroDuck 舵机标定参数）
DEFAULT_KP = 0.55
DEFAULT_KD = 0.0
DEFAULT_TAU_LIMIT = 0.96

OBS_SIZE = 61
CMD_SIZE = 13


@dataclass(frozen=True)
class DuckBinding:
    """将 ORCA Lab 场景中的 MicroDuck 实例解析为统一的索引与名称映射。"""

    prefix: str
    joint_names: tuple[str, ...]
    actuator_indices: np.ndarray
    qpos_indices: np.ndarray
    qvel_indices: np.ndarray
    root_qpos_adr: int
    trunk_body: str
    left_ankle_body_id: int
    right_ankle_body_id: int
    gyro_sensor: str
    accel_sensor: str
    ori_sensor: str
    floor_geoms: tuple[str, ...]


def bind_microduck(env: OrcaGymEulerEnv, preferred_prefix: str = "") -> DuckBinding:
    """在当前 ORCA Lab 场景中自动查找 MicroDuck 机器人并建立 14 关节索引。"""
    model = env.model
    adict = model.get_actuator_dict()
    act_names = list(adict.keys())

    # 自动识别场景中的鸭子前缀（例如 duck_000 或 robot_allcollisions_usda_1）
    prefix = preferred_prefix
    if not prefix:
        for an in act_names:
            if an.endswith("_left_hip_yaw"):
                prefix = an[: -len("_left_hip_yaw")]
                break
    if not prefix:
        raise RuntimeError(
            "当前 ORCA Lab 场景未找到 MicroDuck 机器人，请先载入 level-02/layouts/ 中的 MicroDuck 布局。"
        )

    jnames: list[str] = []
    act_idx: list[int] = []
    qpos_idx: list[int] = []
    qvel_idx: list[int] = []
    for suf in JOINT_ORDER:
        target = f"{prefix}_{suf}"
        matches = [i for i, an in enumerate(act_names) if an == target]
        if len(matches) != 1:
            raise RuntimeError(f"未找到执行器 {target}（场景现有：{act_names[:6]}...）")
        ai = matches[0]
        jn = adict[act_names[ai]]["JointName"]
        act_idx.append(ai)
        jnames.append(jn)
        qpos_idx.append(int(env.jnt_qposadr(jn)))
        qvel_idx.append(int(env.jnt_dofadr(jn)))

    root_joint = f"{prefix}_trunk_base_freejoint"
    root_qadr = int(env.jnt_qposadr(root_joint))
    trunk_body = f"{prefix}_trunk_base"
    lf_bid = int(model.body_name2id(f"{prefix}_ankle_left"))
    rf_bid = int(model.body_name2id(f"{prefix}_ankle_right"))

    floor_geoms = tuple(
        g for g in model.get_geom_dict() if "floor" in g.lower() or "ground" in g.lower()
    )

    return DuckBinding(
        prefix=prefix,
        joint_names=tuple(jnames),
        actuator_indices=np.asarray(act_idx, dtype=np.int64),
        qpos_indices=np.asarray(qpos_idx, dtype=np.int64),
        qvel_indices=np.asarray(qvel_idx, dtype=np.int64),
        root_qpos_adr=root_qadr,
        trunk_body=trunk_body,
        left_ankle_body_id=lf_bid,
        right_ankle_body_id=rf_bid,
        gyro_sensor=f"{prefix}_imu_ang_vel",
        accel_sensor=f"{prefix}_imu_accel",
        ori_sensor=f"{prefix}_orientation",
        floor_geoms=floor_geoms,
    )


def bind_all_microducks(env: OrcaGymEulerEnv) -> list[DuckBinding]:
    """发现并绑定当前 ORCA Lab 场景中的全部 MicroDuck 机器人（按名称排序）。"""
    act_names = list(env.model.get_actuator_dict().keys())
    prefixes = sorted({an[: -len("_left_hip_yaw")] for an in act_names if an.endswith("_left_hip_yaw")})
    if not prefixes:
        raise RuntimeError(
            "当前 ORCA Lab 场景未找到 MicroDuck 机器人，请先载入 level-02/layouts/ 中的 MicroDuck 布局。"
        )
    return [bind_microduck(env, preferred_prefix=p) for p in prefixes]


def reset_ducks(
    env: OrcaGymEulerEnv,
    ducks: Sequence[DuckBinding],
    poses: Sequence[tuple[Sequence[float], float]],
    joint_pose: np.ndarray = DEFAULT_POSE,
) -> None:
    """将场景中的多只 MicroDuck 同时复位到指定位置、偏航角与标准站姿，并清空速度。"""
    env.reset_simulation()
    qpos = env.data.qpos.copy()
    for duck, (root_xyz, yaw_rad) in zip(ducks, poses):
        cy, sy = np.cos(0.5 * yaw_rad), np.sin(0.5 * yaw_rad)
        qpos[duck.root_qpos_adr : duck.root_qpos_adr + 7] = [
            float(root_xyz[0]),
            float(root_xyz[1]),
            float(root_xyz[2]),
            float(cy),
            0.0,
            0.0,
            float(sy),
        ]
        qpos[duck.qpos_indices] = np.asarray(joint_pose, dtype=np.float64)
    env.set_joint_qpos(qpos)
    env.set_joint_qvel(np.zeros_like(env.data.qvel))
    env.mj_forward()
    env.render()


def pd_ctrl_multi(
    env: OrcaGymEulerEnv,
    ducks: Sequence[DuckBinding],
    q_targets: Sequence[np.ndarray],
    kps: Sequence[float],
    kds: Sequence[float],
    tau_limit: float = DEFAULT_TAU_LIMIT,
) -> tuple[np.ndarray, list[np.ndarray]]:
    """同时计算多只 MicroDuck 的软件 PD 控制量并合并为一条执行器输入向量。"""
    ctrl = np.zeros(env.model.nu, dtype=np.float32)
    taus: list[np.ndarray] = []
    for duck, q_t, kp, kd in zip(ducks, q_targets, kps, kds):
        q = env.data.qpos[duck.qpos_indices]
        dq = env.data.qvel[duck.qvel_indices]
        tau = np.clip(kp * (q_t - q) - kd * dq, -tau_limit, tau_limit)
        ctrl[duck.actuator_indices] = (q + tau).astype(np.float32)
        taus.append(tau)
    return ctrl, taus


def step_pd_substeps(
    env: OrcaGymEulerEnv,
    ducks: Sequence[DuckBinding],
    q_targets: Sequence[np.ndarray],
    kps: Sequence[float],
    kds: Sequence[float],
    tau_limit: float = DEFAULT_TAU_LIMIT,
    substeps: int = FRAME_SKIP,
) -> list[np.ndarray]:
    """以 200 Hz 逐子步刷新软件 PD 力矩并推进物理，避免 20 ms 内单位增益偏置产生寄生刚度。"""
    last_taus: list[np.ndarray] = []
    for _ in range(substeps):
        ctrl, last_taus = pd_ctrl_multi(env, ducks, q_targets, kps, kds, tau_limit=tau_limit)
        env.do_simulation(ctrl, 1)
    env.render()
    return last_taus


def reset_duck(
    env: OrcaGymEulerEnv,
    duck: DuckBinding,
    root_xyz: Sequence[float] = (0.0, 0.0, 0.125),
    yaw_rad: float = 0.0,
    joint_pose: np.ndarray = DEFAULT_POSE,
) -> None:
    """将 MicroDuck 瞬时复位到指定坐标、偏航角与标准站姿，并清空全部速度。"""
    env.reset_simulation()
    qpos = env.data.qpos.copy()
    cy, sy = np.cos(0.5 * yaw_rad), np.sin(0.5 * yaw_rad)
    qpos[duck.root_qpos_adr : duck.root_qpos_adr + 7] = [
        float(root_xyz[0]),
        float(root_xyz[1]),
        float(root_xyz[2]),
        float(cy),
        0.0,
        0.0,
        float(sy),
    ]
    qpos[duck.qpos_indices] = np.asarray(joint_pose, dtype=np.float64)
    env.set_joint_qpos(qpos)
    env.set_joint_qvel(np.zeros_like(env.data.qvel))
    env.mj_forward()
    env.render()


def pd_ctrl_vector(
    env: OrcaGymEulerEnv,
    duck: DuckBinding,
    q_target: np.ndarray,
    kp: float | np.ndarray = DEFAULT_KP,
    kd: float | np.ndarray = DEFAULT_KD,
    tau_limit: float = DEFAULT_TAU_LIMIT,
) -> tuple[np.ndarray, np.ndarray]:
    """按软件 PD 律计算力矩并映射到 ORCA Lab 执行器输入。

    ORCA Lab 中 MicroDuck 位置执行器的默认增益为 gain=1, bias=-1（即 τ = u - q）。
    因此传入 u = q + clip(Kp*(q* - q) - Kd*dq, -tau_max, +tau_max)，即可在纯公开接口下
    精确实现任意 (Kp, Kd) 与力矩限幅。返回 (ctrl, tau)。
    """
    q = env.data.qpos[duck.qpos_indices]
    dq = env.data.qvel[duck.qvel_indices]
    tau = np.clip(kp * (q_target - q) - kd * dq, -tau_limit, tau_limit)
    ctrl = np.zeros(env.model.nu, dtype=np.float32)
    ctrl[duck.actuator_indices] = (q + tau).astype(np.float32)
    return ctrl, tau


def quat_rotate_inverse(q_wxyz: np.ndarray, v: np.ndarray) -> np.ndarray:
    """将世界系三维向量 v 按四元数 q=[w,x,y,z] 的逆旋转到机体系。"""
    w = float(q_wxyz[0])
    xyz = np.asarray(q_wxyz[1:4], dtype=np.float64)
    t = 2.0 * np.cross(xyz, v)
    return v - w * t + np.cross(xyz, t)


def quat_to_rpy_deg(q_wxyz: np.ndarray) -> tuple[float, float, float]:
    """将四元数 [w, x, y, z] 转为直观的 (roll, pitch, yaw) 角度（度）。"""
    w, x, y, z = [float(v) for v in q_wxyz]
    roll = np.degrees(np.arctan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y)))
    sinp = np.clip(2.0 * (w * y - z * x), -1.0, 1.0)
    pitch = np.degrees(np.arcsin(sinp))
    yaw = np.degrees(np.arctan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z)))
    return float(roll), float(pitch), float(yaw)


def read_imu_and_feet(env: OrcaGymEulerEnv, duck: DuckBinding) -> dict[str, np.ndarray | float]:
    """读取当前帧的 IMU（角速度、线加速度、投影重力、姿态角）与左右足底垂直接触力。"""
    sdata = env.query_sensor_data([duck.gyro_sensor, duck.accel_sensor])
    gyro = np.asarray(sdata[duck.gyro_sensor], dtype=np.float64)
    accel = np.asarray(sdata[duck.accel_sensor], dtype=np.float64)
    quat = np.asarray(env.data.body_xquat(duck.trunk_body), dtype=np.float64)
    proj_g = quat_rotate_inverse(quat, np.array([0.0, 0.0, -1.0]))
    roll, pitch, yaw = quat_to_rpy_deg(quat)

    # cfrc_ext 每行布局为 [mx, my, mz, fx, fy, fz]，第 5 列即世界系垂直反力 Fz（牛顿）
    cfrc = env.get_cfrc_ext()
    left_fz = max(0.0, float(cfrc[duck.left_ankle_body_id, 5]))
    right_fz = max(0.0, float(cfrc[duck.right_ankle_body_id, 5]))

    return {
        "pos": np.asarray(env.data.body_xpos(duck.trunk_body), dtype=np.float64).copy(),
        "quat": quat.copy(),
        "gyro": gyro,
        "accel": accel,
        "proj_g": proj_g,
        "roll_deg": roll,
        "pitch_deg": pitch,
        "yaw_deg": yaw,
        "left_fz": left_fz,
        "right_fz": right_fz,
    }


def build_policy_obs(
    env: OrcaGymEulerEnv,
    duck: DuckBinding,
    last_action: np.ndarray,
    command: np.ndarray,
) -> np.ndarray:
    """组装与 MicroDuck ONNX 策略严格对齐的 61 维观测向量。"""
    gyro = np.asarray(
        env.query_sensor_data([duck.gyro_sensor])[duck.gyro_sensor], dtype=np.float32
    )
    quat = np.asarray(env.data.body_xquat(duck.trunk_body), dtype=np.float64)
    proj_g = quat_rotate_inverse(quat, np.array([0.0, 0.0, -1.0])).astype(np.float32)
    q_rel = (env.data.qpos[duck.qpos_indices] - DEFAULT_POSE).astype(np.float32)
    dq = env.data.qvel[duck.qvel_indices].astype(np.float32)
    return np.concatenate(
        [gyro, proj_g, q_rel, dq, last_action.astype(np.float32), command.astype(np.float32)]
    )
