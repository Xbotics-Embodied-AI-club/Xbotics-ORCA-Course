# 入门 02：仿真程序与脚本控制

本课用 Python 脚本接管 ORCA Lab 的物理时钟，按方向键 `↑ / ↓ / ← / →` 控制小球绕过红色障碍物、推倒 12 块骨牌，再按 `R` 一键复位，预计学时约 60 分钟。脚本通过 **OrcaGym** 接口与 ORCA Lab 通信，中级双足控制与高级策略推理沿用同一套主循环结构；学习本课需要具备基础 Python 语法。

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
      <li>具备基础 Python 语法，能读懂变量、循环与函数调用</li>
      <li>已按 <a href="../setup.html">环境安装</a> 完成 <code>uv sync</code>；下文命令双系统一致</li>
    </ul>
  </div>
</div>

入门 01 的小球松手之后，只能沿斜坡滚下，运行过程中无法干预。机器人控制则要求程序在仿真运行时不断读取状态、计算控制量、再写回仿真器，每秒重复几十次。本课用到 ORCA Lab 的 **手动启动模式** 和 OrcaGym 的 **仿真环境接口**，把这个循环完整搭建一遍：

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

选择手动启动后，ORCA Lab 加载场景并等待外部脚本通过本地通信端口 `localhost:50051` 接管物理计算。

### 2.2 Python 主循环的四个环节与控制频率

脚本连上 `localhost:50051` 后，物理步进求解在 Python 进程的 **OrcaGym** 中执行，每推进 $N_{\mathrm{skip}}$ 个物理步就调用 `render()` 把最新位姿同步到 ORCA Lab 视口渲染，同时从视口读取键盘按键：

<div class="orca-fig">
  <svg viewBox="0 0 920 268" role="img" aria-label="ORCA Lab 视口进程与 Python OrcaGym 物理求解进程通过 localhost:50051 通信及子步时钟架构图">
    <rect x="0" y="0" width="920" height="268" rx="12" fill="#ffffff"/>
    <rect x="14" y="14" width="278" height="134" rx="10" fill="#f6f8fc" stroke="#204f85" stroke-width="1.8"/>
    <text x="153" y="42" text-anchor="middle" font-size="15" font-weight="700" fill="#204f85">ORCA Lab 视口进程</text>
    <text x="153" y="68" text-anchor="middle" font-size="13" fill="#334155">无仿真程序（手动启动）模式</text>
    <text x="153" y="96" text-anchor="middle" font-size="13" fill="#526071">· 管理三维场景与资产布局</text>
    <text x="153" y="120" text-anchor="middle" font-size="13" fill="#526071">· 渲染视口画面、捕获键盘输入</text>
    <rect x="628" y="14" width="278" height="134" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="1.8"/>
    <text x="767" y="42" text-anchor="middle" font-size="15" font-weight="700" fill="#c2410c">Python 脚本（OrcaGym）</text>
    <text x="767" y="68" text-anchor="middle" font-size="13" fill="#334155">OrcaGymEulerEnv 主循环</text>
    <text x="767" y="96" text-anchor="middle" font-size="13" fill="#526071">· 推进物理步进、施加外力与复位</text>
    <text x="767" y="120" text-anchor="middle" font-size="13" fill="#526071">· 读取刚体坐标（body_xpos）</text>
    <rect x="384" y="14" width="152" height="24" rx="12" fill="#e6effa"/>
    <text x="460" y="30" text-anchor="middle" font-size="12" font-weight="700" fill="#204f85">localhost:50051</text>
    <line x1="620" y1="70" x2="306" y2="70" stroke="#ea580c" stroke-width="2.2"/>
    <polygon points="308,64 294,70 308,76" fill="#ea580c"/>
    <text x="460" y="60" text-anchor="middle" font-size="12.5" font-weight="600" fill="#c2410c">render() 同步最新位姿刷新画面</text>
    <line x1="300" y1="118" x2="614" y2="118" stroke="#204f85" stroke-width="2.2"/>
    <polygon points="612,112 626,118 612,124" fill="#204f85"/>
    <text x="460" y="108" text-anchor="middle" font-size="12.5" font-weight="600" fill="#204f85">场景初始布局 · KeyboardInput（按键）</text>
    <rect x="14" y="166" width="892" height="88" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="32" y="192" font-size="13.5" font-weight="700" fill="#1e293b">单次控制周期 <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">T</tspan><tspan font-size="10.5" dy="3">ctrl</tspan><tspan dy="-3"> = 0.02 s（50 Hz）</tspan></text>
    <text x="888" y="192" text-anchor="end" font-size="13" font-weight="600" fill="#204f85">10 个物理子步（Δt = 0.002 s，500 Hz）→ 刷新 1 帧</text>
    <g fill="#dbeafe" stroke="#204f85" stroke-width="1.2">
      <rect x="32"  y="206" width="76" height="32" rx="4"/>
      <rect x="114" y="206" width="76" height="32" rx="4"/>
      <rect x="196" y="206" width="76" height="32" rx="4"/>
      <rect x="278" y="206" width="76" height="32" rx="4"/>
      <rect x="360" y="206" width="76" height="32" rx="4"/>
      <rect x="442" y="206" width="76" height="32" rx="4"/>
      <rect x="524" y="206" width="76" height="32" rx="4"/>
      <rect x="606" y="206" width="76" height="32" rx="4"/>
      <rect x="688" y="206" width="76" height="32" rx="4"/>
    </g>
    <rect x="770" y="206" width="118" height="32" rx="4" fill="#ffedd5" stroke="#ea580c" stroke-width="1.4"/>
    <text x="70"  y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #1</text>
    <text x="152" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #2</text>
    <text x="234" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #3</text>
    <text x="316" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #4</text>
    <text x="398" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #5</text>
    <text x="480" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #6</text>
    <text x="562" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #7</text>
    <text x="644" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #8</text>
    <text x="726" y="226" text-anchor="middle" font-size="12" fill="#1e3a5f">Δt #9</text>
    <text x="829" y="226" text-anchor="middle" font-size="12" font-weight="700" fill="#c2410c">Δt #10 + render</text>
  </svg>
</div>

主循环按固定的四个环节反复推进仿真：

<div class="orca-flow">
  <div class="orca-flow-step"><strong>① 读取状态</strong>采样键盘输入与刚体坐标</div>
  <div class="orca-flow-step"><strong>② 写入控制</strong>按方向键施加或清零外力</div>
  <div class="orca-flow-step"><strong>③ 推进物理</strong>连续计算 \(N_{\mathrm{skip}}\) 个 \(\Delta t\)</div>
  <div class="orca-flow-step"><strong>④ 同步画面</strong>把新位姿推到三维视口</div>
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
:caption: level-01/scripts/01_minimal_loop.py（最小主循环核心片段）

env = OrcaGymEulerEnv(
    frame_skip=frame_skip,         # 默认 10 个物理子步
    orcagym_addr=args.addr,        # 默认 localhost:50051
    agent_names=["MinimalLoop"],
    time_step=args.time_step,      # 默认 Δt = 0.002 s（500 Hz）
    render_mode="human",
)

env.reset_simulation()             # 复位全部刚体到初始位姿
env.mj_forward()                   # 刷新运动学坐标
env.render()                       # 推送首帧到视口

ball_body = find_ball_body(env)    # 自动查找场景中的小球刚体名
ctrl = np.zeros(env.model.nu, dtype=np.float32)

for tick in range(1, n_ticks + 1):
    env.do_simulation(ctrl, frame_skip)               # 前进一个控制周期
    env.render()                                      # 刷新视口画面
    pos = np.asarray(env.data.body_xpos(ball_body)).copy()  # 读取小球坐标
```

### 2.3 物理步长为什么不能过大

仿真器只在每一步的时刻检测碰撞，两步之间物体经过了哪里并不检查。小球直径 $0.30\ \mathrm{m}$、骨牌厚 $0.06\ \mathrm{m}$，小球从入门 01 的斜坡滚到坡底时速度约为 $2\ \mathrm{m/s}$，两种步长下单步移动的距离相差很大：

<div class="orca-fig">
  <svg viewBox="0 0 920 264" role="img" aria-label="精细物理步长与过粗步长导致小球嵌入骨牌内部的按比例几何对比图">
    <rect x="0" y="0" width="920" height="264" rx="12" fill="#ffffff"/>
    <!-- Top row: fine dt = 0.002 s (scale 200 px/m: ball r=30, domino w=12 h=72) -->
    <rect x="12" y="12" width="896" height="112" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="30" y="50" font-size="14.5" font-weight="700" fill="#065f46">精细步长 Δt = 0.002 s</text>
    <text x="30" y="78" font-size="13" fill="#334155">单步前进 0.004 m ≪ 骨牌厚 0.06 m</text>
    <line x1="278" y1="106" x2="720" y2="106" stroke="#64748b" stroke-width="1.8"/>
    <circle cx="446" cy="76" r="30" fill="#bae6fd" opacity="0.28"/>
    <circle cx="476" cy="76" r="30" fill="#bae6fd" opacity="0.45"/>
    <circle cx="506" cy="76" r="30" fill="#38bdf8" stroke="#204f85" stroke-width="1.8"/>
    <rect x="536" y="34" width="12" height="72" rx="2" fill="#eff6ff" stroke="#204f85" stroke-width="2"/>
    <text x="558" y="48" font-size="12.5" font-weight="600" fill="#204f85">骨牌厚 0.06 m</text>
    <text x="412" y="42" text-anchor="middle" font-size="12.5" fill="#526071">球径 0.30 m</text>
    <circle cx="536" cy="76" r="5" fill="#0f9d58" stroke="#ffffff" stroke-width="1.8"/>
    <rect x="734" y="42" width="156" height="50" rx="8" fill="#ecfdf5" stroke="#0f9d58" stroke-width="1.4"/>
    <text x="812" y="72" text-anchor="middle" font-size="13.5" font-weight="700" fill="#065f46">准确检出表面接触</text>
    <!-- Bottom row: coarse dt = 0.06 s (single step 0.12 m = 24 px -> ball jumps from cx=500 to cx=524, right edge 554 embeds across domino 536..548) -->
    <rect x="12" y="138" width="896" height="114" rx="10" fill="#fffaf5" stroke="#fed7aa" stroke-width="1.4"/>
    <text x="30" y="176" font-size="14.5" font-weight="700" fill="#c2410c">过粗步长 Δt = 0.06 s</text>
    <text x="30" y="204" font-size="13" fill="#334155">单步前进 0.12 m = 2 × 骨牌厚</text>
    <line x1="278" y1="234" x2="720" y2="234" stroke="#64748b" stroke-width="1.8"/>
    <circle cx="500" cy="204" r="30" fill="#bae6fd" opacity="0.45" stroke="#204f85" stroke-width="1.6" stroke-dasharray="5 4"/>
    <text x="454" y="168" text-anchor="middle" font-size="12.5" fill="#526071">第 k 步</text>
    <rect x="536" y="162" width="12" height="72" rx="2" fill="#eff6ff" stroke="#204f85" stroke-width="2"/>
    <circle cx="524" cy="204" r="30" fill="rgba(234,88,12,0.34)" stroke="#ea580c" stroke-width="2.2"/>
    <rect x="536" y="177" width="12" height="54" fill="rgba(220,38,38,0.45)"/>
    <text x="588" y="168" text-anchor="middle" font-size="12.5" font-weight="700" fill="#c2410c">第 k+1 步</text>
    <line x1="500" y1="168" x2="524" y2="168" stroke="#ea580c" stroke-width="2"/>
    <polygon points="518,164 527,168 518,172" fill="#ea580c"/>
    <rect x="734" y="168" width="156" height="50" rx="8" fill="#ffedd5" stroke="#ea580c" stroke-width="1.4"/>
    <text x="812" y="198" text-anchor="middle" font-size="13.5" font-weight="700" fill="#c2410c">嵌入骨牌，链条中断</text>
  </svg>
</div>

$$
\begin{aligned}
\Delta t = 0.002\ \mathrm{s}: \quad v\,\Delta t &= 2 \times 0.002 = 0.004\ \mathrm{m} \\
\Delta t = 0.06\ \mathrm{s}: \quad v\,\Delta t &= 2 \times 0.06 = 0.12\ \mathrm{m}
\end{aligned}
$$

骨牌厚度只有 $0.06\ \mathrm{m}$。步长取 $0.06\ \mathrm{s}$ 时，小球一步就移动了两倍骨牌厚度，会直接嵌入骨牌内部，产生接触穿透与方向偏转，骨牌链随之中断。第 3.2 节用两条命令验证这个差别。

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

先通过 **文件 → 打开布局** 载入入门 01 的 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json) 用于第 3.2 节步长对照（下方演示以第 3.3 节障碍赛道为例，手动启动步骤完全相同），按下面两步启动。左下角状态栏显示 **`运行时模式 (RunTime)`** 时，ORCA Lab 已就绪，可以接收终端里的 Python 脚本连接：

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <span class="orca-guide-hint">视频版与图文版二选一，点击截图可放大</span>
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
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点右上角绿色「运行」按钮</span></div>
        <img src="../_static/media/steps/l2-manual-1.jpg" alt="点击右上角绿色运行按钮打开启动弹窗" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">选「无仿真程序（手动启动）」并启动</span></div>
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

# 过粗步长（16.7 Hz 求解）：单步嵌入偏转，后段骨牌未倒
uv run python level-01/scripts/01_minimal_loop.py --time-step 0.06
```

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">精细步长 \(\Delta t = 0.002\ \mathrm{s}\)｜碰撞准确，12 块全倒</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-dt-fine-poster.jpg">
      <source src="../_static/media/l2-dt-fine.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">过粗步长 \(\Delta t = 0.06\ \mathrm{s}\)｜嵌入偏转，链条中断</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-dt-coarse-poster.jpg">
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
| `↑` / `↓` | 沿左右方向绕开红色障碍块 | $\pm y$ 水平推力 |
| `→` / `←` | 推向骨牌链或反向制动 | $\pm x$ 水平推力 |
| `R` | 清空外力并瞬时复位全场景 | `clear_all_forces()` + `reset_simulation()` |
| `Esc` | 清空外力并退出脚本 | 释放连接，不关闭 ORCA Lab |

:::{admonition} 视角移动与键盘焦点说明
:class: tip

ORCA Lab 用 **`鼠标右键 + W/A/S/D`** 控制视角移动，控球脚本因此采用方向键，调整视角时不会误推小球。脚本通过 `KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, addr)` 直接读取视口按键，运行后请**左键单击一次三维视口**让其获得键盘焦点。
:::

主循环中读键、防连按复位、施力与松键清零的核心代码如下：

```{code-block} python
:caption: level-01/scripts/02_keyboard_ball.py（键盘读取、施力与复位核心片段）

keyboard.update()
keys = keyboard.get_state()

if keys.get("R", 0):
    if not reset_latch:           # 防连按抖动，单次按键只复位一次
        reset_scene(env)          # 内部先 clear_all_forces() 再 reset_simulation()
        reset_latch = True
    time.sleep(STEP_DT)
    continue
reset_latch = False

force = compute_force(keys, args.force)
if np.any(force != 0.0):
    env.apply_body_force(ball_body, force, zero_torque)
elif not args.no_clear_force:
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
    <span class="orca-guide-hint">视频版与图文版二选一，点击截图可放大</span>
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
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">终端连入脚本，键盘绕障推倒骨牌</span></div>
        <img src="../_static/media/steps/l2-manual-3.jpg" alt="进入运行时模式后运行脚本键盘控球绕障推倒全部骨牌" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">按 <code>R</code> 一键复位，点右上角「停止」</span></div>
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
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-force-clear-poster.jpg">
      <source src="../_static/media/l2-force-clear.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">忘记清零（<code>--no-clear-force</code>）｜持续加速失控</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-force-runaway-poster.jpg">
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
    <span class="orca-kicker">第二档 · 独立实践</span>
    <h3>个人弯道赛道绕障与阻尼刹车</h3>
    <p>在入门 01 的 90° 转弯赛道中加入障碍物，分别用 <code>--force 3.0</code> 与 <code>--force 12.0</code> 比较控球手感，选定推力后完成绕障。再给 <code>02_keyboard_ball.py</code> 增加刹车：用 <code>env.data.body_cvel(ball_body)[3:5]</code> 读取小球水平速度 \(\mathbf{v}\)，按 <code>Space</code> 键时施加阻尼力 \(\mathbf{F}_{\mathrm{brake}} = -c\,\mathbf{v}\)，取 \(c = 4.0\ \mathrm{N\cdot s/m}\)。</p>
    <p><strong>完成作品包含</strong></p>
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

到目前为止，场景里用的都是资产库中的现成物体。下一课 [入门 03：外部三维资产导入](03-usd-import.md) 把自己在 SolidWorks 中设计的零件转换成 OpenUSD 资产，放到骨牌赛道终点，并继续用本课的脚本控球完成综合作品。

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
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>完成本节实践后，可按社区规范整理作品，开课后统一提交并参与交流共创：</p>
  <ul>
    <li>整理仿真场景配置文件、脚本代码与演示录屏；</li>
    <li>在交流群与课程仓库 Issues 中交流仿真与排障问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">查看提交规范（开课开放）</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看项目作品库</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">答疑与交流方式</a>
  </div>
</div>
