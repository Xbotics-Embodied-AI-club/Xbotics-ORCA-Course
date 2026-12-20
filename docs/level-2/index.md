# 第二级 · 中级：机器人控制与学习

<div class="orca-grid-2">
  <figure class="orca-fig" style="margin:0;">
    <img src="../_static/media/l2_microduck_swarm.jpg" alt="ORCA Lab 中 16 只彩色 MicroDuck 纯仿真运动控制">
    <figcaption>ORCA Lab 26.11.1 中 16 只彩色 MicroDuck 纯仿真运动控制</figcaption>
  </figure>
  <figure class="orca-fig" style="margin:0;">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="外部并行强化学习多环境同步训练">
    <figcaption>外部并行强化学习多环境同步训练与 ORCA Lab 闭环回放</figcaption>
  </figure>
</div>

本级围绕 14 自由度双足机器人 **MicroDuck**（全程纯仿真，配合 **MiniDuck 网页仿真台** 辅助理解）逐层回答三个核心问题：怎样让机器人动起来、怎样感知复杂地形、怎样用强化学习自主学会行走。

| 面向人群 | 前置要求 | 硬件环境 | 阶段综合挑战 |
| --- | --- | --- | --- |
| 机器人 / AI 学生、转具身工程师 | 完成入门级 + Python / NumPy | 双系统 · RTX 4060+（训练建议 4070+） | 在「斜坡 + 粗糙地面 + 低摩擦面」组合地形稳定行走 ≥10 秒 |

## 本级 3 课路线

1. **[中级 01：动起来——关节与运动控制](01-motion-control.md)**（第 5 周开讲）
2. **[中级 02：感知世界——地形与多传感器](02-terrain-sensors.md)**（第 6 周开讲）
3. **[中级 03：自主学习——强化学习验证与训练](03-rl-training.md)**（第 7 周开讲）
