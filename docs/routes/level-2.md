---
orphan: true
---

# 中级：双足控制与强化学习

围绕 14 自由度双足机器人 **MicroDuck**，沿着「让机器人动起来 → 感知自身与环境 → 通过训练学会自主行走」三条主线，打通 PD 关节控制、组合地形多传感观测与并行强化学习训练回放。

<div class="orca-shots">
  <img src="../_static/media/l2_microduck_swarm.jpg" alt="ORCA Lab 中 16 只彩色 MicroDuck 纯仿真运动控制">
  <img src="../_static/media/l2_microduck_parallel.jpg" alt="MicroDuck 多环境并行强化学习训练">
</div>

## 1. 本级适用与产出

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>面向人群</strong>机器人 / AI 方向学生、转型具身的算法工程师</div>
  <div class="orca-spec-item"><strong>前置知识</strong>完成入门级，熟悉 Python 与 NumPy</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>Ubuntu / Windows，RTX 4060+（训练推荐 4070+），ORCA Lab 26.11.1</div>
  <div class="orca-spec-item"><strong>独立产出</strong>MicroDuck 复杂地形强化学习行走策略与多视角回放</div>
  <div class="orca-spec-item"><strong>跳级条件</strong>具备足式机器人强化学习经验可直接进入高级</div>
  <div class="orca-spec-item"><strong>后续项目</strong>高级双臂操作开发、足式运控科研与仿真竞赛</div>
</div>

## 2. 本级三课内容

| 课次 | 核心问题与主题 | 课堂必做、课后进阶与独立产出 |
| --- | --- | --- |
| **[中级 01](../level-2/01-joint-pd-control.md)** | **动起来**：关节与运动控制 | 拆解 14 自由度关节限位，三机同屏实跑 3 组 PD 擂台与三鸭编队人浪舞，产出控制脚本与跟踪曲线 |
| **[中级 02](../level-2/02-terrain-sensors.md)** | **感知世界**：地形与多传感器 | 搭建带起终点门架的斜坡、15 块凸丘与蓝冰组合赛道（配合 MiniDuck 网页仿真台），接通头载相机、IMU 与足底反力 |
| **[中级 03](../level-2/03-rl-locomotion.md)** | **自主学习**：多技能 RL 与编舞 | **课堂必做**：对比异常步态、玩转踢球/前滚翻/起身 5 合 1 特技与在线编舞 3 鸭 SuperMimic 齐舞，现场跑 5 分钟并行训练；**课后进阶**：调奖励与域随机化提分 |

## 3. 核心技术要点与阶段综合挑战

- **训练与回放解耦**：在外部并行强化学习框架中高速训练策略，导出权重回 ORCA Lab 验证真实接触物理与视觉表现。
- **多传感同屏观察**：结合 MiniDuck 网页仿真台与 ORCA Lab，同步对照机身姿态（IMU）、第一视角画面与足底受力波形。
- **阶段综合挑战（MicroDuck 复杂地形行走挑战赛）**：在「斜坡 + 粗糙地面 + 低摩擦面」组合地形连续稳定行走 $\ge 10\ \mathrm{s}$，提交策略权重、地形与控制脚本及多视角回放录屏。
