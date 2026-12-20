# 课程总览

12 节全程纯仿真实战课，拆成 **入门、中级、高级、特色课** 四个阶段。先直接看每一级能亲手跑出来的真实画面与工程成品：

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/l1_domino_turn.jpg">
      <source src="_static/media/turn.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">入门 · 物理仿真基础（3 课）</span>
    <h3>从零代码骨牌赛道到 Python 控球与自导资产</h3>
    <p>吃透物理步长、碰撞体、质量与摩擦四大底层规律，再接脚本实时控制与外部 USD 模型。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> <a href="level-1/01-physics-basics.html">物理仿真基础操作</a> — 搭建 90° 转弯骨牌赛道与 3 组物理对照</li>
      <li><strong>02</strong> <a href="level-1/roadmap.html">仿真程序与脚本控制</a> — Python 接管主循环，键盘控球绕障复位</li>
      <li><strong>03</strong> <a href="level-1/roadmap.html">外部三维资产导入</a> — 米制缩放校准、刚体与凸分解碰撞体修复</li>
    </ul>
  </div>
</div>

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-ducks.jpg">
      <source src="_static/media/case-ducks.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">中级 · 双足控制与强化学习（3 课）</span>
    <h3>亲手训出复杂地形行走的双足强化学习策略</h3>
    <p>围绕 14 自由度双足机器人 MicroDuck，走通 PD 调参、多传感组合地形与并行 RL 训验闭环。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> 关节与运动控制 — 14 自由度限位拆解与 3 组 PD 参数跟踪对照</li>
      <li><strong>02</strong> 地形与多传感器 — 斜坡 / 粗糙 / 低摩擦地形 + 相机、IMU 与足底反馈</li>
      <li><strong>03</strong> <a href="routes/level-2.html">强化学习与回放</a> — 并行训练行走策略并导出回 ORCA Lab 闭环回放</li>
    </ul>
  </div>
</div>

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-manip.jpg">
      <source src="_static/media/case-manip.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">高级 · 双臂操作与模仿学习（3 课）</span>
    <h3>不用 VR，跑通双臂分拣 ACT 闭环与量化提分</h3>
    <p>直接对接具身智能算法岗高频工程链路：脚本批量数采、纯实时观测闭环与 20 种子归因评测。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> 操作基础与批量数采 — 免 VR 脚本批量采集并清洗 ≥50 条分拣轨迹</li>
      <li><strong>02</strong> ACT 闭环与 VLA 选修 — 纯实时视觉/本体闭环推理（附 VLA 选修）</li>
      <li><strong>03</strong> <a href="routes/level-3.html">批量评测与归因优化</a> — 固定 20 种子按四象限归因并复测提分</li>
    </ul>
  </div>
</div>

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-multiphys.jpg">
      <source src="_static/media/case-multiphys.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">特色课 · 前沿专题（3 课）</span>
    <h3>MCP 智能体自动造景、自动评测框架与多物理场</h3>
    <p>三节专题相互独立，覆盖对话式造景、无人值守回归测试、柔体流体与自定义求解器开发。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> Agent 智能造景 — 自然语言驱动 MCP 生成 ≥8 物体交互桌面并自动纠偏</li>
      <li><strong>02</strong> 自动化评测框架 — 配置驱动的初始化、成功判定与多变体汇总模板</li>
      <li><strong>03</strong> <a href="routes/level-4.html">多物理场与求解器</a> — 柔体叠衣、流体倒水对照与自定义实时求解器</li>
    </ul>
  </div>
</div>

## 按你的背景选起点

| 当前背景 | 推荐起点 | 带走的核心成果 |
| --- | --- | --- |
| **零仿真基础 / 高校学生** | [入门 01](level-1/01-physics-basics.md) 顺序学起 | 物理引擎直觉 + 四级完整 GitHub 作品集 |
| **有编程与仿真基础** | 入门 02 或 [中级路线](routes/level-2.md) | 脚本接管主循环 + 双足 RL 训验闭环 |
| **有足式 RL 经验** | [高级路线](routes/level-3.md) 直进 | 免 VR 批量数采 + ACT 实时闭环 + 20 种子评测 |
| **科研与仿真竞赛团队** | [特色课](routes/level-4.md) 按需单选 | MCP 自动造景 + 自动回归评测 + 多物理场 |
