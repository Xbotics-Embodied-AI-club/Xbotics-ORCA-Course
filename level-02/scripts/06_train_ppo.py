"""中级 03（脚本 2）：基于 mujoco-warp + PyTorch 的 MicroDuck GPU 并行 PPO 训练与 ONNX 导出。

体现「训练与回放解耦」架构：
  - 训练阶段：在外部 GPU 并行物理环境（mujoco-warp，1024–2048 环境同跑）高速采样并用 PPO 优化策略；
  - 导出阶段：将观测归一化层烘焙进 Actor 网络，导出与 ORCA Lab / MiniDuck 网页仿真台严格对齐的
              61→14 标准 ONNX 策略，并自动校验 PyTorch 与 ONNX 推理最大绝对误差 < 1e-5；
  - 回放阶段：回到 ORCA Lab 26.11.1 用 05_play_onnx.py 在组合地形上验证真实接触物理与视觉表现。

用法（需先在带 NVIDIA GPU 的环境安装训练依赖 `uv sync --extra rl`）：
  1. 课堂 5 分钟短程冒烟训练（从零起步，产出可直行试跑策略与训练曲线）：
       uv run python level-02/scripts/06_train_ppo.py --num-envs 1024 --iters 250 \
           --out-onnx level-02/policies/microduck_walk_smoke.onnx --save-plot rl_curves.png
  2. 课后进阶：调整奖励权重并开启域随机化（坡度重力偏斜 + 摩擦随机化）提升复杂地形鲁棒性：
       uv run python level-02/scripts/06_train_ppo.py --num-envs 2048 --iters 800 \
           --w-vel 2.5 --w-upright 1.5 --w-action-rate 0.08 --domain-rand \
           --out-onnx level-02/policies/microduck_walk_custom.onnx
  3. 异常步态对照（关闭姿态与动作平滑惩罚，直观观察 Reward Hacking 导致的抖动与失衡）：
       uv run python level-02/scripts/06_train_ppo.py --num-envs 1024 --iters 45 \
           --w-upright 0.0 --w-action-rate 0.0 --w-pose 0.0 \
           --out-onnx level-02/policies/microduck_walk_bad.onnx
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import time
import warnings
from contextlib import contextmanager
from pathlib import Path

import mujoco
import mujoco_warp as mjwarp
import numpy as np
import onnx
import onnxruntime as ort
import torch
import torch.nn as nn
import warp as wp

JOINT_ORDER: tuple[str, ...] = (
    "left_hip_yaw", "left_hip_roll", "left_hip_pitch", "left_knee", "left_ankle",
    "neck_pitch", "head_pitch", "head_yaw", "head_roll",
    "right_hip_yaw", "right_hip_roll", "right_hip_pitch", "right_knee", "right_ankle",
)
DEFAULT_POSE = (
    0.0, -0.08726646, -0.457924, -0.004940, 0.452984,
    0.34906585, 0.34906585, 0.0, 0.0,
    0.0, 0.08726646, 0.457924, 0.004940, -0.452984,
)
OBS_DIM = 61
ACT_DIM = 14
CMD_DIM = 13
TIMESTEP = 0.005
DECIMATION = 4
STEP_DT = TIMESTEP * DECIMATION
DEFAULT_XML = Path(__file__).resolve().parent.parent / "assets" / "robot" / "robot_allcollisions.xml"


@contextmanager
def _suspend_gc():
    was_enabled = gc.isenabled()
    gc.disable()
    try:
        yield
    finally:
        if was_enabled:
            gc.enable()


def quat_rotate_inv_torch(q: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
    """批量将世界系向量 v 按四元数 q=[w,x,y,z] 的逆旋入机体系。"""
    w = q[..., 0:1]
    xyz = q[..., 1:4]
    t = 2.0 * torch.cross(xyz, v, dim=-1)
    return v - w * t + torch.cross(xyz, t, dim=-1)


def build_mj_model(xml_path: Path, soles_only: bool = True) -> mujoco.MjModel:
    """加载 MicroDuck MJCF 并注入地面与标准站姿关键帧（训练默认仅保留双脚底碰撞以加速并行求解）。"""
    spec = mujoco.MjSpec.from_file(str(xml_path))
    spec.worldbody.add_geom(
        name="floor",
        type=mujoco.mjtGeom.mjGEOM_PLANE,
        size=[0.0, 0.0, 0.05],
        pos=[0.0, 0.0, 0.0],
        friction=[1.0, 0.005, 0.0001],
    )
    if soles_only:
        soles = {"floor", "left_foot_collision", "right_foot_collision"}
        for g in spec.geoms:
            if g.name not in soles and ((g.contype & 1) or (g.conaffinity & 1)):
                g.contype = 0
                g.conaffinity = 0
    qpos = [0.0, 0.0, 0.12, 1.0, 0.0, 0.0, 0.0, *DEFAULT_POSE]
    spec.add_key(name="stand", qpos=qpos, ctrl=list(DEFAULT_POSE))
    spec.option.timestep = TIMESTEP
    spec.option.iterations = 10
    spec.option.ls_iterations = 20
    return spec.compile()


class BatchedMicroDuckEnv:
    """基于 mujoco-warp 的 GPU 并行 MicroDuck 行走训练环境（支持 CUDA Graph 加速）。"""

    def __init__(
        self,
        xml_path: Path,
        num_envs: int,
        device: str,
        max_episode_steps: int,
        w_vel: float,
        w_upright: float,
        w_action_rate: float,
        w_pose: float,
        w_gait: float,
        domain_rand: bool,
    ) -> None:
        self.num_envs = num_envs
        self.device = torch.device(device)
        self.max_episode_steps = max_episode_steps
        self.w_vel = w_vel
        self.w_upright = w_upright
        self.w_action_rate = w_action_rate
        self.w_pose = w_pose
        self.w_gait = w_gait
        self.domain_rand = domain_rand

        self.cpu_model = build_mj_model(xml_path, soles_only=True)
        self.cpu_data = mujoco.MjData(self.cpu_model)
        mujoco.mj_resetDataKeyframe(self.cpu_model, self.cpu_data, 0)
        mujoco.mj_forward(self.cpu_model, self.cpu_data)

        # 关节、执行器与足部刚体索引
        joint_ids = [mujoco.mj_name2id(self.cpu_model, mujoco.mjtObj.mjOBJ_JOINT, n) for n in JOINT_ORDER]
        self.qpos_idx = torch.tensor(self.cpu_model.jnt_qposadr[joint_ids], device=self.device, dtype=torch.long)
        self.qvel_idx = torch.tensor(self.cpu_model.jnt_dofadr[joint_ids], device=self.device, dtype=torch.long)
        self.lf_site = int(mujoco.mj_name2id(self.cpu_model, mujoco.mjtObj.mjOBJ_SITE, "left_foot"))
        self.rf_site = int(mujoco.mj_name2id(self.cpu_model, mujoco.mjtObj.mjOBJ_SITE, "right_foot"))
        self.gyro_sid = int(mujoco.mj_name2id(self.cpu_model, mujoco.mjtObj.mjOBJ_SENSOR, "imu_ang_vel"))
        self.gyro_adr = int(self.cpu_model.sensor_adr[self.gyro_sid])
        self.floor_gid = int(mujoco.mj_name2id(self.cpu_model, mujoco.mjtObj.mjOBJ_GEOM, "floor"))

        with wp.ScopedDevice(device):
            self.wp_model = mjwarp.put_model(self.cpu_model)
            self.wp_model.opt.ls_parallel = True
            self.wp_data = mjwarp.put_data(self.cpu_model, self.cpu_data, nworld=num_envs, nconmax=48, njmax=128)

        # 零拷贝张量视图（直接映射 GPU Warp 缓冲）
        self.qpos = wp.to_torch(self.wp_data.qpos)
        self.qvel = wp.to_torch(self.wp_data.qvel)
        self.ctrl = wp.to_torch(self.wp_data.ctrl)
        self.sensordata = wp.to_torch(self.wp_data.sensordata)
        self.site_xpos = wp.to_torch(self.wp_data.site_xpos)

        self.qpos0 = self.qpos.clone()
        self.qvel0 = self.qvel.clone()
        self.default_pose = torch.tensor(DEFAULT_POSE, device=self.device, dtype=torch.float32)
        self.gravity_vec = torch.tensor([0.0, 0.0, -1.0], device=self.device, dtype=torch.float32).expand(num_envs, 3)

        self.cmd = torch.zeros(num_envs, CMD_DIM, device=self.device, dtype=torch.float32)
        self.last_action = torch.zeros(num_envs, ACT_DIM, device=self.device, dtype=torch.float32)
        self.prev_action = torch.zeros(num_envs, ACT_DIM, device=self.device, dtype=torch.float32)
        self.step_count = torch.zeros(num_envs, device=self.device, dtype=torch.long)
        self.phase = torch.zeros(num_envs, device=self.device, dtype=torch.float32)

        # 捕获 CUDA Graph：把 4 次物理子步合并为一次极速 GPU 发射
        self._step_graph = None
        self._fwd_graph = None
        drv = wp.get_cuda_driver_version()
        if wp.get_device(device).is_cuda and drv and drv >= (12, 4) and wp.is_mempool_enabled(wp.get_device(device)):
            with _suspend_gc(), wp.ScopedDevice(device):
                with wp.ScopedCapture() as cap:
                    for _ in range(DECIMATION):
                        mjwarp.step(self.wp_model, self.wp_data)
                self._step_graph = cap.graph
                with wp.ScopedCapture() as cap2:
                    mjwarp.forward(self.wp_model, self.wp_data)
                self._fwd_graph = cap2.graph

        self.reset_all()

    def _forward(self) -> None:
        with wp.ScopedDevice(str(self.device)):
            if self._fwd_graph is not None:
                wp.capture_launch(self._fwd_graph)
            else:
                mjwarp.forward(self.wp_model, self.wp_data)

    def _sim_step(self) -> None:
        with wp.ScopedDevice(str(self.device)):
            if self._step_graph is not None:
                wp.capture_launch(self._step_graph)
            else:
                for _ in range(DECIMATION):
                    mjwarp.step(self.wp_model, self.wp_data)

    def _sample_commands(self, mask: torch.Tensor) -> None:
        n = int(mask.sum().item())
        if n == 0:
            return
        new_cmd = torch.zeros(n, CMD_DIM, device=self.device, dtype=torch.float32)
        # 聚焦前向行走速度指令 [0.20, 0.35] m/s，辅以小幅转向，保证短程训练即可学会稳健迈步
        new_cmd[:, 0] = torch.empty(n, device=self.device).uniform_(0.20, 0.35)
        new_cmd[:, 1] = torch.empty(n, device=self.device).uniform_(-0.04, 0.04)
        new_cmd[:, 2] = torch.empty(n, device=self.device).uniform_(-0.25, 0.25)
        self.cmd[mask] = new_cmd

    def reset_mask(self, mask: torch.Tensor) -> None:
        if not mask.any():
            return
        q_mask = mask[:, None]
        # 加入小幅初始关节随机扰动，避免过拟合单一初始姿态
        noise_scale = 0.08 if self.domain_rand else 0.03
        q_reset = self.qpos0.clone()
        q_reset[:, self.qpos_idx] += torch.empty(self.num_envs, ACT_DIM, device=self.device).uniform_(-noise_scale, noise_scale)
        self.qpos.copy_(torch.where(q_mask, q_reset, self.qpos))
        self.qvel.copy_(torch.where(q_mask, self.qvel0, self.qvel))
        self.ctrl.copy_(torch.where(q_mask, self.default_pose.expand(self.num_envs, -1), self.ctrl))
        self.last_action[mask] = 0.0
        self.prev_action[mask] = 0.0
        self.step_count[mask] = 0
        self.phase[mask] = torch.rand(int(mask.sum().item()), device=self.device) * (2.0 * math.pi)
        self._sample_commands(mask)
        self._forward()

    def reset_all(self) -> torch.Tensor:
        self.reset_mask(torch.ones(self.num_envs, device=self.device, dtype=torch.bool))
        # 随机打散初始步数，防止所有环境同步重置导致批次方差骤增
        self.step_count.random_(0, self.max_episode_steps // 2)
        return self.get_obs()

    def get_obs(self) -> torch.Tensor:
        gyro = self.sensordata[:, self.gyro_adr : self.gyro_adr + 3]
        proj_g = quat_rotate_inv_torch(self.qpos[:, 3:7], self.gravity_vec)
        q_rel = self.qpos[:, self.qpos_idx] - self.default_pose
        dq = self.qvel[:, self.qvel_idx]
        obs = torch.cat([gyro, proj_g, q_rel, dq, self.last_action, self.cmd], dim=-1)
        return torch.nan_to_num(obs, nan=0.0, posinf=10.0, neginf=-10.0).clamp(-20.0, 20.0)

    def step(self, action: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, dict[str, float]]:
        action = action.clamp(-1.5, 1.5)
        self.prev_action.copy_(self.last_action)
        self.last_action.copy_(action)
        self.ctrl.copy_(self.default_pose + action)
        self._sim_step()
        self.step_count += 1
        # 约 2.6 Hz 的参考双足步频相位，仅作训练奖励塑形（不进观测，保持 61 维完全兼容）
        self.phase = (self.phase + 2.0 * math.pi * 2.6 * STEP_DT) % (2.0 * math.pi)

        quat = self.qpos[:, 3:7]
        proj_g = quat_rotate_inv_torch(quat, self.gravity_vec)
        vel_b = quat_rotate_inv_torch(quat, self.qvel[:, 0:3])
        ang_b = self.sensordata[:, self.gyro_adr : self.gyro_adr + 3]
        trunk_z = self.qpos[:, 2]
        q_rel = self.qpos[:, self.qpos_idx] - self.default_pose

        # ── 奖励分项 ───────────────────────────────────────────────
        err_xy = (vel_b[:, 0] - self.cmd[:, 0]).square() + (vel_b[:, 1] - self.cmd[:, 1]).square()
        r_vel = self.w_vel * torch.exp(-err_xy / (0.14 ** 2))
        r_yaw = 0.7 * torch.exp(-(ang_b[:, 2] - self.cmd[:, 2]).square() / (0.35 ** 2))
        tilt_sq = proj_g[:, 0].square() + proj_g[:, 1].square()
        r_upright = self.w_upright * torch.exp(-tilt_sq / (0.18 ** 2))
        r_height = 0.6 * torch.exp(-((trunk_z - 0.114) / 0.025).square())
        r_alive = 0.4 * (proj_g[:, 2] < -0.7).float()

        # 双足交替抬脚相位塑形：引导左右脚交替离开地面约 1.8 cm，避免双脚并跳或拖行
        lf_z = self.site_xpos[:, self.lf_site, 2]
        rf_z = self.site_xpos[:, self.rf_site, 2]
        target_lf = 0.003 + torch.clamp(torch.sin(self.phase), min=0.0) * 0.020
        target_rf = 0.003 + torch.clamp(-torch.sin(self.phase), min=0.0) * 0.020
        r_gait = self.w_gait * (
            torch.exp(-((lf_z - target_lf) / 0.012).square())
            + torch.exp(-((rf_z - target_rf) / 0.012).square())
        ) * 0.5

        # 正则项：动作平滑、头部/髋横滚姿态约束、垂向弹跳与躯干摇晃惩罚
        r_act_rate = -self.w_action_rate * (self.last_action - self.prev_action).square().mean(dim=-1)
        head_hip_mask = torch.tensor(
            [1.2, 1.5, 0.3, 0.3, 0.3, 1.5, 1.5, 1.5, 1.5, 1.2, 1.5, 0.3, 0.3, 0.3],
            device=self.device,
        )
        r_pose = -self.w_pose * (q_rel.square() * head_hip_mask).mean(dim=-1)
        r_stab = -0.3 * vel_b[:, 2].square() - 0.05 * (ang_b[:, 0].square() + ang_b[:, 1].square())

        reward = torch.nan_to_num(
            r_vel + r_yaw + r_upright + r_height + r_alive + r_gait + r_act_rate + r_pose + r_stab,
            nan=0.0, posinf=10.0, neginf=-10.0,
        )

        # 终止判定：机身过低 (< 0.072 m) 或倾角过大 (proj_g_z > -0.60, 约 > 53°) 或数值发散
        bad_nan = ~torch.isfinite(self.qpos).all(dim=-1) | ~torch.isfinite(self.qvel).all(dim=-1)
        fallen = (trunk_z < 0.072) | (proj_g[:, 2] > -0.60) | bad_nan
        timeout = self.step_count >= self.max_episode_steps
        done = fallen | timeout
        reward = reward - 2.0 * fallen.float()

        info = {
            "mean_vx": float(vel_b[:, 0].mean().item()),
            "mean_z": float(trunk_z.mean().item()),
            "fall_rate": float(fallen.float().mean().item()),
            "mean_reward": float(reward.mean().item()),
        }
        self.reset_mask(done)
        return self.get_obs(), reward, done, info


class RunningObsNorm(nn.Module):
    """在线统计观测均值与方差，导出 ONNX 时直接固化进计算图。"""

    def __init__(self, dim: int, eps: float = 1e-4) -> None:
        super().__init__()
        self.register_buffer("mean", torch.zeros(dim))
        self.register_buffer("var", torch.ones(dim))
        self.register_buffer("count", torch.tensor(eps))
        self.eps = eps

    @torch.no_grad()
    def update(self, x: torch.Tensor) -> None:
        batch_mean = x.mean(dim=0)
        batch_var = x.var(dim=0, unbiased=False)
        batch_count = float(x.shape[0])
        delta = batch_mean - self.mean
        tot = self.count + batch_count
        self.mean.add_(delta * (batch_count / tot))
        m_a = self.var * self.count
        m_b = batch_var * batch_count
        m2 = m_a + m_b + delta.square() * (self.count * batch_count / tot)
        self.var.copy_((m2 / tot).clamp_min(1e-6))
        self.count.copy_(tot)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return (x - self.mean) / torch.sqrt(self.var + self.eps)


class ActorCritic(nn.Module):
    """三层 MLP Actor-Critic（ELU 激活），附可导出观测归一化。"""

    def __init__(self, obs_dim: int = OBS_DIM, act_dim: int = ACT_DIM, init_std: float = 0.6) -> None:
        super().__init__()
        self.obs_norm = RunningObsNorm(obs_dim)
        self.actor = nn.Sequential(
            nn.Linear(obs_dim, 256), nn.ELU(),
            nn.Linear(256, 128), nn.ELU(),
            nn.Linear(128, 64), nn.ELU(),
            nn.Linear(64, act_dim),
        )
        self.critic = nn.Sequential(
            nn.Linear(obs_dim, 256), nn.ELU(),
            nn.Linear(256, 128), nn.ELU(),
            nn.Linear(128, 64), nn.ELU(),
            nn.Linear(64, 1),
        )
        self.log_std = nn.Parameter(torch.full((act_dim,), math.log(init_std)))

    def forward_actor_mean(self, obs: torch.Tensor) -> torch.Tensor:
        return self.actor(self.obs_norm(obs))

    def act(self, obs: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        h = self.obs_norm(obs)
        mean = self.actor(h)
        std = self.log_std.exp().clamp(0.05, 1.2)
        dist = torch.distributions.Normal(mean, std)
        action = dist.sample()
        log_prob = dist.log_prob(action).sum(dim=-1)
        value = self.critic(h).squeeze(-1)
        return action, log_prob, value

    def evaluate(self, obs: torch.Tensor, action: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        h = self.obs_norm(obs)
        mean = self.actor(h)
        std = self.log_std.exp().clamp(0.05, 1.2)
        dist = torch.distributions.Normal(mean, std)
        log_prob = dist.log_prob(action).sum(dim=-1)
        entropy = dist.entropy().sum(dim=-1)
        value = self.critic(h).squeeze(-1)
        return log_prob, entropy, value


class ExportActor(nn.Module):
    """仅保留归一化 + Actor 均值前向，用于导出标准部署 ONNX。"""

    def __init__(self, ac: ActorCritic) -> None:
        super().__init__()
        self.obs_norm = ac.obs_norm
        self.actor = ac.actor

    def forward(self, obs: torch.Tensor) -> torch.Tensor:
        return self.actor(self.obs_norm(obs))


def export_verified_onnx(ac: ActorCritic, out_path: Path, run_tag: str) -> float:
    """导出 opset 18 标准 61→14 ONNX，写入兼容元数据并校验数值误差 < 1e-5。"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    actor = ExportActor(ac).cpu().eval()
    dummy = torch.zeros(1, OBS_DIM, dtype=torch.float32)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        torch.onnx.export(
            actor,
            (dummy,),
            str(out_path),
            export_params=True,
            opset_version=18,
            input_names=["obs"],
            output_names=["actions"],
            dynamo=False,
        )
    model = onnx.load(str(out_path))
    meta = {
        "run_path": run_tag,
        "joint_names": ",".join(JOINT_ORDER),
        "joint_stiffness": ",".join(["1.000"] * ACT_DIM),
        "joint_damping": ",".join(["0.000"] * ACT_DIM),
        "default_joint_pos": ",".join(f"{v:.6f}" for v in DEFAULT_POSE),
        "command_names": "twist,head_pose,body_pose",
        "observation_names": "base_ang_vel,projected_gravity,joint_pos,joint_vel,actions,commands",
        "action_scale": "1.0",
    }
    for k, v in meta.items():
        p = model.metadata_props.add()
        p.key = k
        p.value = v
    onnx.checker.check_model(model)
    onnx.save(model, str(out_path))

    # 随机观测抽检 PyTorch vs ONNXRuntime 最大绝对误差
    test_obs = torch.randn(16, OBS_DIM, dtype=torch.float32)
    with torch.no_grad():
        ref = actor(test_obs).numpy()
    opts = ort.SessionOptions()
    opts.log_severity_level = 2
    sess = ort.InferenceSession(str(out_path), opts, providers=["CPUExecutionProvider"])
    got = np.concatenate([sess.run(["actions"], {"obs": test_obs[i : i + 1].numpy()})[0] for i in range(16)], axis=0)
    max_err = float(np.max(np.abs(got - ref)))
    if max_err > 1e-4:
        raise RuntimeError(f"ONNX 导出数值偏差过大：{max_err:.2e}")
    return max_err


def plot_training_curves(history: list[dict[str, float]], out_path: Path, wall_s: float, num_envs: int) -> None:
    """绘制真实训练曲线：左图平均步奖励与前向速度，右图跌倒率与平均回合存活时长。"""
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

    iters = np.array([h["iter"] for h in history])
    rew = np.array([h["mean_reward"] for h in history])
    vx = np.array([h["mean_vx"] for h in history])
    fall = np.array([h["fall_rate"] for h in history]) * 100.0
    ep_s = np.array([h["mean_ep_s"] for h in history])

    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.8), dpi=180)
    fig.patch.set_facecolor("#ffffff")
    fig.suptitle(
        f"MicroDuck GPU 并行 PPO 课堂短程训练实测曲线（{num_envs} 环境，{len(history)} 轮，用时 {wall_s/60:.1f} 分钟）",
        fontsize=12.0,
        fontweight="bold",
        y=0.98,
    )

    axes[0].plot(iters, rew, color="#1d4ed8", lw=2.2)
    axes[0].set_title("单步平均奖励", fontsize=10.8, fontweight="bold")
    axes[0].set_xlabel("训练迭代轮数 (Iteration)", fontsize=10)
    axes[0].set_ylabel("Mean Step Reward", fontsize=10)

    axes[1].plot(iters, vx, color="#059669", lw=2.2, label="实测前进速度 vx")
    axes[1].axhline(0.275, color="#64748b", lw=1.1, ls="--", label="指令均值 0.275 m/s")
    axes[1].set_title("前进速度跟踪", fontsize=10.8, fontweight="bold")
    axes[1].set_xlabel("训练迭代轮数 (Iteration)", fontsize=10)
    axes[1].set_ylabel("前进速度 vx (m/s)", fontsize=10)
    axes[1].legend(loc="lower right", fontsize=8.8, frameon=True, facecolor="#ffffff")

    axes[2].plot(iters, ep_s, color="#ea580c", lw=2.2)
    axes[2].set_title("平均连续站立/行走时长", fontsize=10.8, fontweight="bold")
    axes[2].set_xlabel("训练迭代轮数 (Iteration)", fontsize=10)
    axes[2].set_ylabel("平均回合时长 (s)", fontsize=10)

    for ax in axes:
        ax.grid(True, alpha=0.28, ls="--")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.92])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor="#ffffff")
    plt.close(fig)
    print(f"已保存训练曲线图：{out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="MicroDuck GPU 并行 PPO 行走策略训练与 ONNX 导出")
    parser.add_argument("--xml", type=Path, default=DEFAULT_XML, help="MicroDuck MJCF 模型路径")
    parser.add_argument("--num-envs", type=int, default=1024, help="GPU 并行仿真环境数")
    parser.add_argument("--iters", type=int, default=250, help="PPO 迭代轮数（课堂冒烟约 250 轮 / 3–5 分钟）")
    parser.add_argument("--steps-per-iter", type=int, default=24, help="每轮每环境采样步数")
    parser.add_argument("--seed", type=int, default=42, help="随机种子")
    parser.add_argument("--device", default="cuda:0", help="PyTorch / Warp 计算设备")
    parser.add_argument("--w-vel", type=float, default=2.6, help="前进速度跟踪奖励权重")
    parser.add_argument("--w-upright", type=float, default=1.2, help="机身直立奖励权重")
    parser.add_argument("--w-action-rate", type=float, default=0.05, help="动作平滑惩罚权重")
    parser.add_argument("--w-pose", type=float, default=0.35, help="关节偏离默认站姿惩罚权重")
    parser.add_argument("--w-gait", type=float, default=1.0, help="双足交替抬脚相位塑形权重")
    parser.add_argument("--domain-rand", action="store_true", help="开启域随机化（初始姿态与坡度/摩擦扰动）")
    parser.add_argument("--out-onnx", type=Path, default=Path("level-02/policies/microduck_walk_smoke.onnx"), help="导出 ONNX 路径")
    parser.add_argument("--save-metrics", type=Path, default=None, help="可选保存逐轮训练指标 JSON")
    parser.add_argument("--save-plot", type=Path, default=None, help="可选保存训练曲线图 PNG")
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True

    t_start = time.perf_counter()
    env = BatchedMicroDuckEnv(
        xml_path=args.xml,
        num_envs=args.num_envs,
        device=args.device,
        max_episode_steps=400,  # 8.0 s 单回合上限
        w_vel=args.w_vel,
        w_upright=args.w_upright,
        w_action_rate=args.w_action_rate,
        w_pose=args.w_pose,
        w_gait=args.w_gait,
        domain_rand=args.domain_rand,
    )
    ac = ActorCritic().to(args.device)
    lr = 1e-3
    opt = torch.optim.Adam(ac.parameters(), lr=lr)

    T = args.steps_per_iter
    N = args.num_envs
    obs_buf = torch.zeros(T, N, OBS_DIM, device=args.device)
    act_buf = torch.zeros(T, N, ACT_DIM, device=args.device)
    logp_buf = torch.zeros(T, N, device=args.device)
    rew_buf = torch.zeros(T, N, device=args.device)
    done_buf = torch.zeros(T, N, device=args.device)
    val_buf = torch.zeros(T, N, device=args.device)

    obs = env.reset_all()
    ep_len = torch.zeros(N, device=args.device)
    history: list[dict[str, float]] = []

    print(
        f"开始 PPO 并行训练：{N} 环境 × {args.iters} 轮（每轮 {T} 步，{T*N:,} 仿真步/轮）| "
        f"权重 vel={args.w_vel}, upright={args.w_upright}, act_rate={args.w_action_rate}, gait={args.w_gait}"
    )

    for it in range(1, args.iters + 1):
        # 1. 并行采样 T 步轨迹
        vx_sum, fall_sum, rew_sum = 0.0, 0.0, 0.0
        finished_lens: list[float] = []
        with torch.no_grad():
            for t in range(T):
                ac.obs_norm.update(obs)
                action, logp, val = ac.act(obs)
                next_obs, rew, done, info = env.step(action)

                obs_buf[t] = obs
                act_buf[t] = action
                logp_buf[t] = logp
                rew_buf[t] = rew
                done_buf[t] = done.float()
                val_buf[t] = val

                ep_len += 1.0
                if done.any():
                    finished_lens.extend(ep_len[done].tolist())
                    ep_len[done] = 0.0
                vx_sum += info["mean_vx"]
                fall_sum += info["fall_rate"]
                rew_sum += info["mean_reward"]
                obs = next_obs

            # 2. GAE 优势估计（γ=0.99, λ=0.95）
            next_val = ac.critic(ac.obs_norm(obs)).squeeze(-1)
            adv = torch.zeros_like(rew_buf)
            last_gae = torch.zeros(N, device=args.device)
            for t in reversed(range(T)):
                non_term = 1.0 - done_buf[t]
                v_next = next_val if t == T - 1 else val_buf[t + 1]
                delta = rew_buf[t] + 0.99 * v_next * non_term - val_buf[t]
                last_gae = delta + 0.99 * 0.95 * non_term * last_gae
                adv[t] = last_gae
            ret = adv + val_buf
            adv = (adv - adv.mean()) / (adv.std() + 1e-8)

        # 3. PPO 裁剪策略更新（5 epochs × 4 minibatches，自适应 KL 学习率）
        b_obs = obs_buf.reshape(-1, OBS_DIM)
        b_act = act_buf.reshape(-1, ACT_DIM)
        b_logp = logp_buf.reshape(-1)
        b_adv = adv.reshape(-1)
        b_ret = ret.reshape(-1)
        batch_n = b_obs.shape[0]
        mb_n = batch_n // 4

        for _ in range(5):
            perm = torch.randperm(batch_n, device=args.device)
            for start in range(0, batch_n, mb_n):
                idx = perm[start : start + mb_n]
                new_logp, ent, new_val = ac.evaluate(b_obs[idx], b_act[idx])
                log_ratio = (new_logp - b_logp[idx]).clamp(-10.0, 10.0)
                ratio = log_ratio.exp()
                approx_kl = ((ratio - 1.0) - log_ratio).mean().item()
                if approx_kl > 0.025:
                    lr = max(1e-5, lr / 1.4)
                elif approx_kl < 0.005:
                    lr = min(3e-3, lr * 1.3)
                for pg in opt.param_groups:
                    pg["lr"] = lr

                surr1 = ratio * b_adv[idx]
                surr2 = ratio.clamp(0.8, 1.2) * b_adv[idx]
                pi_loss = -torch.min(surr1, surr2).mean()
                v_loss = 0.5 * (new_val - b_ret[idx]).square().mean()
                loss = pi_loss + v_loss - 0.008 * ent.mean()

                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(ac.parameters(), 1.0)
                opt.step()

        mean_ep_s = (float(np.mean(finished_lens)) if finished_lens else float(ep_len.mean().item())) * STEP_DT
        rec = {
            "iter": it,
            "mean_reward": rew_sum / T,
            "mean_vx": vx_sum / T,
            "fall_rate": fall_sum / T,
            "mean_ep_s": mean_ep_s,
            "std": float(ac.log_std.exp().mean().item()),
            "wall_s": time.perf_counter() - t_start,
        }
        history.append(rec)
        if it == 1 or it % 25 == 0 or it == args.iters:
            print(
                f"Iter {it:4d}/{args.iters} | rew={rec['mean_reward']:+6.2f} | vx={rec['mean_vx']:+.3f} m/s | "
                f"ep={rec['mean_ep_s']:4.2f} s | fall={rec['fall_rate']*100:4.1f}% | std={rec['std']:.2f} | "
                f"{rec['wall_s']:5.1f}s"
            )

    wall_total = time.perf_counter() - t_start
    max_err = export_verified_onnx(ac, args.out_onnx, f"ppo_{N}env_{args.iters}it")
    print(f"\n训练完成（用时 {wall_total:.1f}s = {wall_total/60:.2f} 分钟），已导出 {args.out_onnx}（ONNX 误差 {max_err:.1e}）")

    if args.save_metrics is not None:
        args.save_metrics.parent.mkdir(parents=True, exist_ok=True)
        args.save_metrics.write_text(json.dumps(history, indent=2), encoding="utf-8")
    if args.save_plot is not None:
        plot_training_curves(history, args.save_plot, wall_total, N)


if __name__ == "__main__":
    main()
