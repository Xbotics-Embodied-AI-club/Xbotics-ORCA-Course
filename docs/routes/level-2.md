# 第二级 · 中级：双足控制与强化学习

围绕 14 自由度双足机器人 **MicroDuck**，用三节课走通「关节 PD 控制 → 地形与多传感器感知 → 并行强化学习训练与高保真回放」全流程。

<div class="orca-grid-2">
  <figure class="orca-fig" style="margin:0;">
    <img src="../_static/media/l2_microduck_swarm.jpg" alt="ORCA Lab 中 16 只彩色 MicroDuck 纯仿真运动控制">
    <figcaption>ORCA Lab 纯仿真下的 MicroDuck 多机运动控制</figcaption>
  </figure>
  <figure class="orca-fig" style="margin:0;">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="MicroDuck 多环境并行强化学习训练">
    <figcaption>多环境并行强化学习训练与复杂地形行走</figcaption>
  </figure>
</div>

## 本级三课内容

| 课次 | 主题 | 核心内容与独立产出 |
| --- | --- | --- |
| **中级 01** | 关节与运动控制 | 拆解 14 自由度关节限位，对比 3 组 PD 参数，产出跟踪曲线 |
| **中级 02** | 地形与多传感器 | 搭建斜坡、粗糙地面与低摩擦区，接入相机、IMU 与足底反馈 |
| **中级 03** | 强化学习与回放 | 剖析奖励函数，并行训练行走策略并导出回 ORCA Lab 闭环回放 |

## 核心技术要点

- **训练与回放解耦**：在外部并行强化学习框架中高速训练策略，再导入 ORCA Lab 验证真实接触物理与视觉表现。
- **多传感同屏观察**：结合 MiniDuck 网页仿真台与 ORCA Lab，直观对照机身姿态（IMU）、第一视角画面与足底受力波形。
- **阶段目标**：产出能在斜坡、粗糙地面与低摩擦区稳定行走 ≥10 秒的双足强化学习策略。
