# 入门 01：物理仿真基础操作

本课面向物理仿真入门学员，具备基础电脑操作即可起步，全程在 **ORCA Lab** 界面中完成，不需要写代码。你会搭出一条滚球撞骨牌赛道，再用三组对照实验看清碰撞体、重量与摩擦怎样改变仿真结果。

## 1. 课程概览

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/hero-poster.jpg">
    <source src="../_static/media/hero-showcase.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>在自己电脑上运行 ORCA Lab，并同步 39 个云端 3D 资产</li>
      <li>12 块直排与 16 块转弯骨牌赛道（场景配置文件与录屏）</li>
      <li>理解步长、碰撞体、重量与摩擦 4 个基础物理参数的作用</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>电脑配置符合 <a href="../setup.html">环境安装</a> 的硬件分档，无需机器人与编程经验</li>
      <li>已按环境安装一行 <code>uv sync</code> 装好 ORCA Lab 26.11.1</li>
      <li>已注册 <a href="https://simassets.orca3d.cn/">simassets.orca3d.cn</a> 免费开发者账号</li>
    </ul>
  </div>
</div>

机器人抓杯子、迈步落脚，成败都取决于接触：用多大的力、会不会打滑、撞上之后往哪边倒。在真机上逐次试验耗时长、容易损坏设备，每次的地面和光照也很难保持一致。物理仿真把接触过程放到电脑里计算，同一个场景可以只改一个参数，重跑一次就能对比。本课会用到 ORCA Lab 的三项核心功能：**云端资产库**、**场景布局编辑**和**属性栏物理参数调节**。

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>预计学时</strong>约 60 分钟（不含软件安装）</div>
  <div class="orca-spec-item"><strong>前置关联</strong>完成 <a href="../setup.html">环境安装</a> 即可开始；已有仿真经验可直接进入 <a href="02-script-control.html">入门 02</a></div>
  <div class="orca-spec-item"><strong>后续衔接</strong>本课的骨牌赛道会在入门 02、入门 03 中继续使用</div>
</div>

:::{admonition} 首次体验建议
:class: hint

如果刚装好软件、想先花 10 分钟快速体验成品场景，可先完成 [10 分钟 Quick Start](../quickstart.md)，再回到本课从零搭建并系统理解背后的物理规则。
:::

### 1.1 ORCA Lab 能计算哪些物理场景

上面的画面全部由 ORCA Lab 实时计算得到。机器人开发中常见的三类场景，都可以在这一个平台里搭建；场景越复杂，对显卡和内存的要求越高，选型对照 [环境安装](../setup.md)。

<div class="orca-grid-3">
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-ducks.jpg">
      <source src="../_static/media/case-ducks.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">双足运动</span>
      <span class="orca-card-title">16 只双足小鸭子一起前滚翻</span>
      <p>16 台机器人同时蹬地、翻转、落地缓冲，每次撞地受力都由引擎按牛顿力学实时算出来。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-manip.jpg">
      <source src="../_static/media/case-manip.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">双臂抓放</span>
      <span class="orca-card-title">双臂厨房摆盘与灵巧手分拣</span>
      <p>实时算出手指摩擦力和夹爪接触，机器人可以把零散物品抓起来、放稳、排整齐。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-multiphys.jpg">
      <source src="../_static/media/case-multiphys.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">复杂材质</span>
      <span class="orca-card-title">沙粒、液体、软体与硬物同场交互</span>
      <p>数万颗沙粒、流动的液体、柔软物体和刚性零件放在同一个场景里互相推挤变形。</p>
    </div>
  </div>
</div>

## 2. 技术与产品能力

### 2.1 机器人研发为什么需要物理仿真

大语言模型可以从互联网上现成的文字中学习，机器人动手做事则需要另一类数据：接触力、关节力矩、物体的重量和地面的摩擦。这些量在网页文字和普通视频里没有记录，只能在与物理世界的交互中获得。完全依靠真机采集和试错，会遇到三个问题：

<div class="orca-grid-3">
  <div class="orca-metric-card">
    <span class="orca-kicker">数据采集</span>
    <span class="orca-metric-old">真机示范：一台机器人一次录一条</span>
    <span class="orca-metric-new">仿真：多场景同时采集</span>
    <p>高级 01 用脚本自动采集双臂分拣数据，采集过程不占用真机，也不需要 VR 设备。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">反复试错</span>
    <span class="orca-metric-old">真机摔倒：可能损坏电机，需停机检修</span>
    <span class="orca-metric-new">仿真：一键回到初始状态</span>
    <p>双足机器人学走路要经历大量摔倒，中级 03 把这个阶段放在仿真里完成。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">对比评测</span>
    <span class="orca-metric-old">真机换灯光、换地板，结果难以对比</span>
    <span class="orca-metric-new">仿真：每次条件一致</span>
    <p>训练时随机变换光照、重量和地面摩擦，评测时用同一组 20 道固定考题比较算法。</p>
  </div>
</div>

把仿真接入研发流程的常用路线是 **Real2Sim2Real**：先按真实场景建立仿真，在仿真中训练和评测，再把策略部署回真机。

<div class="orca-stage" style="border-bottom:none; padding-top:0.5rem;">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/r2s2r-sim.jpg">
      <source src="../_static/media/r2s2r-sim.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">Real2Sim2Real 研发主线</span>
    <h3>先在仿真中建模与训练，再部署到真机</h3>
    <ul class="orca-stage-list">
      <li><strong>1. Real → Sim</strong>：按真实尺寸、重量和摩擦建出虚拟场景与机器人</li>
      <li><strong>2. Sim 规模训练</strong>：多场景并行试错、自动采数据、固定考题评测</li>
      <li><strong>3. Sim → Real</strong>：策略通过随机扰动检验后，再部署到实体机器人</li>
    </ul>
  </div>
</div>

双足行走、双臂抓放这些任务，底层都由同样几项物理规则决定：时间步长、碰撞体、重量与摩擦。下面依次说明，第 3 节再用骨牌赛道逐项验证。

### 2.2 仿真器怎样让物体「动起来」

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

### 2.3 外观网格与物理碰撞体

仿真器给每个物体配了两层相互独立的形状：

- **外观网格（Visual Mesh）**：决定物体在屏幕上的样子，不参与受力计算。
- **物理碰撞体（Collider）**：决定物体会不会挡住别的物体，接触力都在这一层上计算。

<div class="orca-fig">
  <svg viewBox="0 0 920 272" role="img" aria-label="外观网格、物理碰撞体与关闭碰撞穿模对比示意图">
    <rect x="0" y="0" width="920" height="272" rx="12" fill="#ffffff"/>
    <defs>
      <radialGradient id="ballGrad1" cx="38%" cy="32%" r="65%">
        <stop offset="0%" stop-color="#99f6e4"/>
        <stop offset="55%" stop-color="#38bdf8"/>
        <stop offset="100%" stop-color="#1d4ed8"/>
      </radialGradient>
    </defs>
    <rect x="10" y="12" width="284" height="248" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="152" y="39" text-anchor="middle" font-size="14.5" font-weight="700" fill="#204f85">① 外观网格（Visual Mesh）</text>
    <circle cx="152" cy="126" r="48" fill="url(#ballGrad1)" stroke="#1e40af" stroke-width="1.5"/>
    <ellipse cx="152" cy="126" rx="48" ry="16" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="1.2"/>
    <ellipse cx="152" cy="126" rx="18" ry="48" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="1.2"/>
    <text x="152" y="206" text-anchor="middle" font-size="13" font-weight="600" fill="#1e293b">决定颜色、材质与渲染形状</text>
    <text x="152" y="229" text-anchor="middle" font-size="12.5" fill="#526071">只管屏幕显示，不参与受力计算</text>
    <rect x="318" y="12" width="284" height="248" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="460" y="39" text-anchor="middle" font-size="14.5" font-weight="700" fill="#c2410c">② 物理碰撞体（Collider）</text>
    <polygon points="368,182 552,182 368,144" fill="#e2e8f0" stroke="#94a3b8" stroke-width="1.4"/>
    <circle cx="462" cy="116" r="46" fill="rgba(234,88,12,0.10)" stroke="#ea580c" stroke-width="2.4" stroke-dasharray="7 5"/>
    <circle cx="452" cy="161" r="5" fill="#ea580c"/>
    <line x1="452" y1="161" x2="466" y2="108" stroke="#ea580c" stroke-width="2.2"/>
    <polygon points="461,112 468,101 471,115" fill="#ea580c"/>
    <text x="514" y="120" font-size="13.5" font-weight="700" fill="#ea580c">支撑力 <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">N</tspan></text>
    <text x="460" y="206" text-anchor="middle" font-size="13" font-weight="600" fill="#1e293b">决定是否阻挡与接触受力</text>
    <text x="460" y="229" text-anchor="middle" font-size="12.5" fill="#526071">碰撞开关由 contype 控制</text>
    <rect x="626" y="12" width="284" height="248" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="768" y="39" text-anchor="middle" font-size="14.5" font-weight="700" fill="#204f85">③ 开启 vs 关闭碰撞体</text>
    <polygon points="656,136 800,136 656,104" fill="#dbeafe" stroke="#204f85" stroke-width="1.4"/>
    <circle cx="722" cy="95" r="22" fill="url(#ballGrad1)"/>
    <circle cx="722" cy="95" r="24" fill="none" stroke="#0f9d58" stroke-width="2" stroke-dasharray="5 4"/>
    <text x="808" y="92" font-size="12.5" font-weight="700" fill="#0f9d58">contype = 1</text>
    <text x="808" y="112" font-size="12" fill="#334155">沿坡正常滚动</text>
    <line x1="646" y1="152" x2="890" y2="152" stroke="#dce4ef" stroke-width="1.2" stroke-dasharray="4 4"/>
    <polygon points="656,226 800,226 656,194" fill="#dbeafe" stroke="#204f85" stroke-width="1.4"/>
    <circle cx="722" cy="212" r="22" fill="url(#ballGrad1)" opacity="0.82"/>
    <line x1="722" y1="176" x2="722" y2="244" stroke="#ea580c" stroke-width="2" stroke-dasharray="4 3"/>
    <polygon points="717,239 722,250 727,239" fill="#ea580c"/>
    <text x="808" y="200" font-size="12.5" font-weight="700" fill="#c2410c">contype = 0</text>
    <text x="808" y="220" font-size="12" fill="#334155">外观仍在，但</text>
    <text x="808" y="238" font-size="12" fill="#334155">直接穿坡下落</text>
  </svg>
</div>

两个物体看上去已经碰到却互相穿过，通常就是其中一个缺少碰撞体，或者碰撞开关被关闭。在 ORCA Lab 里，这个开关是碰撞体属性中的 `contype`，第 3.5 节会把它改成 `0` 来观察效果。

### 2.4 骨牌连锁倒下的三个条件：间距、能量与摩擦

本课的骨牌高 $H = 0.36\ \mathrm{m}$、厚 $t = 0.06\ \mathrm{m}$，相邻间距 $d = 0.2\ \mathrm{m}$。要让一整排依次倒下，需要同时满足三个条件。

**条件一：间距小于骨牌高度，前一块才能碰到后一块**

<div class="orca-split-geom">
  <svg viewBox="0 0 560 390" role="img" aria-label="骨牌倾倒几何条件 d 小于 H">
    <line x1="40" y1="320" x2="520" y2="320" stroke="#204f85" stroke-width="2.5"/>
    <rect x="150" y="95" width="38" height="225" fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="6 5" rx="3"/>
    <rect x="313" y="95" width="38" height="225" fill="#eff6ff" stroke="#204f85" stroke-width="2.5" rx="3"/>
    <path d="M188 95 A225 225 0 0 1 313 133" fill="none" stroke="#64748b" stroke-width="2" stroke-dasharray="6 5"/>
    <polygon points="188,320 313,133 282,112 157,299" fill="#eff6ff" stroke="#204f85" stroke-width="2.5"/>
    <circle cx="313" cy="133" r="8" fill="#ea580c" stroke="#ffffff" stroke-width="2.5"/>
    <line x1="125" y1="95" x2="125" y2="320" stroke="#526071" stroke-width="1.5"/>
    <line x1="116" y1="95" x2="134" y2="95" stroke="#526071" stroke-width="1.5"/>
    <line x1="116" y1="320" x2="134" y2="320" stroke="#526071" stroke-width="1.5"/>
    <text x="108" y="213" text-anchor="end" font-size="18" fill="#1e293b"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">H</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.36 m</tspan></text>
    <line x1="188" y1="350" x2="313" y2="350" stroke="#526071" stroke-width="1.5"/>
    <line x1="188" y1="341" x2="188" y2="359" stroke="#526071" stroke-width="1.5"/>
    <line x1="313" y1="341" x2="313" y2="359" stroke="#526071" stroke-width="1.5"/>
    <text x="250" y="378" text-anchor="middle" font-size="18" fill="#1e293b"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">d</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.2 m</tspan></text>
    <line x1="382" y1="133" x2="382" y2="320" stroke="#526071" stroke-width="1.5"/>
    <line x1="373" y1="133" x2="391" y2="133" stroke="#526071" stroke-width="1.5"/>
    <line x1="373" y1="320" x2="391" y2="320" stroke="#526071" stroke-width="1.5"/>
    <text x="400" y="232" text-anchor="start" font-size="16" font-weight="600" fill="#ea580c">撞击高 <tspan font-family="Times New Roman, STIXGeneral, serif" font-weight="400" font-size="18">0.33 m</tspan></text>
  </svg>
  <div>
    <p>前一块骨牌向前倾倒时，顶端会划出一段半径等于自身高度 \(H = 0.36\ \mathrm{m}\) 的圆弧。两块距离必须小于身高（\(d &lt; H\)），前一块才够得着下一块。</p>
    <p>中心距取 \(d = 0.2\ \mathrm{m}\)、骨牌厚 \(t = 0.06\ \mathrm{m}\) 时，相邻净间隙为 \(0.14\ \mathrm{m}\)，刚好撞在下一块约 \(0.33\ \mathrm{m}\) 高的上部，撞击点高于骨牌重心，推倒更省力。</p>
  </div>
</div>

**条件二：撞击能量足够抬高骨牌的重心**

骨牌翻倒之前，重心要先升到支撑边的正上方，升高的距离为：

$$
\Delta h = \frac{1}{2}\left(\sqrt{H^2 + t^2} - H\right) = \frac{1}{2}\left(\sqrt{0.36^2 + 0.06^2} - 0.36\right) \approx 0.0025\ \mathrm{m}
$$

把骨牌密度调到 `5000` 后，每块重 $6.48\ \mathrm{kg}$，推倒它至少需要：

$$
E_{\min} = m g\,\Delta h \approx 6.48 \times 9.8 \times 0.0025 \approx 0.16\ \mathrm{J}
$$

小球从 $0.28\ \mathrm{m}$ 高处滚下，能带来的能量由它的重量决定：

| 小球重量 | 滚到坡底的能量 | 与 $0.16\ \mathrm{J}$ 相比 | 结果 |
| --- | --- | --- | --- |
| $1.41\ \mathrm{kg}$（默认） | $3.9\ \mathrm{J}$ | 大于 | 推倒全部骨牌 |
| $0.028\ \mathrm{kg}$（`density` 改为 `2`） | $0.077\ \mathrm{J}$ | 小于 | 撞上后弹回 |

**条件三：底部摩擦足够大，骨牌先翻倒而不是先滑走**

<div class="orca-split-geom">
  <svg viewBox="0 0 560 350" role="img" aria-label="骨牌底部静摩擦与倾倒力矩受力分析示意图">
    <rect x="0" y="0" width="560" height="350" rx="10" fill="#ffffff"/>
    <!-- Ground -->
    <line x1="36" y1="286" x2="524" y2="286" stroke="#204f85" stroke-width="2.5"/>
    <!-- Upright domino -->
    <rect x="206" y="66" width="56" height="220" rx="3" fill="#eff6ff" stroke="#204f85" stroke-width="2.5"/>
    <!-- Center of mass & gravity -->
    <circle cx="234" cy="176" r="4.5" fill="#204f85"/>
    <line x1="234" y1="176" x2="234" y2="246" stroke="#204f85" stroke-width="2.2"/>
    <polygon points="229,240 234,252 239,240" fill="#204f85"/>
    <text x="234" y="272" text-anchor="middle" font-family="Times New Roman, STIXGeneral, serif" font-style="italic" font-size="17" font-weight="700" fill="#204f85">mg</text>
    <!-- Push force F at h = 0.15 m -->
    <line x1="114" y1="194" x2="196" y2="194" stroke="#ea580c" stroke-width="2.8"/>
    <polygon points="192,188 205,194 192,200" fill="#ea580c"/>
    <text x="150" y="182" text-anchor="middle" font-family="Times New Roman, STIXGeneral, serif" font-style="italic" font-size="19" font-weight="700" fill="#ea580c">F</text>
    <!-- Height h dimension -->
    <line x1="88" y1="194" x2="88" y2="286" stroke="#526071" stroke-width="1.5"/>
    <line x1="80" y1="194" x2="96" y2="194" stroke="#526071" stroke-width="1.5"/>
    <line x1="80" y1="286" x2="96" y2="286" stroke="#526071" stroke-width="1.5"/>
    <text x="72" y="245" text-anchor="end" font-size="15.5" fill="#1e293b"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">h</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.15 m</tspan></text>
    <!-- Thickness t dimension -->
    <line x1="206" y1="312" x2="262" y2="312" stroke="#526071" stroke-width="1.5"/>
    <line x1="206" y1="304" x2="206" y2="320" stroke="#526071" stroke-width="1.5"/>
    <line x1="262" y1="304" x2="262" y2="320" stroke="#526071" stroke-width="1.5"/>
    <text x="234" y="338" text-anchor="middle" font-size="16" fill="#1e293b"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">t</tspan><tspan font-family="Times New Roman, STIXGeneral, serif"> = 0.06 m</tspan></text>
    <!-- Friction force f at bottom -->
    <line x1="226" y1="286" x2="148" y2="286" stroke="#0f9d58" stroke-width="3"/>
    <polygon points="154,280 140,286 154,292" fill="#0f9d58"/>
    <text x="150" y="274" text-anchor="middle" font-size="15.5" font-weight="600" fill="#0f9d58"><tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">f</tspan> ≤ <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">μmg</tspan></text>
    <!-- Pivot O + tipping arc -->
    <circle cx="262" cy="286" r="6" fill="#ea580c" stroke="#ffffff" stroke-width="2"/>
    <text x="275" y="308" font-size="14" font-weight="700" fill="#ea580c">支点 <tspan font-family="Times New Roman, STIXGeneral, serif" font-style="italic">O</tspan></text>
    <path d="M 278 96 A 190 190 0 0 1 324 128" fill="none" stroke="#ea580c" stroke-width="2.2" stroke-dasharray="5 4"/>
    <polygon points="319,131 330,134 326,122" fill="#ea580c"/>
    <!-- Right legend boxes -->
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

### 2.5 ORCA Lab 在本课提供的能力

| 能力 | 本课怎么用 | 作用 |
| --- | --- | --- |
| **物理参数直接编辑** | 在属性栏展开碰撞体，修改 `density`、`contype`、`Friction x` | 每次只改一项，运行后直接看到它对结果的影响 |
| **场景保存与复现** | 布局保存为 `.json` 文件，停止仿真即回到初始状态 | 同一场景可以反复运行，也可以发给他人对照验证 |
| **云端资产库** | 订阅并同步 39 个基础资产 | 斜坡、小球和骨牌已带碰撞体，拖入后即可参与计算 |
| **OpenUSD 标准资产** | 入门 03 导入自己的 `.usda` 模型 | 外部软件制作的三维模型可以接入同一个场景 |

<div class="orca-doc-links">
  <span class="orca-doc-links-label">ORCA Lab 官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/操作指南/界面总览">界面总览</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/场景与资产使用/拖入资产与修改布局">拖入资产与修改布局</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/操作指南/编辑器/递归显示与编辑">递归显示与编辑</a>
</div>

## 3. 动手实践

操作顺序：同步资产 → 摆放坡道、小球与首块骨牌 → 载入 12 块完整赛道并运行 → 逐项修改物理参数，完成三组对照实验。

### 3.1 认识界面区域并同步免费资产

打开 ORCA Lab 26.11.1，整个界面的区域按操作环节分为三组：顶部负责工程管理与仿真启停，中左侧用于查看和选中场景物体，底部与右侧用于取用资产和调节物理参数：

<div class="orca-fig">
  <img src="../_static/media/ui-zones.jpg" alt="ORCA Lab 26.11.1 界面区域分布：顶部菜单与运行控制、左侧大纲、中间三维视口、右侧属性栏与底部资产栏">
</div>

<div class="orca-spec-strip orca-ui-groups">
  <div class="orca-spec-item">
    <strong>顶部控制</strong>
    <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">1</span><div><strong>菜单栏</strong>：打开保存布局、登录账号、同步资产</div></div>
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

在网页上免费订阅云端资产包「新手实例库配套资产」，再同步到 ORCA Lab，就能得到斜坡、小球和骨牌等 39 个基础资产：

::::{tab-set}

:::{tab-item} ① 网页免费订阅资产包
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
        <div class="orca-step-head">第 1 步｜点底部绿色按钮「打开资产库」</div>
        <img src="../_static/media/steps/op-subscribe-1.jpg" alt="点击底部资产栏绿色按钮打开资产库" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜切「资产包」搜索「新手实例库」</div>
        <img src="../_static/media/steps/op-subscribe-2.jpg" alt="在资产库下拉框切到资产包并搜索新手实例库" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜查看 39 个资产并点「订阅资产包」</div>
        <img src="../_static/media/steps/op-subscribe-3.jpg" alt="打开新手实例库配套资产卡片并点击订阅资产包" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜弹窗点蓝色「订阅」确认免费获取</div>
        <img src="../_static/media/steps/op-subscribe-4.jpg" alt="在确认弹窗点击蓝色订阅按钮完成免费订阅" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 同步 39 个资产到本地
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
        <div class="orca-step-head">第 1 步｜切回 ORCA Lab，点顶部「资产」</div>
        <img src="../_static/media/steps/op-sync-1.jpg" alt="切回 ORCA Lab 主界面点击顶部菜单资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜下拉菜单点「同步资产」</div>
        <img src="../_static/media/steps/op-sync-2.jpg" alt="在资产下拉菜单点击同步资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜等待拉取「新手实例库配套资产」</div>
        <img src="../_static/media/steps/op-sync-3.jpg" alt="同步窗口自动下载新手实例库配套资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜底部加载新资产，右下角显示已完成</div>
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
  <div class="orca-spec-item"><strong>小球</strong>半径 \(r = 0.15\ \mathrm{m}\)，重 \(1.41\ \mathrm{kg}\)</div>
  <div class="orca-spec-item"><strong>坡道</strong>坡顶高 \(0.28\ \mathrm{m}\)，缩放 \(0.03\)</div>
  <div class="orca-spec-item"><strong>12 块骨牌</strong>高 \(H = 0.36\ \mathrm{m}\)，厚 \(t = 0.06\ \mathrm{m}\)，间距 \(d = 0.2\ \mathrm{m}\)</div>
</div>

ORCA Lab 默认以米为长度单位，$x$ 轴沿赛道向前、$y$ 轴向左、$z$ 轴垂直向上（例如 $z = 0.43$ 表示物体中心离地面 $43\ \mathrm{cm}$）。从底部资产栏把物体依次拖入视口，在右侧 **属性 → 变换** 中填入下表数值：

| 物体 | 资产关键词 | 统一缩放 | 旋转（$x, y, z$） | 位置（$x, y, z$） |
| --- | --- | --- | --- | --- |
| **坡道** | `smooth_slope` | `0.03` | `(0, 0, 180°)` | `(1.16, -0.9, 0)` |
| **小球** | `sphere_usda` | `1.0` | `(0, 0, 0)` | `(-1.35, 0, 0.43)` |
| **首块骨牌** | 浅蓝色长方体块 | `0.3` | `(0, -90°, 0)` | `(0.66, 0, 0.181)` |

三个物体的分步操作如下：

::::{tab-set}

:::{tab-item} ① 放置坡道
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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-slope.jpg">
        <source src="../_static/media/op-slope.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>搜索「坡度」</button>
      <button type="button" class="orca-step-btn" data-t="9.8"><span>2</span>拖入视口选中</button>
      <button type="button" class="orca-step-btn" data-t="14.2"><span>3</span>缩放改 0.03</button>
      <button type="button" class="orca-step-btn" data-t="23.0"><span>4</span>旋 180° 设位置</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜搜索「坡度」，找到平滑坡度障碍物</div>
        <img src="../_static/media/steps/op-slope-1.jpg" alt="在资产栏搜索坡度并定位第 5 个平滑坡度障碍物" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜拖入视口，大纲选中斜坡物体</div>
        <img src="../_static/media/steps/op-slope-2.jpg" alt="将斜坡拖入视口并在左侧大纲选中 smooth_slope_obstacle_1" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜属性栏将 <code>uniformScale</code> 改为 <code>0.03</code></div>
        <img src="../_static/media/steps/op-slope-3.jpg" alt="在右侧属性栏将 uniformScale 改为 0.03" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜<code>Rotate z = 180°</code>，位置 <code>(1.16, -0.9, 0)</code></div>
        <img src="../_static/media/steps/op-slope-4.jpg" alt="在属性栏设置旋转角度与坐标位置完成斜坡摆放" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 放置小球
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
        <div class="orca-step-head">1. 搜索 <code>sphere</code> 找到小球</div>
        <img src="../_static/media/steps/op-ball-1.jpg" alt="底部资产栏搜索 sphere 并定位 sphere_usda" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">2. 拖入坡顶并选中</div>
        <img src="../_static/media/steps/op-ball-2.jpg" alt="将小球拖到坡顶并在大纲选中 sphere_usda_1" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">3. 位置设 <code>(-1.35, 0, 0.43)</code></div>
        <img src="../_static/media/steps/op-ball-3.jpg" alt="属性栏将 Translate 设为 (-1.35, 0, 0.43)" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ③ 竖起首块骨牌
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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-domino.jpg">
        <source src="../_static/media/op-domino.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>搜索「长方体」</button>
      <button type="button" class="orca-step-btn" data-t="10.5"><span>2</span>拖入视口选中</button>
      <button type="button" class="orca-step-btn" data-t="16.5"><span>3</span>缩放改 0.3</button>
      <button type="button" class="orca-step-btn" data-t="21.8"><span>4</span>绕 y 旋 -90°</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜搜索「长方体」，找到浅蓝色块</div>
        <img src="../_static/media/steps/op-domino-1.jpg" alt="资产栏搜索长方体并定位浅蓝色长方体块" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜拖入视口放置并选中长方体块</div>
        <img src="../_static/media/steps/op-domino-2.jpg" alt="将浅蓝色长方体块拖入视口并选中" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜属性栏将 <code>uniformScale</code> 改为 <code>0.3</code></div>
        <img src="../_static/media/steps/op-domino-3.jpg" alt="属性栏将长方体块统一缩放改为 0.3" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜设 <code>Rotate y = -90°</code> 将其竖立</div>
        <img src="../_static/media/steps/op-domino-4.jpg" alt="绕 y 轴旋转 -90 度将长方体块竖立成骨牌" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

::::

### 3.3 载入 12 块完整布局、运行与复位

其余骨牌按 $0.2\ \mathrm{m}$ 间距沿 $x$ 轴依次排开。仓库里已备好排满 12 块骨牌的场景配置文件 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)，直接打开它，点击运行并选择 **`Empty Loop Simulation`**，点击停止即可回到初始状态：

::::{tab-set}

:::{tab-item} ① 载入 12 块布局文件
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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-layout.jpg">
        <source src="../_static/media/op-layout.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>文件 → 打开布局</button>
      <button type="button" class="orca-step-btn" data-t="1.8"><span>2</span>选场景配置文件</button>
      <button type="button" class="orca-step-btn" data-t="4.8"><span>3</span>弹窗确认切换</button>
      <button type="button" class="orca-step-btn" data-t="8.8"><span>4</span>铺开 12 块赛道</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜点顶部菜单「文件 → 打开布局」</div>
        <img src="../_static/media/steps/op-layout-1.jpg" alt="点击顶部菜单文件再选打开布局" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜选中 12 块骨牌场景配置文件</div>
        <img src="../_static/media/steps/op-layout-2.jpg" alt="在文件选择窗口中选中 12 块骨牌场景配置文件" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜弹窗点「放弃修改」确认切换</div>
        <img src="../_static/media/steps/op-layout-3.jpg" alt="在未保存修改确认弹窗点击放弃修改" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜大纲与视口铺开 12 块完整赛道</div>
        <img src="../_static/media/steps/op-layout-4.jpg" alt="大纲与视口完整显示 12 块骨牌赛道" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 运行仿真与停止复位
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
        <div class="orca-step-head">第 1 步｜点右上角绿色「运行」按钮</div>
        <img src="../_static/media/steps/op-run-1.jpg" alt="点击右上角绿色运行按钮" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜选 <code>Empty Loop Simulation</code> 并启动</div>
        <img src="../_static/media/steps/op-run-2.jpg" alt="在弹窗中选中 Empty Loop Simulation 并点击启动" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜观察小球沿坡滚下推倒 12 块骨牌</div>
        <img src="../_static/media/steps/op-run-3.jpg" alt="仿真运行后小球沿坡滚落并依次推倒 12 块骨牌" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜点右上角「停止」，赛道无损复位</div>
        <img src="../_static/media/steps/op-run-4.jpg" alt="点击右上角停止按钮，骨牌与小球回到初始位置" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

::::

修改过的场景用 **文件 → 另存为**（`Ctrl+Shift+S`）保存成新的 `.json` 布局文件，之后通过 **文件 → 打开布局** 即可重新载入。

### 3.4 展开碰撞体，修改物理参数

选中物体后，属性栏默认只显示位置和大小。点击工具栏的 **递归显示**，再展开底部的 **碰撞体（Collider）**，就能修改密度（重量）、碰撞开关与摩擦系数：

::::{tab-set}

:::{tab-item} ① 改密度（density）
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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-density.jpg">
        <source src="../_static/media/op-density.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>选中目标小球</button>
      <button type="button" class="orca-step-btn" data-t="4.2"><span>2</span>点「递归显示」</button>
      <button type="button" class="orca-step-btn" data-t="7.2"><span>3</span>底部开碰撞体</button>
      <button type="button" class="orca-step-btn" data-t="12.5"><span>4</span>density 改为 2</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜点工具栏「递归显示」，展开「碰撞体」</div>
        <img src="../_static/media/props-step1.png" alt="点击顶部工具栏递归显示并展开底部碰撞体" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜修改 <code>density</code>、<code>contype</code> 与 <code>Friction x</code></div>
        <img src="../_static/media/props-step2.png" alt="高亮标出密度、碰撞开关与摩擦系数第一项" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

:::{tab-item} ② 改摩擦（Friction x）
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
        <div class="orca-step-head">1. 选中场景里的蓝色地板</div>
        <img src="../_static/media/steps/op-friction-1.jpg" alt="在视口中选中蓝色地板物体" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">2. 属性栏点开「碰撞体」</div>
        <img src="../_static/media/steps/op-friction-2.jpg" alt="在属性栏展开地板底部的碰撞体" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">3. <code>Friction x</code> 改为 <code>0.05</code></div>
        <img src="../_static/media/steps/op-friction-3.jpg" alt="将碰撞体下的 Friction x 修改为 0.05" loading="lazy">
      </div>
    </div>
  </div>
</div>
:::

::::

### 3.5 对照实验一：关闭碰撞体

选中小球，把碰撞体中的 `contype` 改为 `0` 后运行。小球仍然显示在画面里，但会直接穿过斜坡落下。观察后把 `contype` 恢复为默认值，再做下一组实验。

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">开启碰撞（默认）｜沿坡滚落推倒骨牌</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/opening.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">关闭碰撞（<code>contype = 0</code>）｜小球穿坡下落</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/no-collision.mp4" type="video/mp4">
    </video>
  </div>
</div>

### 3.6 对照实验二：改变小球重量

把第一块骨牌 `domino_01` 的 `density` 改为 `5000`（重 $6.48\ \mathrm{kg}$），先用默认小球运行一次，再把小球的 `density` 改为 `2`（重量由 $1.41\ \mathrm{kg}$ 降到 $0.028\ \mathrm{kg}$）重新运行。两次结果与第 2.4 节算出的能量条件一致：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">\(1.41\ \mathrm{kg}\) 默认球（\(3.9\ \mathrm{J} \ge 0.16\ \mathrm{J}\)）｜推倒全部骨牌</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/mass-heavy-ball.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">\(0.028\ \mathrm{kg}\) 轻球（\(0.077\ \mathrm{J} &lt; 0.16\ \mathrm{J}\)）｜撞上弹回</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/mass-light-ball.mp4" type="video/mp4">
    </video>
  </div>
</div>

### 3.7 对照实验三：降低地面摩擦

两个物体接触时，仿真器默认取两者中较大的摩擦系数，因此要**同时把地板和骨牌的 `Friction x` 改为 `0.05`**。可以直接载入已铺设可编辑地板 `ice` 的 [`level-01/layouts/domino-ice-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-ice-scene.json)，再把地板和骨牌的 `Friction x` 同时改为 `0.05` 后运行。摩擦系数低于临界值 $0.2$ 后，整排骨牌一起向前滑动：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">摩擦系数 \(\mu = 0.5\)（\(&gt; 0.2\)）｜底部抓地翻倒</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/fric-05.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">摩擦系数 \(\mu = 0.05\)（\(&lt; 0.2\)）｜整排打滑漂移</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/fric-005.mp4" type="video/mp4">
    </video>
  </div>
</div>

:::{admonition} 从骨牌摩擦到机器人域随机化
:class: tip

现实中的瓷砖、地毯和灰尘会让地面摩擦系数在 $0.3$ 到 $1.0$ 之间变化。中级和高级课训练机器人时，会在仿真里随机变换物体重量和地面摩擦（域随机化），让策略适应不同的地面条件。
:::

## 4. 实践挑战

<div class="orca-challenge-grid">
  <div class="orca-tier orca-tier-basic">
    <span class="orca-kicker">第一档 · 基础复现</span>
    <h3>跑通直排赛道与三组对照</h3>
    <ul>
      <li>订阅并同步「新手实例库配套资产」，资产栏能看到 39 个资产</li>
      <li>按参数表摆好坡道、小球和首块骨牌</li>
      <li>载入 <code>domino-scene.json</code> 并运行，12 块骨牌全部倒下</li>
      <li>点击停止，小球与骨牌回到初始位置</li>
      <li>小球 <code>contype</code> 改为 <code>0</code>，看到小球穿过斜坡</li>
      <li>第一块骨牌 <code>domino_01</code> 密度改为 <code>5000</code>、小球密度改为 <code>2</code>，看到小球弹回</li>
      <li>载入 <code>domino-ice-scene.json</code>，将地板与骨牌的 <code>Friction x</code> 同改为 <code>0.05</code> 后运行，看到整排骨牌打滑</li>
      <li>用「另存为」保存一份自己的场景配置文件</li>
    </ul>
  </div>
  <div class="orca-tier orca-tier-adv">
    <span class="orca-kicker">第二档 · 独立实践</span>
    <h3>16 块骨牌 90° 转弯，一次全倒</h3>
    <p>把直排赛道改成「直排 5 块 + 圆弧段 6 块 + 直排 5 块」。圆弧半径 \(R = 0.8\ \mathrm{m}\)，圆弧段每块比前一块多绕 \(z\) 轴旋转 \(15^\circ\)，相邻间距保持 \(d = 0.2\ \mathrm{m}\)。可对照参考布局 <a href="https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-turn-scene.json"><code>domino-turn-scene.json</code></a>。</p>
    <p><strong>可验收结果</strong></p>
    <ul>
      <li>转弯赛道场景配置文件，默认摩擦下一次推倒全部 16 块骨牌</li>
      <li>地板与骨牌摩擦同降至 \(\mu = 0.05\) 的对照场景，复现整排打滑</li>
      <li>一段包含上述两次运行的短录屏</li>
    </ul>
  </div>
</div>

16 块转弯赛道的运行效果：

<div class="orca-video" style="max-width:780px;">
  <video controls muted loop playsinline preload="metadata">
    <source src="../_static/media/turn.mp4" type="video/mp4">
  </video>
</div>

## 5. 总结与拓展

### 5.1 本课回顾

- **学会的技术**：用步长、碰撞体、重量和摩擦解释物体为什么会动、会倒、会滑；遇到穿模、推不动、打滑时，知道该检查哪一项参数。
- **ORCA Lab 解决的问题**：不需要购置实物，就能搭出赛道、单独改变一个物理参数并重复运行，场景保存成文件后可以随时复现。
- **可迁移的场景**：下面三类工作都会用到本课的搭景、调参与对照方法。

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">科研与毕业设计</span>
      <span class="orca-card-title">可复现的对照实验</span>
      <p>固定场景、每次只改一个物理参数，得到可以重复验证的对照结果，实验场景和录屏可随论文一起保存。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">机器人竞赛</span>
      <span class="orca-card-title">赛前搭建练习场地</span>
      <p>按赛题尺寸搭建障碍与道具，提前检查地面摩擦和物体重量变化时，机器人任务是否仍能完成。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">工程开发</span>
      <span class="orca-card-title">仿真异常排查</span>
      <p>机械臂抓取打滑、零件互相穿过时，先核对碰撞体、质量与摩擦配置，再检查控制程序。</p>
    </div>
  </div>
</div>

### 5.2 可复用工程文件

- [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)：12 块直排骨牌赛道，入门 02 会用它做步长对照实验
- [`level-01/layouts/domino-ice-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-ice-scene.json)：铺设可编辑地板的低摩擦实验场景
- [`level-01/layouts/domino-turn-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-turn-scene.json)：16 块骨牌 90° 转弯赛道
- 你自己保存的场景配置文件与录屏

### 5.3 下一课与后续作品

下一课 [入门 02：仿真程序与脚本控制](02-script-control.md) 会撤掉斜坡，用 Python 脚本和 **OrcaGym** 接口控制小球绕过障碍，再推倒同样的 12 块骨牌。整套 12 课分四级推进，每一级完成一套可运行的工程（视频预览见 [课程总览](../curriculum.md)）：

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="../_static/media/l1_domino_turn.jpg" alt="入门级 16 块骨牌 90 度转弯赛道">
    <div class="orca-card-body">
      <span class="orca-kicker">第 1 件作品 · 入门 01–03（物理仿真基础）</span>
      <span class="orca-card-title">可交互滚球骨牌闯关赛道</span>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>直排、转弯与障碍骨牌赛道场景配置文件与通关录屏</li>
          <li>Python 键盘实时控球与一键复位控制脚本</li>
          <li>自制双红纹保龄球瓶 3D 道具（含缩放与碰撞配置）</li>
          <li>独立搭场景、调参数、脚本控物与导入外部模型能力</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="MicroDuck 并行强化学习多环境训练（外部训练环境画面）">
    <div class="orca-card-body">
      <span class="orca-kicker">第 2 件作品 · 中级 01–03（机器人控制与学习）</span>
      <span class="orca-card-title">MicroDuck 复杂地形自主行走策略</span>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>14 关节控制脚本与刚度阻尼跟踪曲线对比图</li>
          <li>斜坡、粗糙地面与低摩擦地形及相机姿态采集脚本</li>
          <li>能在复杂地形稳走 10 秒以上的强化学习策略权重</li>
          <li>从手动调参到改奖励训策略的完整流程，可作课题起点</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面操作闭环">
    <div class="orca-card-body">
      <span class="orca-kicker">第 3 件作品 · 高级 01–03（具身智能应用开发）</span>
      <span class="orca-card-title">双臂药品分拣模仿学习闭环与提分报告</span>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>免 VR 脚本自动采集并清洗的 ≥50 条双臂分拣数据集</li>
          <li>纯实时看图执行的模仿学习（ACT）策略</li>
          <li>20 组固定考题的成功率对比表与失败归因报告</li>
          <li>完整跑通仿真搭建、数据采集、策略训练与闭环评测工程流程</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_scene_tabletop.jpg" alt="特色课 AI 智能体多物体桌面造景">
    <div class="orca-card-body">
      <span class="orca-kicker">第 4 件作品 · 特色 01–03（智能场景与多物理场）</span>
      <span class="orca-card-title">AI 自动搭景、自动评测与底层物理扩展</span>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>自然语言 AI 搭 8 物体桌面并修穿模的对比报告（MCP）</li>
          <li>无人值守连跑 10 轮自动打分的评测模板（Harness）</li>
          <li>柔性机械臂、软体与水流流体耦合交互，或自写实时求解器</li>
          <li>具备批量造景、持续回归评测与非刚体物理开发起点</li>
        </ul>
      </div>
    </div>
  </div>
</div>

## 6. 学习支持

**相关文档与下一课**：[界面总览](https://docs.orca3d.cn/#/OrcaLab/操作指南/界面总览) · [拖入资产与修改布局](https://docs.orca3d.cn/#/OrcaLab/场景与资产使用/拖入资产与修改布局) · [递归显示与编辑](https://docs.orca3d.cn/#/OrcaLab/操作指南/编辑器/递归显示与编辑) ｜ 下一课：[入门 02：仿真程序与脚本控制](02-script-control.md)

:::{dropdown} 点击运行后小球悬在空中不动
:icon: question
- **原因**：启动弹窗里选了「无仿真程序（手动启动）」，物理时钟在等待外部脚本驱动（入门 02 会用到这种模式）。
- **处理**：停止后重新点击运行，在弹窗中选中 **`Empty Loop Simulation`**。
:::

:::{dropdown} 只改了骨牌摩擦到 0.05，骨牌依然翻倒不打滑
:icon: question
- **原因**：两物体接触默认取较大摩擦系数，地板还是默认高摩擦。
- **处理**：铺设地板并将**地板与骨牌的 `Friction x` 同时改为 `0.05`**。
:::

:::{dropdown} 属性栏里找不到 density 和 Friction
:icon: question
- **原因**：选中了物体顶层，还没有展开底部的碰撞体层级。
- **处理**：点击顶部工具栏的 **递归显示** 图标展开子级列表，滚到底部点开 **碰撞体** 修改。
:::

:::{dropdown} 转弯骨牌链在弯道中途断掉
:icon: question
- **原因**：相邻块偏转角过大（超过 $25^\circ$）或间距大于骨牌高度 $H$。
- **处理**：保持圆弧半径约 $0.8\ \mathrm{m}$、每块转角增量 $15^\circ$、间距 $d = 0.2\ \mathrm{m}$。
:::

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>完成本节实践后，你可以直接提交作品并参与持续共创：</p>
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
