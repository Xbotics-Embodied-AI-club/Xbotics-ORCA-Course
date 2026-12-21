# 入门 02：仿真程序与脚本控制

撤掉斜坡、摆上红色障碍物，用 30 行 Python 接管 ORCA Lab 物理时钟，按方向键 `↑ / ↓ / ← / →` 控球走 S 形绕障推倒 12 块骨牌，再按 `R` 一键无损复位。中级双足控制与高级策略推理都跑在同一套主循环之上。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-hero-keyboard.jpg">
    <source src="../_static/media/l2-hero-keyboard.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>可运行的最小主循环与键盘控球 Python 脚本</li>
      <li>平地红色障碍骨牌赛道场景配置文件</li>
      <li>用 Python 接管步长、实时施力清零与一键复位的本领</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-physics-basics.html">入门 01</a>，已同步「新手实例库配套资产」</li>
      <li>具备基础 Python 语法，<code>uv sync</code> 环境正常</li>
      <li>下文 <code>uv run python</code> 命令双系统一致</li>
    </ul>
  </div>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>平地障碍赛道</strong><code>domino-obstacle-scene.json</code>，红色障碍块 \(0.48\ \mathrm{m}\)</div>
  <div class="orca-spec-item"><strong>实时控制节拍</strong>步长 \(\Delta t = 0.002\ \mathrm{s}\)，每 10 步采样一次（\(50\ \mathrm{Hz}\)）</div>
  <div class="orca-spec-item"><strong>交互控制</strong>方向键 <code>↑/↓/←/→</code> 水平施力绕障，<code>R</code> 清零外力一键复位</div>
</div>

## 1. 切入手动启动模式与脚本主循环

入门 01 点击右上角绿色运行按钮后，选的是 **`Empty Loop Simulation`**，由软件内置空循环自动推进重力和碰撞，外部脚本无法插手。要让 Python 代码接管物理时钟并实时施力，第一步是把仿真器切到 **`无仿真程序（手动启动）`**：此时物理时钟暂停在原地，等待外部脚本通过本地通信端口 `localhost:50051` 一步步驱动。

### 1.1 在 ORCA Lab 中开启「无仿真程序（手动启动）」

打开任意赛道布局后，按下面两步启动，看到左下角状态栏切换为 **`运行时模式 (RunTime)`**，即表示 ORCA Lab 已就绪，可以接收终端里的 Python 脚本连接：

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

### 1.2 Python 主循环的四拍与控制节拍

脚本连上 `localhost:50051` 后，主循环按固定四拍反复推进仿真：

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

最小主循环脚本见 [`level-01/scripts/01_minimal_loop.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/01_minimal_loop.py)，核心只有十几行代码：

```python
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

for tick in range(250):
    env.do_simulation(ctrl, 10)               # 前进 0.02 s 物理时间
    env.render()                              # 刷新视口
    pos = env.data.body_xpos("ball_sphere")   # 读取小球实时坐标 (x, y, z)
```

## 2. 跑通最小主循环：时间步长对照实验

现在直接用 `01_minimal_loop.py` 接管入门 01 的斜坡骨牌赛道，同时验证为什么物理步长 $\Delta t$ 不能设得太粗：引擎只在离散时刻检测碰撞，$\Delta t$ 过大时，高速滚落的小球会在单步内直接跨进骨牌内部，引起接触穿透与方向偏转，导致骨牌链中途断裂。

按下面两步在自己电脑上跑通对照：

1. 在 ORCA Lab 中通过 `文件 → 打开布局` 载入入门 01 的 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)，按第 1.1 节方法以 **`无仿真程序（手动启动）`** 启动仿真。
2. 在仓库根目录依次运行精细步长与过粗步长两条命令，观察视口结果与终端打印的小球坐标：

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

<div class="orca-note">
  <p>提高仿真吞吐量应靠增加并行环境数或增大 <code>frame_skip</code> 渲染间隔，刚体操作与双足接触通常将物理步长保持在 \(\Delta t \in [0.001,\ 0.002]\ \mathrm{s}\)。</p>
</div>

## 3. 键盘实时控球绕障与一键复位

`01_minimal_loop.py` 只推动了物理时间，还没有给物体施加控制。接下来换成平地红色障碍赛道 [`level-01/layouts/domino-obstacle-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-obstacle-scene.json)，在主循环里接入实时键盘读取、水平推力与一键复位（完整脚本见 [`level-01/scripts/02_keyboard_ball.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/02_keyboard_ball.py)）。

### 3.1 按键映射、施力计算与核心代码

| 按键 | 物理动作 | 方向映射 |
| --- | --- | --- |
| `↑` / `↓` | 沿前后方向绕开红色障碍块 | $\pm y$ 水平推力 |
| `→` / `←` | 推向骨牌链或反向制动 | $\pm x$ 水平推力 |
| `R` | 清空外力并瞬时复位全场景 | `clear_all_forces()` + `reset_simulation()` |
| `Esc` | 清空外力并退出脚本 | 释放连接，不关闭 ORCA Lab |

ORCA Lab 将 **`鼠标右键 + W/A/S/D`** 绑定为三维视角漫游，因此控制脚本统一采用方向键 **`↑ / ↓ / ← / →`**，运行中随时按右键调视角也不会误推小球（与后续中级双足遥操按键保持一致）。脚本通过 `KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, addr)` 直接读取视口按键，无需另开图形窗口。同时按下两个方向键时先做单位化 $\mathbf{F} = F_0 \frac{\mathbf{d}}{\|\mathbf{d}\|}$，避免斜向合力增大 $\sqrt{2}$ 倍。对半径 $r = 0.15\ \mathrm{m}$、质量 $m = 1.41\ \mathrm{kg}$ 的实心滚球，施加 $F = 6.0\ \mathrm{N}$ 水平推力时，无滑滚动的水平加速度为：

$$
a = \frac{5}{7}\,\frac{F}{m} = \frac{5}{7} \times \frac{6.0}{1.41} \approx 3.0\ \mathrm{m/s^2}
$$

主循环里的读键、复位、施力与松键清零逻辑如下：

```python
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

### 3.2 启动联调与控球操作

1. 在 ORCA Lab 停止上一步的仿真，打开平地障碍赛道 `level-01/layouts/domino-obstacle-scene.json`，同样按第 1.1 节选择 **`无仿真程序（手动启动）`** 启动。
2. 在仓库根目录运行控球脚本，然后**左键单击一次 ORCA Lab 三维视口获取焦点**，即可用方向键 `↑ / ↓ / ← / →` 绕障撞倒 12 块骨牌，按 `R` 复位重来：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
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

### 3.3 外力清零对照：松键不清空为何失控

底层物理引擎会把 `apply_body_force` 写进持久外力缓存（`xfrc_applied`）。松开按键后如果不主动调用 `clear_body_force`，上次写进去的推力会在后面每一步 $\Delta t$ 里继续推着球跑。

下面两组实录使用相同的按键序列（轻点 `↑` $0.36\ \mathrm{s}$ 再点 `↓` $0.36\ \mathrm{s}$ 后松开所有按键）：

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

## 4. 挑战任务：扩展控球手感与阻尼刹车

1. **调整推力并跑通个人赛道**：分别用 `--force 3.0` 与 `--force 12.0` 运行 `02_keyboard_ball.py`，在你的 90° 转弯赛道中增加障碍物，完成键盘绕障推倒全部骨牌并按 `R` 复位。
2. **添加一键阻尼刹车**：在 `02_keyboard_ball.py` 中读取小球水平线速度 `v = env.data.body_cvel(ball_body)[3:5]`，按 `Space` 键时施加阻尼力 $\mathbf{F}_{\mathrm{brake}} = -c\,\mathbf{v}$（取 $c = 4.0\ \mathrm{N\cdot s/m}$），使小球平稳刹停；交付修改后的控制脚本、赛道布局与通关录屏。

## 5. 常见问题

:::{dropdown} 运行脚本报错无法连接 localhost:50051
- **原因**：ORCA Lab 未启动仿真，或启动时选了 `Empty Loop Simulation` 占用本地仿真通道。
- **处理**：点击右上角「停止」，重新点击「运行」并按第 1.1 节选中 **`无仿真程序（手动启动）`**，待左下角显示 `运行时模式 (RunTime)` 后再运行脚本。
:::

:::{dropdown} 终端已连上，但按方向键小球不动
- **原因**：键盘焦点停留在终端窗口，ORCA Lab 视口未收到按键事件。
- **处理**：左键单击一次 ORCA Lab 三维视口空白处，再按 `↑ / ↓ / ← / →` 控球（按住右键加 `W/A/S/D` 用于移动摄像机，不影响小球）。
:::

:::{dropdown} 按 R 复位后小球立刻自己滑走
- **原因**：`reset_simulation()` 只重置位置与速度，不清空已写入的外力缓存。
- **处理**：复位前先调用 `env.clear_all_forces()`，再依次调用 `reset_simulation()` 与 `mj_forward()`。
:::

:::{dropdown} 为什么实测加速度比 F/m 小
- **原因**：实心球在地面无滑滚动时，外力做功同时转化为平动动能和转动动能，水平加速度为 $a = \frac{5}{7}\frac{F}{m}$。
- **处理**：需要更快响应时适当调大 `--force` 即可。
:::
