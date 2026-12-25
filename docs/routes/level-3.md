# 高级：具身智能应用开发

在 **ORCA Lab** 中围绕同一任务 **双臂药品分拣**（并演示工业电柜操作迁移），打通机器人操作基础、免 VR 脚本批量数采与清洗、**π0.5 + LoRA** 参数高效微调与实时视觉闭环，以及固定 20 组随机种子的失败归因与复测优化。

:::{admonition} 课程上线进度
:class: note

高级 01–03 详细图文、配套 Jupyter Notebook 与示例工程将随课程进度同步上线；本页先给出高级三课路线与阶段实践目标。
:::

<div class="orca-shots">
  <figure class="orca-shot-fig">
    <img src="../_static/media/l3_dualarm_kitchen.jpg" alt="ORCA Lab 双臂桌面协同操作仿真场景">
    <figcaption>ORCA Lab 双臂桌面协同操作仿真</figcaption>
  </figure>
  <figure class="orca-shot-fig">
    <img src="../_static/media/l3_dexterous_sort.jpg" alt="ORCA Lab 双臂灵巧手分拣盒装物品">
    <figcaption>ORCA Lab 双臂灵巧手盒装物品分拣仿真</figcaption>
  </figure>
</div>

## 1. 本级适用与产出

<div class="orca-spec-grid-2">
  <div class="orca-spec-item"><strong>面向人群</strong>具身算法工程师、高校科研与仿真赛事团队</div>
  <div class="orca-spec-item"><strong>前置知识</strong>具备中级基础，熟悉 PyTorch 与模仿学习基础</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>推荐 Ubuntu 22.04/24.04，32 GB 及以上内存；π0.5 + LoRA 微调建议单卡 24 GB 及以上显存（RTX 4090 / 5090 或云端单卡，具体微调参数与显存占用由松应确认），ORCA Lab 26.11.1</div>
  <div class="orca-spec-item"><strong>独立产出</strong>≥50 条清洗数据集、实时闭环 π0.5 + LoRA 微调权重与 20 回合评测报告</div>
  <div class="orca-spec-item"><strong>跳级条件</strong>熟悉数采与 π0.5 + LoRA 闭环可直接学习高级 03 与特色课</div>
  <div class="orca-spec-item"><strong>后续项目</strong>具身操作竞赛、论文基线实验与特色课自动评测</div>
</div>

## 2. 本级三课内容

| 课次 | 主题 | 核心内容与独立产出 |
| --- | --- | --- |
| **高级 01** | **操作基础与分拣数采** | 末端位姿、坐标系、正逆运动学与抓取阶段拆分；免 VR 脚本批量采集与光照位置随机化，清洗产出 $\ge 50$ 条标准分拣数据集（提供预采示例数据集与 VR 采集对比） |
| **高级 02** | **π0.5 + LoRA 微调与闭环** | 按松应确认的微调参数与数据格式，用清洗后数据完成 π0.5 + LoRA 微调，跑通实时视觉、文本指令与本体状态闭环 |
| **高级 03** | **20 种子评测与优化** | 固定 20 组随机种子自动化评测，按数据、策略、视角与物理四类原因切片定位短板，迭代后同种子复测对比成功率 |

## 3. 核心技术要点

:::{admonition} π0.5 + LoRA 参数高效微调与实时闭环
:class: important

高级课主线采用开源视觉-语言-动作模型 **π0.5** 的 **LoRA 参数高效微调**方案，避开 70–80 GB 显存的全量微调，单卡 24 GB 及以上显存（如本地 RTX 4090 / 5090 或云端单卡，参考实测最低约 22.5 GB）即可完成微调与实时视觉闭环验证；具体 LoRA 微调参数、训练框架与验证配置由松应确认锁定，无本地 24 GB 显卡的学员也可结合预采示例数据、参考权重与云端单卡完成复现。
:::

- **免 VR 批量数采**：用自动化脚本替代 VR 遥操作设备，快速生成多视角轨迹并自动筛除抓偏等异常样本。
- **实时观测闭环**：推理阶段只读实时视觉画面与关节状态，不做开环轨迹回放，真实检验策略泛化能力。

<div class="orca-doc-links">
  <span class="orca-doc-links-label">官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/采集任务配置文件">采集任务配置</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/感知/传感器">传感器教程</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/物理仿真/外力应用与IK">外力应用与 IK</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/工具/Robomimic适配器">Robomimic 适配器</a>
</div>

## 4. 实践挑战

每节单课采用**两级实践挑战**（第一档为对着前文逐项完成的基础复现清单，第二档为独立实践）：

| 课次 | 第一档 · 基础复现（作业清单） | 第二档 · 独立实践 |
| --- | --- | --- |
| **高级 01** | 用脚本批量采集并清洗出 $\ge 50$ 条分拣轨迹，输出清洗统计 | 加入位置或光照随机化重新采集，对比清洗前后样本质量 |
| **高级 02** | 按松应确认的基线微调参数完成 π0.5 + LoRA 微调，并用实时视觉与关节状态跑通闭环分拣 | 调整 LoRA 微调关键超参（rank、学习率、训练步数或数据增强配置）重新微调，对比训练曲线与闭环表现 |
| **高级 03** | 固定 20 组随机种子跑完首轮评测，按四类原因归类失败回合 | 针对主要短板完成至少 1 轮迭代，用同一组 20 个随机种子复测并对比成功率 |

### 高级阶段综合挑战：双臂药品分拣端到端开发与优化

- **基础达标**：产出不少于 50 条清洗后的分拣轨迹及统计、可运行的 π0.5 + LoRA 微调策略权重，并跑完首轮 20 组固定种子评测与失败归因。
- **进阶优化**：针对主要失败原因完成至少 1 轮数据补充或策略调整，在相同 20 组种子复测中取得可量化的成功率提升，提交前后对比表、归因报告与回放录屏（亦可选择工业电柜操作作为平行进阶任务）。

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>高级课上线后，可按社区规范整理作品提交评审并参与交流共创：</p>
  <ul>
    <li>整理清洗后的数据统计、模型权重、评测对比表与回放录屏；</li>
    <li>在交流群与课程仓库 Issues 中交流数采、训练与评测问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">查看提交规范（开课开放）</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看项目作品库</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">答疑与交流方式</a>
  </div>
</div>
