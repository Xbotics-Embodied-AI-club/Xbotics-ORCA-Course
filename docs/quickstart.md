# 10 分钟 Quick Start

载入一条预制的滚球骨牌赛道，运行仿真，再改两个物体的密度，观察同一颗小球从推倒整排骨牌变成撞上就弹回。全程在界面里操作，不写代码。

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>预计耗时</strong>10 分钟，共 5 步</div>
  <div class="orca-spec-item"><strong>前置准备</strong>已按 <a href="setup.html">环境安装</a> 完成资产订阅、<code>uv sync</code> 与首次同步</div>
  <div class="orca-spec-item"><strong>体验效果</strong>修改小球与骨牌的密度，直接看到碰撞结果的变化</div>
</div>

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="_static/media/opening-poster.jpg">
    <source src="_static/media/opening.mp4" type="video/mp4">
  </video>
</div>

画面是本页即将体验的 12 块直排滚球骨牌赛道，按下面 5 步即可在本地复现并完成密度对照。

## 1. 五步操作

| 步骤 | 用时 | 操作 | 完成标志 |
| --- | --- | --- | --- |
| **第 1 步** | 1 分钟 | 打开 ORCA Lab，认识视口、大纲与属性栏 | 视口显示棋盘格地面 |
| **第 2 步** | 2 分钟 | 载入 `level-01/layouts/domino-scene.json` | 大纲列出小球、坡道与 12 块骨牌 |
| **第 3 步** | 1 分钟 | 点击绿色运行按钮 | 小球滚下，骨牌依次倒下 |
| **第 4 步** | 3 分钟 | 修改密度后再次运行 | 轻球撞上首块骨牌后弹回 |
| **第 5 步** | 3 分钟 | 停止复位，另存为自己的场景 | `my-works/` 里多出 `my-domino.json` |

### 第 1 步：打开软件，认识界面区域

打开终端，进入安装时下载的 `Xbotics-ORCA-Course` 文件夹，运行 `uv run orcalab`。界面按操作环节分成三组：顶部控制（① 菜单栏、⑥ 运行 / 停止）、场景与视口（② 大纲、③ 三维视口）、资产与属性（⑤ 资产栏、④ 属性栏）。快速体验只需用到大纲、三维视口、属性栏与运行按钮。

<div class="orca-fig">
  <img src="_static/media/ui-zones.jpg" alt="ORCA Lab 26.11.1 界面区域分布：顶部菜单与运行控制、左侧大纲、中间三维视口、右侧属性栏与底部资产栏">
</div>

### 第 2 步：载入骨牌场景

ORCA Lab 菜单里的「布局」就是场景配置文件，扩展名是 `.json`。点击 **文件 → 打开布局**，在课程仓库中选择 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)。弹窗询问是否保存当前场景时，选择「放弃修改」。

<div class="orca-step-shots orca-step-shots-1610">
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">选中 <code>domino-scene.json</code> 并打开</span></div>
    <img src="_static/media/steps/op-layout-2.jpg" alt="在文件选择窗口中选中 level-01/layouts/domino-scene.json 并打开" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">视口铺开 12 块骨牌赛道</span></div>
    <img src="_static/media/steps/op-layout-4.jpg" alt="大纲与视口完整显示 12 块骨牌赛道" loading="lazy">
  </div>
</div>

### 第 3 步：运行仿真

点击右上角的绿色运行按钮，在弹窗中选择 **`Empty Loop Simulation`** 并启动。小球沿斜坡滚落，依次推倒 12 块骨牌。

<div class="orca-step-shots orca-step-shots-1610">
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">选择 Empty Loop Simulation</span></div>
    <img src="_static/media/steps/op-run-2.jpg" alt="在弹窗中选中 Empty Loop Simulation 并点击启动" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">小球推倒 12 块骨牌</span></div>
    <img src="_static/media/steps/op-run-3.jpg" alt="仿真运行后小球沿坡滚落并依次推倒 12 块骨牌" loading="lazy">
  </div>
</div>

### 第 4 步：修改密度，对比碰撞结果

:::{admonition} 修改物理参数前请先停止仿真
:class: warning

仿真运行中修改属性不会写回初始状态。每次调整 `density` 之前，先点击右上角停止按钮，让小球与骨牌回到初始位置。
:::

按顺序修改两个物体，观察两次运行的差别，数值填好后按 `Enter` 生效：

1. 在大纲中选中第一块骨牌 `domino_01`，点击工具栏最右侧两张重叠方块的图标 **递归显示**，在属性栏底部展开 **碰撞体**，将 `density` 从默认的 `50` 改为 `5000`。
2. 运行一次。默认小球重 1.41 kg，仍能推倒这块重骨牌，并带动其余 11 块依次倒下。
3. 停止后选中小球 `ball`，用同样的方法将 `density` 从 `100` 改为 `2`，小球只剩 0.028 kg。
4. 再次运行，小球撞上第一块骨牌后弹回，全部 12 块骨牌保持直立。

<div class="orca-step-shots">
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点工具栏「递归显示」，展开「碰撞体」</span></div>
    <img src="_static/media/props-step1.png" alt="点击顶部工具栏递归显示并展开底部碰撞体" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">找到 <code>density</code> 修改密度参数</span></div>
    <img src="_static/media/props-step2.png" alt="碰撞体中依次标出 density、conaffinity 与 contype、Friction x" loading="lazy">
  </div>
</div>

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">小球 1.41 kg｜推倒全部骨牌</div>
    <video controls muted loop playsinline preload="metadata" poster="_static/media/mass-heavy-ball-poster.jpg">
      <source src="_static/media/mass-heavy-ball.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">小球 0.028 kg｜撞上首块后弹回</div>
    <video controls muted loop playsinline preload="metadata" poster="_static/media/mass-light-ball-poster.jpg">
      <source src="_static/media/mass-light-ball.mp4" type="video/mp4">
    </video>
  </div>
</div>

:::{admonition} 为什么只需修改第一块骨牌的密度？
:class: hint

默认场景中骨牌密度为 `50`，即便把小球密度降到 `2` 仍会推倒它。将第一块骨牌 `domino_01` 调至 `5000` 后，推倒它所需的最小能量提高到约 0.16 J：默认重球带来 3.9 J，能顺利推倒并触发整排连锁反应；轻球只有 0.077 J，撞上就弹回。
:::

:::{dropdown} 继续尝试：修改摩擦（Friction x）
:icon: beaker
打开 [`level-01/layouts/domino-ice-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-ice-scene.json)，这个场景在骨牌下面铺了一块可以编辑的地板 `ice`。两个物体接触时，仿真器取两者中较大的摩擦系数，因此要把地板和 12 块骨牌的 `Friction x` 都改为 `0.05`，一共 13 处。再次运行，整排骨牌站着滑到地板边缘才倒下。完整步骤见 [入门 01 第 3.7 节](level-1/01-physics-basics.md)。

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">Friction x = 0.5｜骨牌翻倒</div>
    <video controls muted loop playsinline preload="metadata" poster="_static/media/fric-05-poster.jpg">
      <source src="_static/media/fric-05.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">Friction x = 0.05｜整排滑走</div>
    <video controls muted loop playsinline preload="metadata" poster="_static/media/fric-005-poster.jpg">
      <source src="_static/media/fric-005.mp4" type="video/mp4">
    </video>
  </div>
</div>
:::

### 第 5 步：复位并保存自己的场景

点击停止按钮，小球与骨牌回到初始位置。然后点击 **文件 → 另存为**，把位置换到安装时新建的 `my-works/` 文件夹，文件名改为 `my-domino.json` 后保存；课程自带的 `domino-scene.json` 保持原样。以后点击 **文件 → 打开布局** 就能再次载入自己的场景。

## 2. 下一步学什么

<div class="orca-flow-4">
  <div class="orca-flow-card">
    <span class="orca-kicker">入门 01</span>
    <h3>从零搭建这个场景</h3>
    <p>亲手搭出斜坡与 90° 转弯赛道，理解物理步进与核心参数。</p>
    <a class="orca-entry-link" href="level-1/01-physics-basics.html">学习入门 01 →</a>
  </div>
  <div class="orca-flow-card">
    <span class="orca-kicker">入门 02</span>
    <h3>用 Python 控制小球</h3>
    <p>接入 OrcaGym 接口，用键盘实时控球并实现一键复位。</p>
    <a class="orca-entry-link" href="level-1/02-script-control.html">学习入门 02 →</a>
  </div>
  <div class="orca-flow-card">
    <span class="orca-kicker">中级 · 需熟悉 Python 与基础仿真</span>
    <h3>体验双足机器人运动控制</h3>
    <p>围绕 14 自由度双足机器人 MicroDuck，学习关节 PD 控制、多传感观测与策略训练。</p>
    <a class="orca-entry-link" href="routes/level-2.html">查看中级路线 →</a>
  </div>
  <div class="orca-flow-card">
    <span class="orca-kicker">项目作品库</span>
    <h3>查看更多仿真作品</h3>
    <p>浏览骨牌闯关、双足运动、双臂操作与多物理场演示。</p>
    <a class="orca-entry-link" href="projects.html">浏览作品 →</a>
  </div>
</div>
