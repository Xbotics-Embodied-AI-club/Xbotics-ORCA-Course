"""中级 03（脚本 3）：SuperMimic 通用参考轨迹跟踪器——在 ORCA Lab 中实跳编舞（支持 .mdm 与 .npz）。

配合在线舞蹈编舞台（https://xbotics-embodied-ai-club.github.io/Xbotics-MiniDuck-Course/_static/web-sim/dance.html）：
  1. 在浏览器中拖拽 20 个动作卡片、自捏姿势并卡节拍编舞，点击「物理试跳」并一键导出 `.mdm` 或 `.npz`；
  2. 运行本脚本，使用同一份 430 维 SuperMimic 通用跟踪策略（`microduck_supermimic.onnx`）在 200 Hz
     MuJoCo + HD-1910 BAM 物理内核中实时闭环跟踪整套舞步，并将每一帧真实物理位姿同步渲染到
     ORCA Lab 26.11.1 的单鸭（`microduck-flat.json`）或三鸭编队（`microduck-arena.json`）视口。

内置 4 支现成 50 Hz 样例舞曲（`level-02/motions/`）：
  - chain_demo.mdm   （17 秒多动作舞蹈串烧：律动 + 旋转 + 前滚翻 + 摆姿）
  - moonwalk.mdm     （太空步，6.0 s）
  - spin_flat.mdm    （原地旋转，2.8 s）
  - roulade_demo.mdm （正头落地前滚翻，5.0 s）

运行：
  uv run python level-02/scripts/07_dance_mimic.py --motion level-02/motions/chain_demo.mdm
  uv run python level-02/scripts/07_dance_mimic.py --motion level-02/motions/spin_flat.mdm
"""

from __future__ import annotations

import argparse
import struct
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np
import onnxruntime as ort
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from duck_common import (  # noqa: E402
    CONTROL_DT,
    DEFAULT_POSE,
    FRAME_SKIP,
    JOINT_ORDER,
    TIME_STEP,
    bind_all_microducks,
    quat_rotate_inverse,
)

ROOT_L2 = Path(__file__).resolve().parent.parent
DEFAULT_MIMIC_ONNX = ROOT_L2 / "policies" / "microduck_supermimic.onnx"
DEFAULT_MOTION = ROOT_L2 / "motions" / "chain_demo.mdm"
HD1910_XML = ROOT_L2 / "assets" / "robot" / "robot_hd1910.xml"

GOAL_OFFSETS = (0, 4, 8, 12, 16, 20)
PROPRIO_DIM = 48
PROPRIO_COMPACT_DIM = 34
REF_FRAME_DIM = 24
REF_COND_DIM = len(GOAL_OFFSETS) * REF_FRAME_DIM  # 144

# HD-1910 舵机 BAM 物理参数（与在线舞蹈编舞台及 0.15.0 固件逐项对齐）
BAM_GAIN = 5.0 * 0.166 * 1.321738701681577
BAM_MAX_PWM = 0.97
BAM_VIN = 6.0
BAM_KT_OVER_R = 0.6237611235393989 / 4.910191564179625
BAM_KT2_OVER_R = (0.6237611235393989 ** 2) / 4.910191564179625
BAM_VISCOUS = 0.0003101648214055195
BAM_FRICTION = 0.015803365327573492
BAM_ARMATURE = 0.0017819049974475338

JOINT_LOWER = np.array(
    [-0.4363, -0.3840, -1.5708, -1.5708, -1.5708, -1.5708, -1.5708, -2.9671, -0.4363,
     -0.5236, -0.3840, -1.5708, -1.5708, -1.5708],
    dtype=np.float64,
)
JOINT_UPPER = np.array(
    [+0.5236, +0.3840, +1.5708, +1.5708, +1.5708, +1.0472, +1.5708, +2.9671, +0.4363,
     +0.4363, +0.3840, +1.5708, +1.5708, +1.5708],
    dtype=np.float64,
)


def quat_apply(q_wxyz: np.ndarray, v: np.ndarray) -> np.ndarray:
    """用四元数 [w, x, y, z] 正向旋转三维向量 v。"""
    w = float(q_wxyz[0])
    xyz = np.asarray(q_wxyz[1:4], dtype=np.float64)
    t = 2.0 * np.cross(xyz, v)
    return v + w * t + np.cross(xyz, t)


@dataclass(frozen=True)
class DanceMotion:
    """50 Hz 参考动作轨迹（统一抽象 .mdm 二进制与 .npz 两种编舞台导出格式）。"""

    name: str
    frames: int
    joint_pos_rel: np.ndarray  # [T, 14] rad (相对 DEFAULT_POSE)
    root_quat: np.ndarray      # [T, 4]  [w, x, y, z]
    root_z: np.ndarray         # [T]     m
    v_body: np.ndarray         # [T, 3]  m/s
    w_body_z: np.ndarray       # [T]     rad/s


def load_mdm(path: Path) -> DanceMotion:
    """解析固件 0.15.0 原生 `.mdm`（MDMT v1）二进制舞蹈文件。"""
    raw = path.read_bytes()
    if len(raw) < 64 or raw[:4] != b"MDMT":
        raise ValueError(f"不是合法的 .mdm（MDMT）动作文件：{path}")
    _, hdr_len, _, _ = struct.unpack_from("<HHII", raw, 4)
    name = raw[16:32].split(b"\x00", 1)[0].decode("ascii", errors="ignore") or path.stem
    num_frames, _fps, stride, _enc, _flags = struct.unpack_from("<IHHHH", raw, 32)
    if stride != 48:
        raise ValueError(f"不支持的 .mdm 帧步长：{stride}")
    arr = np.frombuffer(raw, dtype="<i2", count=num_frames * 24, offset=hdr_len).reshape(num_frames, 24)

    joint_pos_rel = arr[:, 0:14].astype(np.float64) / 10000.0
    root_quat = arr[:, 14:18].astype(np.float64) / 32767.0
    qnorm = np.linalg.norm(root_quat, axis=1, keepdims=True)
    root_quat = np.where(qnorm > 1e-8, root_quat / np.maximum(qnorm, 1e-8), np.array([1.0, 0.0, 0.0, 0.0]))
    root_z = arr[:, 18].astype(np.float64) / 10000.0
    v_body = arr[:, 19:22].astype(np.float64) / 4000.0
    w_body_z = arr[:, 22].astype(np.float64) / 2000.0
    return DanceMotion(name, int(num_frames), joint_pos_rel, root_quat, root_z, v_body, w_body_z)


def load_npz_motion(path: Path) -> DanceMotion:
    """解析在线舞蹈编舞台导出的 50 Hz `.npz` 参考动作文件。"""
    z = np.load(path)
    jpos = np.asarray(z["joint_pos"], dtype=np.float64)
    rpos = np.asarray(z["root_pos"], dtype=np.float64)
    rquat = np.asarray(z["root_quat"], dtype=np.float64)
    rlin = np.asarray(z["root_lin_vel"], dtype=np.float64)
    rang = np.asarray(z["root_ang_vel"], dtype=np.float64)
    T = len(jpos)
    v_body = np.zeros((T, 3), dtype=np.float64)
    w_body_z = np.zeros(T, dtype=np.float64)
    for t in range(T):
        v_body[t] = quat_rotate_inverse(rquat[t], rlin[t])
        w_body_z[t] = quat_rotate_inverse(rquat[t], rang[t])[2]
    return DanceMotion(path.stem, T, jpos - DEFAULT_POSE[None, :], rquat, rpos[:, 2], v_body, w_body_z)


def load_motion(path: Path) -> DanceMotion:
    if not path.is_file():
        raise FileNotFoundError(f"未找到动作文件：{path}")
    return load_mdm(path) if path.suffix.lower() == ".mdm" else load_npz_motion(path)


def build_ref_condition(motion: DanceMotion, frame_idx: int) -> np.ndarray:
    """按 SuperMimic 规范组装未来 6 个锚点 [0,4,8,12,16,20] 的 144 维参考条件向量。"""
    max_i = max(0, motion.frames - 1)
    t_cur = min(max(0, frame_idx), max_i)
    q_cur = motion.root_quat[t_cur]
    out = np.zeros(REF_COND_DIM, dtype=np.float32)
    cur = 0
    for off in GOAL_OFFSETS:
        idx = min(t_cur + off, max_i)
        q = motion.root_quat[idx]
        out[cur : cur + 14] = motion.joint_pos_rel[idx]
        cur += 14
        out[cur : cur + 3] = quat_rotate_inverse(q, np.array([0.0, 0.0, -1.0]))
        cur += 3
        out[cur] = float(motion.root_z[idx])
        cur += 1
        rel_fwd = quat_rotate_inverse(q_cur, quat_apply(q, np.array([1.0, 0.0, 0.0])))
        out[cur : cur + 2] = rel_fwd[:2]
        cur += 2
        out[cur : cur + 3] = motion.v_body[idx]
        cur += 3
        out[cur] = float(motion.w_body_z[idx])
        cur += 1
    return out


class HD1910BamSim:
    """单只 MicroDuck 的 200 Hz MuJoCo + HD-1910 BAM 闭环物理跟踪内核。"""

    def __init__(self, xml_path: Path, history_len: int) -> None:
        spec = mujoco.MjSpec.from_file(str(xml_path))
        spec.worldbody.add_geom(
            name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[0.0, 0.0, 0.05], pos=[0.0, 0.0, 0.0]
        )
        spec.option.timestep = TIME_STEP
        self.model = spec.compile()
        self.data = mujoco.MjData(self.model)

        self.qidx = [self.model.jnt_qposadr[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, j)] for j in JOINT_ORDER]
        self.didx = [self.model.jnt_dofadr[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, j)] for j in JOINT_ORDER]
        self.aidx = [mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_ACTUATOR, j) for j in JOINT_ORDER]
        self.trunk_bid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "trunk_base")
        self.gyro_adr = self.model.sensor_adr[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SENSOR, "imu_ang_vel")]

        # 将 14 个执行器切为纯力矩输入，加载实测 HD-1910 BAM 阻尼、摩擦与转子惯量
        for k in range(14):
            self.model.actuator_gainprm[self.aidx[k], :] = 0.0
            self.model.actuator_gainprm[self.aidx[k], 0] = 1.0
            self.model.actuator_biasprm[self.aidx[k], :] = 0.0
            self.model.dof_damping[self.didx[k]] = BAM_VISCOUS
            self.model.dof_frictionloss[self.didx[k]] = BAM_FRICTION
            self.model.dof_armature[self.didx[k]] = BAM_ARMATURE

        self.h_len = history_len
        self.last_action = np.zeros(14, dtype=np.float32)
        self.history: list[np.ndarray] = []

    def reset(self, motion: DanceMotion) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[0:3] = [0.0, 0.0, float(motion.root_z[0]) + 0.002]
        self.data.qpos[3:7] = motion.root_quat[0]
        for k, qi in enumerate(self.qidx):
            self.data.qpos[qi] = float(DEFAULT_POSE[k] + motion.joint_pos_rel[0, k])
        mujoco.mj_forward(self.model, self.data)
        self.last_action[:] = 0.0
        p0 = self.read_proprio48()
        self.history = [p0.copy() for _ in range(self.h_len)]

    def read_proprio48(self) -> np.ndarray:
        gyro = self.data.sensordata[self.gyro_adr : self.gyro_adr + 3].astype(np.float32)
        pg = quat_rotate_inverse(self.data.xquat[self.trunk_bid], np.array([0.0, 0.0, -1.0])).astype(np.float32)
        q_rel = np.array([self.data.qpos[qi] for qi in self.qidx], dtype=np.float32) - DEFAULT_POSE.astype(np.float32)
        dq = np.array([self.data.qvel[di] for di in self.didx], dtype=np.float32)
        return np.concatenate([gyro, pg, q_rel, dq, self.last_action])

    def step_policy(self, sess: ort.InferenceSession, in_name: str, out_name: str, motion: DanceMotion, frame_idx: int, obs_dim: int) -> tuple[float, bool]:
        p_now = self.read_proprio48()
        self.history = (self.history[1:] + [p_now]) if self.h_len > 1 else [p_now]

        obs = np.zeros(obs_dim, dtype=np.float32)
        cur = 0
        for h in self.history[:-1]:
            obs[cur : cur + 20] = h[:20]
            obs[cur + 20 : cur + 34] = h[34:48]
            cur += PROPRIO_COMPACT_DIM
        obs[cur : cur + PROPRIO_DIM] = self.history[-1]
        cur += PROPRIO_DIM
        obs[cur : cur + REF_COND_DIM] = build_ref_condition(motion, frame_idx)

        act = sess.run([out_name], {in_name: obs[None, :]})[0][0].astype(np.float32)
        self.last_action = act
        qt = np.clip(DEFAULT_POSE + act.astype(np.float64), JOINT_LOWER, JOINT_UPPER)

        # 4 × 5 ms = 20 ms（200 Hz HD-1910 BAM 电压饱和与反电动势阻尼闭环）
        for _ in range(FRAME_SKIP):
            for k in range(14):
                duty = np.clip((qt[k] - self.data.qpos[self.qidx[k]]) * BAM_GAIN, -BAM_MAX_PWM, BAM_MAX_PWM)
                self.data.ctrl[self.aidx[k]] = BAM_VIN * duty * BAM_KT_OVER_R - BAM_KT2_OVER_R * self.data.qvel[self.didx[k]]
            mujoco.mj_step(self.model, self.data)

        qcur = np.array([self.data.qpos[qi] for qi in self.qidx], dtype=np.float64)
        rmse_deg = float(np.degrees(np.sqrt(np.mean((qcur - (DEFAULT_POSE + motion.joint_pos_rel[frame_idx])) ** 2))))
        pg = quat_rotate_inverse(self.data.xquat[self.trunk_bid], np.array([0.0, 0.0, -1.0]))
        ref_g = quat_rotate_inverse(motion.root_quat[frame_idx], np.array([0.0, 0.0, -1.0]))
        fell = bool(pg[2] > -0.5 and ref_g[2] < -0.8)
        return rmse_deg, fell

    def root_and_joints(self) -> tuple[np.ndarray, np.ndarray]:
        root7 = self.data.qpos[0:7].copy()
        j14 = np.array([self.data.qpos[qi] for qi in self.qidx], dtype=np.float64)
        return root7, j14


def default_offsets(n: int, spacing: float = 0.48) -> list[tuple[float, float]]:
    if n == 1:
        return [(0.0, 0.0)]
    y0 = -0.5 * spacing * (n - 1)
    return [(0.0, y0 + i * spacing) for i in range(n)]


def main() -> None:
    parser = argparse.ArgumentParser(description="SuperMimic 通用舞蹈跟踪器——ORCA Lab 3D 实时编舞回放")
    parser.add_argument("--addr", default="localhost:50051", help="ORCA Lab gRPC 地址")
    parser.add_argument("--onnx", type=Path, default=DEFAULT_MIMIC_ONNX, help="SuperMimic ONNX 权重路径")
    parser.add_argument("--motion", type=Path, default=DEFAULT_MOTION, help="舞蹈动作文件（.mdm 或 .npz）")
    parser.add_argument("--phase-shift", type=int, default=0, help="多鸭编队每只鸭子错拍起步帧数（0=齐舞，15=错峰接力）")
    parser.add_argument("--repeat", type=int, default=1, help="循环次数")
    parser.add_argument("--max-seconds", type=float, default=0.0, help="大于 0 时限制最大播放时长（秒）")
    parser.add_argument("--no-realtime", action="store_true", help="关闭实时节流")
    args = parser.parse_args()

    motion = load_motion(args.motion)
    opts = ort.SessionOptions()
    opts.log_severity_level = 2
    sess = ort.InferenceSession(str(args.onnx), opts, providers=["CPUExecutionProvider"])
    in_name = sess.get_inputs()[0].name
    out_name = sess.get_outputs()[0].name
    obs_dim = int(sess.get_inputs()[0].shape[-1])
    h_len = 1 + (obs_dim - PROPRIO_DIM - REF_COND_DIM) // PROPRIO_COMPACT_DIM
    print(
        f"已加载 SuperMimic 跟踪器：{args.onnx.name}（{obs_dim} 维，{h_len} 帧历史）\n"
        f"舞蹈曲目：{motion.name}（{motion.frames} 帧，{motion.frames / 50.0:.2f} s）"
    )

    env = OrcaGymEulerEnv(
        frame_skip=FRAME_SKIP,
        orcagym_addr=args.addr,
        agent_names=["DuckDanceMimic"],
        time_step=TIME_STEP,
        render_mode="human",
    )
    try:
        ducks = bind_all_microducks(env)
        n = len(ducks)
        offsets = default_offsets(n, spacing=0.46)
        sims = [HD1910BamSim(HD1910_XML, h_len) for _ in range(n)]
        for s in sims:
            s.reset(motion)

        env.reset_simulation()
        total_frames = motion.frames * max(1, args.repeat)
        if args.max_seconds > 0:
            total_frames = min(total_frames, int(round(args.max_seconds / CONTROL_DT)))

        rmse_acc: list[float] = []
        fell_ticks = 0
        for step in range(total_frames):
            t0 = time.perf_counter()
            qpos_orca = env.data.qpos.copy()
            for i, (duck, sim, (ox, oy)) in enumerate(zip(ducks, sims, offsets)):
                f_idx = max(0, step - i * args.phase_shift) % motion.frames
                rmse, fell = sim.step_policy(sess, in_name, out_name, motion, f_idx, obs_dim)
                if i == 0:
                    rmse_acc.append(rmse)
                    if fell:
                        fell_ticks += 1
                root7, j14 = sim.root_and_joints()
                root7[0] += ox
                root7[1] += oy
                qpos_orca[duck.root_qpos_adr : duck.root_qpos_adr + 7] = root7
                qpos_orca[duck.qpos_indices] = j14

            env.set_joint_qpos(qpos_orca)
            env.set_joint_qvel(np.zeros_like(env.data.qvel))
            env.mj_forward()
            env.render()

            if step % 50 == 0:
                r0, _ = sims[0].root_and_joints()
                print(
                    f"t={step * CONTROL_DT:5.2f}s | 帧 {step % motion.frames:4d}/{motion.frames} | "
                    f"pos=({r0[0]:+.2f},{r0[1]:+.2f},{r0[2]*100:4.1f}cm) | RMSE={rmse_acc[-1]:4.1f}°"
                )

            if not args.no_realtime:
                rem = CONTROL_DT - (time.perf_counter() - t0)
                if rem > 0:
                    time.sleep(rem)

        print(
            f"舞蹈完成 [{motion.name}] | {n} 只 MicroDuck | 平均关节跟踪 RMSE={np.mean(rmse_acc):.1f}° | "
            f"倾倒帧数={fell_ticks}/{total_frames}"
        )
    except KeyboardInterrupt:
        print("\n收到 Ctrl+C，结束舞蹈回放。")
    finally:
        env.close()


if __name__ == "__main__":
    main()
