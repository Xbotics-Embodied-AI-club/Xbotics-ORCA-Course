# 入门 01：物理仿真基础操作

本课面向物理仿真入门学员，具备基础电脑操作即可起步，预计学时约 60 分钟（不含软件安装与第 4 节作品）。全程在 **ORCA Lab** 界面中完成，不需要写代码：你会搭出一条滚球撞骨牌赛道，再用三组对照实验看清碰撞体、重量与摩擦怎样改变仿真结果。

## 1. 课程概览

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l1_domino_turn.jpg">
    <source src="../_static/media/turn.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>在 ORCA Lab 中搭出 12 块直排骨牌赛道，会运行、复位与保存</li>
      <li>说得清步长、碰撞体、重量与摩擦 4 项物理参数各起什么作用</li>
      <li>本课作品：16 块骨牌转弯赛道、低摩擦对照场景与录屏（<a href="#submit-l1-01">提交清单</a>）</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>电脑配置符合 <a href="../setup.html">环境安装</a> 的硬件分档，无需机器人与编程经验</li>
      <li>已按环境安装完成账号注册、资产订阅、<code>uv sync</code>、首次启动与资产同步</li>
      <li>已有仿真操作经验可直接进入 <a href="02-script-control.html">入门 02</a></li>
    </ul>
  </div>
</div>

机器人抓杯子、迈步落脚，底层成败都取决于刚体接触：撞击能量够不够、碰撞开关开没开、底部会不会打滑。本课用一条经典的滚球撞骨牌赛道，带你上手 ORCA Lab 的三项核心界面功能——**云端资产库**、**场景布局编辑**与**属性栏物理参数调节**（关于物理仿真在机器人研发中的作用及 ORCA Lab 多物理场能力，见 {ref}`首页：认识 ORCA Lab <about-orcalab>`）。

:::{admonition} 首次体验建议
:class: hint

如果刚装好软件、想先花 10 分钟快速体验成品场景，可先完成 [10 分钟 Quick Start](../quickstart.md)，再回到本课从零搭建并系统理解背后的物理规则。
:::

## 2. 技术与产品能力

无论是双足行走、双臂抓放还是滚球撞骨牌，底层都由同样几项物理规则决定：物理步长、外观网格与碰撞体、质量与摩擦。下面先讲清这四项机制，第 3 节再用骨牌赛道逐项验证。

### 2.1 仿真器怎样让物体「动起来」

物理仿真器把连续的时间切成很短的小段，每一小段叫一个**物理步长** $\Delta t$，逐段计算物体的运动。ORCA Lab 默认取 $\Delta t = 0.001\ \mathrm{s}$（每秒计算 1000 步），每算完 20 步在屏幕上刷新 1 帧画面：

<div class="orca-frames">
  <figure class="orca-frame">
    <img src="../_static/media/step-0.jpg" alt="第 0 步：小球在坡顶松手">
    <span>\(k = 0\)（松手）</span>
  </figure>
  <figure class="orca-frame">
    <img src="../_static/media/step-500.jpg" alt="第 500 步：0.5 秒小球滚到坡中">
    <span>\(k = 500\)（\(0.5\ \mathrm{s}\)）</span>
  </figure>
  <figure class="orca-frame">
    <img src="../_static/media/step-1000.jpg" alt="第 1000 步：1.0 秒小球接近坡底">
    <span>\(k = 1000\)（\(1.0\ \mathrm{s}\)）</span>
  </figure>
  <figure class="orca-frame">
    <img src="../_static/media/step-1300.jpg" alt="第 1300 步：1.3 秒撞上首块骨牌">
    <span>\(k = 1300\)（撞击）</span>
  </figure>
</div>

小球从坡顶滚下到推倒全部 12 块骨牌，用时 $2.6\ \mathrm{s}$，对应后台连续计算的 **2600 步**。每一步都按固定的四个环节算出物体的新位置：

<div class="orca-flow">
  <div class="orca-flow-step"><strong>① 看谁碰到了谁</strong>检查哪些物体表面接触</div>
  <div class="orca-flow-step"><strong>② 算清接触力</strong>算出支撑、碰撞与摩擦力</div>
  <div class="orca-flow-step"><strong>③ 算出新速度</strong>按受力更新物体速度 \(v\)</div>
  <div class="orca-flow-step"><strong>④ 挪到新位置</strong>向前推进一小步 \(\Delta t\)</div>
</div>

位置更新用的就是「路程 = 速度 × 时间」：

$$
x_{k+1} = x_k + v_{k+1}\,\Delta t
$$

例如小球此刻速度 $v = 1.0\ \mathrm{m/s}$、步长 $\Delta t = 0.001\ \mathrm{s}$，这一步就向前移动 $1.0 \times 0.001 = 0.001\ \mathrm{m}$（1 毫米），连续计算几千步就得到流畅的滚动。

### 2.2 外观网格与物理碰撞体

仿真器给每个物体配了两层相互独立的形状：

- **外观网格（Visual Mesh）**：决定物体在屏幕上的样子，不参与受力计算。
- **物理碰撞体（Collider）**：决定物体会不会挡住别的物体，接触力都在这一层上计算。

<div class="orca-fig">
  <svg viewBox="0 0 920 278" role="img" aria-label="外观网格、物理碰撞体与关闭碰撞穿模对比示意图">
    <rect x="0" y="0" width="920" height="278" rx="12" fill="#ffffff"/>
    <defs>
      <radialGradient id="ballGrad1" cx="38%" cy="32%" r="65%">
        <stop offset="0%" stop-color="#99f6e4"/>
        <stop offset="55%" stop-color="#38bdf8"/>
        <stop offset="100%" stop-color="#1d4ed8"/>
      </radialGradient>
    </defs>
    <rect x="10" y="12" width="284" height="254" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="152" y="40" text-anchor="middle" font-size="15" font-weight="700" fill="#204f85">① 外观网格（Visual Mesh）</text>
    <circle cx="152" cy="128" r="48" fill="url(#ballGrad1)" stroke="#1e40af" stroke-width="1.5"/>
    <ellipse cx="152" cy="128" rx="48" ry="16" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="1.2"/>
    <ellipse cx="152" cy="128" rx="18" ry="48" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="1.2"/>
    <text x="152" y="210" text-anchor="middle" font-size="13.5" font-weight="600" fill="#1e293b">决定颜色、材质与渲染形状</text>
    <text x="152" y="234" text-anchor="middle" font-size="13" fill="#526071">只管屏幕显示，不参与受力计算</text>
    <rect x="318" y="12" width="284" height="254" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="460" y="40" text-anchor="middle" font-size="15" font-weight="700" fill="#c2410c">② 物理碰撞体（Collider）</text>
    <polygon points="368,184 552,184 368,146" fill="#e2e8f0" stroke="#94a3b8" stroke-width="1.4"/>
    <circle cx="462" cy="118" r="46" fill="rgba(234,88,12,0.10)" stroke="#ea580c" stroke-width="2.4" stroke-dasharray="7 5"/>
    <circle cx="452" cy="163" r="5" fill="#ea580c"/>
    <line x1="452" y1="163" x2="466" y2="110" stroke="#ea580c" stroke-width="2.2"/>
    <polygon points="461,114 468,103 471,117" fill="#ea580c"/>
    <text x="514" y="122" font-size="14" font-weight="700" fill="#ea580c">支撑力 <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">N</tspan></text>
    <text x="460" y="210" text-anchor="middle" font-size="13.5" font-weight="600" fill="#1e293b">决定是否阻挡与接触受力</text>
    <text x="460" y="234" text-anchor="middle" font-size="13" fill="#526071">碰撞开关：contype 与 conaffinity</text>
    <rect x="626" y="12" width="284" height="254" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="768" y="40" text-anchor="middle" font-size="15" font-weight="700" fill="#204f85">③ 开启 vs 关闭碰撞体</text>
    <polygon points="650,136 786,136 650,104" fill="#dbeafe" stroke="#204f85" stroke-width="1.4"/>
    <circle cx="714" cy="95" r="22" fill="url(#ballGrad1)"/>
    <circle cx="714" cy="95" r="24" fill="none" stroke="#0f9d58" stroke-width="2" stroke-dasharray="5 4"/>
    <text x="796" y="92" font-size="13" font-weight="700" fill="#0f9d58">两项均为 1</text>
    <text x="796" y="114" font-size="13" fill="#334155">沿坡正常滚动</text>
    <line x1="646" y1="154" x2="890" y2="154" stroke="#dce4ef" stroke-width="1.2" stroke-dasharray="4 4"/>
    <polygon points="650,228 786,228 650,196" fill="#dbeafe" stroke="#204f85" stroke-width="1.4"/>
    <circle cx="714" cy="214" r="22" fill="url(#ballGrad1)" opacity="0.82"/>
    <line x1="714" y1="178" x2="714" y2="246" stroke="#ea580c" stroke-width="2" stroke-dasharray="4 3"/>
    <polygon points="709,241 714,252 719,241" fill="#ea580c"/>
    <text x="796" y="200" font-size="13" font-weight="700" fill="#c2410c">两项均为 0</text>
    <text x="796" y="222" font-size="13" fill="#334155">坡面仍可见，</text>
    <text x="796" y="242" font-size="13" fill="#334155">小球穿坡下落</text>
  </svg>
</div>

两个物体看上去已经碰到却互相穿过，通常是其中一个缺少碰撞体，或者碰撞开关被关闭。在 ORCA Lab 里，碰撞开关由碰撞体属性中的 `contype` 与 `conaffinity` 两项组成，默认都是 `1`；把一个物体的两项都改为 `0`，它就不再与任何物体碰撞。第 3.5 节用斜坡来观察这个效果。

### 2.3 骨牌连锁倒下的三个条件

本课的骨牌高 $H = 0.36\ \mathrm{m}$、厚 $t = 0.06\ \mathrm{m}$，相邻中心距 $d = 0.2\ \mathrm{m}$。要让一整排依次倒下，需要同时满足三个条件。

**条件一：间距小于骨牌高度，才能碰到后一块**

<div class="orca-split-geom">
  <svg viewBox="0 0 560 404" role="img" aria-label="骨牌倾倒几何条件：中心距 d 等于 0.2 m、净间隙 0.14 m、撞击高度 0.33 m">
    <!-- Ground (scale: 625 px/m, H = 225 px, t = 37.5 px, d_center = 125 px, gap = 87.5 px) -->
    <line x1="40" y1="320" x2="520" y2="320" stroke="#204f85" stroke-width="2.5"/>
    <!-- Centerlines for center-to-center d = 0.2 m -->
    <line x1="168.75" y1="76" x2="168.75" y2="360" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="4 4"/>
    <line x1="293.75" y1="76" x2="293.75" y2="360" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="4 4"/>
    <!-- Domino 1 upright (dashed): x = 150..187.5, y = 95..320 -->
    <rect x="150" y="95" width="37.5" height="225" fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="6 5" rx="3"/>
    <!-- Domino 2 upright: x = 275..312.5, y = 95..320 -->
    <rect x="275" y="95" width="37.5" height="225" fill="#eff6ff" stroke="#204f85" stroke-width="2.5" rx="3"/>
    <!-- Swing arc of top-right corner from (187.5, 95) to (275, 112.7), r = 225 -->
    <path d="M 187.5 95 A 225 225 0 0 1 275 112.7" fill="none" stroke="#64748b" stroke-width="2" stroke-dasharray="6 5"/>
    <!-- Domino 1 tilted by 22.885 deg around pivot (187.5, 320) -->
    <polygon points="187.5,320 275,112.7 240.45,98.12 152.95,305.42" fill="#eff6ff" stroke="#204f85" stroke-width="2.5"/>
    <!-- Contact point at (275, 112.7) -> height 0.332 m -->
    <circle cx="275" cy="112.7" r="7.5" fill="#ea580c" stroke="#ffffff" stroke-width="2.5"/>
    <!-- Height H dimension -->
    <line x1="124" y1="95" x2="124" y2="320" stroke="#526071" stroke-width="1.5"/>
    <line x1="115" y1="95" x2="133" y2="95" stroke="#526071" stroke-width="1.5"/>
    <line x1="115" y1="320" x2="133" y2="320" stroke="#526071" stroke-width="1.5"/>
    <text x="108" y="213" text-anchor="end" font-size="18" fill="#1e293b"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">H</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.36 m</tspan></text>
    <!-- Clear gap 0.14 m dimension above -->
    <line x1="187.5" y1="62" x2="275" y2="62" stroke="#526071" stroke-width="1.4"/>
    <line x1="187.5" y1="54" x2="187.5" y2="70" stroke="#526071" stroke-width="1.4"/>
    <line x1="275" y1="54" x2="275" y2="70" stroke="#526071" stroke-width="1.4"/>
    <text x="231" y="46" text-anchor="middle" font-size="15.5" fill="#526071">净间隙 <tspan font-family="Times New Roman, STIXGeneral, serif" font-size="16.5">0.14 m</tspan></text>
    <!-- Center-to-center d = 0.2 m dimension below -->
    <line x1="168.75" y1="354" x2="293.75" y2="354" stroke="#204f85" stroke-width="1.6"/>
    <line x1="168.75" y1="345" x2="168.75" y2="363" stroke="#204f85" stroke-width="1.6"/>
    <line x1="293.75" y1="345" x2="293.75" y2="363" stroke="#204f85" stroke-width="1.6"/>
    <text x="231" y="384" text-anchor="middle" font-size="18" fill="#1e293b">中心距 <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">d</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.2 m</tspan></text>
    <!-- Impact height 0.33 m dimension -->
    <line x1="344" y1="112.7" x2="344" y2="320" stroke="#ea580c" stroke-width="1.6"/>
    <line x1="335" y1="112.7" x2="353" y2="112.7" stroke="#ea580c" stroke-width="1.6"/>
    <line x1="335" y1="320" x2="353" y2="320" stroke="#ea580c" stroke-width="1.6"/>
    <text x="364" y="222" text-anchor="start" font-size="16.5" font-weight="600" fill="#ea580c">撞击高 <tspan font-family="Times New Roman, STIXGeneral, serif" font-weight="400" font-size="18">0.33 m</tspan></text>
  </svg>
  <div>
    <p>前一块骨牌向前倾倒时，顶端会划出一段半径等于自身高度 \(H = 0.36\ \mathrm{m}\) 的圆弧。两块距离必须小于身高（\(d &lt; H\)），前一块才够得着下一块。</p>
    <p>中心距取 \(d = 0.2\ \mathrm{m}\)、骨牌厚 \(t = 0.06\ \mathrm{m}\) 时，相邻净间隙为 \(0.14\ \mathrm{m}\)，刚好撞在下一块约 \(0.33\ \mathrm{m}\) 高的上部，撞击点高于骨牌重心，推倒更省力。</p>
  </div>
</div>

**条件二：撞击能量足够抬高骨牌的重心**

骨牌翻倒之前，重心要先升到支撑边的正上方，升高的距离为：

$$
\begin{aligned}
\Delta h &= \frac{1}{2}\left(\sqrt{H^2 + t^2} - H\right) \\
&= \frac{1}{2}\left(\sqrt{0.36^2 + 0.06^2} - 0.36\right) \\
&\approx 0.0025\ \mathrm{m}
\end{aligned}
$$

把骨牌密度调到 `5000` 后，每块重 $6.48\ \mathrm{kg}$，推倒它至少需要：

$$
\begin{aligned}
E_{\min} &= m g\,\Delta h \\
&\approx 6.48 \times 9.8 \times 0.0025 \approx 0.16\ \mathrm{J}
\end{aligned}
$$

小球从 $0.28\ \mathrm{m}$ 高处滚下，能带来的能量由它的重量决定：

| 小球重量 | 滚到坡底的能量 | 结果 |
| --- | --- | --- |
| $1.41\ \mathrm{kg}$（默认） | $3.9\ \mathrm{J} > 0.16\ \mathrm{J}$ | 推倒全部骨牌 |
| $0.028\ \mathrm{kg}$（`density` 改为 `2`） | $0.077\ \mathrm{J} < 0.16\ \mathrm{J}$ | 撞上后弹回 |

**条件三：底部摩擦足够大，骨牌翻倒而不滑走**

<div class="orca-split-geom">
  <svg viewBox="0 0 560 350" role="img" aria-label="骨牌底部静摩擦与倾倒力矩受力分析示意图">
    <rect x="0" y="0" width="560" height="350" rx="10" fill="#ffffff"/>
    <line x1="36" y1="286" x2="524" y2="286" stroke="#204f85" stroke-width="2.5"/>
    <rect x="206" y="66" width="56" height="220" rx="3" fill="#eff6ff" stroke="#204f85" stroke-width="2.5"/>
    <circle cx="234" cy="176" r="4.5" fill="#204f85"/>
    <line x1="234" y1="176" x2="234" y2="246" stroke="#204f85" stroke-width="2.2"/>
    <polygon points="229,240 234,252 239,240" fill="#204f85"/>
    <text x="234" y="272" text-anchor="middle" font-family="Times New Roman, STIXGeneral, serif" font-style="italic" font-size="17" font-weight="700" fill="#204f85">mg</text>
    <line x1="114" y1="194" x2="196" y2="194" stroke="#ea580c" stroke-width="2.8"/>
    <polygon points="192,188 205,194 192,200" fill="#ea580c"/>
    <text x="150" y="182" text-anchor="middle" font-family="Times New Roman, STIXGeneral, serif" font-style="italic" font-size="19" font-weight="700" fill="#ea580c">F</text>
    <line x1="88" y1="194" x2="88" y2="286" stroke="#526071" stroke-width="1.5"/>
    <line x1="80" y1="194" x2="96" y2="194" stroke="#526071" stroke-width="1.5"/>
    <line x1="80" y1="286" x2="96" y2="286" stroke="#526071" stroke-width="1.5"/>
    <text x="72" y="245" text-anchor="end" font-size="15.5" fill="#1e293b"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">h</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.15 m</tspan></text>
    <line x1="206" y1="312" x2="262" y2="312" stroke="#526071" stroke-width="1.5"/>
    <line x1="206" y1="304" x2="206" y2="320" stroke="#526071" stroke-width="1.5"/>
    <line x1="262" y1="304" x2="262" y2="320" stroke="#526071" stroke-width="1.5"/>
    <text x="234" y="338" text-anchor="middle" font-size="16" fill="#1e293b"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">t</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.06 m</tspan></text>
    <line x1="226" y1="286" x2="148" y2="286" stroke="#0f9d58" stroke-width="3"/>
    <polygon points="154,280 140,286 154,292" fill="#0f9d58"/>
    <text x="150" y="274" text-anchor="middle" font-size="15.5" font-weight="600" fill="#0f9d58"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">f</tspan> ≤ <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">μmg</tspan></text>
    <circle cx="262" cy="286" r="6" fill="#ea580c" stroke="#ffffff" stroke-width="2"/>
    <text x="275" y="308" font-size="14" font-weight="700" fill="#ea580c">支点 <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">O</tspan></text>
    <path d="M 278 96 A 190 190 0 0 1 324 128" fill="none" stroke="#ea580c" stroke-width="2.2" stroke-dasharray="5 4"/>
    <polygon points="319,131 330,134 326,122" fill="#ea580c"/>
    <rect x="348" y="88" width="184" height="72" rx="8" fill="#ecfdf5" stroke="#0f9d58" stroke-width="1.5"/>
    <text x="364" y="114" font-size="14" font-weight="700" fill="#065f46">μ &gt; 0.2（抓地）</text>
    <text x="364" y="140" font-size="13" fill="#334155">底部稳住，绕 O 翻倒</text>
    <rect x="348" y="178" width="184" height="72" rx="8" fill="#fff7ed" stroke="#ea580c" stroke-width="1.5"/>
    <text x="364" y="204" font-size="14" font-weight="700" fill="#c2410c">μ &lt; 0.2（打滑）</text>
    <text x="364" y="230" font-size="13" fill="#334155">底部先滑，整排漂移</text>
  </svg>
  <div>
    <p>推力 \(F\) 作用在高 \(h = 0.15\ \mathrm{m}\) 处。骨牌绕底角支点 \(O\) 翻倒需要力矩满足 \(F h &gt; m g\,t/2\)，底部不打滑需要静摩擦满足 \(F &lt; \mu m g\)，两式合并得到临界摩擦系数：</p>
    <p style="text-align:center; margin: 0.7rem 0;">\(\displaystyle \mu &gt; \frac{t}{2h} = \frac{0.06}{2 \times 0.15} = 0.2\)</p>
    <p>摩擦系数低于 \(0.2\) 时，地面抓不住骨牌底边，整排骨牌会先沿地面滑走而不再翻倒。</p>
  </div>
</div>

### 2.4 ORCA Lab 在本课提供的能力

| 能力 | 本课怎么用 | 作用 |
| --- | --- | --- |
| **物理参数直接编辑** | 在属性栏展开碰撞体，修改密度、碰撞开关与摩擦系数 | 每次只改一项，运行后直接看到它对结果的影响 |
| **场景保存与复现** | 场景配置保存为 `.json` 文件，停止仿真即回到初始状态 | 同一场景可以反复运行，也可以发给他人对照验证 |
| **云端 Sim-Ready 资产库** | 订阅并同步 39 个基础资产，拖入即带完整碰撞体与物理属性 | 无需手工补画碰撞体，直接搭建并参与物理计算 |

<div class="orca-doc-links">
  <span class="orca-doc-links-label">ORCA Lab 官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/操作指南/界面总览">界面总览</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/场景与资产使用/拖入资产与修改布局">拖入资产与修改布局</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/操作指南/编辑器/递归显示与编辑">递归显示与编辑</a>
</div>

## 3. 动手实践

操作顺序：确认资产已同步 → 摆放坡道、小球与首块骨牌 → 载入 12 块完整赛道并运行 → 逐项修改物理参数，完成三组对照实验。

### 3.1 认识界面，确认资产已同步

打开 ORCA Lab 26.11.1，界面按操作环节分为三组：顶部负责工程管理与仿真启停，中左侧用于查看和选中场景物体，底部与右侧用于取用资产和调节物理参数（下列序号对应图上标注）：

<div class="orca-fig">
  <img src="../_static/media/ui-zones.jpg" alt="ORCA Lab 26.11.1 界面区域分布：顶部菜单与运行控制、左侧大纲、中间三维视口、右侧属性栏与底部资产栏">
</div>

<div class="orca-spec-strip orca-ui-groups">
  <div class="orca-spec-item">
    <strong>顶部控制</strong>
    <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">1</span><div><strong>菜单栏</strong>：打开保存布局、查看账号、同步资产</div></div>
    <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">6</span><div><strong>运行 / 停止</strong>：启动仿真与一键回到初始位置</div></div>
  </div>
  <div class="orca-spec-item">
    <strong>场景与视口</strong>
    <div class="orca-legend-item"><span class="orca-badge">2</span><div><strong>大纲</strong>：按层级查看并选中场景里的每个物体</div></div>
    <div class="orca-legend-item"><span class="orca-badge">3</span><div><strong>三维视口</strong>：摆放物体、旋转缩放观察仿真画面</div></div>
  </div>
  <div class="orca-spec-item">
    <strong>资产与属性</strong>
    <div class="orca-legend-item"><span class="orca-badge">5</span><div><strong>资产栏</strong>：搜索拖入三维物体、点「打开资产库」</div></div>
    <div class="orca-legend-item"><span class="orca-badge">4</span><div><strong>属性栏</strong>：修改位置、大小、重量与摩擦等参数</div></div>
  </div>
</div>

视口里的镜头用鼠标右键控制：按住右键拖动可以转动视角，同时按 `W/A/S/D` 前后左右移动，按 `E/Q` 升高或降低镜头。找不到某个物体时，在大纲里点选它再按 `Z`，镜头就会对准它。

本课用到的斜坡、小球和骨牌都来自云端资产包「新手实例库配套资产」。在资产栏左侧点选这个分类，右上角显示 `39 / … 个资产`，说明 39 个资产已经同步，可以直接进入第 3.2 节。分类里没有它或数量不足时，先在网页上免费订阅，再同步到本地（约 737 MB，首次同步需几分钟）：

::::{tab-set}

:::{tab-item} ① 网页免费订阅资产包
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-subscribe.jpg">
        <source src="../_static/media/op-subscribe.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>打开资产库</button>
      <button type="button" class="orca-step-btn" data-t="3.0"><span>2</span>切资产包搜索</button>
      <button type="button" class="orca-step-btn" data-t="12.0"><span>3</span>打开卡片订阅</button>
      <button type="button" class="orca-step-btn" data-t="23.0"><span>4</span>弹窗确认订阅</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点底部绿色按钮「打开资产库」</span></div>
        <img src="../_static/media/steps/op-subscribe-1.jpg" alt="点击底部资产栏绿色按钮打开资产库" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">切「资产包」搜索「新手实例库」</span></div>
        <img src="../_static/media/steps/op-subscribe-2.jpg" alt="在资产库下拉框切到资产包并搜索新手实例库" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">查看 39 个资产并点「订阅资产包」</span></div>
        <img src="../_static/media/steps/op-subscribe-3.jpg" alt="打开新手实例库配套资产卡片并点击订阅资产包" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title">弹窗点蓝色「订阅」确认免费获取</span></div>
        <img src="../_static/media/steps/op-subscribe-4.jpg" alt="在确认弹窗点击蓝色订阅按钮完成免费订阅" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 同步 39 个资产到本地
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-sync.jpg">
        <source src="../_static/media/op-sync.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>切回 ORCA Lab</button>
      <button type="button" class="orca-step-btn" data-t="5.8"><span>2</span>资产 → 同步资产</button>
      <button type="button" class="orca-step-btn" data-t="13.8"><span>3</span>等待拉取资产包</button>
      <button type="button" class="orca-step-btn" data-t="33.0"><span>4</span>右下角提示完成</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">切回 ORCA Lab，点顶部「资产」</span></div>
        <img src="../_static/media/steps/op-sync-1.jpg" alt="切回 ORCA Lab 主界面点击顶部菜单资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">下拉菜单点「同步资产」</span></div>
        <img src="../_static/media/steps/op-sync-2.jpg" alt="在资产下拉菜单点击同步资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">等待拉取「新手实例库配套资产」</span></div>
        <img src="../_static/media/steps/op-sync-3.jpg" alt="同步窗口自动下载新手实例库配套资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title">底部加载新资产，右下角显示已完成</span></div>
        <img src="../_static/media/steps/op-sync-4.jpg" alt="资产栏加载完成且状态栏显示同步已完成" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

::::

### 3.2 摆放坡道、小球与首块骨牌

用资产包里的斜坡、小球和浅蓝色长方体，可以拼出下面这条滚球骨牌赛道：

<div class="orca-fig">
  <img src="../_static/media/scene.jpg" alt="小球、坡道与 12 块骨牌目标场景">
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>小球</strong>半径 \(r = 0.15\ \mathrm{m}\)<br>重 \(1.41\ \mathrm{kg}\)</div>
  <div class="orca-spec-item"><strong>坡道</strong>小球松手处坡面高 \(0.28\ \mathrm{m}\)<br>缩放 \(0.03\)</div>
  <div class="orca-spec-item"><strong>12 块骨牌</strong>高 \(H = 0.36\ \mathrm{m}\) · 厚 \(t = 0.06\ \mathrm{m}\)<br>间距 \(d = 0.2\ \mathrm{m}\)</div>
</div>

ORCA Lab 默认以米为长度单位，$x$ 轴沿赛道向前、$y$ 轴向左、$z$ 轴垂直向上（例如 $z = 0.43$ 表示物体中心离地面 $43\ \mathrm{cm}$）。从底部资产栏把物体依次拖入视口，在右侧 **属性 → 变换** 中填写下表的数值，括号里依次是 $x$、$y$、$z$ 三格，每格填完按 `Enter`：

| 物体 | 在资产栏搜索 | `uniformScale` | `Rotate` | `Translate` |
| --- | --- | --- | --- | --- |
| **坡道** | `terrain_slope_10`，显示名「平滑坡度障碍物」 | `0.03` | `(0, 0, 180)` | `(1.16, -0.9, 0)` |
| **小球** | `sphere`，选 `sphere_usda` | `1.0` | `(0, 0, 0)` | `(-1.35, 0, 0.43)` |
| **首块骨牌** | 「长方体」，选「浅蓝色长方体块」 | `0.3` | `(0, -90, 0)` | `(0.66, 0, 0.181)` |

坡道原始长度约 63 m，刚拖进来时视口里往往看不出它在哪里；在大纲中选中 `smooth_slope_obstacle_1`，把 `uniformScale` 改为 `0.03`，它就缩到赛道的尺寸。资产栏的缩略图有时是一块纯色，以名称为准。三个物体的分步操作如下：

::::{tab-set}

:::{tab-item} ① 放置坡道
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-slope.jpg">
        <source src="../_static/media/op-slope.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>搜索坡道资产</button>
      <button type="button" class="orca-step-btn" data-t="3.5"><span>2</span>拖入视口选中</button>
      <button type="button" class="orca-step-btn" data-t="11.9"><span>3</span>缩放改 0.03</button>
      <button type="button" class="orca-step-btn" data-t="15.4"><span>4</span>旋 180° 设位置</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">搜索 <code>terrain_slope_10</code> 找到坡道</span></div>
        <img src="../_static/media/steps/op-slope-1.jpg" alt="在资产栏搜索 terrain_slope_10，唯一结果是平滑坡度障碍物" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">拖入视口，在大纲中选中坡道</span></div>
        <img src="../_static/media/steps/op-slope-2.jpg" alt="将斜坡拖入视口并在左侧大纲选中 smooth_slope_obstacle_1" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">属性栏将 <code>uniformScale</code> 改为 <code>0.03</code></span></div>
        <img src="../_static/media/steps/op-slope-3.jpg" alt="在右侧属性栏将 uniformScale 改为 0.03" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title"><code>Rotate z = 180</code>，位置 <code>(1.16, -0.9, 0)</code></span></div>
        <img src="../_static/media/steps/op-slope-4.jpg" alt="在属性栏设置旋转角度与坐标位置完成斜坡摆放" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 放置小球
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-ball.jpg">
        <source src="../_static/media/op-ball.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>搜索 sphere</button>
      <button type="button" class="orca-step-btn" data-t="4.0"><span>2</span>拖入视口并选中</button>
      <button type="button" class="orca-step-btn" data-t="13.0"><span>3</span>设位置 (-1.35, 0, 0.43)</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-3 orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">搜索 <code>sphere</code> 找到小球</span></div>
        <img src="../_static/media/steps/op-ball-1.jpg" alt="底部资产栏搜索 sphere 并定位 sphere_usda" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">拖入坡顶并选中</span></div>
        <img src="../_static/media/steps/op-ball-2.jpg" alt="将小球拖到坡顶并在大纲选中 sphere_usda_1" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">位置设 <code>(-1.35, 0, 0.43)</code></span></div>
        <img src="../_static/media/steps/op-ball-3.jpg" alt="属性栏将 Translate 设为 (-1.35, 0, 0.43)" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ③ 竖起首块骨牌
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-domino.jpg">
        <source src="../_static/media/op-domino.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>搜索「长方体」</button>
      <button type="button" class="orca-step-btn" data-t="10.5"><span>2</span>拖入视口选中</button>
      <button type="button" class="orca-step-btn" data-t="16.5"><span>3</span>缩放改 0.3</button>
      <button type="button" class="orca-step-btn" data-t="21.8"><span>4</span>旋 -90° 设位置</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">搜索「长方体」，找到浅蓝色块</span></div>
        <img src="../_static/media/steps/op-domino-1.jpg" alt="资产栏搜索长方体并定位浅蓝色长方体块" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">拖入视口放置并选中长方体块</span></div>
        <img src="../_static/media/steps/op-domino-2.jpg" alt="将浅蓝色长方体块拖入视口并选中" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">属性栏将 <code>uniformScale</code> 改为 <code>0.3</code></span></div>
        <img src="../_static/media/steps/op-domino-3.jpg" alt="属性栏将长方体块统一缩放改为 0.3" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title"><code>Rotate y = -90</code>，位置 <code>(0.66, 0, 0.181)</code></span></div>
        <img src="../_static/media/steps/op-domino-4.jpg" alt="绕 y 轴旋转 -90 度并填写位置，长方体块竖立成骨牌" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

::::

其余 11 块骨牌沿 $x$ 轴每隔 $0.2\ \mathrm{m}$ 摆一块，填写方法与首块相同。下一节直接载入课程仓库里已经排好 12 块骨牌的赛道，继续做物理对照实验。

### 3.3 载入 12 块完整布局、运行与复位

场景配置文件在 ORCA Lab 菜单里叫「布局」，扩展名是 `.json`。点击 **文件 → 打开布局**，选择课程仓库里的 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)，载入排满 12 块骨牌的赛道。再点击运行，在弹窗中选择 **`Empty Loop Simulation`**，由 ORCA Lab 自己推进物理时钟；点击停止，全部物体回到初始位置：

::::{tab-set}

:::{tab-item} ① 载入 12 块布局文件
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-layout.jpg">
        <source src="../_static/media/op-layout.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>文件 → 打开布局</button>
      <button type="button" class="orca-step-btn" data-t="4.1"><span>2</span>选场景配置文件</button>
      <button type="button" class="orca-step-btn" data-t="9.6"><span>3</span>弹窗确认切换</button>
      <button type="button" class="orca-step-btn" data-t="13.4"><span>4</span>铺开 12 块赛道</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点顶部菜单「文件 → 打开布局」</span></div>
        <img src="../_static/media/steps/op-layout-1.jpg" alt="点击顶部菜单文件再选打开布局" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">选中 <code>domino-scene.json</code> 并打开</span></div>
        <img src="../_static/media/steps/op-layout-2.jpg" alt="在文件选择窗口中选中 level-01/layouts/domino-scene.json 并打开" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">弹窗点「放弃修改」确认切换</span></div>
        <img src="../_static/media/steps/op-layout-3.jpg" alt="在未保存修改确认弹窗点击放弃修改" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title">大纲与视口铺开 12 块完整赛道</span></div>
        <img src="../_static/media/steps/op-layout-4.jpg" alt="大纲与视口完整显示 12 块骨牌赛道" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 运行仿真与停止复位
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-run.jpg">
        <source src="../_static/media/op-run.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>点绿色运行按钮</button>
      <button type="button" class="orca-step-btn" data-t="3.6"><span>2</span>选 Empty Loop</button>
      <button type="button" class="orca-step-btn" data-t="12.8"><span>3</span>观察 12 块全倒</button>
      <button type="button" class="orca-step-btn" data-t="22.0"><span>4</span>点停止无损复位</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点右上角绿色「运行」按钮</span></div>
        <img src="../_static/media/steps/op-run-1.jpg" alt="点击右上角绿色运行按钮" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">选 <code>Empty Loop Simulation</code> 并启动</span></div>
        <img src="../_static/media/steps/op-run-2.jpg" alt="在弹窗中选中 Empty Loop Simulation 并点击启动" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">观察小球沿坡滚下推倒 12 块骨牌</span></div>
        <img src="../_static/media/steps/op-run-3.jpg" alt="仿真运行后小球沿坡滚落并依次推倒 12 块骨牌" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title">点右上角「停止」，赛道无损复位</span></div>
        <img src="../_static/media/steps/op-run-4.jpg" alt="点击右上角停止按钮，骨牌与小球回到初始位置" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

::::

要保留自己的修改，先停止仿真，再点击 **文件 → 另存为**。另存为窗口默认填着当前文件的名字，保存前把位置换到 [环境安装](../setup.md) 时新建的 `my-works/` 文件夹，并改成自己的文件名，例如 `my-works/my-domino.json`；课程自带的场景文件保持原样，后面几节还会反复用到。

### 3.4 认识属性栏中的物理参数

选中物体后，属性栏默认只显示位置和大小。点击工具栏最右侧两张重叠方块的图标 **递归显示**，再展开属性栏底部的 **碰撞体**，就能找到本课要修改的三组物理参数：

- **`density`（密度）**：密度乘以碰撞体体积就是质量，例如小球默认 `density = 100`，对应 $1.41\ \mathrm{kg}$。`mass` 一栏显示的 `1.000` 只在勾选 `fixedMass` 后才生效。
- **`contype` 与 `conaffinity`（碰撞开关）**：两项默认都是 `1`，都改为 `0` 后物体不再参与碰撞。
- **`Friction x`（摩擦系数）**：骨牌默认为 `0.5`。

下面两段演示指出这些参数在界面里的位置，第二段用的是第 3.7 节的 `domino-ice-scene.json`：

::::{tab-set}

:::{tab-item} ① 找到密度与碰撞开关
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-density.jpg">
        <source src="../_static/media/op-density.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>选中目标小球</button>
      <button type="button" class="orca-step-btn" data-t="4.2"><span>2</span>点「递归显示」</button>
      <button type="button" class="orca-step-btn" data-t="7.2"><span>3</span>底部开碰撞体</button>
      <button type="button" class="orca-step-btn" data-t="12.5"><span>4</span>修改 density</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点工具栏「递归显示」，展开「碰撞体」</span></div>
        <img src="../_static/media/props-step1.png" alt="点击顶部工具栏递归显示并展开底部碰撞体" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">找到密度、碰撞开关与摩擦系数三组参数</span></div>
        <img src="../_static/media/props-step2.png" alt="碰撞体中依次标出 density、conaffinity 与 contype、Friction x" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 找到摩擦系数
<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-friction.jpg">
        <source src="../_static/media/op-friction.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>选中铺设的地板</button>
      <button type="button" class="orca-step-btn" data-t="2.2"><span>2</span>展开碰撞体找 Friction</button>
      <button type="button" class="orca-step-btn" data-t="9.0"><span>3</span>Friction x 改为 0.05</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-3 orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">选中场景里的蓝色地板</span></div>
        <img src="../_static/media/steps/op-friction-1.jpg" alt="在视口中选中蓝色地板物体" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">属性栏点开「碰撞体」</span></div>
        <img src="../_static/media/steps/op-friction-2.jpg" alt="在属性栏展开地板底部的碰撞体" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title"><code>Friction x</code> 改为 <code>0.05</code></span></div>
        <img src="../_static/media/steps/op-friction-3.jpg" alt="将碰撞体下的 Friction x 修改为 0.05" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

::::

### 3.5 对照实验一：关闭碰撞体

回到 `domino-scene.json`，确认仿真已经停止。选中斜坡 `slope`，把碰撞体中的 `contype` 和 `conaffinity` 都改为 `0`，再点击运行。坡面仍然显示在画面里，小球却直接穿过它落到地面，只从坡面上露出球顶：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">开启碰撞（默认）｜沿坡滚落推倒骨牌</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/opening-poster.jpg">
      <source src="../_static/media/opening.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">斜坡两项改为 <code>0</code>｜小球穿坡落地</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/no-collision-poster.jpg">
      <source src="../_static/media/no-collision.mp4" type="video/mp4">
    </video>
  </div>
</div>

判断两个物体会不会碰撞时，仿真器拿一方的 `contype` 与另一方的 `conaffinity` 配对，两种配对里只要有一种两边都是 `1`，就按接触处理。只把斜坡的其中一项改为 `0`，另一种配对仍然成立，碰撞就还在，所以两项要一起改。观察完成后停止仿真，把两项都改回 `1`，或者重新打开 `domino-scene.json`，再做下一组实验。

### 3.6 对照实验二：改变小球重量

在 `domino-scene.json` 中按顺序修改两个物体，每次修改前先停止仿真：

1. 选中第一块骨牌 `domino_01`，把 `density` 由 `50` 改为 `5000`，它变成 $6.48\ \mathrm{kg}$ 的重骨牌；保持小球不变，运行一次。
2. 选中小球 `ball`，把 `density` 由 `100` 改为 `2`，重量从 $1.41\ \mathrm{kg}$ 降到 $0.028\ \mathrm{kg}$，再运行一次。

两次结果与第 2.3 节算出的能量条件一致：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">\(1.41\ \mathrm{kg}\) 默认球（\(3.9\ \mathrm{J} > 0.16\ \mathrm{J}\)）｜推倒全部骨牌</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/mass-heavy-ball-poster.jpg">
      <source src="../_static/media/mass-heavy-ball.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">\(0.028\ \mathrm{kg}\) 轻球（\(0.077\ \mathrm{J} &lt; 0.16\ \mathrm{J}\)）｜撞上弹回</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/mass-light-ball-poster.jpg">
      <source src="../_static/media/mass-light-ball.mp4" type="video/mp4">
    </video>
  </div>
</div>

### 3.7 对照实验三：降低地面摩擦

两个物体接触时，仿真器默认取两者中较大的摩擦系数，因此要**同时把地板和骨牌的 `Friction x` 改为 `0.05`**。场景自带的棋盘格地面不在大纲里，不能修改摩擦，[`level-01/layouts/domino-ice-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-ice-scene.json) 因此在骨牌下面多铺了一块可以编辑的地板 `ice`：

1. 打开 `domino-ice-scene.json`，先用默认摩擦运行一次，骨牌依次翻倒，然后停止仿真。
2. 选中地板 `ice`，把 `Friction x` 改为 `0.05`；再从 `domino_01` 到 `domino_12` 逐块做同样的修改，连同地板一共改 13 处。
3. 按住右键加 `S` 把镜头拉远，直到能看到地板 `ice` 的右边缘，再另存为 `my-works/low-friction.json`。镜头位置会随场景一起保存，第 4 节整理作品时会用到这个文件。
4. 再运行一次。摩擦系数低于临界值 $0.2$，小球撞上后，整排骨牌站着向前滑动约 2 秒；最前面的骨牌滑出地板、踩到摩擦更大的棋盘格地面，才开始倒下：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">摩擦系数 \(\mu = 0.5\)（\(&gt; 0.2\)）｜底部抓地翻倒</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/fric-05-poster.jpg">
      <source src="../_static/media/fric-05.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">摩擦系数 \(\mu = 0.05\)（\(&lt; 0.2\)）｜整排打滑漂移</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/fric-005-poster.jpg">
      <source src="../_static/media/fric-005.mp4" type="video/mp4">
    </video>
  </div>
</div>

:::{admonition} 从骨牌摩擦到机器人域随机化
:class: tip

现实中的瓷砖、地毯和灰尘会让地面摩擦系数在 $0.3$ 到 $1.0$ 之间变化。中级和高级课训练机器人时，会在仿真里随机变换物体重量和地面摩擦（域随机化），让策略适应不同的地面条件。
:::

## 4. 实践挑战

第一档用来自查，逐项做到即可，不用交文件；第二档是本课作品，完成后按 {ref}`第 4.2 节的提交清单 <submit-l1-01>` 打包提交。

### 4.1 两档任务

<div class="orca-challenge-grid">
  <div class="orca-tier orca-tier-basic">
    <span class="orca-kicker">第一档 · 基础复现<span class="orca-status-tag">自查，不用提交</span></span>
    <h3>跑通直排赛道与三组对照</h3>
    <ul class="orca-checklist">
      <li>资产栏的「新手实例库配套资产」分类下有 39 个资产（3.1）</li>
      <li>按参数表摆好坡道、小球和首块骨牌（3.2）</li>
      <li>打开 <code>domino-scene.json</code> 并运行，12 块骨牌全部倒下（3.3）</li>
      <li>点击停止，小球与骨牌回到初始位置（3.3）</li>
      <li>斜坡的两项碰撞开关都改为 <code>0</code>，看到小球穿过坡面（3.5）</li>
      <li><code>domino_01</code> 密度改为 <code>5000</code>、小球密度改为 <code>2</code>，看到小球撞上后弹回（3.6）</li>
      <li>13 处 <code>Friction x</code> 都改为 <code>0.05</code>，看到整排骨牌站着向前滑动，另存为 <code>low-friction.json</code>（3.7）</li>
    </ul>
  </div>
  <div class="orca-tier orca-tier-adv">
    <span class="orca-kicker">第二档 · 独立实践<span class="orca-status-tag orca-status-tag-submit">本课作品，需要提交</span></span>
    <h3>16 块骨牌 90° 转弯，一次全倒</h3>
    <p>把直排赛道改成「直排 5 块 + 圆弧段 6 块 + 直排 5 块」，完成效果就是本课开头的演示。圆弧半径 \(R = 0.8\ \mathrm{m}\)，圆弧段每块比前一块多转 \(15^\circ\)，相邻中心距是 \(2R\sin 7.5^\circ \approx 0.209\ \mathrm{m}\)，小于骨牌高度 \(0.36\ \mathrm{m}\)，前一块倒下时够得着后一块。</p>
    <ol>
      <li><strong>建文件夹</strong>：在 <code>my-works/</code> 下新建 <code>L1-01-turn-track-昵称</code>，里面再建一个 <code>layouts</code> 文件夹。</li>
      <li><strong>另存场景</strong>：打开 <code>level-01/layouts/domino-scene.json</code>，另存为作品文件夹里的 <code>layouts/turn-track.json</code>。</li>
      <li><strong>改 7 块</strong>：<code>domino_01</code>–<code>domino_05</code> 保持不动，<code>domino_06</code>–<code>domino_12</code> 按下面的坐标表修改。</li>
      <li><strong>补 4 块</strong>：选中 <code>domino_12</code>，按 4 次 <code>Ctrl+D</code> 复制出 <code>domino_13</code>–<code>domino_16</code>，同样按坐标表逐块填写。</li>
      <li><strong>保存并运行</strong>：按 <code>Ctrl+S</code> 保存，用 <code>Empty Loop Simulation</code> 运行，16 块骨牌一次全部倒下。</li>
      <li><strong>放入对照场景</strong>：把第 3.7 节保存的 <code>my-works/low-friction.json</code> 复制到作品文件夹的 <code>layouts</code> 里。</li>
    </ol>
  </div>
</div>

第 6–16 块骨牌的坐标如下，每块的 `Translate z` 都填 `0.181`，`uniformScale` 都填 `0.3`。用 `Ctrl+D` 复制出的 4 块会落在原块旁边，`uniformScale` 和 `Rotate` 恢复成 `1` 和 `0`，这两项也要重新填写。

<div class="orca-compact">

| 骨牌 | Translate x | Translate y | Rotate <span class="orca-nowrap">(x, y, z)</span> |
| --- | --- | --- | --- |
| `domino_06` | `1.666` | `0.035` | `(90, -75, 90)` |
| `domino_07` | `1.856` | `0.122` | `(90, -60, 90)` |
| `domino_08` | `2.017` | `0.256` | `(90, -45, 90)` |
| `domino_09` | `2.138` | `0.426` | `(90, -30, 90)` |
| `domino_10` | `2.211` | `0.622` | `(90, -15, 90)` |
| `domino_11` | `2.230` | `0.830` | `(90, 0, 90)` |
| `domino_12` | `2.230` | `1.030` | `(90, 0, 90)` |
| `domino_13` | `2.230` | `1.230` | `(90, 0, 90)` |
| `domino_14` | `2.230` | `1.430` | `(90, 0, 90)` |
| `domino_15` | `2.230` | `1.630` | `(90, 0, 90)` |
| `domino_16` | `2.230` | `1.830` | `(90, 0, 90)` |

</div>

以 `domino_06` 为例，填好后的属性栏和整条赛道如下。摆完后可以与课程的参考布局 [`domino-turn-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-turn-scene.json) 对照：

<div class="orca-fig">
  <img src="../_static/media/steps/l1-turn-1.jpg" alt="选中 domino_06，属性栏中 Translate 为 1.666、0.035、0.181，Rotate 为 90、-75、90，uniformScale 为 0.3，视口中 16 块骨牌排成 90 度转弯" loading="lazy">
</div>

(submit-l1-01)=
### 4.2 提交清单

作品文件夹里放齐下面 4 个文件，再把整个文件夹压缩成同名的 `.zip`。例如昵称是 `alex`，交的就是 `L1-01-turn-track-alex.zip`：

<div class="orca-submit">

| 文件 | 放什么 | 合格标准 |
| --- | --- | --- |
| `layouts/turn-track.json` | 第二档完成的 16 块骨牌转弯赛道 | 打开后用 `Empty Loop Simulation` 运行，16 块骨牌一次全部倒下 |
| `layouts/low-friction.json` | 第 3.7 节保存的低摩擦场景，从 `my-works/` 复制过来 | 地板 `ice` 与 12 块骨牌的 `Friction x` 都是 `0.05`，小球撞上后整排骨牌站着向前滑动，滑出地板边缘才倒下 |
| `demo.mp4` 或 `demo.webm` | 一段录屏：运行 `turn-track.json`，停止后打开 `low-friction.json` 再运行一次 | 两次运行都从点击「运行」录到骨牌全部倒下，标题栏能看到场景文件名 |
| `README.md` | 按 {ref}`README 模板 <readme-template>` 填写 | 写明电脑配置、两个场景的运行步骤、第一档自查结果和一条复盘 |

</div>

提交入口开课后在社区页开放。录屏与打包的具体操作见 {ref}`作品提交与评审 <submit>`。

## 5. 总结与拓展

### 5.1 本课回顾

- **学会的技术**：用步长、碰撞体、重量和摩擦解释物体为什么会动、会倒、会滑；遇到穿模、推不动、打滑时，知道该检查哪一项参数。
- **ORCA Lab 解决的问题**：不需要购置实物，就能搭出赛道、单独改变一个物理参数并重复运行，场景保存成文件后可以随时复现。
- **可迁移的场景**：下面三类工作都会用到本课的搭景、调参与对照方法。

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">科研与毕业设计</span>
      <span class="orca-card-title">可复现对照实验</span>
      <p>固定场景、单变量调参，场景与录屏可随论文归档复现。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">机器人竞赛</span>
      <span class="orca-card-title">赛前虚拟练场</span>
      <p>按赛题尺寸搭好障碍，提前测试摩擦与重量变化的影响。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">工程开发</span>
      <span class="orca-card-title">仿真异常排查</span>
      <p>抓取打滑或零件穿模时，先核碰撞体、质量与摩擦配置。</p>
    </div>
  </div>
</div>

### 5.2 可复用工程文件

- [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)：12 块直排骨牌赛道，入门 02 会用它做步长对照实验
- [`level-01/layouts/domino-ice-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-ice-scene.json)：铺设可编辑地板的低摩擦实验场景
- [`level-01/layouts/domino-turn-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-turn-scene.json)：16 块骨牌 90° 转弯赛道
- 你的作品文件夹 `my-works/L1-01-turn-track-昵称/`：入门 02 的作品从其中的 `turn-track.json` 开始

### 5.3 下一课

下一课 [入门 02：仿真程序与脚本控制](02-script-control.md) 会撤掉斜坡，用 Python 脚本和 **OrcaGym** 接口控制小球绕过障碍，再推倒同样的 12 块骨牌。四个阶段共 12 课的完整路线与代表作品见 {ref}`首页：课程体系 <course-system>` 与 [项目作品库](../projects.md)。

## 6. 学习支持

:::{dropdown} 点击运行后小球悬在空中不动
:icon: question
- **原因**：启动弹窗里选了「无仿真程序（手动启动）」，物理时钟在等待外部脚本驱动（入门 02 会用到这种模式）。
- **处理**：停止后重新点击运行，在弹窗中选中 **`Empty Loop Simulation`**。
:::

:::{dropdown} 只改了骨牌摩擦到 0.05，骨牌依然翻倒不打滑
:icon: question
- **原因**：两物体接触默认取较大摩擦系数，地板还是默认高摩擦。
- **处理**：打开铺设了可编辑地板的 `domino-ice-scene.json`，将**地板与骨牌的 `Friction x` 同时改为 `0.05`**。
:::

:::{dropdown} 属性栏里找不到 density 和 Friction
:icon: question
- **原因**：选中了物体顶层，还没有展开底部的碰撞体层级。
- **处理**：点击工具栏最右侧的 **递归显示** 图标展开子级列表，滚到属性栏底部点开 **碰撞体** 修改。
:::

:::{dropdown} 改了密度或摩擦，运行结果却没有变化
:icon: question
- **原因**：修改时仿真还在运行，运行中的修改不会写回初始状态；或者输入数值后没有按 `Enter`。
- **处理**：点击停止，重新填写并按 `Enter`，确认数值已经变化后再运行。
:::

:::{dropdown} 用 Ctrl+D 复制出的骨牌变成平躺的大块
:icon: question
- **原因**：复制出的物体不带原来的缩放和旋转，`uniformScale` 回到 `1`，`Rotate` 回到 `0`。
- **处理**：把 `uniformScale` 填回 `0.3`，再按第 4.1 节的坐标表填写 `Rotate` 与 `Translate`。
:::

:::{dropdown} 转弯骨牌链在弯道中途断掉
:icon: question
- **原因**：某一块的 `Rotate` 或位置填错，骨牌侧着倒，或者离下一块太远。
- **处理**：停止仿真后从断开处往前检查 2–3 块，`Rotate` 的三个数都要与坐标表一致；从上方俯视时，相邻两块应当只转过 $15^\circ$、间距均匀。
:::

:::{dropdown} 不小心覆盖了课程自带的场景文件
:icon: question
- **原因**：直接按 `Ctrl+S` 会保存到当前打开的文件。
- **处理**：在课程仓库根目录运行 `git checkout -- level-01/layouts`，自带的场景文件会恢复原样，`my-works/` 里的文件不受影响。
:::

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>按提交清单整理好作品包，开课后在社区页统一提交：</p>
  <ul>
    <li>提交内容：<code>L1-01-turn-track-昵称.zip</code>，包含 2 份场景配置文件、1 段录屏和 1 份 <code>README.md</code>；</li>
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
