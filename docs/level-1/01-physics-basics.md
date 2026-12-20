# 入门 01：物理仿真基础操作

<div class="orca-meta">
  <div><strong>课程定位</strong>：面向 C 端开发者的首节公开直播课（60 分钟 · 零代码入门）</div>
  <div><strong>节奏配比</strong>：前半程 <strong>32 分钟（53%）</strong> 趋势与课程吸引力 + 后半程 <strong>28 分钟</strong> 零代码动手</div>
  <div><strong>前置条件</strong>：装好 ORCA Lab 26.11.1 并登录账号（见 <a href="../overview/setup.html">环境准备</a>），无需编程与力学基础</div>
  <div><strong>本课产出</strong>：亲手搭出滚球撞 12 块骨牌赛道、完成 3 组物理对照、挑战 16 块 90° 转弯赛道</div>
</div>

<div class="orca-actions" style="margin-top:0; margin-bottom:1.4rem;">
  <a class="orca-btn orca-btn-primary" href="../_static/slides/ORCA-Lab-入门01-物理仿真基础操作.pdf" target="_blank" rel="noopener">下载本课完整课件 PDF（31 页）</a>
  <a class="orca-btn orca-btn-secondary" href="https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts" target="_blank" rel="noopener">获取本课实测布局文件（JSON）</a>
</div>

---

## 一、开场大片：一台电脑上的物理仿真能跑出什么？（0–5 分钟）

在讲任何概念之前，先看 32 秒真实跑在 ORCA 物理仿真引擎里的画面——从 16 只彩色双足小鸭子同步前滚翻，到大型仓库里成群人形与四足协同、灵巧手精细分拣零件、双臂厨房摆盘、工业电柜按键，再到颗粒流体与软体形变：

<div class="orca-video-wrap">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/hero-poster.jpg">
    <source src="../_static/media/hero-showcase.mp4" type="video/mp4">
  </video>
  <div class="orca-video-caption">ORCA 物理仿真能力集锦（32 秒无水印版）：运动群控 · 灵巧与双臂操作 · 颗粒流体与软体多物理场</div>
</div>

这 32 秒背后其实是具身智能仿真里最核心的三类能力——**一台装了免费 ORCA Lab 的电脑就能全部跑起来**：

<div class="orca-grid-3">
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_swarm.jpg" alt="16 只 MicroDuck 多机运动群控">
    <div class="orca-card-body">
      <span class="orca-tag orca-tag-orange">能力 1 · 运动控制</span>
      <h3>多机运动群控</h3>
      <p>16 只双足 MicroDuck 与大型仓库多形态机器人同时受力、平衡、迈步与翻滚，每一帧都由刚体动力学实时算出。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dexterous_sort.jpg" alt="灵巧手与双臂操作">
    <div class="orca-card-body">
      <span class="orca-tag orca-tag-purple">能力 2 · 灵巧操作</span>
      <h3>灵巧手与双臂协同</h3>
      <p>精准处理指尖接触、夹爪摩擦与多物体堆叠，覆盖桌面分拣、厨房摆盘与工业电柜按键等复杂任务。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_multiphys_fluid.jpg" alt="沙粒流体与软体多物理场">
    <div class="orca-card-body">
      <span class="orca-tag orca-tag-blue">能力 3 · 多物理场</span>
      <h3>刚体、流体与软体耦合</h3>
      <p>不止算硬邦邦的方块，还能把刚体与沙粒颗粒、流体倒水、衣物柔体放进同一套物理引擎中实时交互。</p>
    </div>
  </div>
</div>

---

## 二、未来是什么趋势？为什么全行业都在押注 Real2Sim2Real？（5–15 分钟）

如果你关注最近两年的具身智能与人形机器人赛道，会发现所有头部团队都在做同一件事：**把训练场搬进物理仿真器**。原因非常现实——只靠真机硬采、硬训，已经撞上了三堵绕不过去的墙：

| 维度 | 纯真机开发面临的现实瓶颈 | 物理仿真（Real2Sim2Real）带来的范式反转 |
| --- | --- | --- |
| **数据与效率** | 工程师穿戴遥操作设备单机逐条采集，一天最多几百条轨迹，远远喂不饱 VLA 与大模型 | 同一场景并行开启成百上千个虚拟环境，自动化脚本与合成数据实现百倍级提速 |
| **安全与成本** | 强化学习前期机器人会摔倒上万次，真机一次撞击维修动辄数万元、停机数天 | 碰撞零损耗，策略失败后一键瞬间复位，把「真机一年摔不完的跟头」浓缩到一小时内练完 |
| **泛化与复现** | 换个桌子高度、地面变滑、灯光变化，真机策略立刻掉点；实验条件难以精确复现 | 在仿真里自由随机化质量、摩擦、光照与物体位姿，且用固定随机种子量化评测每一次改动 |

<div class="orca-hook-box">
  <p><strong>一句话看透行业趋势：</strong>未来具身智能的研发流水线是 <strong>Real（真实场景与物理规律）→ Sim（高保真数字训练场低成本批量炼丹）→ Real（验证通过后部署落地）</strong>。而策略能否真正用得住，最底层的决定因素只有一条——<strong>你对物理建模、碰撞接触与物理参数的掌控够不够准</strong>。</p>
</div>

---

## 三、学这门课有什么用？12 课真作品提前剧透（15–28 分钟）

这门课不是「听完就忘的概念科普」，而是**每一级都让你亲手做出一件能演示、能复现、能放进简历或项目里的硬核仿真作品**：

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="../_static/media/l1_domino_turn.jpg" alt="入门级 16 块骨牌 90 度转弯赛道">
    <div class="orca-card-body">
      <span class="orca-tag orca-tag-green">入门 3 课作品</span>
      <h3>滚球骨牌闯关赛道（零代码 → 键盘控球 → 自导模型）</h3>
      <p>今天先零代码搭出 12 块骨牌赛道并挑战 90° 转弯；下两节接上 Python 键盘绕障与外部三维模型导入，打通物理仿真全部基本功。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="中级 MicroDuck 并行强化学习训练">
    <div class="orca-card-body">
      <span class="orca-tag orca-tag-orange">中级 3 课作品</span>
      <h3>MicroDuck 复杂地形强化学习行走策略</h3>
      <p>从 14 自由度 PD 关节控制学起，搭建斜坡、粗糙地面与低摩擦区多传感观测，走通外部并行 RL 训练并回到 ORCA Lab 做高保真闭环回放。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面操作闭环">
    <div class="orca-card-body">
      <span class="orca-tag orca-tag-purple">高级 3 课作品</span>
      <h3>双臂药品分拣端到端模仿学习与评测报告</h3>
      <p>免 VR 脚本化批量采数并清洗坏轨迹，训练纯实时观测闭环 ACT 策略，用固定 20 种子跑量化评测并按四象限归因把成功率提上去。</p>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_scene_tabletop.jpg" alt="特色课 AI 智能体多物体桌面造景">
    <div class="orca-card-body">
      <span class="orca-tag orca-tag-blue">特色 3 课作品</span>
      <h3>AI 智能体自动造景 + 自动评测 + 自研求解器</h3>
      <p>用自然语言驱动内置 MCP 智能体自动摆出物理合理的交互工作台，搭无人值守回归评测框架，体验多物理场并手写热传导/电磁求解器。</p>
    </div>
  </div>
</div>

### 对不同学习者，学完直接能拿去做什么？

- <strong>高校学生（本科 / 研究生）</strong>：零设备费搭建自己的具身智能实验环境，直接将双足 RL 行走或双臂 ACT 分拣改造成课程大作业、毕业设计或科研实验基线。
- **软件 / AI 工程师转具身**：补齐「物理引擎 + 机器人控制 + 仿真数据管线 + 闭环量化评测」四块工程拼图，拿出一套完整的 GitHub 作品集。
- **具身竞赛与研发团队**：直接复用这套标准化环境、免 VR 脚本数采、20 种子自动评测与 MCP 造景工具链，大幅压缩备赛与算法迭代周期。

---

## 四、3 分钟看懂仿真器怎样「算得像真的」（28–32 分钟）

看完了整套课的大图景，现在回到最根本的问题：<strong>仿真器里的球为什么会顺着斜坡滚下来、撞倒一整排骨牌？</strong>

仿真器并不是预先播放一段动画，而是把连续时间切成极小的**物理步长 $\Delta t$**，每一步按牛顿力学实时推演下一刻的状态：

$$
x_{k+1} = x_k + v_{k+1}\,\Delta t
$$

在 ORCA Lab 的默认物理循环中，$\Delta t = 0.001\ \mathrm{s}$（每秒精确计算 1000 步），每 20 步刷新 1 帧画面（50 帧/秒）。小球从坡顶滚下并推倒 12 块骨牌全程 2.6 秒，后台实际连续算了 **2600 步**。

<figure class="orca-fig">
  <img src="../_static/media/fig-step-4frames.jpg" alt="小球滚坡推倒骨牌四帧推进与步长公式">
  <figcaption>图 1：物理步长（Δt = 0.001 s）推进过程——从松手（k = 0）到撞击第一块骨牌（k = 1300）</figcaption>
</figure>

每推进这 0.001 秒，仿真器内部固定完成四件事：**① 检测碰撞**（哪些物体几何发生接触）→ **② 求解接触力**（算出支持力、挤压与摩擦力）→ **③ 更新速度与位置** → **④ 时间前进 $\Delta t$**。

### 一个初学者最容易踩误区的核心概念：外观网格 ≠ 物理碰撞体

在物理引擎里，同一个小球实际由两套独立几何组成：<strong>外观网格（Visual Mesh）</strong>只管你在屏幕上看到什么颜色和形状；<strong>物理碰撞体（Collider）</strong>才真正参与接触力计算。把小球的碰撞体关掉后，小球依然清晰可见，却会直接穿过斜坡掉下去：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head orca-head-ok">默认开启碰撞｜沿坡滚下推倒 12 块骨牌</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/opening.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">小球与坡道碰撞体发生接触，产生支持力与摩擦力沿坡滚落。</div>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head orca-head-warn">关闭碰撞开关（contype = 0）｜小球直接穿坡下落</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/no-collision.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">外观网格仍在渲染，但没有碰撞体计算接触力，重力直接把球拉穿坡面。</div>
  </div>
</div>

---

## 五、零代码动手实操：搭出你的第一条骨牌赛道（32–52 分钟）

下面正式进入动手环节，全程**不写一行代码**，在 ORCA Lab 26.11.1 中完成免费资产订阅、赛道搭建、一键运行复位与物理参数对照。

### 步骤 1：认识界面分区并同步免费资产包

打开 ORCA Lab，先记住六个核心区域：**顶部菜单栏**（打开布局、同步资产）、**左侧大纲**（管理场景内所有物体）、**中央视口**（三维交互预览）、**右侧属性栏**（调变换与物理参数）、**底部资产栏**（拖入三维资产）以及**右上角运行/停止按钮**。

<figure class="orca-fig">
  <img src="../_static/media/fig-ui-6zones.jpg" alt="ORCA Lab 26.11.1 界面六大分区标注">
  <figcaption>图 2：ORCA Lab 26.11.1 编辑器六大功能分区</figcaption>
</figure>

1. 点击底部资产栏绿色按钮 **打开资产库**（或浏览器打开 `simassets.orca3d.cn`）。
2. 将筛选类型切换为 **资产包**，搜索 **新手实例库配套资产**（共 39 个基础物理资产，约 738 MB），点击免费订阅。
3. 回到 ORCA Lab，点击菜单栏 **资产 → 同步资产**，等待右下角出现「资产同步：已完成」，即可在底部资产栏直接看到全部 39 个基础物理资产。

### 步骤 2：搭出「坡道 + 小球 + 12 块骨牌」赛道

本课只用免费包里的三种基础资产（斜坡、小球、浅蓝色长方块），就能拼出完整赛道：

<figure class="orca-fig">
  <img src="../_static/media/fig-scene-dims.jpg" alt="目标场景与小球、坡道、12块骨牌尺寸布局">
  <figcaption>图 3：目标场景几何规格——小球半径 0.15 m（1.41 kg），坡顶高 0.28 m，12 块骨牌高 0.36 m、间距 0.2 m</figcaption>
</figure>

按以下参数依次将物体从底部资产栏拖入视口，并在右侧 **属性 → 变换** 中填入数值：

| 物体 | 资产筛选关键词 | 统一缩放 | 旋转（x, y, z） | 位置（x, y, z） | 物理要点 |
| --- | --- | --- | --- | --- | --- |
| **坡道** | 坡度（`smooth_slope`） | `0.03` | `(0, 0, 180°)` | `(1.16, -0.9, 0)` | 高的一端朝向小球起点 |
| **小球** | `sphere_usda` | `1.0` | `(0, 0, 0)` | `(-1.35, 0, 0.43)` | 球心比坡面高出一个半径（0.15 m），避免初始穿模 |
| **第一块骨牌** | 浅蓝色长方体块 | `0.3` | `(0, -90°, 0)` | `(0.66, 0, 0.181)` | 绕 $y$ 轴立起，形成高 $H=0.36\ \mathrm{m}$、厚 $t=0.06\ \mathrm{m}$ 的骨牌 |

#### 为什么骨牌间距必须设为 0.2 m？

前一块骨牌绕底边向前倾倒时，顶端划出一条半径等于骨牌高度 $H = 0.36\ \mathrm{m}$ 的圆弧。只有当相邻间距 $d < H$ 时，前一块倒下才碰得到下一块；本场景取 $d = 0.2\ \mathrm{m}$，撞击点落在下一块骨牌 $0.30\ \mathrm{m}$ 高的中上部，既稳健又省力：

<figure class="orca-fig">
  <img src="../_static/media/fig-domino-geom.jpg" alt="骨牌间距几何条件 d 小于 H 真比例示意图">
  <figcaption>图 4：骨牌链传递的几何条件 d &lt; H（d = 0.2 m，撞击点高 0.30 m）</figcaption>
</figure>

### 步骤 3：一键载入完整布局、运行与自动复位

亲手摆完第一块骨牌理解坐标变换后，无需手工重复摆剩余 11 块——直接载入课程配套的 12 块完整布局文件 `level-01/layouts/domino-scene.json`：

::::{tab-set}

:::{tab-item} Ubuntu / Windows 通用操作
1. 点击顶部菜单 **文件 → 打开布局**，选择仓库内的 `level-01/layouts/domino-scene.json`。
2. 点击右上角绿色 <strong>运行（▶）</strong> 按钮，在弹窗中选择默认自带的 **`Empty Loop Simulation`** 并启动。
3. 观察小球在 1.3 秒内滚下斜坡撞上第一块骨牌、再经 1.3 秒推倒全部 12 块骨牌。
4. 点击右上角 <strong>停止（■）</strong> 按钮——场景瞬间无损恢复到初始状态，可以零成本反复调参重测。
:::

::::

---

## 六、物理参数怎样决定运动结果？（52–57 分钟）

在右侧属性栏将搜索下拉框切换为 **递归显示**，选中物体下方的 <strong>碰撞体（Collider）</strong>，即可直接调节最关键的四个物理参数：<strong>密度（density）</strong>、<strong>质量（mass）</strong>、<strong>碰撞开关（contype）</strong> 与 <strong>摩擦系数（Friction 第一项）</strong>。

<figure class="orca-fig">
  <img src="../_static/media/fig-physics-props.jpg" alt="ORCA Lab 属性栏递归显示选中碰撞体并定位密度、质量、碰撞开关与摩擦系数">
  <figcaption>图 5：打开「递归显示」定位碰撞体，直接修改密度、碰撞开关与摩擦系数</figcaption>
</figure>

### 对照实验一：小球太轻为什么推不动重骨牌？

将 12 块骨牌的密度统一调大至 `5000`（每块重 $6.48\ \mathrm{kg}$），再分别测试两种质量的小球：

- 重骨牌绕底棱翻倒时，重心至少需抬高 $\Delta h = 2.5\ \mathrm{mm}$，翻倒能量门槛为 $E_{\min} = mg\Delta h \approx 0.16\ \mathrm{J}$。
- 默认小球（密度 `100`，质量 $1.41\ \mathrm{kg}$）滚到坡底带来约 **$3.9\ \mathrm{J}$** 动能（门槛的 24 倍），轻松推倒全部 12 块；
- 轻球（密度 `2`，质量 $0.028\ \mathrm{kg}$）仅带来 **$0.077\ \mathrm{J}$** 动能（不到门槛一半），撞上重骨牌后直接弹回！

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head orca-head-ok">1.41 kg 小球（3.9 J ≥ 门槛 0.16 J）｜轻松全倒</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/mass-heavy-ball.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">小球能量远超翻倒门槛，完整触发 12 块重骨牌链式倒塌。</div>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head orca-head-warn">0.028 kg 轻球（0.077 J &lt; 门槛）｜撞上直接弹回</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/mass-light-ball.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">轻球无法把重骨牌重心抬过底棱，碰撞后弹回、骨牌纹丝不动。</div>
  </div>
</div>

### 对照实验二：地面太滑为什么整排漂移而不翻倒？

在刚体接触计算中，两个物体接触时**默认取两者摩擦系数的较大值**，因此需将**地板与骨牌的 Friction 第一项同时修改**。当水平推力作用在高度 $h = 0.15\ \mathrm{m}$ 处时，骨牌「先翻倒而非先打滑」的静摩擦门槛为：

$$
\mu > \frac{t}{2h} = \frac{0.06}{2 \times 0.15} = 0.2
$$

- 当 $\mu = 0.5 > 0.2$：骨牌底部被静摩擦力牢牢卡住，推力形成翻倒力矩，顺次翻倒；
- 当 $\mu = 0.05 < 0.2$：底部先失去抓地力，整排骨牌像在冰面上一样被推着平移滑走！（可直接载入 `level-01/layouts/domino-ice-scene.json` 复现）

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head orca-head-ok">摩擦系数 μ = 0.5（&gt; 0.2）｜底部抓地，顺次翻倒</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/fric-05.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">足够大的底部静摩擦提供支点，驱动骨牌绕底棱翻转。</div>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head orca-head-warn">摩擦系数 μ = 0.05（&lt; 0.2）｜底部打滑，整排漂移</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/fric-005.mp4" type="video/mp4">
    </video>
    <div class="orca-compare-foot">地板与骨牌摩擦同降至 0.05 后，底部失抓导致整排向前滑移。</div>
  </div>
</div>

```{admonition} 从骨牌回到具身智能：为什么这一步至关重要？
:class: note
真实世界里地砖、地毯、灰尘都会让机器人脚底摩擦发生明显偏移。在中级与高级课中，我们正是通过理解这些物理参数并在仿真中对质量、摩擦做<strong>域随机化（Domain Randomization）</strong>，让策略面对真实环境偏差依然稳健。
```

---

## 七、课后挑战与常见失败复盘（57–60 分钟）

### 课后挑战：闯关赛道第一关（16 块骨牌 90° 转弯链）

在 12 块直排赛道的基础上，将赛道升级为 **16 块骨牌的 90° 转弯骨牌链**，并测试低摩擦下的漂移对照：

- **几何排布提示**：前段直排 5 块 + 半径 $0.8\ \mathrm{m}$ 圆弧段 6 块（每块比上一块多绕 $z$ 轴旋转 $15^\circ$）+ 后段直排 5 块。
- **过关标准**：默认摩擦下小球滚落一次推倒全部 16 块骨牌；铺地板并将摩擦调至 `0.05` 时出现成排打滑现象。
- **参考布局**：`level-01/layouts/domino-turn-scene.json`（已在 ORCA Lab 26.11.1 实测一次全倒）。

<div class="orca-video-wrap" style="max-width:760px;">
  <video controls muted loop playsinline preload="metadata">
    <source src="../_static/media/turn.mp4" type="video/mp4">
  </video>
  <div class="orca-video-caption">课后挑战参考效果：16 块骨牌 90° 转弯一次全倒</div>
</div>

### 常见失败与复盘

:::{dropdown} 现象：点击右上角运行后，小球悬在空中纹丝不动
- **可能原因**：在启动弹窗里误选了「无仿真程序（手动启动）」，没有启动物理主循环。
- **怎么查**：点击停止，重新点击运行并在弹窗中明确选中 **`Empty Loop Simulation`** 后再启动。
:::

:::{dropdown} 现象：只改了骨牌的摩擦系数到 0.05，骨牌依然原地翻倒没有打滑
- **可能原因**：两物体接触时物理引擎取两者摩擦系数的较大值，地板仍保持较高的默认摩擦。
- **怎么查**：按步骤先铺设一块地板并选中地板的碰撞体，将**地板与骨牌的 Friction 第一项同时改为 `0.05`** 再运行。
:::

:::{dropdown} 现象：属性栏里找不到 density 和 Friction 参数
- **可能原因**：选中了物体的顶层节点（只显示变换），未展开到下方的碰撞体（Collider）层级。
- **怎么查**：在属性栏顶部把过滤选项切换为 **递归显示**，向下滚动找到带 **碰撞体** 图标的分组即可修改。
:::

:::{dropdown} 现象：转弯骨牌链在拐弯处突然断掉，后半段没有倒
- **可能原因**：相邻骨牌偏转角过大（例如每块转 $30^\circ$）或间距超过骨牌高度，导致倒下方向偏离下一块骨牌中心。
- **怎么查**：将弯道半径保持在 $0.8\ \mathrm{m}$ 左右、每块相对上一块增量控制在 $15^\circ$ 且间距保持 $0.2\ \mathrm{m}$。
:::

---

**下一讲预告**：进入 [入门 02：仿真程序与脚本控制](02-script-control.md)——在同一条骨牌赛道上撤掉斜坡、摆入障碍物，用 Python 接管仿真循环，亲手写出键盘控球绕障脚本！
