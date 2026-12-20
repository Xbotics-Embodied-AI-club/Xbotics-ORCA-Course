# 入门 02：仿真程序与脚本控制

**入门 01 里你只能靠斜坡和默认空循环让小球自由滚落；从这一课开始，我们用 Python 代码亲手接管物理时钟与外力，键盘控球绕过障碍物推倒骨牌并一键复位。**

先看本课最终效果——去掉斜坡、放上红色静态障碍物后，由 `level-01/scripts/02_keyboard_ball.py` 实时读取键盘输入，操控小球走 S 形绕障推倒全部 12 块骨牌，最后按 `R` 无损复位：

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-hero-keyboard.jpg">
    <source src="../_static/media/l2-hero-keyboard.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>平地障碍赛道</strong><code>domino-obstacle-scene.json</code>，红色障碍块 \(0.48\ \mathrm{m}\)</div>
  <div class="orca-spec-item"><strong>实时控制节拍</strong>步长 \(\Delta t = 0.002\ \mathrm{s}\)，每 10 步采样一次（\(50\ \mathrm{Hz}\)）</div>
  <div class="orca-spec-item"><strong>交互控制</strong><code>W/A/S/D</code> 水平施力绕障，<code>R</code> 清零外力一键复位</div>
</div>

## 1. 谁在推进物理时间：从内置循环到自写脚本

点击右上角运行按钮时，ORCA Lab 弹窗里有两种启动方式：选 **`Empty Loop Simulation`** 时，后台运行内置的空循环，只推进重力与碰撞；选 **`无仿真程序（手动启动）`** 时，物理时钟暂停在原地，等待你的 Python 脚本通过 `localhost:50051` 接管每一步。

接管后，你的主循环按固定四拍循环执行：

<div class="orca-flow">
  <div class="orca-flow-step"><strong>① 读取状态</strong>采样键盘输入与刚体坐标</div>
  <div class="orca-flow-step"><strong>② 写入控制</strong>按按键施加或清零外力</div>
  <div class="orca-flow-step"><strong>③ 推进物理</strong>连续计算 \(N_{\mathrm{skip}}\) 个 \(\Delta t\)</div>
  <div class="orca-flow-step"><strong>④ 同步画面</strong>调用 <code>render()</code> 刷新视口</div>
</div>

每次调用 `do_simulation(ctrl, frame_skip)` 会前进 $N_{\mathrm{skip}}$ 个物理步，对应一次控制周期 $T_{\mathrm{ctrl}}$ 与控制频率 $f_{\mathrm{ctrl}}$：

$$
T_{\mathrm{ctrl}} = N_{\mathrm{skip}} \cdot \Delta t, \qquad f_{\mathrm{ctrl}} = \frac{1}{N_{\mathrm{skip}} \cdot \Delta t}
$$

本课取 $\Delta t = 0.002\ \mathrm{s}$、$N_{\mathrm{skip}} = 10$，后台物理求解以 $500\ \mathrm{Hz}$ 保证接触精度，前端脚本以 $f_{\mathrm{ctrl}} = 50\ \mathrm{Hz}$ 采样键盘并刷新视口。完整最小循环见 [`level-01/scripts/01_minimal_loop.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/01_minimal_loop.py)：

```python
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

# 连接正在等待的 ORCA Lab 视口，配置物理步长与每帧子步数
env = OrcaGymEulerEnv(
    frame_skip=10,                  # 每次推进 10 个物理步
    orcagym_addr="localhost:50051", # ORCA Lab 本地 gRPC 地址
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

在 ORCA Lab 载入入门 01 的 `level-01/layouts/domino-scene.json` 并以「无仿真程序（手动启动）」运行后，在仓库根目录直接执行：

```bash
uv run python level-01/scripts/01_minimal_loop.py --time-step 0.002
```

## 2. 步长不能随便调大：时间步长对照实验

很多初学者会想把 $\Delta t$ 调大 30 倍来「算得更快」。但物理引擎只在每个离散时刻检测碰撞——$\Delta t$ 过大时，高速运动的小球在单步内直接跨进骨牌内部，导致**接触穿透、方向偏转与多米诺链中途断裂**。

在完全相同的 `domino-scene.json` 赛道上，只改 `--time-step` 参数即可亲眼验证：

```bash
# 正常精细步长（500 Hz 求解）：12 块骨牌顺畅全倒
uv run python level-01/scripts/01_minimal_loop.py --time-step 0.002

# 过粗步长（16.7 Hz 求解）：碰撞穿透偏转，后段骨牌未倒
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
  <p><strong>工程口径：</strong>想加快仿真吞吐量时，应提高并行环境数或调整 <code>frame_skip</code> 渲染间隔，而不是把物理步长 \(\Delta t\) 粗放到破坏接触精度的区间。刚体操作与双足接触通常保持 \(\Delta t \in [0.001,\ 0.002]\ \mathrm{s}\)。</p>
</div>

## 3. 手动启动模式与脚本联调流程

载入本课障碍赛道 [`level-01/layouts/domino-obstacle-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-obstacle-scene.json) 后，按下方视频四步完成「手动启动 → 脚本接管 → 键盘绕障 → 停止退出」完整联调：

<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l2-op-manual-start.jpg">
      <source src="../_static/media/l2-op-manual-start.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>点绿色运行按钮</button>
    <button type="button" class="orca-step-btn" data-t="2.8"><span>2</span>选「无仿真程序」启动</button>
    <button type="button" class="orca-step-btn" data-t="13.5"><span>3</span>终端连入控球绕障</button>
    <button type="button" class="orca-step-btn" data-t="26.8"><span>4</span>按 R 复位并停止仿真</button>
  </div>
</div>

## 4. 实时键盘施力、外力清零与一键复位

完整控球脚本见 [`level-01/scripts/02_keyboard_ball.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/02_keyboard_ball.py)。只需在仓库根目录执行一条命令，然后**单击一次 ORCA Lab 三维视口**获取键盘焦点即可开玩：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

| 按键 | 物理动作 | 方向映射 |
| --- | --- | --- |
| `W` / `S`（或 `↑` / `↓`） | 沿前后方向绕开红色障碍块 | $\pm y$ 水平推力 |
| `D` / `A`（或 `→` / `←`） | 推向骨牌链或反向制动 | $\pm x$ 水平推力 |
| `R` | 清空外力并瞬时复位全场景 | `clear_all_forces()` + `reset_simulation()` |
| `Esc` | 清空外力并安全退出脚本 | 释放连接，不关闭 ORCA Lab |

脚本用 `KeyboardInput(KeyboardInputSourceType.ORCASTUDIO, addr)` 直接从 ORCA Lab 视口读取按键，无需弹出额外窗口；斜向同时按两键时先做单位化 $\mathbf{F} = F_0 \frac{\mathbf{d}}{\|\mathbf{d}\|}$，避免斜向推力多出 $\sqrt{2}$ 倍。对于半径 $r = 0.15\ \mathrm{m}$、质量 $m = 1.41\ \mathrm{kg}$ 的实心滚球，无滑滚动的水平加速度满足：

$$
a = \frac{5}{7}\,\frac{F}{m} \approx 3.0\ \mathrm{m/s^2} \quad (F = 6.0\ \mathrm{N})
$$

核心控制段只有十余行——特别留意松开按键后的 `clear_body_force` 调用：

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

### 4.1 关键避坑对照：忘记清零外力为何失控

在底层动力学求解器中，`apply_body_force` 写入的是**持久外力缓冲区（`xfrc_applied`）**——除非显式调用 `clear_body_force`，否则上一拍写进去的力会在后续每一个 $\Delta t$ 里持续施加。

下面两组实录使用完全相同的按键输入（轻点 `W` $0.36\ \mathrm{s}$ 再点 `S` $0.36\ \mathrm{s}$ 后松开所有按键）：

```bash
# 正常清零外力：松手后小球稳稳停住
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0

# 故意跳过 clear_body_force：松手后残留推力让小球持续加速飞出视野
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

## 5. 进阶练习

1. **感受推力与惯性**：分别以 `--force 3.0` 与 `--force 12.0` 运行 `02_keyboard_ball.py`，体会实心球在低滚阻平地上「加速容易、制动需提前反向给力」的动力学手感。
2. **添加一键阻尼刹车**：在 `02_keyboard_ball.py` 中读取小球水平线速度 `v = env.data.body_cvel(ball_body)[3:5]`，当按下 `Space` 时施加阻尼力 $\mathbf{F}_{\mathrm{brake}} = -c\,\mathbf{v}$（取 $c = 4.0\ \mathrm{N\cdot s/m}$），把小球改成松手按空格即平稳刹停的手感。

## 6. 常见问题

:::{dropdown} 运行脚本报错无法连接 localhost:50051
- **原因**：ORCA Lab 未启动仿真，或启动时选成了 `Empty Loop Simulation` 占用了本地仿真通道。
- **处理**：点击右上角「停止」，重新点击「运行」并选中 **`无仿真程序（手动启动）`**，待左下角显示 `运行时模式 (RunTime)` 后再运行脚本。
:::

:::{dropdown} 终端已连上，但按 W / A / S / D 小球纹丝不动
- **原因**：键盘焦点还停留在终端窗口，ORCA Lab 视口未收到按键事件。
- **处理**：用鼠标**左键单击一次 ORCA Lab 三维视口空白处**，不要按住右键（右键加 `W/A/S/D` 是移动摄像机视角），再按方向键控球。
:::

:::{dropdown} 按 R 复位后小球立刻自己往旁边滑走
- **原因**：`reset_simulation()` 只重置位置和速度，没有自动清空之前写入的外力缓存。
- **处理**：复位函数里务必先调用 `env.clear_all_forces()`，再依次执行 `reset_simulation()` 与 `mj_forward()`。
:::

:::{dropdown} 为什么同样推力下小球移动比直线受力公式算出来的慢一点
- **原因**：实心球在地面无滑滚动时，外力做功同时转化为平动动能与转动动能，有效加速度为 $a = \frac{5}{7}\frac{F}{m}$ 而非 $\frac{F}{m}$。
- **处理**：这是真实刚体滚动动力学的结果，需要更快响应时适当增大 `--force` 即可。
:::
