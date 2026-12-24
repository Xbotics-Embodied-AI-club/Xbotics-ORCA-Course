# 入门 02：仿真程序与脚本控制

本课用 Python 脚本接管 ORCA Lab 的物理时钟，按方向键 `↑ / ↓ / ← / →` 控制小球绕过红色障碍物、推倒 12 块骨牌，再按 `R` 一键复位，预计学时约 60 分钟（不含第 4 节作品）。脚本通过 **OrcaGym** 接口与 ORCA Lab 通信，中级双足控制与高级策略推理沿用同一套主循环结构；学习本课需要具备基础 Python 语法。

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
      <li>用 Python 脚本推进仿真，会设置步长、施加推力、清除外力与一键复位</li>
      <li>用键盘控制小球绕过障碍、推倒整排骨牌</li>
      <li>本课作品：转弯障碍赛道、带刹车的控球脚本与录屏（<a href="#submit-l1-02">提交清单</a>）</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-physics-basics.html">入门 01</a>，已同步「新手实例库配套资产」</li>
      <li>具备基础 Python 语法，能读懂变量、循环与函数调用</li>
      <li>已按 <a href="../setup.html">环境安装</a> 完成 <code>uv sync</code>；下文命令在两种系统上写法相同</li>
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
\Delta t = 0.002\ \mathrm{s}:\ v\,\Delta t &= 2 \times 0.002 = 0.004\ \mathrm{m} \\
\Delta t = 0.06\ \mathrm{s}:\ v\,\Delta t &= 2 \times 0.06 = 0.12\ \mathrm{m}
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

操作顺序：以手动模式启动仿真 → 运行最小主循环并对比两种步长 → 切换到障碍赛道用键盘控球 → 对比清除与不清除外力的差别。

### 3.1 以手动模式启动仿真

打开入门 01 用过的 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)，点击运行后选「无仿真程序（手动启动）」，下文称为手动模式。左下角状态栏显示 **`运行时模式 (RunTime)`** 时，ORCA Lab 已经就绪，正在等待 Python 脚本连接：

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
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
      <button type="button" class="orca-step-btn" data-t="2.6"><span>2</span>选「无仿真程序」并启动</button>
      <button type="button" class="orca-step-btn" data-t="10.2"><span>3</span>状态栏显示运行时模式</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-3 orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点绿色「运行」按钮</span></div>
        <img src="../_static/media/steps/l2-manual-1.jpg" alt="点击右上角绿色运行按钮打开启动弹窗" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">选「无仿真程序」并启动</span></div>
        <img src="../_static/media/steps/l2-manual-2.jpg" alt="选中无仿真程序（手动启动）并点击启动按钮" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">状态栏显示运行时模式</span></div>
        <img src="../_static/media/steps/l2-start-3.jpg" alt="左下角状态栏显示运行时模式 (RunTime)" loading="lazy">
      </div>
    </div>
  </div>
</div>

### 3.2 运行最小主循环，对比两种步长

启动 ORCA Lab 的那个终端会一直被它占用，运行脚本要**另开一个终端**，并进入课程仓库根目录。先运行精细步长（500 Hz 求解）：

```bash
uv run python level-01/scripts/01_minimal_loop.py --time-step 0.002
```

脚本连上后，视口里的小球开始滚动，终端每 0.5 s 打印一次小球坐标，运行 5 s 后自动结束，12 块骨牌全部倒下：

```text
已连接 ball_sphere | Δt = 0.0020 s, frame_skip = 10, 控制频率 = 50.0 Hz
t_sim =  0.50 s | 位置 = (-1.201, -0.000, +0.405) m
t_sim =  1.00 s | 位置 = (-0.752, -0.000, +0.326) m
t_sim =  1.50 s | 位置 = (-0.004, +0.000, +0.194) m
t_sim =  2.00 s | 位置 = (+0.684, +0.000, +0.172) m
```

脚本把连接那一刻的场景当作初始状态，此时骨牌已经倒下，要先让场景复位：在 ORCA Lab 点击停止，再按第 3.1 节重新手动启动，然后运行过粗步长（约 16.7 Hz 求解）：

```bash
uv run python level-01/scripts/01_minimal_loop.py --time-step 0.06
```

小球第一次撞击就嵌进骨牌并被弹偏，后段骨牌没有倒下。两次运行的画面对比如下：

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

| 按键 | 小球在画面里的运动 | 脚本执行的动作 |
| --- | --- | --- |
| `↑` / `↓` | 向远处 / 向近处滚动，用来绕开障碍块 | 施加 $+y$ / $-y$ 方向的水平推力 |
| `→` / `←` | 向右 / 向左滚动，用来冲向骨牌或减速 | 施加 $+x$ / $-x$ 方向的水平推力 |
| `R` | 小球与骨牌回到初始位置 | 先 `clear_all_forces()`，再 `reset_simulation()` |
| `Esc` | 场景停在当前画面 | 清空外力并退出脚本，ORCA Lab 保持打开 |

:::{admonition} 方向键控球，右键加 W/A/S/D 移动镜头
:class: tip

两套按键互不影响，运行中随时可以调整视角。脚本通过 OrcaGym 的 `KeyboardInput` 读取视口收到的按键，因此脚本启动后要先**左键单击一次三维视口**，按键才会送到小球。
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

1. 在 ORCA Lab 中停止上一步的仿真，打开平地障碍赛道 [`level-01/layouts/domino-obstacle-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-obstacle-scene.json)，按第 3.1 节以 **`无仿真程序（手动启动）`** 启动。
2. 在课程仓库根目录运行控球脚本，`--force` 是推力大小，单位为牛顿：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

3. 终端提示「请单击 ORCA Lab 视口」后，左键单击一次三维视口。先用 `↑` 或 `↓` 让小球绕过障碍块，再回到骨牌的正前方，按住 `→` 冲向第一块骨牌，12 块依次倒下。没有撞正时按 `R` 复位，重新开始。

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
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

两次实验做相同的动作：轻点一下 `↑`，再轻点一下 `↓`（各约 0.4 s），然后松开所有按键。

1. 在第 3.3 节的脚本里按 `R` 复位，做一遍这组动作；如果仿真已经停止，先重新手动启动并运行第 3.3 节的命令。松键时脚本调用 `clear_body_force`，小球停在起点附近。
2. 按 `R` 复位，再按 `Esc` 退出脚本，加上 `--no-clear-force` 重新运行。单击视口后做同样的动作，松键后推力仍留在小球上，小球越滚越快，直到离开画面。

```bash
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

第一档用来自查，逐项做到即可，不用交文件；第二档是本课作品，完成后按 {ref}`第 4.2 节的提交清单 <submit-l1-02>` 打包提交。

### 4.1 两档任务

<div class="orca-challenge-grid">
  <div class="orca-tier orca-tier-basic">
    <span class="orca-kicker">第一档 · 基础复现<span class="orca-status-tag">自查，不用提交</span></span>
    <h3>跑通主循环与键盘控球</h3>
    <ul class="orca-checklist">
      <li>以「无仿真程序（手动启动）」启动，状态栏显示「运行时模式 (RunTime)」（3.1）</li>
      <li>用 <code>--time-step 0.002</code> 运行最小主循环，12 块骨牌全部倒下（3.2）</li>
      <li>停止并重新手动启动，用 <code>--time-step 0.06</code> 再运行一次，看到骨牌链中断（3.2）</li>
      <li>打开 <code>domino-obstacle-scene.json</code>，运行控球脚本并单击视口（3.3）</li>
      <li>用方向键绕过红色障碍块，推倒 12 块骨牌（3.3）</li>
      <li>按 <code>R</code> 复位，小球与骨牌回到初始位置（3.3）</li>
      <li>加上 <code>--no-clear-force</code> 运行，看到松键后小球继续加速（3.4）</li>
    </ul>
  </div>
  <div class="orca-tier orca-tier-adv">
    <span class="orca-kicker">第二档 · 独立实践<span class="orca-status-tag orca-status-tag-submit">本课作品，需要提交</span></span>
    <h3>在转弯赛道上绕障，并给小球加上刹车</h3>
    <p>把入门 01 的转弯赛道改成平地障碍赛道，再给控球脚本增加刹车：按住 <code>Space</code> 时施加与速度方向相反的阻尼力 \(\mathbf{F}_{\mathrm{brake}} = -c\,\mathbf{v}\)，取 \(c = 4.0\ \mathrm{N\cdot s/m}\)，小球约 1.5 s 内停住。</p>
    <ol>
      <li><strong>建文件夹</strong>：在 <code>my-works/</code> 下新建 <code>L1-02-brake-track-昵称</code>，里面建 <code>layouts</code> 和 <code>scripts</code> 两个文件夹。</li>
      <li><strong>搭场景</strong>：打开入门 01 完成的 <code>turn-track.json</code>，或课程自带的 <code>level-01/layouts/domino-turn-scene.json</code>，另存为作品文件夹里的 <code>layouts/obstacle-turn-track.json</code>；选中斜坡 <code>slope</code> 按 <code>Delete</code> 删除，小球 <code>ball</code> 的 <code>Translate</code> 改为 <code>(-1.5, 0, 0.151)</code>。</li>
      <li><strong>放障碍</strong>：在资产栏搜索 <code>box_red_usda</code>，把「浅粉色立方体块」拖入视口，<code>uniformScale</code> 填 <code>1.6</code>，<code>Translate</code> 填 <code>(-0.35, 0, 0)</code>，碰撞体的 <code>density</code> 改为 <code>50000</code>，这样小球撞上也推不动它；按 <code>Ctrl+S</code> 保存。</li>
      <li><strong>写刹车</strong>：把 <code>level-01/scripts/02_keyboard_ball.py</code> 复制成 <code>scripts/keyboard_brake.py</code>，用 <code>env.data.body_cvel(ball_body)[3:5]</code> 读取小球的水平速度 \(\mathbf{v}\)，按住 <code>Space</code> 时施加上面的阻尼力。</li>
      <li><strong>选推力</strong>：以手动模式启动，分别用 <code>--force 3.0</code> 和 <code>--force 12.0</code> 运行自己的脚本，比较控球手感后选定一个推力。</li>
      <li><strong>跑完全程</strong>：绕过障碍块，途中按住 <code>Space</code> 停住一次，再对正第一块骨牌推倒全部 16 块，最后按 <code>R</code> 复位。</li>
    </ol>
  </div>
</div>

第二档的完成效果：

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-challenge.jpg">
    <source src="../_static/media/l2-challenge.mp4" type="video/mp4">
  </video>
</div>

运行自己的脚本时，把命令里的路径换成作品文件夹，`alex` 换成自己的昵称：

```bash
uv run python my-works/L1-02-brake-track-alex/scripts/keyboard_brake.py --force 6.0
```

:::{dropdown} 刹车代码加在哪里
:icon: code

在主循环计算推力的 `force = compute_force(keys, args.force)` 下面加入 `Space` 分支，后面的施力与松键清零代码不用改：

```python
force = compute_force(keys, args.force)
if keys.get("Space", 0):                            # 按住 Space 时改为刹车
    vx, vy = env.data.body_cvel(ball_body)[3:5]     # 小球水平速度（m/s）
    force = np.array([-4.0 * vx, -4.0 * vy, 0.0])   # F = -c·v，与速度方向相反
```
:::

(submit-l1-02)=
### 4.2 提交清单

作品文件夹里放齐下面 4 个文件，再把整个文件夹压缩成同名的 `.zip`。例如昵称是 `alex`，交的就是 `L1-02-brake-track-alex.zip`：

<div class="orca-submit">

| 文件 | 放什么 | 合格标准 |
| --- | --- | --- |
| `layouts/obstacle-turn-track.json` | 第二档完成的转弯障碍赛道 | 没有斜坡，障碍块挡在小球与第一块骨牌之间，被小球撞到也不移动 |
| `scripts/keyboard_brake.py` | 增加了刹车的控球脚本 | 按住 `Space` 后小球减速直到停住，方向键、`R` 与 `Esc` 的作用不变 |
| `demo.mp4` 或 `demo.webm` | 一段连续录屏 | 依次看到方向键绕过障碍、`Space` 停住一次、16 块骨牌全部倒下、按 `R` 全部复位，标题栏能看到场景文件名 |
| `README.md` | 按 {ref}`README 模板 <readme-template>` 填写 | 写明电脑配置、带有选定 `--force` 的运行命令、第一档自查结果和一条复盘 |

</div>

提交入口开课后在社区页开放。录屏与打包的具体操作见 {ref}`作品提交与评审 <submit>`。

## 5. 总结与拓展

### 5.1 本课回顾

- **学会的技术**：用「读取状态 → 写入控制 → 推进物理 → 同步画面」的主循环控制仿真，会计算控制频率，知道步长过大和外力残留分别会造成什么现象。
- **ORCA Lab 解决的问题**：场景在界面中搭建，控制逻辑写在 Python 脚本里，两者通过 OrcaGym 连接；修改控制代码后不需要重新搭建场景。
- **可迁移的场景**：科研中的控制算法对照实验、竞赛中的键盘遥操作与自动复位、工程中的控制程序仿真联调，都可以沿用这套主循环。中级课把推力换成关节目标角度，就能控制双足机器人。

### 5.2 可复用工程文件

- [`level-01/scripts/01_minimal_loop.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/01_minimal_loop.py)：最小主循环，可作为新控制脚本的起点
- [`level-01/scripts/02_keyboard_ball.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/02_keyboard_ball.py)：键盘读取、施力、清除外力与一键复位
- [`level-01/layouts/domino-obstacle-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-obstacle-scene.json)：平地红色障碍骨牌赛道
- 你的作品文件夹 `my-works/L1-02-brake-track-昵称/`：入门 03 会在这条赛道的终点放上自己的模型

### 5.3 下一课

到目前为止，场景里用的都是资产库中的现成物体。下一课 [入门 03：外部三维资产导入](03-usd-import.md) 把自己设计的三维零件转换成 OpenUSD 资产，放到骨牌赛道终点，并继续用本课的脚本控球完成综合作品。

## 6. 学习支持

:::{dropdown} 运行脚本报错无法连接 localhost:50051
:icon: question
- **原因**：ORCA Lab 未启动仿真，或启动时选了 `Empty Loop Simulation` 占用本地仿真通道。
- **处理**：点击右上角「停止」，重新点击「运行」并按第 3.1 节选中 **`无仿真程序（手动启动）`**，待左下角显示 `运行时模式 (RunTime)` 后再运行脚本。
:::

:::{dropdown} 脚本一连上，骨牌已经是倒下的
:icon: question
- **原因**：脚本把连接那一刻的场景当作初始状态，上一次运行结束后场景没有复位。
- **处理**：退出脚本，在 ORCA Lab 点击停止，再按第 3.1 节重新手动启动；使用控球脚本时，也可以先按 `R` 复位再按 `Esc` 退出。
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
  <p>按提交清单整理好作品包，开课后在社区页统一提交：</p>
  <ul>
    <li>提交内容：<code>L1-02-brake-track-昵称.zip</code>，包含 1 份场景配置文件、1 个控球脚本、1 段录屏和 1 份 <code>README.md</code>；</li>
    <li>在交流群与课程仓库 Issues 中交流仿真与排障问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">作品提交与评审</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看项目作品库</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">答疑与交流方式</a>
  </div>
</div>
