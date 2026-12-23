# 中级：双足控制与强化学习

围绕 14 自由度双足机器人 **MicroDuck**，沿着「让机器人动起来 → 感知自身与环境 → 通过训练学会自主行走」三条主线，在 **ORCA Lab** 中通过 **OrcaGym** 接口打通 PD 关节控制、组合地形多传感观测与并行强化学习训练回放。

<div class="orca-shots">
  <img src="../_static/media/l2_microduck_swarm.jpg" alt="ORCA Lab 中 16 只彩色 MicroDuck 纯仿真运动控制">
  <img src="../_static/media/l2_microduck_parallel.jpg" alt="MicroDuck 多环境并行强化学习训练">
</div>

## 1. 本级适用与产出

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>面向人群</strong>机器人 / AI 方向学生、转型具身的算法工程师</div>
  <div class="orca-spec-item"><strong>前置知识</strong>完成入门级，熟悉 Python 与 NumPy</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>Ubuntu / Windows，RTX 4060+（或官方已验证异构算力），16–32 GB 内存，ORCA Lab 26.11.1</div>
  <div class="orca-spec-item"><strong>独立产出</strong>MicroDuck 复杂地形强化学习行走策略与多视角回放</div>
  <div class="orca-spec-item"><strong>跳级条件</strong>具备足式机器人强化学习经验可直接进入高级</div>
  <div class="orca-spec-item"><strong>后续项目</strong>高级双臂操作开发、足式运控科研与仿真竞赛</div>
</div>

## 2. 本级三课内容

| 课次 | 核心问题与主题 | 课堂必做、课后进阶与独立产出 |
| --- | --- | --- |
| **中级 01** | **动起来**：关节与运动控制 | 拆解 14 自由度关节限位，三机同屏实跑 3 组 PD 擂台与三鸭编队人浪舞，产出控制脚本与跟踪曲线 |
| **中级 02** | **感知世界**：地形与多传感器 | 搭建带起终点门架的斜坡、15 块凸丘与蓝冰组合赛道（配合 MiniDuck 网页仿真台），接通头载相机、IMU 与足底反力 |
| **中级 03** | **自主学习**：多技能 RL 与编舞 | **课堂必做**：对比异常步态，实跑行走/踢球/前滚翻/坐站/起身 5 合 1 技能与在线编舞 3 鸭 SuperMimic 齐舞，跑通端到端并行强化学习训练与 ONNX 回放验证；**课后进阶**：调奖励与域随机化提分 |

## 3. 核心技术要点

:::{admonition} 双引擎支持与训练回放解耦
:class: note

ORCA Lab 同时支持 MuJoCo 与自研欧拉（Euler）双引擎。中级课采用「外部并行高速训练 + ONNX 权重导出 + ORCA Lab 26.11.1 / OrcaGym 闭环回放评测」的解耦流程，训练后端可按显卡条件灵活选用并行加速方案。
:::

- **多传感同屏观察**：结合 MiniDuck 网页仿真台与 ORCA Lab，同步对照机身姿态（IMU）、第一视角画面与足底受力波形。

<div class="orca-doc-links">
  <span class="orca-doc-links-label">官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/机器人控制/关节控制">关节控制</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/感知/传感器">传感器教程</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/API参考/环境">OrcaGym 环境 API</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/工具/RLlib适配器">RLlib 适配器</a>
</div>

## 4. 实践挑战：三级梯度

中级实践挑战按「基础复现 → 独立实践 → 高难度区分挑战」逐级提高难度，前两档检验是否学会，第三档用实测指标拉开差距：

| 课次 | 基础复现 | 独立实践 | 高难度区分挑战 |
| --- | --- | --- | --- |
| **中级 01** | 复现三组 PD 对照与按键动作编排 | 改 PD 参数或编队节奏，编出一段不倒的新动作 | 连续 3 拍单足平衡抬腿 + 鞠躬回正，按稳定时长、最大倾角、力矩饱和率与跟踪均方根误差（RMSE）计分 |
| **中级 02** | 导入组合赛道并读出三路传感 | 改坡度与凸丘高度重新生成赛道，对比传感波形 | 坡度 $8^\circ$–$10^\circ$、凸丘 9–11 mm、冰区 $\mu \le 0.16$ 并加入单边侧倾区，自动判别滑移起止时刻与偏航漂移率 |
| **中级 03** | 复现多技能回放、编舞齐舞与短程训练 | 改奖励权重或舞谱，训练并回放自己的策略 | 中级综合选拔赛：自主设计奖励与域随机化，或自定义多技能状态机，在高难度赛道连续无跌倒穿越 |

**中级综合选拔赛**的达标线是在「斜坡 + 粗糙地面 + 低摩擦面」组合地形连续稳定行走 $\ge 10\ \mathrm{s}$，达标后按满分 100 分区分名次：

| 评分项 | 分值 | 考察内容 |
| --- | --- | --- |
| 连续稳走与赛道穿越 | 25 | 无跌倒时长，以及是否完整穿过三个地形区 |
| 速度与航向跟踪 | 25 | 实际速度与指令的误差、航向保持精度 |
| 低摩擦与抗扰恢复 | 25 | $\mu \le 0.16$ 冰面与外力推扰后的恢复表现 |
| 动作质量与工程规范 | 25 | 动作平滑度、能量效率，以及训练曲线、消融对比与 ONNX 一致性校验 |

提交内容：策略权重、地形与控制脚本、训练曲线与多视角回放录屏。

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA LAB 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>完成本节实践后，你可以直接沉淀作品并参与持续共创：</p>
  <ul>
    <li>提交你的仿真场景配置文件、脚本代码、模型权重与演示录屏；</li>
    <li>与课程讲师及其他开发者交流调参、传感与训练问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">提交挑战作品</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看其他开发者作品</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">加入技术交流群</a>
  </div>
</div>
