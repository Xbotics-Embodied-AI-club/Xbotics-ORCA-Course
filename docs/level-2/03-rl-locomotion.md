# 中级 03：自主学习——强化学习验证、训练与复杂地形挑战

手写 PD 轨迹能让 MicroDuck 原地深蹲和点头，却很难靠手工调角度让双足机器人连续跨过斜坡、凸丘和低摩擦冰面。这一课走通具身算法工程的核心闭环：**在外部 GPU 并行物理环境中高速跑 PPO 训练，导出标准 `61 → 14` ONNX 策略，再回到 ORCA Lab 26.11.1 的组合赛道完成真实闭环验收**。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/m3-hero.jpg">
    <source src="../_static/media/m3-hero.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>理解并跑通「GPU 并行训练 → ONNX 导出 → ORCA Lab 回放」解耦架构</li>
      <li>4 分钟课堂现场从零训出可稳走 10 秒的自研 ONNX 策略与训练曲线</li>
      <li>完成「6° 斜坡 + 粗糙凸丘 + 低摩擦蓝冰」连续稳走 ≥ 10 秒的综合挑战验收</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="02-terrain-sensors.html">中级 02</a>，已导入 <code>combo_track.usda</code> 与 <code>microduck-terrain.json</code></li>
      <li>回放预训策略只需基础 <code>uv sync</code>；现场跑并行训练需执行 <code>uv sync --extra rl</code></li>
      <li>并行训练需要支持 CUDA 12.x 的 NVIDIA 显卡（RTX 3080 Ti / 4070+ 约 4 分钟出结果）</li>
    </ul>
  </div>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>标准策略接口</strong>输入 61 维观测 <code>obs</code> → 输出 14 维关节偏移 <code>actions</code>（ONNX opset 18）</div>
  <div class="orca-spec-item"><strong>课堂短程训练</strong>1024 并行环境 × 300 轮（约 737 万步），RTX 3080 Ti 实测 4.2 分钟</div>
  <div class="orca-spec-item"><strong>综合挑战验收</strong>组合赛道连续稳走 20.0 s，位移 +2.76 m，最大倾角 6.1°（自动判分 PASS）</div>
</div>

## 1. 训练与回放解耦架构与 61 维观测空间

直接在单实例渲染视口里做强化学习，一天都采不够双足学会走路所需的数百万步交互。现代机器人研发把**大规模并行训练**和**高保真交互回放**彻底拆开，中间只通过一份轻量的 `.onnx` 权重文件衔接：

<div class="orca-fig">
  <svg viewBox="0 0 920 225" role="img" aria-label="GPU 并行强化学习训练、ONNX 导出与 ORCA Lab 及网页仿真台双端闭环部署架构">
    <rect x="0" y="0" width="920" height="225" rx="12" fill="#ffffff"/>
    <rect x="18" y="24" width="268" height="176" rx="10" fill="#eff6ff" stroke="#204f85" stroke-width="1.8"/>
    <text x="152" y="50" text-anchor="middle" font-size="14" font-weight="700" fill="#204f85">① 外部 GPU 并行训练</text>
    <text x="152" y="74" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">06_train_ppo.py（mujoco-warp）</text>
    <text x="34" y="102" font-size="11.8" fill="#334155">· 1024 个 MicroDuck 并行步进</text>
    <text x="34" y="124" font-size="11.8" fill="#334155">· CUDA Graph 吞吐 ~2.7 万步/秒</text>
    <text x="34" y="146" font-size="11.8" fill="#334155">· PPO（GAE + 裁剪目标 + KL 调优）</text>
    <text x="34" y="168" font-size="11.8" fill="#334155">· 在线观测归一化 RunningObsNorm</text>
    <line x1="286" y1="112" x2="334" y2="112" stroke="#204f85" stroke-width="2"/>
    <polygon points="334,106 346,112 334,118" fill="#204f85"/>
    <rect x="346" y="42" width="208" height="140" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="1.8"/>
    <text x="450" y="68" text-anchor="middle" font-size="14" font-weight="700" fill="#c2410c">② 标准 ONNX 权重</text>
    <text x="450" y="94" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1e293b">obs [1, 61] → actions [1, 14]</text>
    <text x="364" y="122" font-size="11.5" fill="#334155">· 归一化层烘焙进计算图</text>
    <text x="364" y="144" font-size="11.5" fill="#334155">· 自动核验误差 &lt; 10⁻⁵</text>
    <text x="364" y="166" font-size="11.5" fill="#334155">· 单文件 &lt; 0.8 MB 跨平台</text>
    <line x1="554" y1="90" x2="612" y2="68" stroke="#204f85" stroke-width="1.8"/>
    <polygon points="610,62 624,64 614,74" fill="#204f85"/>
    <line x1="554" y1="134" x2="612" y2="156" stroke="#15803d" stroke-width="1.8"/>
    <polygon points="614,150 624,160 610,162" fill="#15803d"/>
    <rect x="624" y="20" width="278" height="84" rx="10" fill="#f6f8fc" stroke="#204f85" stroke-width="1.6"/>
    <text x="763" y="44" text-anchor="middle" font-size="13.5" font-weight="700" fill="#204f85">③ ORCA Lab 26.11.1 闭环回放</text>
    <text x="640" y="68" font-size="11.8" fill="#334155">· 05_play_onnx.py 方向键实时遥操</text>
    <text x="640" y="90" font-size="11.8" fill="#334155">· 组合地形（斜坡/凸丘/蓝冰）自动验收</text>
    <rect x="624" y="120" width="278" height="84" rx="10" fill="#f0fdf4" stroke="#15803d" stroke-width="1.6"/>
    <text x="763" y="144" text-anchor="middle" font-size="13.5" font-weight="700" fill="#15803d">④ MiniDuck 网页仿真台免安装试跑</text>
    <text x="640" y="168" font-size="11.8" fill="#334155">· 同一份 .onnx 拖入浏览器即时验证</text>
    <text x="640" y="190" font-size="11.8" fill="#334155">· 同步对照五通道实时传感器示波器</text>
  </svg>
</div>

策略网络每一拍（$50\ \mathrm{Hz}$）接收的 61 维观测向量与输出的 14 维动作全部由真实可测信号拼成：

| 切片区间 | 维度 | 物理含义 | 数据来源（中级 01–02） |
| --- | --- | --- | --- |
| `0 : 3` | 3 | 机身三轴角速度 $\boldsymbol{\omega}_b$ | IMU 陀螺仪 `imu_ang_vel` |
| `3 : 6` | 3 | 机体系投影重力 $\mathbf{g}_b$ | `quat_rotate_inverse(quat, [0,0,-1])` |
| `6 : 20` | 14 | 相对标准站姿的关节偏角 $\mathbf{q} - \mathbf{q}_0$ | 14 个关节编码器 `qpos` |
| `20 : 34` | 14 | 14 个关节角速度 $\dot{\mathbf{q}}$ | 关节速度 `qvel` |
| `34 : 48` | 14 | 上一拍发出的策略动作 $\mathbf{a}_{t-1}$ | 历史动作缓冲（消除高频振荡） |
| `48 : 61` | 13 | 速度与姿态指令 $(v_x^*, v_y^*, \omega_z^*, \mathbf{0}_{10})$ | 方向键遥操或自动验收目标 |

网络输出 14 维关节偏移 $\mathbf{a}_t$ 后，目标关节角为 $\mathbf{q}_t^* = \mathbf{q}_0 + \mathbf{a}_t$，再由中级 01 的 PD 控制器（标定刚度 $K_p = 0.55$、力矩限幅 $\tau_{\max} = 0.96\ \mathrm{N\cdot m}$）送进物理引擎。

## 2. 课堂必做 ①：异常步态与标准步态对比及方向键遥操

在自己动手训练之前，先用 [`level-02/scripts/05_play_onnx.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/05_play_onnx.py) 在 ORCA Lab 里对比两份预置权重：

- [`microduck_walk_bad.onnx`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/policies/microduck_walk_bad.onnx)：训练时刻意关掉直立与动作平滑惩罚（`--w-upright 0 --w-action-rate 0 --w-pose 0`），只给极高速度奖励——机器人为了抢前进分猛向前扑，仅撑 $0.56\ \mathrm{s}$ 就侧翻倒地。
- [`microduck_walk_std.onnx`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/policies/microduck_walk_std.onnx)：完整奖励配比训出的标准行走策略——步态节奏稳健，机身倾角控制在 $6^\circ$ 以内。

在 ORCA Lab 载入 `microduck-flat.json` 并选择「无仿真程序（手动启动）」后运行两条对比命令：

```bash
# 异常步态对照：无直立与动作正则，0.56 秒即前扑翻倒
uv run python level-02/scripts/05_play_onnx.py \
    --onnx level-02/policies/microduck_walk_bad.onnx --vx 0.30 --duration 6

# 标准步态对照：步态均匀直立，稳健前移
uv run python level-02/scripts/05_play_onnx.py \
    --onnx level-02/policies/microduck_walk_std.onnx --vx 0.35 --duration 6
```

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">异常步态（<code>microduck_walk_bad.onnx</code>）｜0.56 s 前扑失衡</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/m3-gait-bad.jpg">
      <source src="../_static/media/m3-gait-bad.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">标准步态（<code>microduck_walk_std.onnx</code>）｜稳定交替迈步</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/m3-gait-std.jpg">
      <source src="../_static/media/m3-gait-std.mp4" type="video/mp4">
    </video>
  </div>
</div>

去掉 `--vx` 参数即可切入**交互式方向键遥操**（`↑ / ↓` 前进后退、`← / →` 左右转向、`0` 停止、`R` 复位、`Esc` 退出，全程与右键视角旋转互不冲突）：

```bash
uv run python level-02/scripts/05_play_onnx.py --onnx level-02/policies/microduck_walk_std.onnx
```

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <span class="orca-guide-hint">操作指引（按阅读习惯二选一）</span>
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/m3-op-play-onnx.jpg">
        <source src="../_static/media/m3-op-play-onnx.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>启动策略回放</button>
      <button type="button" class="orca-step-btn" data-t="3.0"><span>2</span>按 ↑ 稳定直行</button>
      <button type="button" class="orca-step-btn" data-t="6.7"><span>3</span>按 ← / → 转向</button>
      <button type="button" class="orca-step-btn" data-t="11.2"><span>4</span>按 R 复位起点</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜运行 <code>05_play_onnx.py</code> 载入策略</div>
        <img src="../_static/media/steps/m3-play-1.jpg" alt="终端启动 05_play_onnx.py 并连接 ORCA Lab 场景">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜按方向键 <code>↑</code> 驱动 MicroDuck 稳步前行</div>
        <img src="../_static/media/steps/m3-play-2.jpg" alt="按方向键上键驱动 MicroDuck 沿直线稳健行走">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜按 <code>← / →</code> 控制原地及行进转向</div>
        <img src="../_static/media/steps/m3-play-3.jpg" alt="按左右方向键控制 MicroDuck 平稳转向">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜按 <code>R</code> 瞬时复位回起跑线</div>
        <img src="../_static/media/steps/m3-play-4.jpg" alt="按 R 键将 MicroDuck 一键复位回起点">
      </div>
    </div>
  </div>
</div>

## 3. 奖励函数设计与课堂必做 ②：5 分钟现场从零训练

### 3.1 奖励函数的五块拼图与数值算例

强化学习不会凭空知道什么是「好看又稳健的双足步态」——它只会最大化你写下的每步标量奖励 $r_t$。[`level-02/scripts/06_train_ppo.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/06_train_ppo.py) 把奖励清晰拆成「前进跟踪 + 机身直立 + 交替抬脚相位 + 动作平滑 + 姿态正则」五个可调分项：

$$
\begin{aligned}
r_t &= w_v \exp\!\left(-\frac{\|\mathbf{v}_{xy} - \mathbf{v}_{xy}^*\|^2}{0.14^2}\right)
     + w_u \exp\!\left(-\frac{g_{b,x}^2 + g_{b,y}^2}{0.18^2}\right)
     + w_g\,r_{\text{gait}} \\
    &\quad - w_a\,\overline{\|\mathbf{a}_t - \mathbf{a}_{t-1}\|^2}
     - w_p\,\overline{\|\mathbf{q}_t - \mathbf{q}_0\|^2} \\[4pt]
r_t &= 2.6\,e^{-0.046} + 1.2\,e^{-0.040} + 1.0 \times 0.82 - 0.05 \times 0.04 - 0.35 \times 0.09 \\
    &= 2.48 + 1.15 + 0.82 - 0.002 - 0.032 \approx +4.42
\end{aligned}
$$

上面代入的是机器人以 $v_x = 0.25\ \mathrm{m/s}$ 跟踪指令 $v_x^* = 0.28\ \mathrm{m/s}$、车身倾角约 $2^\circ$（$g_{b,x}=0.03,\ g_{b,y}=0.02$）时的单步得分。只要某一项权重失衡，策略就会立刻钻空子（Reward Hacking）：

| 典型异常现象 | 失衡原因 | 对应调参修法 |
| --- | --- | --- |
| **前扑翻倒**（`microduck_walk_bad`） | `w_vel` 过大且 `w_upright = 0`、`w_action_rate = 0` | 恢复直立奖励 `w_upright ≥ 1.0` 与动作变化惩罚 |
| **冻住原地不迈步** | 存活分过高、缺少双足交替相位引导 | 保持 `w_gait ≥ 0.8`，把 `w_vel` 提高到 `2.5` 以上 |
| **步态高频抖动 / 踩冰打滑** | 动作平滑权重过小，或训练未加域随机化 | 提高 `w_action_rate` 至 `0.08` 并开启 `--domain-rand` |

### 3.2 课堂现场 4.2 分钟冒烟训练并回 ORCA Lab 回放

安装一次训练依赖后，直接在命令行运行 1024 并行环境 × 300 轮（约 737 万物理步）的短程冒烟训练：

```bash
# 首次运行训练前安装 PyTorch 与 mujoco-warp 依赖
uv sync --extra rl

# 课堂 5 分钟现场从零训练（RTX 3080 Ti 实测 4.2 分钟完成并自动校验导出 ONNX）
uv run python level-02/scripts/06_train_ppo.py \
    --num-envs 1024 --iters 300 \
    --out-onnx level-02/policies/microduck_walk_smoke.onnx \
    --save-plot rl_curves.png
```

<div class="orca-fig">
  <img src="../_static/media/l2-03-rl-curves.png" alt="MicroDuck 1024 并行环境 300 轮 4.2 分钟 GPU PPO 课堂训练实测曲线">
</div>

三条曲线完整记录了双足从零学会走路的两个阶段：前 60 轮策略先学会「站稳不摔」，平均存活时长从 $0.44\ \mathrm{s}$ 跃升至 $7.5\ \mathrm{s}$、跌倒率降至 $0\%$；第 60–300 轮突破「原地站立局部最优」，前进速度从 $0.02\ \mathrm{m/s}$ 持续攀升至 $0.17\ \mathrm{m/s}$，最终导出的 [`microduck_walk_smoke.onnx`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/policies/microduck_walk_smoke.onnx) 与 PyTorch 前向最大误差仅 $1.9 \times 10^{-6}$。

把这份 4.2 分钟从零训出的权重直接喂回 ORCA Lab 26.11.1 的 `05_play_onnx.py`，零样本即可连续稳走 10 秒、前进 $+0.93\ \mathrm{m}$ 且最大倾角仅 $6.0^\circ$：

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/m3-smoke-replay.jpg">
    <source src="../_static/media/m3-smoke-replay.mp4" type="video/mp4">
  </video>
</div>

下面将「启动并行训练 → 核验导出 ONNX → 回到 ORCA Lab 回放 → 组合赛道验收」四步串成完整指引：

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <span class="orca-guide-hint">操作指引（按阅读习惯二选一）</span>
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/m3-op-train-replay.jpg">
        <source src="../_static/media/m3-op-train-replay.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>启动并行 PPO</button>
      <button type="button" class="orca-step-btn" data-t="4.0"><span>2</span>导出校验 ONNX</button>
      <button type="button" class="orca-step-btn" data-t="8.0"><span>3</span>平地回放自研策略</button>
      <button type="button" class="orca-step-btn" data-t="12.0"><span>4</span>组合赛道自动判分</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜运行 <code>06_train_ppo.py</code> 并行训练</div>
        <img src="../_static/media/steps/m3-train-1.jpg" alt="在终端启动 06_train_ppo.py 1024 并行环境训练并观察奖励与速度上升">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜核对训练曲线与 ONNX 导出误差</div>
        <img src="../_static/media/steps/m3-train-2.jpg" alt="检查训练曲线与 ONNX 导出数值误差校验通过提示">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜回放自研 <code>smoke.onnx</code> 策略</div>
        <img src="../_static/media/steps/m3-train-3.jpg" alt="在 ORCA Lab 视口回放 4.2 分钟训出的 microduck_walk_smoke.onnx">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜组合赛道 <code>--eval-combo</code> 验收</div>
        <img src="../_static/media/steps/m3-train-4.jpg" alt="在斜坡、粗糙凸丘与蓝冰组合赛道完成连续行走自动验收">
      </div>
    </div>
  </div>
</div>

## 4. 课后进阶与中级综合挑战验收

### 4.1 课后进阶：修改奖励与域随机化继续提分

课堂 300 轮的速度曲线仍在陡峭上升。课后可以把轮数拉到 800–1200 轮，开启 `--domain-rand` 并对比不同 `--w-upright`、`--w-action-rate` 组合：

```bash
uv run python level-02/scripts/06_train_ppo.py \
    --num-envs 2048 --iters 800 \
    --w-vel 2.8 --w-upright 1.5 --w-action-rate 0.08 --domain-rand \
    --out-onnx level-02/policies/microduck_walk_custom.onnx \
    --save-plot rl_custom_curves.png
```

导出后的 `.onnx` 除在 ORCA Lab 验收外，也可以直接拖进 [MiniDuck 网页仿真台](https://xbotics-embodied-ai-club.github.io/Xbotics-MiniDuck-Course/_static/web-sim/index.html) 的策略槽位，在浏览器中免安装分享给同学试跑。

### 4.2 中级综合挑战：MicroDuck 复杂地形行走赛

在 ORCA Lab 载入 `level-02/layouts/microduck-terrain.json` 并启动手动仿真，运行自动验收命令测试你的策略（将 `--onnx` 替换为自己的策略文件即可）：

```bash
uv run python level-02/scripts/05_play_onnx.py \
    --onnx level-02/policies/microduck_walk_std.onnx \
    --eval-combo --vx 0.35 --duration 20.0
```

| 验收指标 | 达标门槛 | 标准策略实测（`microduck_walk_std.onnx`） |
| --- | --- | --- |
| **连续稳走时长** | $\ge 10.0\ \mathrm{s}$ | **$20.00\ \mathrm{s}$（全程零跌倒）** |
| **横跨地形区** | 连续走过 $6^\circ$ 斜坡 + 15 块凸丘 + 低摩擦蓝冰区 | **累计前进 $+2.76\ \mathrm{m}$，完整穿过三区** |
| **机身稳定包络** | 最低高度 $> 8.0\ \mathrm{cm}$，最大倾角 $< 45^\circ$ | **最低高度 $11.21\ \mathrm{cm}$，最大倾角 $6.1^\circ$** |
| **提交清单** | 策略权重 `.onnx`、训练曲线图、组合地形回放录屏 | 终端自动打印 `PASS（达标）` 与统计摘要 |

完成中级综合挑战后，你已经打通了物理控制、多传感观测与强化学习闭环。接下来可以进入 [高级：双臂操作与模仿学习](../routes/level-3.md)，把视角转向桌面双臂协同抓取、免 VR 脚本数采与视觉模仿学习（ACT）。
