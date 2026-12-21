# ORCA 物理 AI 仿真课程

<div class="orca-open-hero">
  <span class="orca-kicker">XBOTICS × 松应科技 · ORCA LAB 26.11.1 纯仿真开源课程</span>
  <p class="orca-hero-sub">在一台配备 NVIDIA 独显的电脑上，从零代码物理引擎起步，一路做出双足强化学习、双臂模仿学习闭环与 AI 自动造景。</p>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="level-1/01-physics-basics.html">从入门 01 开始</a>
    <a class="orca-btn orca-btn-secondary" href="curriculum.html">看 12 课作品</a>
    <a class="orca-btn orca-btn-secondary" href="setup.html">环境安装</a>
  </div>
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/hero-poster.jpg">
      <source src="_static/media/hero-showcase.mp4" type="video/mp4">
    </video>
  </div>
</div>

## 1. 四级路线：每一级带走一件可运行作品

<div class="orca-grid-2">
  <div class="orca-card">
    <img src="_static/media/l1_domino_turn.jpg" alt="入门级 16 块骨牌 90 度转弯赛道">
    <div class="orca-card-body">
      <span class="orca-kicker">入门 · 3 课</span>
      <h3><a href="level-1/01-physics-basics.html">物理仿真基础：滚球骨牌闯关赛道</a></h3>
      <p>零代码掌握步长、碰撞和质量摩擦规律，接 Python 键盘控球并导入外部三维道具。</p>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l2_microduck_swarm.jpg" alt="中级 MicroDuck 纯仿真运动控制">
    <div class="orca-card-body">
      <span class="orca-kicker">中级 · 3 课</span>
      <h3><a href="routes/level-2.html">机器人控制与学习：MicroDuck 双足行走</a></h3>
      <p>拆解 14 自由度 PD 控制与组合地形多传感观测，跑通并行强化学习训练与闭环回放。</p>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l3_dualarm_kitchen.jpg" alt="高级双臂桌面协同操作仿真">
    <div class="orca-card-body">
      <span class="orca-kicker">高级 · 3 课</span>
      <h3><a href="routes/level-3.html">具身智能应用：双臂药品分拣模仿学习</a></h3>
      <p>免 VR 脚本批量采数清洗、训练纯实时闭环 ACT 策略，并用 20 组固定种子归因提分。</p>
    </div>
  </div>

  <div class="orca-card">
    <img src="_static/media/l4_multiphys_fluid.jpg" alt="特色课颗粒流体与刚体耦合多物理场">
    <div class="orca-card-body">
      <span class="orca-kicker">特色课 · 3 课</span>
      <h3><a href="routes/level-4.html">前沿专题：AI 造景、Harness 评测与多物理场</a></h3>
      <p>MCP 自然语言造景与物理纠偏、Harness 自动化评测框架，以及柔体流体与自研求解器。</p>
    </div>
  </div>
</div>

## 2. 平台与仓库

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
:caption: 入门 · 物理仿真基础

level-1/01-physics-basics
level-1/02-script-control
level-1/03-usd-import
```

```{toctree}
:hidden:
:caption: 中级 · 双足控制与强化学习

课程内容与产出（01–03） <routes/level-2>
```

```{toctree}
:hidden:
:caption: 高级 · 双臂操作与模仿学习

课程内容与产出（01–03） <routes/level-3>
```

```{toctree}
:hidden:
:caption: 特色课 · 前沿专题

三节独立专题（01–03） <routes/level-4>
```
