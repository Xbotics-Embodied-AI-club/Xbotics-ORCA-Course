# 入门 01：物理仿真基础操作

**2026 年学习具身智能，你不需要先买一台几十万的人形机器人——你需要先在自己的电脑里造出一个真实可信的物理世界。**

本课前半部分讲透「未来物理 AI 为什么全面押注仿真」与「学完这 12 课能带走什么硬核成果」；后半部分零代码上手 ORCA Lab 26.11.1，每一步均配有全宽分段录屏视频与高亮指引。

## 1. 一台电脑里正在发生什么

先不讲任何概念，直接看 32 秒真实运行在 ORCA 物理仿真引擎中的多形态机器人与多物理场交互：

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/hero-poster.jpg">
    <source src="../_static/media/hero-showcase.mp4" type="video/mp4">
  </video>
</div>

把这 32 秒拆开看，一台装了免费 ORCA Lab 的独显电脑已经能跑通具身智能最核心的三类物理场景——点击下方视频直接看细节：

<div class="orca-grid-3">
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-ducks.jpg">
      <source src="../_static/media/case-ducks.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">运动控制</span>
      <span class="orca-card-title">16 只双足小鸭子群体前滚翻</span>
      <p>多机同时受力、蹬地、翻转与落地缓冲，每一帧都由刚体动力学实时算出。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-manip.jpg">
      <source src="../_static/media/case-manip.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">灵巧操作</span>
      <span class="orca-card-title">双臂厨房摆盘与灵巧手分拣</span>
      <p>精确计算指尖摩擦、夹爪接触与多物体堆叠，支撑复杂桌面操作任务。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-multiphys.jpg">
      <source src="../_static/media/case-multiphys.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">多物理场</span>
      <span class="orca-card-title">刚体、颗粒流体与软体耦合</span>
      <p>把数万颗沙粒、流体液体、软体布料与刚体放进同一引擎实时交互。</p>
    </div>
  </div>
</div>

## 2. 未来是什么趋势：为什么全行业重押物理 AI

过去三年，大语言模型爆发的核心前提只有一个——**互联网上已经免费堆好了万亿级人类文本**。但具身智能走进现实世界，撞上了一个截然不同的死局：**互联网上没有「物理交互数据集」**。

机器人怎么用恰到好处的力度拿起纸杯、踩在湿滑地砖上怎么不摔倒，无法靠爬网页学会，只能靠真实物理交互试出来。只靠真机硬采、硬训，行业已经撞上了三道绕不过去的墙：

<div class="orca-grid-3">
  <div class="orca-metric-card">
    <span class="orca-kicker">数据速度墙</span>
    <span class="orca-metric-old">真机遥操作：约 50–100 条轨迹 / 天</span>
    <span class="orca-metric-new">物理仿真：单卡百倍并行采数</span>
    <p>同一台显卡同时开启成百上千个平行场景，脚本 24 小时合成多视角轨迹，彻底突破数据瓶颈。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">硬件损耗墙</span>
    <span class="orca-metric-old">真机摔倒：舵机损坏、停机维修数天</span>
    <span class="orca-metric-new">物理仿真：零损耗一键瞬时复位</span>
    <p>强化学习前期机器人会摔倒上万次，仿真把真机一年摔不完的跟头压缩到一小时内零成本练完。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">泛化评测墙</span>
    <span class="orca-metric-old">真机测试：换光换地即掉点、难复现</span>
    <span class="orca-metric-new">物理仿真：域随机化 + 固定种子评测</span>
    <p>自由随机化质量、摩擦与光照，并用固定 20 组随机种子精确对比每一次算法改动到底有没有提分。</p>
  </div>
</div>

这就是为什么全球头部机器人实验室与企业，在 2025–2026 年不约而同把研发主线收束到了同一条技术范式——**Real2Sim2Real**。

<div class="orca-stage" style="border-bottom:none; padding-top:0.5rem;">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/r2s2r-sim.jpg">
      <source src="../_static/media/r2s2r-sim.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">Real2Sim2Real 研发主线</span>
    <h3>物理仿真已成为具身研发主战场</h3>
    <ul class="orca-stage-list">
      <li><strong>1. Real → Sim</strong> — 真实场景、机器人与物理建模</li>
      <li><strong>2. Sim 规模训练</strong> — 并行 RL、批量数采与自动评测</li>
      <li><strong>3. Sim → Real</strong> — 扛住物理随机化再部署落地</li>
    </ul>
  </div>
</div>

## 3. 学这个到底有什么用

对个人和团队来说，2026 年掌握物理仿真全栈不是「多会一个软件」，而是拿到一张**零硬件门槛进入具身智能核心工程链的入场券**：

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">求职与转行</span>
      <span class="orca-card-title">直接对齐具身算法岗高频 JD</span>
      <p>物理引擎建模、RL 训验闭环、模仿学习数据管线、20 种子量化归因——学完带走 4 套可运行 GitHub 工程，面试直接跑给面试官看。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">高校科研与毕设</span>
      <span class="orca-card-title">零设备费搭起论文与毕设基线</span>
      <p>不用等实验室采购几十万真机，用 ORCA Lab 免费资产库与个人独显电脑，就能直接跑双足运控、双臂操作与对照实验。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">具身仿真竞赛</span>
      <span class="orca-card-title">开箱复用标准化提分工具链</span>
      <p>直接复用免 VR 脚本批量数采、固定 20 种子自动评测模板与 MCP 智能体造景，把备赛时间全部省下来打磨算法。</p>
    </div>
  </div>
</div>

全套 12 课按 **入门 → 中级 → 高级 → 特色课** 四级推进，每一级都会亲手做出一件能演示、能复现的作品（完整视频与目录见 [课程总览](../curriculum.md)）：

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="../_static/media/l1_domino_turn.jpg" alt="入门级 16 块骨牌 90 度转弯赛道">
    <div class="orca-card-body">
      <span class="orca-kicker">入门 3 课作品</span>
      <span class="orca-card-title">滚球骨牌闯关赛道（零代码 → 键盘控球 → 自导模型）</span>
      <p>先零代码摸透碰撞、质量与摩擦，再写 Python 键盘绕障脚本并导入外部三维道具。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="中级 MicroDuck 并行强化学习训练">
    <div class="orca-card-body">
      <span class="orca-kicker">中级 3 课作品</span>
      <span class="orca-card-title">MicroDuck 复杂地形强化学习行走策略</span>
      <p>14 自由度 PD 关节调优、斜坡/低摩擦多传感观测，走通并行 RL 训练与高保真回放。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面操作闭环">
    <div class="orca-card-body">
      <span class="orca-kicker">高级 3 课作品</span>
      <span class="orca-card-title">双臂药品分拣 ACT 闭环与量化归因报告</span>
      <p>免 VR 脚本采集清洗 ≥50 条轨迹、训练纯实时观测闭环策略，并用 20 种子归因提分。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_scene_tabletop.jpg" alt="特色课 AI 智能体多物体桌面造景">
    <div class="orca-card-body">
      <span class="orca-kicker">特色 3 课作品</span>
      <span class="orca-card-title">MCP 智能体自动造景 + 自动评测 + 自研求解器</span>
      <p>自然语言生成物理合理工作台、搭配置驱动评测框架，并上手多物理场与自定义求解器。</p>
    </div>
  </div>
</div>

<div class="orca-note">
  <p><strong>从趋势回到今天的第一步：</strong>为什么仿真里 99% 成功率的策略，一到真实物理世界常常翻车？根因往往不在神经网络，而在最底层的四个物理量——<strong>时间步长、碰撞体、质量与摩擦力</strong>。接下来不写一行代码，我们用一条滚球骨牌赛道把这四个底层规律亲手摸透。</p>
</div>

## 4. 仿真器怎样把时间算「活」

仿真器并不是播放预录动画，而是把连续时间切成极小的**物理步长 $\Delta t$**。在 ORCA Lab 的默认物理循环中，$\Delta t = 0.001\ \mathrm{s}$（每秒计算 1000 步），每 20 步刷新 1 帧画面：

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

小球从坡顶滚下并推倒全部 12 块骨牌历时 $2.6\ \mathrm{s}$，后台实际连续算了 **2600 步**。每推进一个 $\Delta t$，引擎按固定顺序完成四步，并按 $x_{k+1} = x_k + v_{k+1}\,\Delta t$ 更新每个物体的状态：

<div class="orca-flow">
  <div class="orca-flow-step"><strong>① 检测碰撞</strong>判断哪些几何体发生接触</div>
  <div class="orca-flow-step"><strong>② 求解接触力</strong>算出支持力、挤压与摩擦</div>
  <div class="orca-flow-step"><strong>③ 更新速度</strong>按牛顿定律更新速度 \(v\)</div>
  <div class="orca-flow-step"><strong>④ 推进位置</strong>算出新位置并前进 \(\Delta t\)</div>
</div>

### 4.1 关键概念：外观网格 ≠ 物理碰撞体

在物理引擎中，同一个小球有两套分开设置的几何：<strong>外观网格（Visual Mesh）</strong>决定你在屏幕上看到什么；<strong>物理碰撞体（Collider）</strong>决定它和别的物体怎样接触受力。关掉碰撞体开关（`contype = 0`）后，小球依然看得见，却会直接穿坡下落：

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

## 5. 认识界面与同步免费资产

打开 ORCA Lab 26.11.1，先看清六个核心区域：

<div class="orca-fig">
  <img src="../_static/media/ui-zones.jpg" alt="ORCA Lab 26.11.1 界面六大功能分区标注">
</div>

<div class="orca-legend-6">
  <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">1</span><div><strong>菜单栏</strong>：打开布局、同步资产、登录账号</div></div>
  <div class="orca-legend-item"><span class="orca-badge">2</span><div><strong>大纲</strong>：查看与选中场景内全部物体</div></div>
  <div class="orca-legend-item"><span class="orca-badge">3</span><div><strong>三维视口</strong>：实时预览、拖拽与旋转视角</div></div>
  <div class="orca-legend-item"><span class="orca-badge">4</span><div><strong>属性栏</strong>：调节物体变换与碰撞体参数</div></div>
  <div class="orca-legend-item"><span class="orca-badge">5</span><div><strong>资产栏</strong>：搜索资产、点击「打开资产库」</div></div>
  <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">6</span><div><strong>运行 / 停止</strong>：一键启动仿真与瞬时复位</div></div>
</div>

点击下方标签切换全宽操作视频，点击视频下方的**步骤按钮**可直接跳到对应小节：

::::{tab-set}

:::{tab-item} ① 网页免费订阅资产包
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-subscribe.jpg">
      <source src="../_static/media/op-subscribe.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>打开资产库</button>
    <button type="button" class="orca-step-btn" data-t="3.0"><span>2</span>切「资产包」搜新手实例</button>
    <button type="button" class="orca-step-btn" data-t="12.0"><span>3</span>打开卡片并点订阅</button>
    <button type="button" class="orca-step-btn" data-t="23.0"><span>4</span>弹窗确认免费订阅</button>
  </div>
</div>
:::

:::{tab-item} ② 同步 39 个资产到本地
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-sync.jpg">
      <source src="../_static/media/op-sync.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>切回 ORCA Lab</button>
    <button type="button" class="orca-step-btn" data-t="5.8"><span>2</span>点「资产 → 同步资产」</button>
    <button type="button" class="orca-step-btn" data-t="13.8"><span>3</span>等待自动拉取资产包</button>
    <button type="button" class="orca-step-btn" data-t="33.0"><span>4</span>右下角提示同步完成</button>
  </div>
</div>
:::

::::

## 6. 零代码搭建骨牌赛道

用免费包里的三种基础资产（斜坡、小球、浅蓝色长方块）即可拼出目标赛道：

<div class="orca-fig">
  <img src="../_static/media/scene.jpg" alt="小球、坡道与 12 块骨牌目标场景">
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>小球</strong>半径 \(r = 0.15\ \mathrm{m}\)，质量 \(1.41\ \mathrm{kg}\)</div>
  <div class="orca-spec-item"><strong>坡道</strong>坡顶高 \(0.28\ \mathrm{m}\)，统一缩放 \(0.03\)</div>
  <div class="orca-spec-item"><strong>12 块骨牌</strong>高 \(H = 0.36\ \mathrm{m}\)，厚 \(t = 0.06\ \mathrm{m}\)，间距 \(d = 0.2\ \mathrm{m}\)</div>
</div>

依次从底部资产栏拖入视口，在右侧 **属性 → 变换** 中填入以下参数：

| 物体 | 资产关键词 | 统一缩放 | 旋转（$x, y, z$） | 位置（$x, y, z$） |
| --- | --- | --- | --- | --- |
| **坡道** | `smooth_slope` | `0.03` | `(0, 0, 180°)` | `(1.16, -0.9, 0)` |
| **小球** | `sphere_usda` | `1.0` | `(0, 0, 0)` | `(-1.35, 0, 0.43)` |
| **首块骨牌** | 浅蓝色长方体块 | `0.3` | `(0, -90°, 0)` | `(0.66, 0, 0.181)` |

::::{tab-set}

:::{tab-item} ① 放置坡道
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-slope.jpg">
      <source src="../_static/media/op-slope.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>搜索「坡度」</button>
    <button type="button" class="orca-step-btn" data-t="9.8"><span>2</span>拖入视口并选中</button>
    <button type="button" class="orca-step-btn" data-t="14.2"><span>3</span>缩放改为 0.03</button>
    <button type="button" class="orca-step-btn" data-t="23.0"><span>4</span>旋转 180° 并设位置</button>
  </div>
</div>
:::

:::{tab-item} ② 放置小球
<div class="orca-step-player">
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
:::

:::{tab-item} ③ 竖起首块骨牌
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-domino.jpg">
      <source src="../_static/media/op-domino.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>搜索「长方体」</button>
    <button type="button" class="orca-step-btn" data-t="10.5"><span>2</span>拖入视口并选中</button>
    <button type="button" class="orca-step-btn" data-t="16.5"><span>3</span>缩放改为 0.3</button>
    <button type="button" class="orca-step-btn" data-t="21.8"><span>4</span>绕 y 旋转 -90° 竖立</button>
  </div>
</div>
:::

::::

### 6.1 为什么骨牌间距取 $0.2\ \mathrm{m}$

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
    <text x="400" y="232" text-anchor="start" font-size="16" font-weight="600" fill="#ea580c">撞击高 <tspan font-family="Times New Roman, STIXGeneral, serif" font-weight="400" font-size="18">0.30 m</tspan></text>
  </svg>
  <div>
    <p>前一块骨牌绕底边向前倾倒时，顶端扫过半径等于高度 \(H = 0.36\ \mathrm{m}\) 的圆弧。只有间距满足 \(d &lt; H\) 才能碰到下一块。</p>
    <p>取 \(d = 0.2\ \mathrm{m}\) 时，撞击点落在下一块 \(0.30\ \mathrm{m}\) 高的中上部，既稳健又省力。</p>
  </div>
</div>

### 6.2 一键载入 12 块布局、运行与复位

理解单个物体的变换后，直接载入实测布局 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts)，点击运行并选 **`Empty Loop Simulation`**，点击停止即可无损复位：

::::{tab-set}

:::{tab-item} ① 载入 12 块布局文件
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-layout.jpg">
      <source src="../_static/media/op-layout.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>文件 → 打开布局</button>
    <button type="button" class="orca-step-btn" data-t="1.8"><span>2</span>选中布局 JSON</button>
    <button type="button" class="orca-step-btn" data-t="4.8"><span>3</span>弹窗确认切换</button>
    <button type="button" class="orca-step-btn" data-t="8.8"><span>4</span>铺开 12 块完整赛道</button>
  </div>
</div>
:::

:::{tab-item} ② 运行仿真与停止复位
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-run.jpg">
      <source src="../_static/media/op-run.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>点绿色运行按钮</button>
    <button type="button" class="orca-step-btn" data-t="3.6"><span>2</span>选 Empty Loop 启动</button>
    <button type="button" class="orca-step-btn" data-t="12.8"><span>3</span>观察 12 块全倒</button>
    <button type="button" class="orca-step-btn" data-t="22.0"><span>4</span>点停止无损复位</button>
  </div>
</div>
:::

::::

## 7. 物理参数怎么调：步进演示与两组对照

选中物体后，默认只显示顶层变换属性。按下面两步展开底层的**碰撞体（Collider）**，就能直接改密度、碰撞开关与摩擦系数：

<div class="orca-step-shots">
  <div class="orca-step-card">
    <div class="orca-step-head">第 1 步｜点击顶部工具栏「递归显示」图标，点开底部「碰撞体」</div>
    <img src="../_static/media/props-step1.png" alt="点击顶部工具栏递归显示并展开底部碰撞体">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head">第 2 步｜修改 <code>density</code>、<code>contype</code> 与 <code>Friction x</code></div>
    <img src="../_static/media/props-step2.png" alt="高亮标出密度、碰撞开关与摩擦系数第一项">
  </div>
</div>

切换下方标签看两段全宽实录操作动画：

::::{tab-set}

:::{tab-item} ① 展开碰撞体修改密度（density）
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-density.jpg">
      <source src="../_static/media/op-density.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>选中目标小球</button>
    <button type="button" class="orca-step-btn" data-t="4.2"><span>2</span>点工具栏「递归显示」</button>
    <button type="button" class="orca-step-btn" data-t="7.2"><span>3</span>滚到底部点开碰撞体</button>
    <button type="button" class="orca-step-btn" data-t="12.5"><span>4</span>将 density 改为 2</button>
  </div>
</div>
:::

:::{tab-item} ② 同时修改地板与骨牌摩擦（Friction x）
<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/op-friction.jpg">
      <source src="../_static/media/op-friction.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>选中铺设的地板</button>
    <button type="button" class="orca-step-btn" data-t="2.2"><span>2</span>展开碰撞体找 Friction</button>
    <button type="button" class="orca-step-btn" data-t="9.0"><span>3</span>将 Friction x 改为 0.05</button>
  </div>
</div>
:::

::::

### 7.1 对照实验一：小球太轻为何推不动重骨牌

将 12 块骨牌密度调至 `5000`（每块重 $6.48\ \mathrm{kg}$），单块翻倒需抬高重心 $\Delta h = 2.5\ \mathrm{mm}$，门槛能量 $E_{\min} = mg\Delta h \approx 0.16\ \mathrm{J}$。$1.41\ \mathrm{kg}$ 默认球坡底动能 $3.9\ \mathrm{J}$ 轻松全倒；$0.028\ \mathrm{kg}$ 轻球仅 $0.077\ \mathrm{J}$，撞上即弹回：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">\(1.41\ \mathrm{kg}\) 小球（\(3.9\ \mathrm{J} \ge 0.16\ \mathrm{J}\)）｜推倒全部骨牌</div>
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

### 7.2 对照实验二：地面太滑为何整排漂移不翻倒

两物体接触时默认取较大摩擦系数，因此需**同时改地板与骨牌的 `Friction x`**（也可直接载入 `level-01/layouts/domino-ice-scene.json`）。推力作用在 $h = 0.15\ \mathrm{m}$ 处时，先翻倒而非先打滑的条件为 $\mu > t / (2h) = 0.2$：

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

<div class="orca-note">
  <p><strong>把这节课连回 Real2Sim2Real：</strong>真实的瓷砖、地毯与灰尘会让脚底摩擦在 \(0.3\) 到 \(1.0\) 之间剧烈波动。到了中级与高级课，我们正是把质量与摩擦做成<strong>域随机化</strong>，逼着神经网络学会适应物理偏差。</p>
</div>

## 8. 进阶练习：16 块骨牌 90° 转弯赛道

在直排赛道基础上升级为 **16 块骨牌 90° 转弯链**（实测参考布局：[`level-01/layouts/domino-turn-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts)）：

- **排布结构**：前段直排 5 块 + 半径 $R = 0.8\ \mathrm{m}$ 圆弧段 6 块 + 后段直排 5 块。
- **转角与间距**：圆弧段每块比前一块多绕 $z$ 轴旋转 $15^\circ$，相邻间距保持 $d = 0.2\ \mathrm{m}$。
- **对比验证**：默认摩擦下一次全倒；地板与骨牌摩擦同降至 $\mu = 0.05$ 时观察成排打滑。

<div class="orca-video" style="max-width:780px;">
  <video controls muted loop playsinline preload="metadata">
    <source src="../_static/media/turn.mp4" type="video/mp4">
  </video>
</div>

## 9. 常见问题

:::{dropdown} 点击运行后小球悬在空中不动
- **原因**：启动弹窗里误选了「无仿真程序（手动启动）」，未启动物理主循环。
- **处理**：停止后重新点击运行，在弹窗中选中 **`Empty Loop Simulation`**。
:::

:::{dropdown} 只改了骨牌摩擦到 0.05，骨牌依然翻倒不打滑
- **原因**：两物体接触取摩擦系数较大值，地板仍为默认高摩擦。
- **处理**：铺设地板并将**地板与骨牌的 `Friction x` 同时改为 `0.05`**。
:::

:::{dropdown} 属性栏里找不到 density 和 Friction
- **原因**：选中了顶层节点，未开启递归显示展开底部的碰撞体（Collider）层级。
- **处理**：点击顶部工具栏的 **递归显示** 图标展开子级列表，滚到底部点开 **碰撞体** 即可修改。
:::

:::{dropdown} 转弯骨牌链在弯道中途断掉
- **原因**：相邻块偏转角过大（如超过 $25^\circ$）或间距大于骨牌高度 $H$。
- **处理**：保持圆弧半径约 $0.8\ \mathrm{m}$、每块转角增量 $15^\circ$、间距 $d = 0.2\ \mathrm{m}$。
:::
