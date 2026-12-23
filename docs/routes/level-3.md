# 高级：具身智能应用开发

在 **ORCA Lab** 中围绕同一任务 **双臂药品分拣**（并演示工业电柜操作迁移），打通机器人操作基础、免 VR 脚本批量数采与清洗、轻量级 **ACT** 策略训练与纯实时观测闭环，以及固定 20 组随机种子的失败归因与复测提分。

:::{admonition} 课程上线进度
:class: note

高级 01–03 详细图文、配套 Jupyter Notebook 与示例工程将随课程进度同步上线；本页先给出高级三课路线与阶段实践目标。
:::

<div class="orca-shots">
  <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="ORCA Lab 双臂桌面协同操作仿真场景">
  <img src="../_static/media/l3_dexterous_sort.jpg" alt="ORCA Lab 双臂灵巧手分拣盒装物品">
</div>

## 1. 本级适用与产出

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>面向人群</strong>具身算法工程师、高校科研与仿真赛事团队</div>
  <div class="orca-spec-item"><strong>前置知识</strong>具备中级基础，熟悉 PyTorch 与模仿学习基础</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>推荐 Ubuntu 22.04/24.04，32 GB 及以上内存；建议 16 GB 及以上显存（如 RTX 4070 Ti SUPER / 4080 / 5080 及以上，以实测为准），ORCA Lab 26.11.1</div>
  <div class="orca-spec-item"><strong>独立产出</strong>≥50 条清洗数据集、纯实时闭环 ACT 策略与 20 回合评测报告</div>
  <div class="orca-spec-item"><strong>跳级条件</strong>熟悉数采与 ACT 闭环可直接学习高级 03 与特色课</div>
  <div class="orca-spec-item"><strong>后续项目</strong>具身操作竞赛、论文基线实验与特色课自动评测</div>
</div>

## 2. 本级三课内容

| 课次 | 主题 | 核心内容与独立产出 |
| --- | --- | --- |
| **高级 01** | **操作基础与分拣数采** | 末端位姿、坐标系、正逆运动学与抓取阶段拆分；免 VR 脚本批量采集与光照位置随机化，清洗产出 $\ge 50$ 条标准分拣数据集（提供预采示例数据集与 VR 采集对比） |
| **高级 02** | **轻量 ACT 策略与闭环** | 用清洗后数据在本地训练轻量 ACT，跑通纯实时视觉与本体闭环 |
| **高级 03** | **20 种子评测与提分** | 固定 20 组随机种子自动化评测，按数据、策略、视角与物理四类原因切片定位短板，迭代后同种子复测对比成功率 |

## 3. 核心技术要点

:::{admonition} 消费级显卡本地训练与闭环
:class: important

高级课采用**轻量级 ACT 策略**，预计消费级 16 GB 及以上显存显卡即可在本地跑通数据清洗、模型训练与纯实时视觉闭环回放（具体以正式课程代码实测为准）。
:::

- **免 VR 批量数采**：用自动化脚本替代 VR 遥操作设备，快速生成多视角轨迹并自动筛除抓偏等异常样本。
- **纯实时观测闭环**：推理阶段只读实时视觉画面与关节状态，不做开环轨迹回放，真实检验策略泛化能力。

<div class="orca-doc-links">
  <span class="orca-doc-links-label">官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/采集任务配置文件">采集任务配置</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/感知/传感器">传感器教程</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/物理仿真/外力应用与IK">外力应用与 IK</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/工具/Robomimic适配器">Robomimic 适配器</a>
</div>

## 4. 实践挑战

每节单课采用**两级实践挑战**（第一档为对着前文逐项完成的基础复现作业清单，第二档为独立实践）：

| 课次 | 第一档 · 基础复现（作业清单） | 第二档 · 独立实践 |
| --- | --- | --- |
| **高级 01** | 用脚本批量采集并清洗出 $\ge 50$ 条分拣轨迹，输出清洗统计 | 加入位置或光照随机化重新采集，对比清洗前后样本质量 |
| **高级 02** | 在本地完成轻量 ACT 训练，并用实时视觉与关节状态跑通闭环分拣 | 调整动作块长度或图像增强配置重新训练，对比训练曲线与闭环表现 |
| **高级 03** | 固定 20 组随机种子跑完首轮评测，按四类原因归类失败回合 | 针对主要短板完成至少 1 轮迭代，用同一组 20 个随机种子复测并量化提分 |

### 高级阶段综合挑战：双臂药品分拣端到端开发与优化

- **提交材料**：不少于 50 条清洗后的数据及统计、ACT 策略权重、优化前后各 20 回合的评测对比表、失败归因报告与回放录屏（亦可选择工业电柜操作作为平行进阶任务）。

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>完成本级实践后，你可以直接提交作品并参与持续共创：</p>
  <ul>
    <li>提交你的仿真场景配置文件、脚本代码、模型权重与演示录屏；</li>
    <li>与课程讲师及其他开发者交流数采、训练与评测问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">提交挑战作品</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看其他开发者作品</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">加入技术交流群</a>
  </div>
</div>
