# 中级 01：动起来——14 自由度关节与 PD 运动控制

从滚动小球跨进有 14 个电机关节的双足机器人 **MicroDuck**。这一课先拆清双足机器人的关节树、镜像符号与 `qpos` / `qvel` 状态维度，再用**三只 MicroDuck 同屏 PD 擂台**直观对照刚度 $K_p$、阻尼 $K_d$ 与力矩限幅如何决定「偏软塌坐、零阻尼震荡、平稳跟踪」，最后用同一套控制器驱动单机或三鸭编队完成点头、平衡深蹲、鞠躬与相位接力人浪舞。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/m1-hero.jpg">
    <source src="../_static/media/m1-hero.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>MicroDuck 平地与三鸭同屏竞技场景配置文件及 14 自由度公共模块</li>
      <li>三机同屏 PD 擂台脚本、单机三组对照脚本与左膝跟踪实测曲线</li>
      <li>按键触发站立、点头、平衡深蹲、鞠躬与三鸭人浪舞的动作编排脚本</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="../level-1/02-script-control.html">入门 02</a>，理解 Python 接管主循环与 <code>uv run python</code></li>
      <li>在云端资产库订阅免费资产包 <code>robot_allcollisions_colour</code>（双足服务机器人）并同步</li>
      <li>已在仓库根目录执行 <code>uv sync</code> 补齐中级所需依赖</li>
    </ul>
  </div>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>机器人构型</strong>14 自由度双足（左腿 5 + 颈头 4 + 右腿 5），整机约 \(0.73\ \mathrm{kg}\)</div>
  <div class="orca-spec-item"><strong>控制节拍</strong>物理步长 \(\Delta t = 0.005\ \mathrm{s}\)，每 4 步更新一次指令（\(50\ \mathrm{Hz}\)）</div>
  <div class="orca-spec-item"><strong>执行器限幅</strong>单关节最大输出力矩 \(\tau_{\max} = 0.96\ \mathrm{N\cdot m}\)，被动阻尼 \(0.053\)</div>
</div>

## 1. 拆解 MicroDuck：14 个关节、镜像符号与状态维度

入门级里的滚球只有一个整体刚体，状态由 3 个位置和 4 个朝向四元数就能写全。双足机器人是由 15 块连杆、14 个铰链电机拼起来的树状多体系统：机身 `trunk_base` 通过无约束浮动基座（`freejoint`）悬在空间中，向下分出**左腿 5 关节与右腿 5 关节**，向上分出**颈部与头部 4 关节**。

<div class="orca-fig">
  <svg viewBox="0 0 920 286" role="img" aria-label="MicroDuck 14 自由度关节树与 qpos 21 维 qvel 20 维状态划分">
    <rect x="0" y="0" width="920" height="286" rx="12" fill="#ffffff"/>
    <rect x="336" y="16" width="248" height="58" rx="10" fill="#eff6ff" stroke="#204f85" stroke-width="2"/>
    <text x="460" y="40" text-anchor="middle" font-size="14.5" font-weight="700" fill="#204f85">机身躯干 trunk_base</text>
    <text x="460" y="61" text-anchor="middle" font-size="12" fill="#334155">浮动基座：位置 (x,y,z) + 四元数 (w,x,y,z)</text>
    <line x1="336" y1="45" x2="152" y2="45" stroke="#204f85" stroke-width="1.8"/>
    <line x1="152" y1="45" x2="152" y2="96" stroke="#204f85" stroke-width="1.8"/>
    <polygon points="146,96 152,108 158,96" fill="#204f85"/>
    <line x1="460" y1="74" x2="460" y2="96" stroke="#ea580c" stroke-width="1.8"/>
    <polygon points="454,96 460,108 466,96" fill="#ea580c"/>
    <line x1="584" y1="45" x2="768" y2="45" stroke="#204f85" stroke-width="1.8"/>
    <line x1="768" y1="45" x2="768" y2="96" stroke="#204f85" stroke-width="1.8"/>
    <polygon points="762,96 768,108 774,96" fill="#204f85"/>
    <rect x="22" y="108" width="260" height="162" rx="10" fill="#f6f8fc" stroke="#204f85" stroke-width="1.5"/>
    <text x="152" y="132" text-anchor="middle" font-size="13.5" font-weight="700" fill="#204f85">左腿 5 关节（索引 0–4）</text>
    <text x="38" y="158" font-size="12" fill="#1e293b">0. left_hip_yaw     [-25°, +30°]</text>
    <text x="38" y="180" font-size="12" fill="#1e293b">1. left_hip_roll    [-22°, +22°]</text>
    <text x="38" y="202" font-size="12" fill="#1e293b">2. left_hip_pitch   [-90°, +90°]</text>
    <text x="38" y="224" font-size="12" fill="#1e293b">3. left_knee        [-90°, +90°]</text>
    <text x="38" y="246" font-size="12" fill="#1e293b">4. left_ankle       [-90°, +90°]</text>
    <rect x="330" y="108" width="260" height="162" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="1.5"/>
    <text x="460" y="132" text-anchor="middle" font-size="13.5" font-weight="700" fill="#c2410c">颈部与头部 4 关节（索引 5–8）</text>
    <text x="346" y="158" font-size="12" fill="#1e293b">5. neck_pitch       [-90°, +60°]</text>
    <text x="346" y="180" font-size="12" fill="#1e293b">6. head_pitch       [-90°, +90°]</text>
    <text x="346" y="202" font-size="12" fill="#1e293b">7. head_yaw        [-170°, +170°]</text>
    <text x="346" y="224" font-size="12" fill="#1e293b">8. head_roll        [-25°, +25°]</text>
    <text x="346" y="252" font-size="11.5" font-weight="600" fill="#9a3412">头部质量 0.189 kg（约占整机 1/4）</text>
    <rect x="638" y="108" width="260" height="162" rx="10" fill="#f6f8fc" stroke="#204f85" stroke-width="1.5"/>
    <text x="768" y="132" text-anchor="middle" font-size="13.5" font-weight="700" fill="#204f85">右腿 5 关节（索引 9–13，镜像）</text>
    <text x="654" y="158" font-size="12" fill="#1e293b">9.  right_hip_yaw   [-30°, +25°]</text>
    <text x="654" y="180" font-size="12" fill="#1e293b">10. right_hip_roll  [-22°, +22°]</text>
    <text x="654" y="202" font-size="12" fill="#1e293b">11. right_hip_pitch [-90°, +90°]</text>
    <text x="654" y="224" font-size="12" fill="#1e293b">12. right_knee      [-90°, +90°]</text>
    <text x="654" y="246" font-size="12" fill="#1e293b">13. right_ankle     [-90°, +90°]</text>
  </svg>
</div>

动手写控制脚本前，先记住三个直接影响写法的运动学事实：

- **广义坐标 `qpos`（21 维）**：机身 3 维位置 + 4 维四元数 + 14 个关节角；复位时先按 `duck.root_qpos_adr` 写前 7 维，再按 `duck.qpos_indices` 写 14 维。
- **广义速度 `qvel`（20 维）**：机身 3 维线速度 + 3 维角速度 + 14 个关节角速度；因为四元数用 3 维角速度求导，`qvel` 总比 `qpos` 少 1 维，读写不能共用同一索引。
- **左右腿镜像符号**：左腿默认站姿 `(hip_pitch, knee, ankle) = (-0.458, -0.005, +0.453)` rad，右腿为 `(+0.458, +0.005, -0.453)` rad；双腿要对称屈膝下蹲，左膝给 $+\Delta q$，右膝必须给 $-\Delta q$。

中级三课全部共享公共模块 [`level-02/scripts/duck_common.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/duck_common.py)，把 14 个关节顺序（`JOINT_ORDER`）、标准站姿（`DEFAULT_POSE`）、单机/多机索引解析与软件 PD 映射收在唯一一处，与后续强化学习策略和 [MiniDuck 网页仿真台](https://xbotics-embodied-ai-club.github.io/Xbotics-MiniDuck-Course/_static/web-sim/index.html) 保持逐位一致。

## 2. 在 ORCA Lab 中载入 MicroDuck 场景并进入手动模式

先在松应资产库（`simassets.orca3d.cn`）订阅免费资产包 `robot_allcollisions_colour`（对应资产名为「双足服务机器人」），回到 ORCA Lab 点击 **资产 → 同步资产**。本课提供两份现成场景配置文件，均可按下面 4 步载入并手动启动：

- [`level-02/layouts/microduck-flat.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/layouts/microduck-flat.json)：单只 MicroDuck 平地场景，用于单机 PD 曲线实测与按键控制。
- [`level-02/layouts/microduck-arena.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/layouts/microduck-arena.json)：三只 MicroDuck 并排编队场景，用于三组 PD 同屏擂台与编队人浪舞。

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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/m1-op-load-duck.jpg">
        <source src="../_static/media/m1-op-load-duck.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>文件 → 打开布局</button>
      <button type="button" class="orca-step-btn" data-t="4.0"><span>2</span>选 microduck-flat</button>
      <button type="button" class="orca-step-btn" data-t="8.2"><span>3</span>确认鸭子与视角</button>
      <button type="button" class="orca-step-btn" data-t="11.7"><span>4</span>手动启动仿真</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜点击顶部菜单「文件 → 打开布局」</div>
        <img src="../_static/media/steps/m1-load-1.jpg" alt="在 ORCA Lab 中点击文件菜单选择打开布局">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜打开 <code>microduck-flat.json</code></div>
        <img src="../_static/media/steps/m1-load-2.jpg" alt="在文件框中选择 level-02/layouts/microduck-flat.json">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜确认 3/4 视口中 MicroDuck 已就位</div>
        <img src="../_static/media/steps/m1-load-3.jpg" alt="确认 MicroDuck 在 3/4 视角下完整居中显示">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜选「无仿真程序（手动启动）」并启动</div>
        <img src="../_static/media/steps/m1-load-4.jpg" alt="点击运行按钮并选择无仿真程序手动启动">
      </div>
    </div>
  </div>
</div>

## 3. 关节控制律与三组 PD 参数对照实验

机器人关节控制常见三种接口：

- **力矩控制**：直接给定电机输出扭矩 $\tau$，精度依赖动力学建模。
- **速度控制**：闭环跟踪目标角速度 $\dot{q}^*$，多用于轮式驱动或匀速云台。
- **位置控制（PD 控制）**：把目标角度 $q^*$ 与当前角速度 $\dot{q}$ 折算成虚拟弹簧阻尼力矩，并受真实舵机出力上限 $\tau_{\max}$ 约束：

$$
\begin{aligned}
\tau_{\mathrm{pd}} &= \mathrm{clip}\!\Big(K_p (q^* - q) - K_d\,\dot{q},\ -\tau_{\max},\ +\tau_{\max}\Big) \\
                   &= \mathrm{clip}\!\Big(2.40 \times (0.65 - 0.15) - 0.090 \times 1.20,\ -0.96,\ +0.96\Big) \\
                   &= \mathrm{clip}(1.092,\ -0.96,\ +0.96) = +0.96\ \mathrm{N\cdot m}
\end{aligned}
$$

式中的每一项都有明确的物理角色：

- **比例刚度 $K_p$**：决定「拉向目标角度的虚拟弹簧有多硬」，太小扛不住自重，太大容易激发高频震荡。
- **微分阻尼 $K_d$**：决定「抵消冲过头惯性的刹车有多强」，专门吸收阶跃响应后的回弹。
- **力矩限幅 $\tau_{\max} = 0.96\ \mathrm{N\cdot m}$**：对应 MicroDuck 舵机的真实出力上限，防止仿真中出现现实电机给不出的超大瞬时扭矩。

在 ORCA Lab 26.11.1 载入的 MicroDuck 资产中，14 个位置执行器默认采用单位增益 $\tau = 1.0\cdot u - 1.0\cdot q$。只要每拍向执行器写入 $u = q + \tau_{\mathrm{pd}}$，就能在不修改底层资产文件的前提下，在纯 Python 中自由调节任意 $(K_p, K_d, \tau_{\max})$：

```python
# level-02/scripts/duck_common.py：软件 PD 力矩律映射到 ORCA Lab 执行器输入
q = env.data.qpos[duck.qpos_indices]
dq = env.data.qvel[duck.qvel_indices]
tau = np.clip(kp * (q_target - q) - kd * dq, -tau_limit, tau_limit)
ctrl[duck.actuator_indices] = (q + tau).astype(np.float32)
```

### 3.1 设计「平衡深蹲」阶跃考题

双足机器人只要重心水平移出 $6\ \mathrm{cm}$ 宽的脚底支撑面就会前扑或后仰。为了清晰对比三组 PD 参数而不被错误姿势干扰，我们按 MicroDuck 矢状面运动学雅可比给双腿设计了一组**平衡深蹲增量**：

$$
\begin{aligned}
\Delta q_{\text{hip}} + \Delta q_{\text{ankle}} &= \Delta q_{\text{knee}} && \text{（保证双脚底始终与地面平行）} \\
\Delta q_{\text{hip}} = 0.525\,\Delta q_{\text{knee}},\quad \Delta q_{\text{ankle}} &= 0.475\,\Delta q_{\text{knee}} && \text{（保证整机质心始终落在脚底中央）}
\end{aligned}
$$

代入左膝弯曲目标 $\Delta q_{\text{knee}} = +0.65\ \mathrm{rad}$（约 $37.2^\circ$），即得 $\Delta q_{\text{hip}} = +0.34\ \mathrm{rad}$、$\Delta q_{\text{ankle}} = +0.31\ \mathrm{rad}$（右腿取相反数），机身竖直平稳下蹲 $1.8\ \mathrm{cm}$ 而不前倾。

### 3.2 三机同屏 PD 擂台与单机曲线实测

[`level-02/scripts/01_pd_tuning.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/01_pd_tuning.py) 同时支持**三鸭同屏擂台**与**单机分项采数出图**两种模式：

```bash
# 方式一（推荐先看效果）：打开 microduck-arena.json，三只小鸭子同屏实跑三组 PD 参数
uv run python level-02/scripts/01_pd_tuning.py --arena --duration 6.5

# 方式二：打开 microduck-flat.json，连续跑完三组参数并导出左膝跟踪、高度与力矩对比图
uv run python level-02/scripts/01_pd_tuning.py --compare-all --save-plot pd_curves.png
```

<div class="orca-grid-3">
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/m1-pd-soft.jpg">
      <source src="../_static/media/m1-pd-soft.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">偏软塌坐 · Kp=0.25, Kd=0.005</span>
      <span class="orca-card-title">刚度不足扛不住自重</span>
      <p>重力直接压弯髋膝关节，机身高度从 11.6 cm 跌至 3.2 cm，稳态角度误差达 5.65°。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/m1-pd-osc.jpg">
      <source src="../_static/media/m1-pd-osc.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">欠阻尼抖动 · Kp=8.50, Kd=0.000</span>
      <span class="orca-card-title">高刚度零阻尼引发高频震荡</span>
      <p>阶跃瞬间超调达 13.37°，力矩在 ±0.96 N·m 限幅间来回打满，把机身抖翻倒地。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/m1-pd-smooth.jpg">
      <source src="../_static/media/m1-pd-smooth.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">平稳跟踪 · Kp=2.40, Kd=0.090</span>
      <span class="orca-card-title">刚度与阻尼匹配、干脆稳定</span>
      <p>机身高度在 11.6 cm 与 9.9 cm 间平稳切换，全程最大倾角仅 4.8°，无超调抖振。</p>
    </div>
  </div>
</div>

下面这张图由 `01_pd_tuning.py --compare-all` 在 ORCA Lab 26.11.1 中实测采数绘制，自上而下同步展示了左膝角度跟踪、机身高度 $z$ 与左膝输出力矩 $\tau$：

<div class="orca-fig">
  <img src="../_static/media/l2-01-pd-curves.png" alt="MicroDuck 三组 PD 参数闭环阶跃跟踪、机身高度与输出力矩实测对比图">
</div>

| 预设组 | $K_p / K_d$ | 超调 | 稳态误差 | 最低高度 $z_{\min}$ | 物理现象归因 |
| --- | --- | --- | --- | --- | --- |
| **偏软塌坐**（`soft`） | `0.25 / 0.005` | — | `5.65°` | `3.21 cm` | 恢复力矩小于重力矩，未发指令前已下沉倾倒 |
| **欠阻尼抖动**（`oscillate`） | `8.50 / 0.000` | `+13.37°` | `1.12°` | `4.44 cm` | 50 Hz 零阶保持相位滞后叠加高增益，触发极限环振荡 |
| **平稳跟踪**（`smooth`） | `2.40 / 0.090` | `+2.40°` | `2.37°` | `9.86 cm` | 足够支撑重力，且 $K_d$ 及时吸收冲量，力矩单峰后迅速归稳 |

<div class="orca-note">
  <p>调参口诀：先调 \(K_p\) 让机器人在站姿下托住自重、响应够快，再逐步加大 \(K_d\) 把阶跃后的回弹压平。想在浏览器里零安装快速体验同类模型，也可以打开配套的 <a href="https://xbotics-embodied-ai-club.github.io/Xbotics-MiniDuck-Course/_static/web-sim/index.html">MiniDuck 网页仿真台</a> 实时观察动作与传感器波形。</p>
</div>

## 4. 键盘触发 14 关节动作编排与三鸭编队人浪舞

直接把目标角度从站立跳变到动作姿态，瞬时误差会打满力矩上限。[`level-02/scripts/02_keyboard_pose.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/02_keyboard_pose.py) 在模式切换时加入一阶低通平滑（$q_{\text{smooth}} \leftarrow 0.85\,q_{\text{smooth}} + 0.15\,q_{\text{raw}}$），并且**自动识别场景里是单只还是三只 MicroDuck**——按数字键 `1–5` 与 `R` 即可触发动作，全程避开 ORCA Lab 的 `鼠标右键 + W/A/S/D` 视角漫游：

| 按键 | 动作模式 | 涉及关节与动作效果 |
| --- | --- | --- |
| `1` | 标准站立 | 14 关节回归 `DEFAULT_POSE`，机身高度 $11.6\ \mathrm{cm}$，最大倾角 $1.9^\circ$ |
| `2` | 点头打招呼 | `neck_pitch`、`head_pitch`、`head_yaw` 与 `head_roll` 协同摆动环顾 |
| `3` | 原地节律深蹲 | 双腿按平衡雅可比同步屈伸，配合髋横滚律动，高度 $10.0$–$11.6\ \mathrm{cm}$ |
| `4` | 礼貌鞠躬致谢 | 双腿平衡屈膝稳住质心，颈头柔和前倾点头致意 |
| `5` | 编队人浪舞 | 在 `microduck-arena.json` 中三只鸭子按 $0.32\ \mathrm{s}$ 相位差依次接力深蹲、抬头与歪头 |
| `R` / `Esc` | 复位 / 退出 | 清空速度回归标准站姿，或安全断开脚本连接 |

在 ORCA Lab 打开 `microduck-flat.json` 或 `microduck-arena.json` 并手动启动仿真后运行：

```bash
# 键盘实时交互（单击 ORCA Lab 视口后按 1 / 2 / 3 / 4 / 5 / R）
uv run python level-02/scripts/02_keyboard_pose.py

# 自动连续演示整套动作（三鸭场景自动演示「人浪舞 → 点头 → 鞠躬」）
uv run python level-02/scripts/02_keyboard_pose.py --demo-seconds 8.0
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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/m1-op-keyboard-pose.jpg">
        <source src="../_static/media/m1-op-keyboard-pose.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>终端启动脚本</button>
      <button type="button" class="orca-step-btn" data-t="3.8"><span>2</span>按 2 点头环顾</button>
      <button type="button" class="orca-step-btn" data-t="7.5"><span>3</span>按 3 节律深蹲</button>
      <button type="button" class="orca-step-btn" data-t="11.5"><span>4</span>按 R 一键复位</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜运行 <code>02_keyboard_pose.py</code></div>
        <img src="../_static/media/steps/m1-pose-1.jpg" alt="运行 02_keyboard_pose.py 并连接 MicroDuck 场景">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜单击视口按 <code>2</code> 触发点头环顾</div>
        <img src="../_static/media/steps/m1-pose-2.jpg" alt="按 2 键触发 MicroDuck 平稳点头与左右环顾">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜按 <code>3</code> 触发原地节律平衡深蹲</div>
        <img src="../_static/media/steps/m1-pose-3.jpg" alt="按 3 键触发 MicroDuck 原地节律平衡深蹲">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜按 <code>R</code> 瞬时复位回标准站立</div>
        <img src="../_static/media/steps/m1-pose-4.jpg" alt="按 R 键瞬时复位 MicroDuck 至标准站姿">
      </div>
    </div>
  </div>
</div>

## 5. 本课小练与下一课预告

- **力矩限幅实验**：在 `01_pd_tuning.py` 中尝试 `--kp 1.2 --kd 0.04 --tau-limit 0.45`，观察降低舵机最大出力对下蹲起立速度的影响。
- **自定义编队节奏**：修改 `02_keyboard_pose.py` 中 `wave` 模式的相位差（默认 `0.32 s`）与深蹲频率，在三鸭场景中编出一段不倒的接力律动。
- **下一课**：机器人能按脚本站稳和编队舞动后，[中级 02：感知世界——组合地形搭建与多传感器接入](02-terrain-sensors.md) 会给它建起带起终点门架的斜坡、凸丘与蓝冰赛道，并同时接通头载第一视角相机、IMU 与双足底接触力波形。
