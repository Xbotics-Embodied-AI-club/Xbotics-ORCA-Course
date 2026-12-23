# 入门 02：仿真程序与脚本控制

本课用 Python 脚本接管 ORCA Lab 的物理时钟，按方向键 `↑ / ↓ / ← / →` 控制小球绕过红色障碍物、推倒 12 块骨牌，再按 `R` 一键复位。脚本通过 **OrcaGym** 接口与 ORCA Lab 通信，中级双足控制与高级策略推理沿用同一套主循环结构。学习本课需要具备入门 Python 基础。

## 1. 课程概览

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-hero-keyboard.jpg">
    <source src="../_static/media/l2-hero-keyboard.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>可运行的最小主循环脚本与键盘控球 Python 脚本</li>
      <li>平地红色障碍骨牌赛道场景配置文件</li>
      <li>用 Python 控制步长、实时施力、清除外力与一键复位</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-physics-basics.html">入门 01</a>，已同步「新手实例库配套资产」</li>
      <li>具备入门 Python 基础，能读懂变量、循环与函数调用</li>
      <li>已按 <a href="../setup.html">环境安装</a> 完成 <code>uv sync</code>；下文命令双系统一致</li>
    </ul>
  </div>
</div>

入门 01 的小球松手之后，只能沿斜坡滚下，运行过程中无法干预。机器人控制则要求程序在仿真运行时不断读取状态、计算控制量、再写回仿真器，每秒重复几十次。本课用到 ORCA Lab 的 **手动启动模式** 和 OrcaGym 的 **仿真环境接口**，把这个循环完整搭建一遍。

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>预计学时</strong>约 60 分钟</div>
  <div class="orca-spec-item"><strong>前置关联</strong>步长对照实验沿用 <a href="01-physics-basics.html">入门 01</a> 的 12 块骨牌赛道</div>
  <div class="orca-spec-item"><strong>后续衔接</strong><a href="03-usd-import.html">入门 03</a> 直接使用本课的控球脚本完成综合作品</div>
</div>

本课场景与控制参数：

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>平地障碍赛道</strong><code>domino-obstacle-scene.json</code>，红色障碍块 \(0.48\ \mathrm{m}\)</div>
  <div class="orca-spec-item"><strong>实时控制节拍</strong>步长 \(\Delta t = 0.002\ \mathrm{s}\)，每 10 步采样一次（\(50\ \mathrm{Hz}\)）</div>
  <div class="orca-spec-item"><strong>交互控制</strong>方向键 <code>↑/↓/←/→</code> 水平施力绕障，<code>R</code> 清零外力一键复位</div>
</div>

## 2. 技术与产品能力

### 2.1 两种启动方式：内置循环与外部脚本

ORCA Lab 点击运行后会弹出仿真程序选择窗口，本级课程用到其中两种：

| 启动方式 | 谁来推进物理时钟 | 适用情形 |
| --- | --- | --- |
| **`Empty Loop Simulation`** | ORCA Lab 内置空循环自动推进 | 只观察重力与碰撞，如入门 01 |
| **`无仿真程序（手动启动）`** | 外部 Python 脚本逐步推进 | 需要读取状态、施加控制，如本课 |

选择手动启动后，物理时钟停在初始时刻，等待外部脚本通过本地通信端口 `localhost:50051` 驱动。

### 2.2 Python 主循环的四个环节与控制频率

脚本连上 `localhost:50051` 后，主循环按固定的四个环节反复推进仿真：

<div class="orca-flow">
  <div class="orca-flow-step"><strong>① 读取状态</strong>采样键盘输入与刚体坐标</div>
  <div class="orca-flow-step"><strong>② 写入控制</strong>按按键施加或清零外力</div>
  <div class="orca-flow-step"><strong>③ 推进物理</strong>连续计算 \(N_{\mathrm{skip}}\) 个 \(\Delta t\)</div>
  <div class="orca-flow-step"><strong>④ 同步画面</strong>调用 <code>render()</code> 刷新视口</div>
</div>

每次调用 `do_simulation(ctrl, frame_skip)` 会前进 $N_{\mathrm{skip}}$ 个物理步 $\Delta t$。本课取 $\Delta t = 0.002\ \mathrm{s}$（后台 $500\ \mathrm{Hz}$ 求解接触）、$N_{\mathrm{skip}} = 10$，对应的控制周期 $T_{\mathrm{ctrl}}$ 与前端采样刷新频率 $f_{\mathrm{ctrl}}$ 为：

$$
\begin{aligned}
T_{\mathrm{ctrl}} &= N_{\mathrm{skip}} \cdot \Delta t = 10 \times 0.002\ \mathrm{s} = 0.02\ \mathrm{s} \\
f_{\mathrm{ctrl}} &= \frac{1}{T_{\mathrm{ctrl}}} = \frac{1}{0.02\ \mathrm{s}} = 50\ \mathrm{Hz}
\end{aligned}
$$

最小主循环脚本见 [`level-01/scripts/01_minimal_loop.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/01_minimal_loop.py)，核心代码如下：

```{code-block} python
:caption: level-01/scripts/01_minimal_loop.py（最小主循环节选）

import numpy as np
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

# 连接正在等待的 ORCA Lab 视口，配置物理步长与每帧子步数
env = OrcaGymEulerEnv(
    frame_skip=10,                  # 每次推进 10 个物理步
    orcagym_addr="localhost:50051", # ORCA Lab 本地通信端口
    agent_names=["MinimalLoop"],
    time_step=0.002,                # 物理步长 Δt = 2 ms（500 Hz）
    render_mode="human",
)

env.reset_simulation()  # 重置全部刚体到初始位姿
env.mj_forward()        # 刷新运动学坐标
env.render()            # 推送首帧到视口

ctrl = np.zeros(env.model.nu, dtype=np.float32)  # 本场景没有电机，控制量为空数组

for tick in range(250):
    env.do_simulation(ctrl, 10)               # 前进 0.02 s 物理时间
    env.render()                              # 刷新视口
    pos = env.data.body_xpos("ball_sphere")   # 读取小球实时坐标 (x, y, z)
```

### 2.3 物理步长为什么不能过大

仿真器只在每一步的时刻检测碰撞，两步之间物体经过了哪里并不检查。小球从入门 01 的斜坡滚到坡底时，速度约为 $2\ \mathrm{m/s}$，两种步长下单步移动的距离相差很大：

$$
\begin{aligned}
\Delta t = 0.002\ \mathrm{s}: \quad v\,\Delta t &= 2 \times 0.002 = 0.004\ \mathrm{m} \\
\Delta t = 0.06\ \mathrm{s}: \quad v\,\Delta t &= 2 \times 0.06 = 0.12\ \mathrm{m}
\end{aligned}
$$

骨牌厚度只有 $0.06\ \mathrm{m}$。步长取 $0.06\ \mathrm{s}$ 时，小球一步就移动了两倍骨牌厚度，会直接进入骨牌内部，产生接触穿透与方向偏转，骨牌链随之中断。第 3.2 节用两条命令验证这个差别。

### 2.4 推力、加速度与外力缓存

脚本按方向键给小球施加水平推力。同时按下两个方向键时，先把方向向量 $\mathbf{d}$ 单位化再乘推力大小 $F_0$，斜向推力就不会增大到 $\sqrt{2}$ 倍：

$$
\mathbf{F} = F_0\,\frac{\mathbf{d}}{\|\mathbf{d}\|}
$$

小球半径 $r = 0.15\ \mathrm{m}$、质量 $m = 1.41\ \mathrm{kg}$，在地面上无滑滚动。推力一部分用来加快平动，一部分用来加快转动，因此水平加速度是 $F/m$ 的 $5/7$。取 $F = 6.0\ \mathrm{N}$：

$$
a = \frac{5}{7}\,\frac{F}{m} = \frac{5}{7} \times \frac{6.0}{1.41} \approx 3.0\ \mathrm{m/s^2}
$$

`apply_body_force` 写入的推力保存在外力缓存 `xfrc_applied` 中，之后每个物理步都会继续生效，直到被改写或清除。因此松开按键时要调用 `clear_body_force`，复位之前要先调用 `clear_all_forces`。

### 2.5 ORCA Lab 与 OrcaGym 的分工

**ORCA Lab** 负责场景、资产与三维画面，**OrcaGym** 是与它配合使用的 Python 接口，兼容 Gymnasium 规范。用这套接口写成的控制循环，可以继续接入强化学习等常用 Python 工具。本课用到的接口如下：

| OrcaGym 接口 | 作用 |
| --- | --- |
| `OrcaGymEulerEnv(...)` | 连接正在等待的 ORCA Lab，设定物理步长与每帧子步数 |
| `env.do_simulation(ctrl, n)` | 写入控制量，向前推进 $n$ 个物理步 |
| `env.render()` | 把最新状态同步到 ORCA Lab 视口 |
| `env.data.body_xpos(name)` | 按名称读取刚体的世界坐标 |
| `env.apply_body_force(name, F, tau)` | 对指定刚体施加外力与外力矩 |
| `env.clear_body_force(name)`、`env.clear_all_forces()` | 清除单个刚体或全场景的外力 |
| `env.reset_simulation()`、`env.mj_forward()` | 恢复初始状态，并刷新各物体坐标 |

步长、推力和初始布局都由脚本参数与场景配置文件确定，换一台电脑也能按相同设置重新运行同一个实验。

<div class="orca-doc-links">
  <span class="orca-doc-links-label">ORCA Lab / OrcaGym 官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/仿真运行/仿真程序配置">仿真程序配置</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/简介/什么是OrcaGym">什么是 OrcaGym</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/API参考/核心API">OrcaGym 核心 API</a>
</div>

## 3. 动手实践

操作顺序：以手动模式启动 ORCA Lab → 运行最小主循环并对比两种步长 → 切换到障碍赛道用键盘控球 → 对比清除与不清除外力的差别。

### 3.1 在 ORCA Lab 中开启「无仿真程序（手动启动）」

在 ORCA Lab 中通过 **文件 → 打开布局** 载入入门 01 的 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)，再按下面两步启动。左下角状态栏显示 **`运行时模式 (RunTime)`** 时，ORCA Lab 已就绪，可以接收终端里的 Python 脚本连接：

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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-op-start-mode.jpg">
        <source src="../_static/media/l2-op-start-mode.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>点绿色运行按钮</button>
      <button type="button" class="orca-step-btn" data-t="2.8"><span>2</span>选「无仿真程序」并启动</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜点右上角绿色「运行」按钮</div>
        <img src="../_static/media/steps/l2-manual-1.jpg" alt="点击右上角绿色运行按钮打开启动弹窗" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜选「无仿真程序（手动启动）」并启动</div>
        <img src="../_static/media/steps/l2-manual-2.jpg" alt="选中无仿真程序手动启动并点击启动按钮" loading="lazy">
      </div>
    </div>
  </div>
</div>

### 3.2 运行最小主循环，对比两种步长

在仓库根目录依次运行下面两条命令，观察视口中的骨牌和终端打印的小球坐标：

```bash
# 精细步长（500 Hz 求解）：碰撞准确，12 块骨牌全部倒下
uv run python level-01/scripts/01_minimal_loop.py --time-step 0.002

# 过粗步长（16.7 Hz 求解）：单步穿透偏转，后段骨牌未倒
uv run python level-01/scripts/01_minimal_loop.py --time-step 0.06
```

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">精细步长 \(\Delta t = 0.002\ \mathrm{s}\)｜碰撞准确，12 块全倒</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l2-dt-fine.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">过粗步长 \(\Delta t = 0.06\ \mathrm{s}\)｜穿透偏转，链条中断</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l2-dt-coarse.mp4" type="video/mp4">
    </video>
  </div>
</div>

:::{admonition} 仿真提速原则：不要随意调大物理步长
:class: important

需要提高仿真速度时，可以增加并行环境数，或增大 `frame_skip` 降低渲染频率；物理步长不宜随意调大，刚体操作与双足接触通常保持在 $\Delta t \in [0.001,\ 0.002]\ \mathrm{s}$。
:::

### 3.3 切换到障碍赛道，用键盘控球

`01_minimal_loop.py` 只推进物理时间，没有施加控制。[`level-01/scripts/02_keyboard_ball.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/02_keyboard_ball.py) 在主循环里加入了键盘读取、水平推力与一键复位，按键对应关系如下：

| 按键 | 物理动作 | 方向映射 |
| --- | --- | --- |
| `↑` / `↓` | 沿前后方向绕开红色障碍块 | $\pm y$ 水平推力 |
| `→` / `←` | 推向骨牌链或反向制动 | $\pm x$ 水平推力 |
| `R` | 清空外力并瞬时复位全场景 | `clear_all_forces()` + `reset_simulation()` |
| `Esc` | 清空外力并退出脚本 | 释放连接，不关闭 ORCA Lab |

:::{admonition} 视角移动与键盘焦点说明
:class: tip

ORCA Lab 用 **`鼠标右键 + W/A/S/D`** 控制视角移动，控球脚本因此采用方向键，调整视角时不会误推小球。脚本通过 `KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, addr)` 直接读取视口按键，运行后请**左键单击一次三维视口**让其获得键盘焦点。
:::

主循环中读键、复位、施力与松键清零的代码如下：

```{code-block} python
:caption: level-01/scripts/02_keyboard_ball.py（键盘读取、施力与复位节选）

# 读取视口实时按键，并计算单位化后的水平推力 (Fx, Fy, 0)
keyboard.update()
keys = keyboard.get_state()

if keys.get("R", 0):
    env.clear_all_forces()   # 必须先清外力再复位，否则残留推力会继续作用
    env.reset_simulation()
    env.mj_forward()
    env.render()

force = compute_force(keys, args.force)
if np.any(force != 0.0):
    env.apply_body_force(ball_body, force, zero_torque)
else:
    env.clear_body_force(ball_body)  # 松键显式清零，避免外力持续残留

env.do_simulation(ctrl, FRAME_SKIP)
env.render()
```

按下面的步骤运行：

1. 在 ORCA Lab 中停止上一步的仿真，打开平地障碍赛道 [`level-01/layouts/domino-obstacle-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-obstacle-scene.json)，同样按第 3.1 节以 **`无仿真程序（手动启动）`** 启动。
2. 在仓库根目录运行控球脚本：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

3. **左键单击一次 ORCA Lab 三维视口**，让它接收键盘输入；用方向键绕过障碍、推倒 12 块骨牌，按 `R` 复位后可以重新开始。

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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-op-keyboard-run.jpg">
        <source src="../_static/media/l2-op-keyboard-run.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>运行脚本绕障推倒骨牌</button>
      <button type="button" class="orca-step-btn" data-t="13.3"><span>2</span>按 R 复位并停止仿真</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜终端连入脚本，键盘绕障推倒骨牌</div>
        <img src="../_static/media/steps/l2-manual-3.jpg" alt="进入运行时模式后运行脚本键盘控球绕障推倒全部骨牌" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜按 <code>R</code> 一键复位，点右上角「停止」</div>
        <img src="../_static/media/steps/l2-manual-4.jpg" alt="按 R 键无损复位全场景后点击停止退出运行" loading="lazy">
      </div>
    </div>
  </div>
</div>

### 3.4 对照实验：松键后不清除外力

下面两组实录使用相同的按键序列：轻点 `↑` $0.36\ \mathrm{s}$，再点 `↓` $0.36\ \mathrm{s}$，然后松开所有按键。第二条命令用 `--no-clear-force` 跳过松键清零：

```bash
# 正常清零外力：松手后小球停住
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0

# 跳过 clear_body_force：松手后残留推力让小球持续加速飞出视野
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0 --no-clear-force
```

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">松键清零（默认）｜反推制动稳稳停住</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l2-force-clear.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">忘记清零（<code>--no-clear-force</code>）｜持续加速失控</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l2-force-runaway.mp4" type="video/mp4">
    </video>
  </div>
</div>

## 4. 实践挑战

<div class="orca-challenge-grid">
  <div class="orca-tier orca-tier-basic">
    <span class="orca-kicker">第一档 · 基础复现</span>
    <h3>跑通主循环与键盘控球</h3>
    <ul>
      <li>以「无仿真程序（手动启动）」启动，状态栏显示「运行时模式 (RunTime)」</li>
      <li>用 <code>--time-step 0.002</code> 运行最小主循环，12 块骨牌全部倒下</li>
      <li>用 <code>--time-step 0.06</code> 再运行一次，看到骨牌链中断</li>
      <li>载入 <code>domino-obstacle-scene.json</code>，运行控球脚本并单击视口</li>
      <li>用方向键绕过红色障碍块，推倒 12 块骨牌</li>
      <li>按 <code>R</code> 复位，小球与骨牌回到初始位置</li>
      <li>加上 <code>--no-clear-force</code> 运行，看到松键后小球继续加速</li>
    </ul>
  </div>
  <div class="orca-tier orca-tier-adv">
    <span class="orca-kicker">第二档 · 进阶拓展</span>
    <h3>个人弯道赛道绕障与阻尼刹车</h3>
    <p>在入门 01 的 90° 转弯赛道中加入障碍物，分别用 <code>--force 3.0</code> 与 <code>--force 12.0</code> 比较控球手感，选定推力后完成绕障。再给 <code>02_keyboard_ball.py</code> 增加刹车：用 <code>env.data.body_cvel(ball_body)[3:5]</code> 读取小球水平速度 \(\mathbf{v}\)，按 <code>Space</code> 键时施加阻尼力 \(\mathbf{F}_{\mathrm{brake}} = -c\,\mathbf{v}\)，取 \(c = 4.0\ \mathrm{N\cdot s/m}\)。</p>
    <p><strong>可验收结果</strong></p>
    <ul>
      <li>带障碍物的转弯赛道场景配置文件</li>
      <li>增加了刹车功能的控制脚本，按住 <code>Space</code> 后小球平稳减速至停下</li>
      <li>一段短录屏：键盘绕障、推倒全部骨牌、按 <code>R</code> 一键复位</li>
    </ul>
  </div>
</div>

## 5. 总结与拓展

### 5.1 本课回顾

- **学会的技术**：用「读取状态 → 写入控制 → 推进物理 → 同步画面」的主循环控制仿真，会计算控制频率，知道步长过大和外力残留分别会造成什么现象。
- **ORCA Lab 解决的问题**：场景在界面中搭建，控制逻辑写在 Python 脚本里，两者通过 OrcaGym 连接；修改控制代码后不需要重新搭建场景。
- **可迁移的场景**：科研中的控制算法对照实验、竞赛中的键盘遥操作与自动复位、工程中的控制程序仿真联调，都可以沿用这套主循环。中级课把推力换成关节目标角度，就能控制双足机器人。

### 5.2 可复用工程文件

- [`level-01/scripts/01_minimal_loop.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/01_minimal_loop.py)：最小主循环，可作为新控制脚本的起点
- [`level-01/scripts/02_keyboard_ball.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/02_keyboard_ball.py)：键盘读取、施力、清除外力与一键复位
- [`level-01/layouts/domino-obstacle-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-obstacle-scene.json)：平地红色障碍骨牌赛道

### 5.3 下一课

到目前为止，场景里用的都是资产库中的现成物体。下一课 [入门 03：外部三维资产导入与配置](03-usd-import.md) 把自己在 SolidWorks 中设计的零件转换成 OpenUSD 资产，放到骨牌赛道终点，并继续用本课的脚本控球完成综合作品。

## 6. 学习支持

:::{dropdown} 运行脚本报错无法连接 localhost:50051
:icon: question
- **原因**：ORCA Lab 未启动仿真，或启动时选了 `Empty Loop Simulation` 占用本地仿真通道。
- **处理**：点击右上角「停止」，重新点击「运行」并按第 3.1 节选中 **`无仿真程序（手动启动）`**，待左下角显示 `运行时模式 (RunTime)` 后再运行脚本。
:::

:::{dropdown} 终端已连上，但按方向键小球不动
:icon: question
- **原因**：键盘焦点停留在终端窗口，ORCA Lab 视口未收到按键事件。
- **处理**：左键单击一次 ORCA Lab 三维视口空白处，再按 `↑ / ↓ / ← / →` 控球（按住右键加 `W/A/S/D` 用于移动摄像机，不影响小球）。
:::

:::{dropdown} 按 R 复位后小球立刻自己滑走
:icon: question
- **原因**：`reset_simulation()` 只重置位置与速度，不清空已写入的外力缓存。
- **处理**：复位前先调用 `env.clear_all_forces()`，再依次调用 `reset_simulation()` 与 `mj_forward()`。
:::

:::{dropdown} 为什么实测加速度比 F/m 小
:icon: question
- **原因**：实心球在地面无滑滚动时，外力做功同时转化为平动动能和转动动能，水平加速度为 $a = \frac{5}{7}\frac{F}{m}$。
- **处理**：需要更快响应时适当调大 `--force` 即可。
:::

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA LAB 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>完成本节实践后，你可以直接沉淀作品并参与持续共创：</p>
  <ul>
    <li>提交你的仿真场景配置文件、脚本代码与演示录屏；</li>
    <li>与课程讲师及其他开发者交流仿真与排障问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">提交挑战作品</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看其他开发者作品</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">加入技术交流群</a>
  </div>
</div>
