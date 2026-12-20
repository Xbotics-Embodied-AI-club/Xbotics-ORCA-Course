# 课程总览

全套课程共 12 节，分为四个递进阶段。每个阶段围绕一个独立仿真作品展开，所有实验均可在一台配备独显的电脑上复现。

## 按背景选起点

<div class="orca-grid-2">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">零仿真基础</span>
      <span class="orca-card-title">从入门 01 顺序学起</span>
      <p>零代码建立物理直觉，再循序引入 Python 控制、强化学习与模仿学习。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">有编程与仿真基础</span>
      <span class="orca-card-title">从入门 02 或中级 01 起步</span>
      <p>直接切入脚本控球、双足 PD 控制与并行强化学习。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">有足式 RL 经验</span>
      <span class="orca-card-title">直进高级 01–03</span>
      <p>重点攻克免 VR 批量数采清洗、ACT 实时闭环与 20 种子归因评测。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">科研与竞赛团队</span>
      <span class="orca-card-title">按需选修特色 01–03</span>
      <p>三节专题相互独立，涵盖 MCP 自动造景、自动评测框架与多物理场。</p>
    </div>
  </div>
</div>

## 第一级 · 入门：物理仿真基础

围绕同一条滚球撞骨牌赛道，打通物理步长、脚本控制与外部三维资产导入。

| 课次 | 主题 | 独立产出 |
| --- | --- | --- |
| [入门 01](level-1/01-physics-basics.md) | 物理仿真基础操作 | 16 块骨牌 90° 转弯赛道 |
| 入门 02 | 仿真程序与脚本控制 | 键盘控球绕障脚本 |
| 入门 03 | 外部三维资产导入 | 含自导道具的完整赛道 |

## 第二级 · 中级：双足控制与强化学习

围绕 14 自由度双足机器人 MicroDuck，走通控制、传感与强化学习闭环。详情见 [中级路线](routes/level-2.md)。

| 课次 | 主题 | 独立产出 |
| --- | --- | --- |
| 中级 01 | 关节与运动控制 | PD 调优脚本与跟踪曲线 |
| 中级 02 | 地形与多传感器 | 组合地形与多路传感回放 |
| 中级 03 | 强化学习验证与训练 | 复杂地形行走 RL 策略 |

## 第三级 · 高级：双臂操作与模仿学习

聚焦双臂桌面药品分拣，完成从数据采集到量化归因的端到端管线。详情见 [高级路线](routes/level-3.md)。

| 课次 | 主题 | 独立产出 |
| --- | --- | --- |
| 高级 01 | 操作基础与批量数采 | ≥50 条清洗后的分拣数据集 |
| 高级 02 | ACT 闭环与 VLA 选修 | 纯实时闭环分拣策略 |
| 高级 03 | 批量评测与归因优化 | 20 种子量化归因报告 |

## 特色课 · 前沿：造景、评测与多物理

三节独立前沿专题，拓展 AI 自动化工具链与底层物理引擎能力。详情见 [特色路线](routes/level-4.md)。

| 课次 | 主题 | 独立产出 |
| --- | --- | --- |
| 特色 01 | Agent 智能造景 | ≥8 物体自动造景布局 |
| 特色 02 | 自动化评测框架 | 多变体无人值守评测模板 |
| 特色 03 | 多物理场与求解器 | 柔体流体对照或求解器源码 |
