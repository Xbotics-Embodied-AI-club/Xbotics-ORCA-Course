# 高级：双臂操作与模仿学习

围绕同一真实任务 **双臂药品分拣**（兼示工业电柜操作迁移），打通机器人操作基础、免 VR 脚本批量数采与清洗、纯实时观测闭环 ACT 策略训练，以及固定 20 组随机种子的失败归因与复测提分。

<div class="orca-shots">
  <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="ORCA 双臂桌面协同操作仿真场景">
  <img src="../_static/media/l3_dexterous_sort.jpg" alt="ORCA 灵巧手与夹爪精细分拣零件">
</div>

## 1. 本级适用与产出

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>面向人群</strong>具身算法工程师、高校科研与仿真赛事团队</div>
  <div class="orca-spec-item"><strong>前置知识</strong>具备中级基础，熟悉 PyTorch 与模仿学习基础</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>推荐 Ubuntu 22.04/24.04，RTX 4070+（16 GB+），ORCA Lab 26.11.1</div>
  <div class="orca-spec-item"><strong>独立产出</strong>≥50 条清洗数据集、纯实时闭环 ACT 策略与 20 回合评测报告</div>
  <div class="orca-spec-item"><strong>跳级条件</strong>熟悉数采与 ACT 闭环可直接学习高级 03 与特色课</div>
  <div class="orca-spec-item"><strong>后续项目</strong>具身操作竞赛、论文基线实验与特色课自动评测</div>
</div>

## 2. 本级三课内容

| 课次 | 主题 | 核心内容与独立产出 |
| --- | --- | --- |
| **高级 01** | 操作基础与分拣数采 | 末端位姿、坐标系、正逆运动学与抓取阶段拆分；免 VR 脚本批量采集与光照位置随机化，清洗产出 $\ge 50$ 条标准分拣数据集（附预采兜底包与 VR 对比） |
| **高级 02** | ACT 闭环与 VLA / VLN 选修 | **必修主线**：用清洗后数据训练 ACT 并跑通纯实时视觉与本体闭环，修复动作尺度错配；**课后选修**：VLA 分离部署与 VLN 导航参考包 |
| **高级 03** | 批量评测、归因与优化 | 固定 20 组随机种子自动化评测，按数据、策略、视角与物理四类原因切片定位短板，迭代后同种子复测对比成功率 |

## 3. 核心技术要点与阶段综合挑战

- **免 VR 批量数采**：用自动化脚本替代 VR 遥操作设备，快速生成多视角轨迹并自动筛除抓偏等异常样本。
- **纯实时观测闭环**：推理阶段只读实时视觉画面与关节状态，不做开环轨迹回放，真实检验策略泛化能力。
- **阶段综合挑战（双臂药品分拣端到端开发与优化）**：提交完整闭环成果（$\ge 50$ 条清洗数据、纯实时闭环 ACT 权重、优化前后 20 回合评测对比表与失败归因报告）；工业电柜操作可作为平行进阶任务。
