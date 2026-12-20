# 入门 01：物理仿真基础操作

本课是整套课程的第一节，零代码上手。前半部分用真实仿真案例讲清具身智能的行业趋势与全套 12 课作品全景；后半部分带你在 ORCA Lab 26.11.1 中亲手搭出滚球骨牌赛道，并通过 3 组对照实验建立物理参数直觉。

<div class="orca-actions" style="margin-top:0; margin-bottom:1.5rem;">
  <a class="orca-btn orca-btn-primary" href="../_static/slides/ORCA-Lab-入门01-物理仿真基础操作.pdf" target="_blank" rel="noopener">下载本课课件 PDF（31 页）</a>
  <a class="orca-btn orca-btn-secondary" href="https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts" target="_blank" rel="noopener">获取本课实测布局（JSON）</a>
</div>

## 开场演示

先看 32 秒真实跑在 ORCA 物理仿真引擎里的画面：16 只双足小鸭子前滚翻、仓库多机协同、灵巧手分拣、双臂摆盘、电柜按键，以及颗粒流体与软体形变。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/hero-poster.jpg">
    <source src="../_static/media/hero-showcase.mp4" type="video/mp4">
  </video>
  <div class="orca-caption">ORCA 物理仿真能力集锦（32 秒）：多机运动 · 灵巧与双臂操作 · 颗粒流体与软体</div>
</div>

这 32 秒覆盖了物理仿真最核心的三类能力，全部可在一台装有 ORCA Lab 的电脑上运行：

<div class="orca-grid-3">
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_swarm.jpg" alt="16 只 MicroDuck 多机运动群控">
    <div class="orca-card-body">
      <span class="orca-kicker">能力 1</span>
      <span class="orca-card-title">多机运动群控</span>
      <p>多台双足、四足与人形机器人同时受力、平衡与翻滚，每一帧由刚体动力学实时算出。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dexterous_sort.jpg" alt="灵巧手与双臂操作">
    <div class="orca-card-body">
      <span class="orca-kicker">能力 2</span>
      <span class="orca-card-title">灵巧手与双臂操作</span>
      <p>精细求解指尖接触、夹爪摩擦与物体堆叠，支撑分拣、摆盘与工业按钮等桌面任务。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_multiphys_fluid.jpg" alt="沙粒流体与软体多物理场">
    <div class="orca-card-body">
      <span class="orca-kicker">能力 3</span>
      <span class="orca-card-title">刚体与多物理场耦合</span>
      <p>把刚体、沙粒颗粒、流体倒水与衣物柔体放进同一引擎，实时计算复杂交互。</p>
    </div>
  </div>
</div>

## 行业趋势：Real2Sim2Real

为什么全球具身智能团队都在把研发搬进物理仿真器？只靠真机硬采、硬训，绕不开三堵墙：

| 瓶颈 | 纯真机开发 | 物理仿真（Real2Sim2Real） |
| --- | --- | --- |
| **数据规模** | 人工遥操作逐条采数，日产仅数百条 | 上百环境并行采集与合成，提速百倍 |
| **试错成本** | 摔倒撞击维修昂贵，硬件停机周期长 | 碰撞零损耗，一键复位反复训练 |
| **泛化评测** | 换光照或地面即掉点，难以精准复现 | 自由随机化物理参数，固定种子量化评测 |

<div class="orca-note">
  <p><strong>核心趋势：</strong>具身智能正在走向 <strong>Real → Sim → Real</strong> 流水线——把 90% 的试错、数采与验证放在高保真仿真里完成，再部署回现实世界。策略稳不稳，底层取决于你对物理建模、碰撞接触与物理参数的掌控。</p>
</div>

## 全套作品与学习收获

全套 12 课共分四级，每一级都带走一件可演示、可复现的仿真作品：

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="../_static/media/l1_domino_turn.jpg" alt="入门级 16 块骨牌 90 度转弯赛道">
    <div class="orca-card-body">
      <span class="orca-kicker">第一级 · 入门</span>
      <span class="orca-card-title">滚球骨牌闯关赛道</span>
      <p>从零代码搭骨牌到 Python 键盘绕障与外部模型导入，打牢物理仿真基本功。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="中级 MicroDuck 并行强化学习训练">
    <div class="orca-card-body">
      <span class="orca-kicker">第二级 · 中级</span>
      <span class="orca-card-title">MicroDuck 强化学习行走</span>
      <p>14 自由度 PD 控制、组合地形多传感观测，跑通并行 RL 训练与高保真回放。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面操作闭环">
    <div class="orca-card-body">
      <span class="orca-kicker">第三级 · 高级</span>
      <span class="orca-card-title">双臂分拣模仿学习闭环</span>
      <p>脚本批量数采清洗、纯实时闭环 ACT 策略训练，与 20 种子归因提分报告。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_scene_tabletop.jpg" alt="特色课 AI 智能体多物体桌面造景">
    <div class="orca-card-body">
      <span class="orca-kicker">特色课 · 前沿</span>
      <span class="orca-card-title">AI 自动造景与多物理场</span>
      <p>MCP 智能体自然语言造景、自动化评测框架，以及柔体流体与自研求解器。</p>
    </div>
  </div>
</div>

- **高校学生**：零设备费搭好个人实验环境，作品可直接延伸为毕业设计或科研基线。
- **软件 / AI 工程师**：补齐物理引擎、控制、数据管线与量化评测拼图，沉淀可复现项目集。
- **竞赛与研发团队**：直接复用免 VR 脚本数采、20 种子评测模板与 MCP 造景工具链。

## 物理仿真原理

仿真器不是播放预录动画，而是把时间切成极小的**物理步长 $\Delta t$**，每步按牛顿力学推演下一刻状态：

$$
x_{k+1} = x_k + v_{k+1}\,\Delta t
$$

ORCA Lab 默认 $\Delta t = 0.001\ \mathrm{s}$（每秒算 1000 步），每 20 步刷新 1 帧画面。小球滚坡推倒 12 块骨牌全程 2.6 秒，后台实际连续算了 2600 步。

<figure class="orca-fig">
  <img src="../_static/media/fig-step-4frames.jpg" alt="小球滚坡推倒骨牌四帧推进与步长公式">
  <figcaption>图 1：步长 Δt = 0.001 s 的推进过程——从松手（k = 0）到撞击首块骨牌（k = 1300）</figcaption>
</figure>

每一步内部固定执行四步：**检测碰撞 → 求解接触力 → 更新速度与位置 → 时间前进 $\Delta t$**。

### 外观网格 ≠ 物理碰撞体

同一个小球由两套几何组成：<strong>外观网格（Visual Mesh）</strong>决定画面长什么样；<strong>物理碰撞体（Collider）</strong>负责接触受力计算。关掉碰撞体后，小球虽然看得见，却会直接穿坡下落：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">开启碰撞（默认）｜沿坡滚落推倒骨牌</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/opening.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">小球与坡面接触体相互作用，产生支持力沿坡滚落。</div>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">关闭碰撞（contype = 0）｜小球穿坡下落</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/no-collision.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">外观网格仍在渲染，但无接触力计算，重力直接拉穿坡面。</div>
  </div>
</div>

## 界面与免费资产同步

打开 ORCA Lab 26.11.1，先熟悉六个核心工作区：

<figure class="orca-fig">
  <img src="../_static/media/fig-ui-6zones.jpg" alt="ORCA Lab 26.11.1 界面六大分区标注">
  <figcaption>图 2：ORCA Lab 26.11.1 编辑器六大功能分区</figcaption>
</figure>

1. 点击底部资产栏绿色按钮 **打开资产库**（或访问 `simassets.orca3d.cn`）。
2. 将类型切换为 **资产包**，搜索并免费订阅 **新手实例库配套资产**（39 个基础物理资产，约 738 MB）。
3. 回到软件点击顶部 **资产 → 同步资产**，等待右下角提示「资产同步：已完成」。

## 搭建骨牌赛道

本课只用免费包里的三种资产（斜坡、小球、浅蓝色长方块），就能搭出完整赛道：

<figure class="orca-fig">
  <img src="../_static/media/fig-scene-dims.jpg" alt="目标场景与小球、坡道、12块骨牌尺寸布局">
  <figcaption>图 3：场景几何规格——小球半径 0.15 m（1.41 kg），坡顶高 0.28 m，骨牌高 0.36 m、间距 0.2 m</figcaption>
</figure>

依次将物体从底部资产栏拖入视口，在右侧 **属性 → 变换** 中填入以下数值：

| 物体 | 资产关键词 | 统一缩放 | 旋转（x, y, z） | 位置（x, y, z） |
| --- | --- | --- | --- | --- |
| **坡道** | `smooth_slope` | `0.03` | `(0, 0, 180°)` | `(1.16, -0.9, 0)` |
| **小球** | `sphere_usda` | `1.0` | `(0, 0, 0)` | `(-1.35, 0, 0.43)` |
| **首块骨牌** | 浅蓝色长方体块 | `0.3` | `(0, -90°, 0)` | `(0.66, 0, 0.181)` |

### 为什么骨牌间距取 0.2 m

骨牌绕底边倾倒时，顶端扫过半径等于高度 $H = 0.36\ \mathrm{m}$ 的圆弧。只有满足间距 $d < H$ 才能碰到下一块；取 $d = 0.2\ \mathrm{m}$ 时，撞击点落在下一块 $0.30\ \mathrm{m}$ 高的中上部，既稳健又省力：

<figure class="orca-fig">
  <img src="../_static/media/fig-domino-geom.jpg" alt="骨牌间距几何条件 d 小于 H 真比例示意图">
  <figcaption>图 4：骨牌链传递的几何条件 d &lt; H（d = 0.2 m，撞击点高 0.30 m）</figcaption>
</figure>

### 一键载入完整布局并运行

理解坐标变换后，直接载入仓库内实测的 12 块骨牌布局文件运行：

1. 点击顶部菜单 **文件 → 打开布局**，选择 `level-01/layouts/domino-scene.json`。
2. 点击右上角绿色 **运行（▶）**，在弹窗中选择 **`Empty Loop Simulation`** 并启动。
3. 观察小球 1.3 秒滚落撞上首块骨牌，并在 2.6 秒内推倒全部 12 块。
4. 点击 **停止（■）**，场景瞬间无损复位，可零成本反复调参。

## 物理参数对照实验

在右侧属性栏将过滤框切为 **递归显示**，选中物体下方的 **碰撞体（Collider）**，即可修改密度（`density`）、质量（`mass`）、碰撞开关（`contype`）与摩擦系数（`Friction` 第一项）：

<figure class="orca-fig">
  <img src="../_static/media/fig-physics-props.jpg" alt="ORCA Lab 属性栏递归显示定位碰撞体与物理参数">
  <figcaption>图 5：打开「递归显示」定位碰撞体，直接修改密度、碰撞开关与摩擦系数</figcaption>
</figure>

### 实验一：小球太轻为何推不动重骨牌

将 12 块骨牌密度调至 `5000`（每块重 $6.48\ \mathrm{kg}$），单块翻倒需抬高重心 $\Delta h = 2.5\ \mathrm{mm}$，门槛能量 $E_{\min} = mg\Delta h \approx 0.16\ \mathrm{J}$。

- **1.41 kg 默认球（密度 `100`）**：坡底动能约 **$3.9\ \mathrm{J}$**，远超门槛，轻松全倒。
- **0.028 kg 轻球（密度 `2`）**：坡底动能仅 **$0.077\ \mathrm{J}$**，撞击后直接弹回。

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">1.41 kg 小球（3.9 J ≥ 0.16 J）｜推倒全部骨牌</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/mass-heavy-ball.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">动能远超翻倒门槛，完整触发 12 块重骨牌链式倒塌。</div>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">0.028 kg 轻球（0.077 J &lt; 0.16 J）｜撞上弹回</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/mass-light-ball.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">动能不足以把骨牌重心抬过底棱，轻球弹回、骨牌不动。</div>
  </div>
</div>

### 实验二：地面太滑为何整排打滑不翻倒

两物体接触时默认取较大摩擦系数，因此需**同时修改地板与骨牌的 Friction 第一项**。水平推力作用在 $h = 0.15\ \mathrm{m}$ 处时，先翻倒而非先打滑的条件为：

$$
\mu > \frac{t}{2h} = \frac{0.06}{2 \times 0.15} = 0.2
$$

$\mu = 0.5$ 时底部抓地顺次翻倒；同时调低至 $\mu = 0.05$（也可直接载入 `level-01/layouts/domino-ice-scene.json`）时，底部失抓导致整排向前滑移：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">摩擦系数 μ = 0.5（&gt; 0.2）｜底部抓地翻倒</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/fric-05.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">静摩擦力提供支点，驱动骨牌绕底棱依次翻转。</div>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">摩擦系数 μ = 0.05（&lt; 0.2）｜整排打滑漂移</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/fric-005.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">地板与骨牌摩擦同降至 0.05，整排像在冰面上一样滑走。</div>
  </div>
</div>

<div class="orca-note">
  <p><strong>从骨牌到机器人：</strong>真实地面材质变化会让机器人脚底摩擦大幅偏移。后续强化学习与模仿学习中，我们正是对质量、摩擦等参数做<strong>域随机化</strong>，让策略适应环境偏差。</p>
</div>

## 进阶练习：90° 转弯赛道

在直排赛道基础上，升级为 **16 块骨牌的 90° 转弯链**（参考布局 `level-01/layouts/domino-turn-scene.json`）：

- **排布结构**：前段直排 5 块 + 半径 $0.8\ \mathrm{m}$ 圆弧段 6 块 + 后段直排 5 块。
- **转角增量**：圆弧段每块比前一块多绕 $z$ 轴旋转 $15^\circ$，相邻间距保持 $0.2\ \mathrm{m}$。
- **对比验证**：默认摩擦下一次全倒；将地板与骨牌摩擦同调至 `0.05` 观察成排打滑。

<div class="orca-video" style="max-width:760px;">
  <video controls muted loop playsinline preload="metadata">
    <source src="../_static/media/turn.mp4" type="video/mp4">
  </video>
  <div class="orca-caption">参考效果：16 块骨牌 90° 转弯一次全倒</div>
</div>

## 常见问题

:::{dropdown} 点击运行后小球悬在空中不动
- **原因**：启动弹窗里误选了「无仿真程序（手动启动）」，未启动物理主循环。
- **处理**：停止后重新点击运行，在弹窗中选中 **`Empty Loop Simulation`**。
:::

:::{dropdown} 只改了骨牌摩擦到 0.05，骨牌依然翻倒不打滑
- **原因**：两物体接触取摩擦系数较大值，地板仍为默认高摩擦。
- **处理**：铺设地板并将**地板与骨牌的 Friction 第一项同时改为 `0.05`**。
:::

:::{dropdown} 属性栏里找不到 density 和 Friction
- **原因**：选中了顶层节点，未展开到下方的碰撞体（Collider）层级。
- **处理**：将属性栏过滤切换为 **递归显示**，滚动找到碰撞体分组即可修改。
:::

:::{dropdown} 转弯骨牌链在弯道中途断掉
- **原因**：相邻块偏转角过大（如超过 $25^\circ$）或间距大于骨牌高度。
- **处理**：保持圆弧半径约 $0.8\ \mathrm{m}$、每块转角增量 $15^\circ$、间距 $0.2\ \mathrm{m}$。
:::
