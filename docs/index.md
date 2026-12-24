# ORCA Lab 物理 AI 仿真课程

<div class="orca-open-hero">
  <span class="orca-kicker">ORCA Lab 26.11.1 物理 AI 仿真开源课程</span>
  <p class="orca-hero-sub">具备基础电脑操作即可从入门 01 起步，入门 02 起需要入门 Python 基础。课程依托 ORCA Lab 26.11.1 与免费云端资产库，从物理赛道建模逐步推进到双足强化学习控制、双臂视觉模仿学习闭环与多物理场前沿实践。</p>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="setup.html">环境安装与起步</a>
    <a class="orca-btn orca-btn-secondary" href="quickstart.html">10 分钟 Quick Start</a>
    <a class="orca-btn orca-btn-secondary" href="curriculum.html">查看 12 课总览</a>
  </div>
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/hero-poster.jpg">
      <source src="_static/media/hero-showcase.mp4" type="video/mp4">
    </video>
  </div>
</div>

:::{admonition} 课程更新与仓库提示
:class: hint

本课程基于 **ORCA Lab 26.11.1** 与免费云端资产库持续更新。入门 01–03 教程、场景布局与控制脚本已完整开放并可直接复现，中级、高级与特色课正文将随课程进度陆续上线。建议通过 [GitHub 仓库](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course) 获取最新代码与场景文件。
:::

(about-orcalab)=
## 1. 认识 ORCA Lab

<div class="orca-product-intro">
  <div class="orca-intro-card">
    <h3>ORCA Lab 是什么</h3>
    <p>面向个人开发者与科研团队的物理 AI 仿真平台，搭配 Python 接口层 <strong>OrcaGym</strong> 与免费云端 Sim-Ready 资产库使用。</p>
  </div>
  <div class="orca-intro-card">
    <h3>核心多物理场能力</h3>
    <p>同时支持刚体、柔性体、软体、颗粒与流体耦合交互计算，并开放实时求解器接口，满足复杂非刚体仿真需求。</p>
  </div>
  <div class="orca-intro-card">
    <h3>OpenUSD 与免费资产</h3>
    <p>原生兼容 OpenUSD 资产标准并配套海量免费 Sim-Ready 资产库，已有三维模型与开源 USD 资产核对单位与碰撞体后可低成本迁移复用。</p>
  </div>
  <div class="orca-intro-card">
    <h3>学会后能做什么项目</h3>
    <p>双足运控与强化学习、双臂操作与模仿学习、自动化回归评测、科研论文复现，以及高校机器人仿真竞赛。</p>
  </div>
</div>

### 1.1 为什么机器人研发需要物理仿真

大语言模型能从互联网文字中学习，但机器人完成抓取、行走等物理交互，需要接触力、关节力矩、物体质量与地面摩擦等物理反馈。依托 **ORCA Lab** 的高保真物理计算与 **OrcaGym** 接口，开发者可以在部署真机前低成本、可复现地完成研发验证：

<div class="orca-grid-3">
  <div class="orca-metric-card">
    <span class="orca-kicker">批量数据采集</span>
    <span class="orca-metric-old">真机示范：一台机器人一次录一条</span>
    <span class="orca-metric-new">仿真：多场景自动采集</span>
    <p>通过 OrcaGym 脚本与多相机传感自动生成示范轨迹，采集过程不占用真机，也不需要穿戴 VR 设备。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">零损耗试错</span>
    <span class="orca-metric-old">真机摔倒：易损电机，需停机检修</span>
    <span class="orca-metric-new">仿真：一键复位与试错</span>
    <p>把双足学走路与极限动作中的大量摔倒留在仿真中完成，单次运行结束即可一键回到初始状态。</p>
  </div>
  <div class="orca-metric-card">
    <span class="orca-kicker">可复现评测</span>
    <span class="orca-metric-old">真机换灯光、换地面，结果难对比</span>
    <span class="orca-metric-new">仿真：固定考题可复现</span>
    <p>训练时随机变换光照、质量与地面摩擦，评测时使用同一组固定场景与随机种子横向对比算法表现。</p>
  </div>
</div>

把仿真接入机器人研发的常用路线是 **Real2Sim2Real**——先按真实物理参数在 ORCA Lab 中建立虚拟场景与机器人，完成规模化训练与评测后，再把策略部署到真机：

<div class="orca-stage" style="border-bottom:none; padding-top:0.4rem;">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/r2s2r-sim.jpg">
      <source src="_static/media/r2s2r-sim.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">Real2Sim2Real 研发主线</span>
    <h3>先在仿真中建模、训练与评测，再部署真机</h3>
    <ul class="orca-stage-list">
      <li><strong>1. Real → Sim</strong>：按真实尺寸、质量与摩擦建立虚拟场景与机器人模型</li>
      <li><strong>2. Sim 规模训练与评测</strong>：多场景并行试错、脚本批量采数、固定考题复现评测</li>
      <li><strong>3. Sim → Real</strong>：策略通过域随机化与扰动检验后，再部署到实体机器人</li>
    </ul>
  </div>
</div>

### 1.2 ORCA Lab 能计算哪些物理场景

机器人研发中常见的三类典型场景，均可在 **ORCA Lab** 同一套平台中实时计算与搭建；场景复杂度对应的显卡与内存分档见 [环境安装与硬件配置](setup.md)：

<div class="orca-grid-3">
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-ducks.jpg">
      <source src="_static/media/case-ducks.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">双足运动</span>
      <span class="orca-card-title">16 只双足小鸭子一起前滚翻</span>
      <p>16 台机器人同时蹬地、翻转、落地缓冲，每次撞地受力都由物理引擎按刚体动力学实时算出来。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-manip.jpg">
      <source src="_static/media/case-manip.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">双臂抓放</span>
      <span class="orca-card-title">双臂厨房摆盘与灵巧手分拣</span>
      <p>实时计算手指摩擦力与夹爪接触力，支持双臂协同把零散物品抓起、放稳并按序摆放。</p>
    </div>
  </div>
  <div class="orca-card">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-multiphys.jpg">
      <source src="_static/media/case-multiphys.mp4" type="video/mp4">
    </video>
    <div class="orca-card-body">
      <span class="orca-kicker">多物理场耦合</span>
      <span class="orca-card-title">沙粒、液体与软体同场交互</span>
      <p>数万颗沙粒、流动的水流、柔性软体与刚性物体可在同一个场景里互相推挤、耦合变形。</p>
    </div>
  </div>
</div>

## 2. 四个核心入口

<div class="orca-entry-grid">
  <div class="orca-entry-card">
    <span class="orca-kicker">快速开始</span>
    <h3>10 分钟 Quick Start</h3>
    <p>不写代码，载入滚球骨牌场景，跑通仿真并对比修改密度前后的碰撞结果。</p>
    <a class="orca-entry-link" href="quickstart.html">开始体验 →</a>
  </div>
  <div class="orca-entry-card">
    <span class="orca-kicker">选择学习路线</span>
    <h3>开发能力地图</h3>
    <p>按项目需求检索 13 项开发能力，直达对应课程与官方文档，入门 4 项附示例工程。</p>
    <a class="orca-entry-link" href="capability-map.html">查找能力 →</a>
  </div>
  <div class="orca-entry-card">
    <span class="orca-kicker">查看项目作品</span>
    <h3>项目作品库</h3>
    <p>观看 4 个代表作品的演示视频，查看难度、所用能力与入门复现入口。</p>
    <a class="orca-entry-link" href="projects.html">浏览作品 →</a>
  </div>
  <div class="orca-entry-card">
    <span class="orca-kicker">加入开发者社区</span>
    <h3>交流、挑战与共创</h3>
    <p>提交挑战作品、查看其他开发者成果，参与技术答疑与赛事共创。</p>
    <a class="orca-entry-link" href="community.html">进入社区 →</a>
  </div>
</div>

## 3. 四级路线与学习成果

每一级都对应一件完整可运行的作品，学完留下场景配置、代码、模型和演示视频：

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="_static/media/l1_domino_turn.jpg" alt="入门级 16 块骨牌 90 度转弯赛道">
    <div class="orca-card-body">
      <span class="orca-kicker">第一级 · 入门：物理仿真基础（第 1–3 课）</span>
      <h3><a href="level-1/01-physics-basics.html">滚球骨牌物理闯关赛道</a></h3>
      <p>先通过界面操作理解碰撞、重量与摩擦，再接入 Python 键盘控球并导入外部 3D 道具。</p>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>直排、转弯与障碍骨牌赛道场景配置文件与录屏</li>
          <li>Python 键盘实时控球与一键复位控制脚本</li>
          <li>完成缩放与碰撞体修复的自制 3D 保龄球瓶道具</li>
          <li>独立搭场景、调参数并将外部 3D 模型接入仿真的能力</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l2_microduck_swarm.jpg" alt="ORCA Lab 中 16 台 MicroDuck 纯仿真运动控制">
    <div class="orca-card-body">
      <span class="orca-kicker">第二级 · 中级：机器人控制与学习（第 4–6 课）</span>
      <h3><a href="routes/level-2.html">MicroDuck 双足运控与强化学习行走</a></h3>
      <p>围绕 14 自由度双足机器人 MicroDuck，依次打通关节 PD 控制、组合地形多传感观测与强化学习策略训练和闭环验证。</p>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>14 自由度关节控制脚本与 PD 刚度阻尼跟踪曲线对比</li>
          <li>斜坡、粗糙地面与低摩擦组合地形及相机、IMU、足底反力观测</li>
          <li>在复杂地形稳定行走的强化学习策略权重与闭环回放</li>
          <li>从手动调参到奖励设计、策略训练与闭环验证的完整流程</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l3_dualarm_kitchen.jpg" alt="ORCA Lab 双臂桌面协同操作仿真">
    <div class="orca-card-body">
      <span class="orca-kicker">第三级 · 高级：具身智能应用开发（第 7–9 课）</span>
      <h3><a href="routes/level-3.html">双臂药品分拣模仿学习项目</a></h3>
      <p>完整跑通免 VR 数采、轻量 ACT 策略训练与 20 组随机种子闭环评测流程。</p>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>免 VR 脚本自动采集并清洗的 ≥50 条双臂分拣数据集</li>
          <li>依据实时视觉与关节状态执行的轻量 ACT 策略与代码</li>
          <li>20 组随机种子的成功率对比表与失败归因报告</li>
          <li>采数、训练、评测、归因与复测的完整流程</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l4_multiphys_fluid.jpg" alt="ORCA Lab 颗粒流体与刚体耦合多物理场仿真">
    <div class="orca-card-body">
      <span class="orca-kicker">特色课 · 前沿拓展：智能场景与多物理场（第 10–12 课，按需单选）</span>
      <h3><a href="routes/level-4.html">AI 造景、自动评测与多物理场耦合</a></h3>
      <p>用自然语言生成场景并校验穿模，搭建无人回归评测，并实践柔性机械臂、软体与水流流体的多物理场耦合。</p>
      <div class="orca-outcome-box">
        <span class="orca-outcome-label">学习成果</span>
        <ul class="orca-outcome-list">
          <li>自然语言 AI 搭景（MCP）与手动搭景耗时对比报告</li>
          <li>一套配置连跑多变体的无人自动评测模板（Harness）</li>
          <li>柔性机械臂、软体与水流流体的耦合交互仿真</li>
          <li>开放实时求解器扩展：编写并验证简易热传导或电磁场求解器</li>
        </ul>
      </div>
    </div>
  </div>
</div>

## 4. 平台与仓库

| 项目 | 入口 |
| --- | --- |
| 仿真平台 | ORCA Lab **26.11.1**（[官方下载](https://www.orca3d.cn/download.html) · [产品文档](https://docs.orca3d.cn/#/README)） |
| Python 接口层 | [OrcaGym 文档](https://docs.orca3d.cn/#/OrcaGym/简介/什么是OrcaGym) |
| 免费资产库 | [simassets.orca3d.cn](https://simassets.orca3d.cn/) |
| 课程仓库 | [Xbotics-ORCA-Course](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course) |
| 环境安装 | [硬件要求与一键安装](setup.md) |

```{toctree}
:hidden:
:caption: 开始学习

curriculum
setup
quickstart
```

```{toctree}
:hidden:
:caption: 入门 · 物理仿真基础

level-1/01-physics-basics
level-1/02-script-control
level-1/03-usd-import
```

```{toctree}
:hidden:
:caption: 中级 · 机器人控制与学习

课程内容与产出（01–03） <routes/level-2>
```

```{toctree}
:hidden:
:caption: 高级 · 具身智能应用开发

课程内容与产出（01–03） <routes/level-3>
```

```{toctree}
:hidden:
:caption: 特色课 · 智能场景与多物理场

三节独立专题（01–03） <routes/level-4>
```

```{toctree}
:hidden:
:caption: 索引与社区

capability-map
projects
community
```
