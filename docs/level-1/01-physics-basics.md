# 入门 01：物理仿真基础操作

一台装了免费 ORCA Lab 的独显电脑，就能直接跑双足群控、双臂分拣和流体耦合。这节课先带你弄清物理 AI 为何向仿真集中、12 节课分别能做出什么作品，再零代码搭出第一条滚球骨牌赛道。

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习目标</strong>
    <ul>
      <li>理解物理步长 \(\Delta t\)、刚体接触与碰撞体分离机制</li>
      <li>完成免费资产包订阅同步、零代码搭建 12 块骨牌赛道</li>
      <li>通过质量与摩擦对照实验验证物理参数对结果的影响</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>零仿真基础可学（已有仿真经验可跳至入门 02 或中级）</li>
      <li>已按 <a href="../setup.html">环境安装</a> 用 <code>uv sync</code> 装好 ORCA Lab 26.11.1</li>
      <li>已注册 <a href="https://simassets.orca3d.cn/">simassets.orca3d.cn</a> 免费账号（承接中级双足）</li>
    </ul>
  </div>
</div>

## 1. 一台电脑里正在发生什么

下面这段 32 秒实录全部运行在 ORCA 物理仿真引擎中，覆盖双足群控、双臂操作与多物理场交互。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/hero-poster.jpg">
    <source src="../_static/media/hero-showcase.mp4" type="video/mp4">
  </video>
</div>

一台配备 RTX 4060 以上显卡的普通电脑，即可运行具身智能最常见的三类物理场景：

<div class="orca-grid-3">
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-ducks.jpg">
      <source src="../_static/media/case-ducks.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">运动控制</span>
      <span class="orca-card-title">16 只双足小鸭子群体前滚翻</span>
      <p>16 台双足机器人同屏蹬地翻转与落地缓冲，每一帧接触力都由刚体动力学实时计算。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-manip.jpg">
      <source src="../_static/media/case-manip.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">灵巧操作</span>
      <span class="orca-card-title">双臂厨房摆盘与灵巧手分拣</span>
      <p>引擎精确求解指尖摩擦与夹爪接触，支撑多物体抓取与桌面协同操作。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/case-multiphys.jpg">
      <source src="../_static/media/case-multiphys.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">多物理场</span>
      <span class="orca-card-title">刚体、颗粒流体与软体耦合</span>
      <p>数万颗沙粒、液体和软体与刚体同场耦合，实时计算形变与流动。</p>
    </div>
  </div>
</div>

## 2. 未来是什么趋势：物理 AI 为何押注仿真

大语言模型靠互联网上万亿级现成文本起步，具身智能走进现实世界面对的却是另一件事：互联网上没有物理交互数据。

机器人拿起纸杯该用多大力、踩到湿瓷砖怎样保持平衡，靠爬网页学不会，只能在物理交互里反复试错。只靠真机采集和训练，行业卡在三道硬门槛上：

<div class="orca-grid-3">
  <div class="orca-metric-card">
    <span class="orca-kicker">数据规模</span>
    <span class="orca-metric-old">真机遥操作：50–100 条轨迹 / 天</span>
    <span class="orca-metric-new">单卡百倍并行采数</span>
    <p>一张显卡同时运行上百个平行场景，脚本全天自动合成多视角轨迹，产量提升两个数量级。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">试错成本</span>
    <span class="orca-metric-old">真机摔倒：舵机损坏、停机维修数天</span>
    <span class="orca-metric-new">零损耗一键复位</span>
    <p>强化学习前期机器人会摔倒上万次，仿真把真机一年的试错压缩到一小时内零成本跑完。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">评测复现</span>
    <span class="orca-metric-old">真机测试：换光换地波动大、难复现</span>
    <span class="orca-metric-new">域随机化 + 20 种子评测</span>
    <p>随机化质量、摩擦与光照条件，再用 20 组固定随机种子直接衡量每次策略改动是否提分。</p>
  </div>
</div>

2025–2026 年，头部机器人实验室和具身赛事（双足运控、双臂分拣、电力巡检）都集中到了同一条研发路线：**Real2Sim2Real**。

<div class="orca-stage" style="border-bottom:none; padding-top:0.5rem;">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/r2s2r-sim.jpg">
      <source src="../_static/media/r2s2r-sim.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">Real2Sim2Real 研发主线</span>
    <h3>仿真成为具身智能训练与验证主战场</h3>
    <ul class="orca-stage-list">
      <li><strong>1. Real → Sim</strong>：按真实尺寸与物理参数建立场景和机器人</li>
      <li><strong>2. Sim 规模训练</strong>：并行 RL、脚本批量采数与固定种子评测</li>
      <li><strong>3. Sim → Real</strong>：在域随机化中跑稳后再迁移部署</li>
    </ul>
  </div>
</div>

## 3. 学这个有什么用：12 课总体路线与作品

掌握物理仿真可以直接落地到求职、科研和竞赛三个方向：

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">求职与转行</span>
      <span class="orca-card-title">对齐具身算法岗高频工程要求</span>
      <p>覆盖物理建模、RL 训练验证、模仿学习数据管线与 20 种子归因，学完带走 4 套可运行 GitHub 工程。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">高校科研与毕设</span>
      <span class="orca-card-title">零硬件费用搭建实验基线</span>
      <p>用个人独显电脑与 ORCA Lab 免费资产库，就能直接跑双足运控、双臂操作与对照实验。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">具身仿真竞赛</span>
      <span class="orca-card-title">复用标准化采数与评测工具链</span>
      <p>直接套用免 VR 脚本采数、固定种子自动评测模板与 MCP 自动造景，把时间花在策略改进上。</p>
    </div>
  </div>
</div>

整套 12 节课从零代码建立物理直觉起步，逐步过渡到独立完成机器人控制、模仿学习与评测，再对接科研实验和具身赛事。全课分为四个阶段，每一级产出一件可运行作品（完整视频演示见 [课程总览](../curriculum.md)）：

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="../_static/media/l1_domino_turn.jpg" alt="入门级 16 块骨牌 90 度转弯赛道">
    <div class="orca-card-body">
      <span class="orca-kicker">入门 01–03 · 物理仿真基础</span>
      <span class="orca-card-title">滚球骨牌闯关赛道</span>
      <p>01 零代码物理对照 → 02 Python 键盘控球绕障 → 03 自导 USD 保龄球瓶通关复位。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="中级 MicroDuck 并行强化学习训练">
    <div class="orca-card-body">
      <span class="orca-kicker">中级 01–03 · 机器人控制与学习</span>
      <span class="orca-card-title">MicroDuck 复杂地形行走策略</span>
      <p>01 14 自由度 PD 调优 → 02 斜坡与低摩擦多传感 → 03 并行 RL 训练与 ORCA Lab 闭环回放。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面操作闭环">
    <div class="orca-card-body">
      <span class="orca-kicker">高级 01–03 · 具身智能应用开发</span>
      <span class="orca-card-title">双臂药品分拣 ACT 闭环与提分报告</span>
      <p>01 免 VR 采集清洗 ≥50 条轨迹 → 02 ACT 实时闭环与 VLA/VLN 选修 → 03 20 种子归因复测。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_scene_tabletop.jpg" alt="特色课 AI 智能体多物体桌面造景">
    <div class="orca-card-body">
      <span class="orca-kicker">特色 01–03 · 前沿专题（按需选学）</span>
      <span class="orca-card-title">AI 造景 + Harness 评测 + 多物理场</span>
      <p>01 MCP 自然语言造景纠偏 · 02 Harness 多变体自动评测 · 03 柔体流体对照与自研求解器。</p>
    </div>
  </div>
</div>

<div class="orca-note">
  <p>很多策略在仿真里成功率很高，换个环境就失效，常见根源在最底层的四个物理量：<strong>时间步长、碰撞体、质量与摩擦系数</strong>。下面不写一行代码，直接用一条滚球骨牌赛道把它们跑明白。</p>
</div>

## 4. 仿真器怎样推进物理时间

物理引擎把连续时间切成离散的**物理步长 $\Delta t$**。在 ORCA Lab 默认循环中，$\Delta t = 0.001\ \mathrm{s}$（每秒计算 1000 步），每计算 20 步刷新 1 帧画面：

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

小球从坡顶滚下并推倒全部 12 块骨牌耗时 $2.6\ \mathrm{s}$，后台连续求解了 **2600 步**。每推进一个 $\Delta t$，引擎顺序完成四步，并按 $x_{k+1} = x_k + v_{k+1}\,\Delta t$ 更新刚体位置：

<div class="orca-flow">
  <div class="orca-flow-step"><strong>① 检测碰撞</strong>判断哪些几何体发生接触</div>
  <div class="orca-flow-step"><strong>② 求解接触力</strong>算出支持力、挤压与摩擦</div>
  <div class="orca-flow-step"><strong>③ 更新速度</strong>按牛顿定律更新速度 \(v\)</div>
  <div class="orca-flow-step"><strong>④ 推进位置</strong>算出新位置并前进 \(\Delta t\)</div>
</div>

### 4.1 外观网格与物理碰撞体分离

同一个物体在仿真器里有两套分开的几何：<strong>外观网格（Visual Mesh）</strong>负责屏幕渲染，<strong>物理碰撞体（Collider）</strong>负责接触受力。将小球碰撞开关设为 `contype = 0` 后，画面上仍然能看见小球，它却会直接穿过坡道下落：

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

## 5. 界面分区与免费资产同步

启动 ORCA Lab 26.11.1 后，主界面分为六个区域：

<div class="orca-fig">
  <img src="../_static/media/ui-zones.jpg" alt="ORCA Lab 26.11.1 界面六大功能分区标注">
</div>

<div class="orca-legend-6">
  <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">1</span><div><strong>菜单栏</strong>：打开布局、同步资产、登录账号</div></div>
  <div class="orca-legend-item"><span class="orca-badge">2</span><div><strong>大纲</strong>：查看与选中场景内全部物体</div></div>
  <div class="orca-legend-item"><span class="orca-badge">3</span><div><strong>三维视口</strong>：实时预览、拖拽与旋转视角</div></div>
  <div class="orca-legend-item"><span class="orca-badge">4</span><div><strong>属性栏</strong>：调节物体变换与碰撞体参数</div></div>
  <div class="orca-legend-item"><span class="orca-badge">5</span><div><strong>资产栏</strong>：搜索资产、点击「打开资产库」</div></div>
  <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">6</span><div><strong>运行 / 停止</strong>：启动仿真与瞬时复位</div></div>
</div>

按下面两步订阅免费资产包「新手实例库配套资产」并同步到本地：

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

免费包中的斜坡、小球和浅蓝色长方块可以拼出目标赛道：

<div class="orca-fig">
  <img src="../_static/media/scene.jpg" alt="小球、坡道与 12 块骨牌目标场景">
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>小球</strong>半径 \(r = 0.15\ \mathrm{m}\)，质量 \(1.41\ \mathrm{kg}\)</div>
  <div class="orca-spec-item"><strong>坡道</strong>坡顶高 \(0.28\ \mathrm{m}\)，统一缩放 \(0.03\)</div>
  <div class="orca-spec-item"><strong>12 块骨牌</strong>高 \(H = 0.36\ \mathrm{m}\)，厚 \(t = 0.06\ \mathrm{m}\)，间距 \(d = 0.2\ \mathrm{m}\)</div>
</div>

依次从底部资产栏拖入视口，在右侧 **属性 → 变换** 中填入下表参数：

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
    <p>前一块骨牌绕底边向前倾倒时，顶端扫过半径等于高度 \(H = 0.36\ \mathrm{m}\) 的圆弧。间距满足 \(d &lt; H\) 才能碰到下一块。</p>
    <p>取 \(d = 0.2\ \mathrm{m}\) 时，撞击点落在下一块 \(0.30\ \mathrm{m}\) 高的中上部，既稳健又省力。</p>
  </div>
</div>

### 6.2 载入 12 块布局、运行与复位

载入课程布局 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts)，点击运行并选择 **`Empty Loop Simulation`**，点击停止后全部物体无损复位：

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

## 7. 调节物理参数与两组对照实验

选中物体后默认只显示顶层变换属性。展开底层的**碰撞体（Collider）**，即可修改密度、碰撞开关与摩擦系数：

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

### 7.1 质量对照：轻球为何推不动重骨牌

将 12 块骨牌密度调至 `5000`（每块重 $6.48\ \mathrm{kg}$），单块翻倒需抬高重心 $\Delta h = 2.5\ \mathrm{mm}$，门槛能量 $E_{\min} = mg\Delta h \approx 0.16\ \mathrm{J}$。$1.41\ \mathrm{kg}$ 默认球坡底动能 $3.9\ \mathrm{J}$，足以推倒整排骨牌；$0.028\ \mathrm{kg}$ 轻球仅 $0.077\ \mathrm{J}$，撞上即弹回：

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

### 7.2 摩擦对照：地面太滑为何整排漂移

两物体接触时默认取较大摩擦系数，需要**同时改地板与骨牌的 `Friction x`**（也可直接载入 `level-01/layouts/domino-ice-scene.json`）。推力作用在 $h = 0.15\ \mathrm{m}$ 处时，先翻倒而非先打滑的条件为 $\mu > t / (2h) = 0.2$：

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
  <p>真实场景里的瓷砖、地毯和灰尘会让脚底摩擦系数在 \(0.3\) 到 \(1.0\) 之间波动。中级与高级课中的<strong>域随机化</strong>，正是通过随机化质量与摩擦参数，让策略适应物理偏差。</p>
</div>

## 8. 挑战任务：16 块骨牌 90° 转弯赛道

在直排赛道基础上搭建 **16 块骨牌 90° 转弯链**（参考布局：[`level-01/layouts/domino-turn-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts)）：

- **排布结构**：前段直排 5 块 + 半径 $R = 0.8\ \mathrm{m}$ 圆弧段 6 块 + 后段直排 5 块。
- **转角与间距**：圆弧段每块比前一块多绕 $z$ 轴旋转 $15^\circ$，相邻间距保持 $d = 0.2\ \mathrm{m}$。
- **交付与验收**：默认摩擦下一次推倒全部 16 块骨牌，再将地板与骨牌摩擦同降至 $\mu = 0.05$ 复现整排打滑；保存赛道布局 JSON 与运行录屏。

<div class="orca-video" style="max-width:780px;">
  <video controls muted loop playsinline preload="metadata">
    <source src="../_static/media/turn.mp4" type="video/mp4">
  </video>
</div>

## 9. 常见问题

:::{dropdown} 点击运行后小球悬在空中不动
- **原因**：启动弹窗里选了「无仿真程序（手动启动）」，未启动物理主循环。
- **处理**：停止后重新点击运行，在弹窗中选中 **`Empty Loop Simulation`**。
:::

:::{dropdown} 只改了骨牌摩擦到 0.05，骨牌依然翻倒不打滑
- **原因**：两物体接触取摩擦系数较大值，地板仍为默认高摩擦。
- **处理**：铺设地板并将**地板与骨牌的 `Friction x` 同时改为 `0.05`**。
:::

:::{dropdown} 属性栏里找不到 density 和 Friction
- **原因**：选中了顶层节点，未开启递归显示展开底部的碰撞体层级。
- **处理**：点击顶部工具栏的 **递归显示** 图标展开子级列表，滚到底部点开 **碰撞体** 修改。
:::

:::{dropdown} 转弯骨牌链在弯道中途断掉
- **原因**：相邻块偏转角过大（超过 $25^\circ$）或间距大于骨牌高度 $H$。
- **处理**：保持圆弧半径约 $0.8\ \mathrm{m}$、每块转角增量 $15^\circ$、间距 $d = 0.2\ \mathrm{m}$。
:::
