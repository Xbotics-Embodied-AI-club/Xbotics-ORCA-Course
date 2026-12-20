# ORCA 物理 AI 仿真课程

<div class="orca-hero">
  <div>
    <span class="orca-kicker">XBOTICS × 松应科技 · 12 节纯仿真实战课</span>
    <p class="orca-lead">不用买真机，在一台电脑上走通具身智能仿真全栈</p>
    <p>从零代码搭建物理骨牌赛道起步，一路进阶到双足强化学习、双臂模仿学习闭环与 AI 自动造景。全套课程基于 <strong>ORCA Lab 26.11.1</strong> 免费资产库，支持 Ubuntu 与 Windows。</p>
    <div class="orca-actions">
      <a class="orca-btn orca-btn-primary" href="level-1/01-physics-basics.html">从第 1 课开始</a>
      <a class="orca-btn orca-btn-secondary" href="setup.html">环境安装</a>
      <a class="orca-btn orca-btn-secondary" href="curriculum.html">课程总览</a>
    </div>
  </div>
  <div class="orca-video" style="margin:0;">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/hero-poster.jpg">
      <source src="_static/media/hero-showcase.mp4" type="video/mp4">
    </video>
    <div class="orca-caption">32 秒演示：MicroDuck 群控、仓库协同、灵巧手分拣、双臂操作与多物理场</div>
  </div>
</div>

## 为什么学物理仿真

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">行业趋势</span>
      <span class="orca-card-title">具身智能转向 Real2Sim2Real</span>
      <p>真机采数慢、碰撞损耗高。先把数据合成、试错与评测搬进仿真，验证通过后再迁回现实。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">实战收获</span>
      <span class="orca-card-title">零硬件做出四份可复现作品</span>
      <p>依次产出骨牌物理赛道、双足 RL 策略、双臂 ACT 闭环与自动化评测框架，可直接用于科研与竞赛。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">工具平台</span>
      <span class="orca-card-title">一套免费工具覆盖全流程</span>
      <p>ORCA Lab 集成云端免费资产库、刚体/柔体/流体多物理引擎、Python 接口与 MCP 智能体。</p>
    </div>
  </div>
</div>

## 四级学习路线

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="_static/media/l1_domino_straight.jpg" alt="入门级滚球推倒 12 块骨牌赛道">
    <div class="orca-card-body">
      <span class="orca-kicker">第一级 · 入门（3 课）</span>
      <h3><a href="level-1/01-physics-basics.html">物理仿真基础：滚球骨牌赛道</a></h3>
      <p>零代码搭建赛道并掌握碰撞、质量与摩擦直觉，再升级 Python 键盘控球与外部模型导入。</p>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l2_microduck_swarm.jpg" alt="中级 MicroDuck 纯仿真群控">
    <div class="orca-card-body">
      <span class="orca-kicker">第二级 · 中级（3 课）</span>
      <h3><a href="routes/level-2.html">机器人控制与学习：MicroDuck 双足</a></h3>
      <p>掌握 14 自由度关节控制、组合地形与多传感器感知，跑通并行强化学习训练与闭环回放。</p>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面协同操作仿真">
    <div class="orca-card-body">
      <span class="orca-kicker">第三级 · 高级（3 课）</span>
      <h3><a href="routes/level-3.html">具身智能应用：双臂分拣闭环</a></h3>
      <p>完成脚本批量数采与轨迹清洗、纯实时观测闭环 ACT 训练，以及 20 种子量化评测与归因提分。</p>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l4_multiphys_fluid.jpg" alt="特色课颗粒流体与刚体耦合多物理场">
    <div class="orca-card-body">
      <span class="orca-kicker">特色课 · 前沿（3 课）</span>
      <h3><a href="routes/level-4.html">智能造景、自动评测与多物理场</a></h3>
      <p>用 MCP 智能体自动造景、搭建配置驱动评测框架，并体验柔体流体与自定义实时求解器。</p>
    </div>
  </div>
</div>

## 平台与仓库

| 项目 | 入口 |
| --- | --- |
| 仿真平台 | ORCA Lab **26.11.1**（[官方下载](https://www.orca3d.cn/download.html) · [产品文档](https://docs.orca3d.cn/#/README)） |
| 免费资产库 | [simassets.orca3d.cn](https://simassets.orca3d.cn/) |
| 课程仓库 | [Xbotics-ORCA-Course](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course) |

```{toctree}
:hidden:
:caption: 开始

curriculum
setup
```

```{toctree}
:hidden:
:caption: 第一级 · 入门

level-1/01-physics-basics
```

```{toctree}
:hidden:
:caption: 进阶路线

routes/level-2
routes/level-3
routes/level-4
```
