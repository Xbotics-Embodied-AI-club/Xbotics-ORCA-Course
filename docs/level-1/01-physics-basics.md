# 入门 01：物理仿真基础操作

**零基础、不买真机、不用写一行代码**：只要有一台带 NVIDIA 独显的普通电脑，就能在免费物理仿真器 ORCA Lab 里跑出机器人世界。这节课先用直观的画面和实数讲清物理仿真为什么越来越重要、学完今天和整套 12 课分别能带走哪些实实在在的作品，再带你亲手搭出第一条滚球撞骨牌赛道。

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>在自己电脑上跑通免费仿真器与 39 个云端 3D 资产</li>
      <li>12 块直排与 16 块转弯骨牌赛道（场景配置文件与录屏）</li>
      <li>看懂步长、碰撞外壳、重量与摩擦 4 个底层物理开关</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>零基础先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>无需机器人与编程基础（有经验可直跳入门 02）</li>
      <li>已按 <a href="../setup.html">环境安装</a> 一行 <code>uv sync</code> 装好 ORCA Lab 26.11.1</li>
      <li>已注册 <a href="https://simassets.orca3d.cn/">simassets.orca3d.cn</a> 免费开发者账号</li>
    </ul>
  </div>
</div>

## 1. 一台普通电脑里，现在能跑出什么

下面这段 32 秒画面全部在一台独显电脑的 ORCA 物理仿真器里实时算出来，没有任何预录动画：

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/hero-poster.jpg">
    <source src="../_static/media/hero-showcase.mp4" type="video/mp4">
  </video>
</div>

拆开来看，今天一台配备 RTX 4060 以上显卡的电脑，已经能把机器人最核心的三类物理场景全部跑起来：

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

## 2. 未来是什么趋势：为什么机器人都在仿真里练

ChatGPT 一类大语言模型能快速成熟，是因为互联网上本来就免费存着海量人类文字。机器人走进现实世界面对的却是另一件事：**互联网上没有教机器人「动手做事」的物理数据**。

拿一只纸杯该用多大劲才不会捏扁、踩在湿瓷砖上怎么迈脚才不会摔倒，靠读网页学不会，只能靠在物理世界里反复试错。如果只靠真机一台一台去采、去摔，会撞上三道硬门槛：

<div class="orca-grid-3">
  <div class="orca-metric-card">
    <span class="orca-kicker">采数据太慢</span>
    <span class="orca-metric-old">真机手把手示范：一天约 50–100 次</span>
    <span class="orca-metric-new">单卡仿真并行：速度高两个数量级</span>
    <p>一张显卡能同时开上百个一模一样的虚拟考场，脚本 24 小时不停录动作，产量翻上百倍。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">真机摔不起</span>
    <span class="orca-metric-old">真机摔一次：坏电机、停机修几天</span>
    <span class="orca-metric-new">仿真零损耗：按一下立刻重来</span>
    <p>机器人学走路前期会摔上万次，仿真把真机一年摔不完的跟头压缩到一小时里零成本练完。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">测试难对比</span>
    <span class="orca-metric-old">真机换灯光换地板，结果忽高忽低</span>
    <span class="orca-metric-new">随机化训练 + 20 组固定考题打分</span>
    <p>训练时自动随机换光照、重量和地面滑度，评测时用 20 组相同考题客观对比算法有没有变强。</p>
  </div>
</div>

2025–2026 年，全球机器人实验室和主流具身赛事（双足行走、双臂分拣、电力巡检）都把研发主线集中到了同一条路：**Real2Sim2Real**（把真实场景搬进仿真里大规模练好，再把本领带回真机）。

<div class="orca-stage" style="border-bottom:none; padding-top:0.5rem;">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/r2s2r-sim.jpg">
      <source src="../_static/media/r2s2r-sim.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">Real2Sim2Real 研发主线</span>
    <h3>先把真实世界搬进电脑练熟，再回现实</h3>
    <ul class="orca-stage-list">
      <li><strong>1. Real → Sim</strong>：按真实尺寸、重量和摩擦建出虚拟场景与机器人</li>
      <li><strong>2. Sim 规模训练</strong>：成百上千场景并行试错、自动采数据、固定考题评测</li>
      <li><strong>3. Sim → Real</strong>：在各种随机扰动下练稳后，再把策略部署到实体机器</li>
    </ul>
  </div>
</div>

## 3. 学完能带走什么：今天 + 整套 12 课的具体收获

很多同学最关心两件事：**今天花一小时能做出什么？整套 12 课学完手里能留下哪些具体作品？**

### 3.1 今天这 1 节课（60 分钟）立刻带走 3 样东西

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">学习成果 ① · 跑通平台</span>
      <span class="orca-card-title">本地 ORCA Lab + 39 个免费 3D 资产</span>
      <p>完成账号登录、免费资产包订阅和同步，以后做任何仿真场景都能直接拖资产开干。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">学习成果 ② · 第一个可运行作品</span>
      <span class="orca-card-title">12 块直排 + 16 块 90° 转弯骨牌赛道</span>
      <p>亲手搭出并保存完整的赛道场景配置文件与一次全倒演示录屏，随时打开重放。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">学习成果 ③ · 底层物理直觉</span>
      <span class="orca-card-title">排查仿真穿模、推不动、打滑的方法</span>
      <p>用 3 组对照实验看清步长、碰撞体、质量和摩擦系数怎样左右结果，遇到仿真异常知道往哪查。</p>
    </div>
  </div>
</div>

### 3.2 整套 12 课学完，具体带走 4 套可运行工程

全套 12 节课按「零代码入门 → 控制双足走路 → 训练双臂抓放 → AI 自动搭景与评测」四级递进，每一级都有明确的文件交付和落地用途（视频预览见 [课程总览](../curriculum.md)）：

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
          <li>30 行 Python 键盘实时控球与一键复位控制脚本</li>
          <li>自制双红纹保龄球瓶 3D 道具（含缩放与碰撞配置）</li>
          <li>独立搭场景、调参数、脚本控物与导入外部模型能力</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="中级 MicroDuck 并行强化学习训练">
    <div class="orca-card-body">
      <span class="orca-kicker">第 2 件作品 · 中级 01–03（双足控制与强化学习）</span>
      <span class="orca-card-title">MicroDuck 复杂地形自主行走策略</span>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>14 关节控制脚本与刚度阻尼跟踪曲线对比图</li>
          <li>斜坡、粗糙地面与低摩擦地形及相机姿态采集脚本</li>
          <li>能在复杂地形稳走 10 秒以上的强化学习策略权重</li>
          <li>从手动调参到改奖励训策略的完整流程，可作毕设基线</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面操作闭环">
    <div class="orca-card-body">
      <span class="orca-kicker">第 3 件作品 · 高级 01–03（双臂操作与模仿学习）</span>
      <span class="orca-card-title">双臂药品分拣模仿学习闭环与提分报告</span>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>免 VR 脚本自动采集并清洗的 ≥50 条双臂分拣数据集</li>
          <li>纯实时看图执行的模仿学习（ACT）策略（附 VLA/导航）</li>
          <li>20 组固定考题的成功率对比表与失败归因报告</li>
          <li>跑通算法岗常用的采数、训练与评测闭环，可写入简历</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="orca-card">
    <img src="../_static/media/l4_scene_tabletop.jpg" alt="特色课 AI 智能体多物体桌面造景">
    <div class="orca-card-body">
      <span class="orca-kicker">第 4 件作品 · 特色 01–03（前沿工具与多物理场）</span>
      <span class="orca-card-title">AI 自动搭景、自动评测与底层物理扩展</span>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>自然语言 AI 搭 8 物体桌面并修穿模的对比报告（MCP）</li>
          <li>无人值守连跑 10 轮自动打分的评测模板（Harness）</li>
          <li>柔体叠衣、流体倒水对照或自写热传导/电磁求解器</li>
          <li>具备批量造景、持续回归评测与非刚体物理开发起点</li>
        </ul>
      </div>
    </div>
  </div>
</div>

### 3.3 不同目标的学员，怎么把这些作品用起来

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">求职与转行</span>
      <span class="orca-card-title">面试直接打开作品跑给面试官看</span>
      <p>4 套 GitHub 工程覆盖物理建模、强化学习行走、模仿学习抓放与 20 题量化评测，直接对应具身算法与仿真工程师的常见岗位要求。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">高校学生与毕设</span>
      <span class="orca-card-title">零设备费搭好论文与毕设基线</span>
      <p>不用等实验室采购几十万实体机器人，在自己的独显电脑上就能直接做双足控制、双臂抓放与对照实验，代码和视频全部可复现。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">准备参加机器人竞赛</span>
      <span class="orca-card-title">直接套用采数、造景与打分模板</span>
      <p>把免 VR 脚本批量采数、固定考题自动评测和 AI 辅助造景直接搬进比赛项目，把精力集中在改策略和拉高成功率上。</p>
    </div>
  </div>
</div>

<div class="orca-note">
  <p>前面看到的双足行走、双臂抓放听起来复杂，底层其实都跑在四个最基本的物理规则上：<strong>时间步长、碰撞外壳、重量与摩擦力</strong>。接下来不写代码，直接用一条滚球撞骨牌赛道把它们亲手跑明白。</p>
</div>

## 4. 仿真器怎样让物体「动起来」

物理仿真器就像拍高速电影：把连续流动的时间切成极小的碎片，每一小片叫一个**物理步长 $\Delta t$**。在 ORCA Lab 里，默认每一步只有 $\Delta t = 0.001\ \mathrm{s}$（千分之一秒，每秒算 1000 步），每算完 20 步才在屏幕上刷新 1 帧画面：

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

小球从坡顶滚下并推倒全部 12 块骨牌，眼睛看起来只有 $2.6\ \mathrm{s}$，后台其实连续算了 **2600 步**。每走一小步 $\Delta t$，引擎都按固定四步算出每个物体的新位置：

<div class="orca-flow">
  <div class="orca-flow-step"><strong>① 看谁碰到了谁</strong>检查哪些物体表面接触</div>
  <div class="orca-flow-step"><strong>② 算清接触力</strong>算出支撑、碰撞与摩擦力</div>
  <div class="orca-flow-step"><strong>③ 算出新速度</strong>按受力更新物体速度 \(v\)</div>
  <div class="orca-flow-step"><strong>④ 挪到新位置</strong>向前推进一小步 \(\Delta t\)</div>
</div>

位置更新用的就是中学里的「路程 = 速度 × 时间」：

$$
x_{k+1} = x_k + v_{k+1}\,\Delta t
$$

例如小球此刻速度 $v = 1.0\ \mathrm{m/s}$、步长 $\Delta t = 0.001\ \mathrm{s}$，这一步就会向前挪动 $1.0 \times 0.001 = 0.001\ \mathrm{m}$（1 毫米），连着算几千步就成了流畅的滚动。

### 4.1 看得见的「皮肤」≠ 算碰撞的「隐形外壳」

初学者最常困惑的问题是「两个物体明明碰上了，为什么会穿过去」。这是因为仿真器给每个物体配了两层分开的形状：

- **外观网格（Visual Mesh）**：像穿在身上的皮肤，只管屏幕显示好不好看。
- **物理碰撞体（Collider）**：像套在外面的隐形硬壳，专门用来算会不会挡住别的物体。

把小球的碰撞开关（`contype`）改成 `0`，相当于拆掉隐形外壳：眼睛依然看得见小球，它却会直接穿过斜坡掉下去：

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

打开 ORCA Lab 26.11.1 后，界面上一共六个常用区域，记住它们的位置就能顺手操作：

<div class="orca-fig">
  <img src="../_static/media/ui-zones.jpg" alt="ORCA Lab 26.11.1 界面六大功能分区标注">
</div>

<div class="orca-legend-6">
  <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">1</span><div><strong>菜单栏</strong>：打开布局、同步资产、登录账号</div></div>
  <div class="orca-legend-item"><span class="orca-badge">2</span><div><strong>大纲</strong>：查看并选中场景里的每个物体</div></div>
  <div class="orca-legend-item"><span class="orca-badge">3</span><div><strong>三维视口</strong>：拖拽物体、旋转缩放观察视角</div></div>
  <div class="orca-legend-item"><span class="orca-badge">4</span><div><strong>属性栏</strong>：修改位置、大小、重量与摩擦</div></div>
  <div class="orca-legend-item"><span class="orca-badge">5</span><div><strong>资产栏</strong>：搜现成 3D 物体、点「打开资产库」</div></div>
  <div class="orca-legend-item"><span class="orca-badge orca-badge-hot">6</span><div><strong>运行 / 停止</strong>：启动仿真与一键回到初始位置</div></div>
</div>

先免费订阅云端资产包「新手实例库配套资产」，再同步到本地软件里，就能拿到斜坡、小球和骨牌等 39 个基础物体：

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

## 6. 零代码搭建骨牌赛道

用免费包里的斜坡、小球和浅蓝色长方块，可以拼出下面这条滚球骨牌赛道：

<div class="orca-fig">
  <img src="../_static/media/scene.jpg" alt="小球、坡道与 12 块骨牌目标场景">
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>小球</strong>半径 \(r = 0.15\ \mathrm{m}\)，重 \(1.41\ \mathrm{kg}\)</div>
  <div class="orca-spec-item"><strong>坡道</strong>坡顶高 \(0.28\ \mathrm{m}\)，缩放 \(0.03\)</div>
  <div class="orca-spec-item"><strong>12 块骨牌</strong>高 \(H = 0.36\ \mathrm{m}\)，厚 \(t = 0.06\ \mathrm{m}\)，间距 \(d = 0.2\ \mathrm{m}\)</div>
</div>

ORCA Lab 默认用米作长度单位，$x$ 轴沿赛道向前、$y$ 轴向左、$z$ 轴垂直向上（比如 $z = 0.43$ 表示物体中心离地面 $43\ \mathrm{cm}$）。从底部资产栏依次拖入视口，在右侧 **属性 → 变换** 填入下表数值：

| 物体 | 资产关键词 | 统一缩放 | 旋转（$x, y, z$） | 位置（$x, y, z$） |
| --- | --- | --- | --- | --- |
| **坡道** | `smooth_slope` | `0.03` | `(0, 0, 180°)` | `(1.16, -0.9, 0)` |
| **小球** | `sphere_usda` | `1.0` | `(0, 0, 0)` | `(-1.35, 0, 0.43)` |
| **首块骨牌** | 浅蓝色长方体块 | `0.3` | `(0, -90°, 0)` | `(0.66, 0, 0.181)` |

熟悉界面后照上表填数即可，初次操作可按下面指引分步完成：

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
    <p>前一块骨牌向前倾倒时，顶端会划出一段半径等于自身高度 \(H = 0.36\ \mathrm{m}\) 的圆弧。两块距离必须小于身高（\(d &lt; H\)），前一块才够得着下一块。</p>
    <p>间距取 \(d = 0.2\ \mathrm{m}\) 时，刚好撞在下一块 \(0.30\ \mathrm{m}\) 高的中上部，既不容易碰空，推倒又最省力。</p>
  </div>
</div>

### 6.2 载入 12 块完整布局、运行与复位

学会摆单个物体后，直接打开仓库里排好的 12 块骨牌场景配置文件 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts)，点运行选 **`Empty Loop Simulation`**，点停止即可一键回到开局状态：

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

## 7. 调节重量与摩擦：两组直观对照实验

选中物体后，右侧属性栏默认只露出位置和大小，展开底层 **碰撞体（Collider）** 即可修改密度（重量）、碰撞开关与摩擦系数：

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

### 7.1 重量对照：小球太轻为何推不动重骨牌

把 12 块骨牌的密度调到 `5000` 后，每块重达 $6.48\ \mathrm{kg}$。要推倒这样一块重骨牌，必须把它的重心抬高 $\Delta h = 2.5\ \mathrm{mm}$，至少需要 $E_{\min} = mg\Delta h \approx 0.16\ \mathrm{J}$ 的撞击能量。默认 $1.41\ \mathrm{kg}$ 的球滚到坡底带了 $3.9\ \mathrm{J}$ 能量，轻松全倒；把小球密度改小成 $0.028\ \mathrm{kg}$ 的「乒乓球」后，能量只剩 $0.077\ \mathrm{J}$，撞上就被弹回：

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

### 7.2 摩擦对照：地面太滑为何整排骨牌漂移不倒

推一块立着的骨牌时，脚底得有足够摩擦力「扒住地面」，它才会往前翻倒；地面像冰面一样滑时，整排骨牌来不及翻，直接一起向前平移滑走。

仿真器计算两物体接触摩擦时默认取较大值，因此要**同时把地板和骨牌的 `Friction x` 改低**（也可直接载入 `level-01/layouts/domino-ice-scene.json`）。推力打在 $h = 0.15\ \mathrm{m}$ 高处时，先翻倒而非先打滑的临界条件是 $\mu > t / (2h) = 0.2$：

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
  <p>现实里瓷砖、地毯和灰尘会让脚底摩擦系数在 \(0.3\) 到 \(1.0\) 之间波动。后面中级和高级课训练机器人时，我们会刻意在仿真里随机变换物体重量和地面滑度（域随机化），让机器人提前适应各种地面。</p>
</div>

## 8. 挑战任务：16 块骨牌 90° 转弯赛道

把直排赛道升级成 **16 块骨牌 90° 转弯链**（参考布局：[`level-01/layouts/domino-turn-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts)）：

- **排布结构**：前段直排 5 块 + 半径 $R = 0.8\ \mathrm{m}$ 圆弧段 6 块 + 后段直排 5 块。
- **转角与间距**：圆弧段每块比前一块多绕 $z$ 轴旋转 $15^\circ$，相邻间距保持 $d = 0.2\ \mathrm{m}$。
- **交付与验收**：默认摩擦下一次推倒全部 16 块骨牌，再将地板与骨牌摩擦同降至 $\mu = 0.05$ 复现整排打滑；保存场景配置文件与运行录屏。

<div class="orca-video" style="max-width:780px;">
  <video controls muted loop playsinline preload="metadata">
    <source src="../_static/media/turn.mp4" type="video/mp4">
  </video>
</div>

## 9. 常见问题

:::{dropdown} 点击运行后小球悬在空中不动
- **原因**：启动弹窗里选了「无仿真程序（手动启动）」，还没有启动物理时钟。
- **处理**：停止后重新点击运行，在弹窗中选中 **`Empty Loop Simulation`**。
:::

:::{dropdown} 只改了骨牌摩擦到 0.05，骨牌依然翻倒不打滑
- **原因**：两物体接触默认取较大摩擦系数，地板还是默认高摩擦。
- **处理**：铺设地板并将**地板与骨牌的 `Friction x` 同时改为 `0.05`**。
:::

:::{dropdown} 属性栏里找不到 density 和 Friction
- **原因**：选中了物体顶层，还没有展开底部的碰撞体层级。
- **处理**：点击顶部工具栏的 **递归显示** 图标展开子级列表，滚到底部点开 **碰撞体** 修改。
:::

:::{dropdown} 转弯骨牌链在弯道中途断掉
- **原因**：相邻块偏转角过大（超过 $25^\circ$）或间距大于骨牌高度 $H$。
- **处理**：保持圆弧半径约 $0.8\ \mathrm{m}$、每块转角增量 $15^\circ$、间距 $d = 0.2\ \mathrm{m}$。
:::
