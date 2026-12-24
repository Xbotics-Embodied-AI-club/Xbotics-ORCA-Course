# 特色课：智能场景与多物理场

基于 **ORCA Lab** 的三节独立前沿专题，覆盖 **Agent 辅助造景与校验**、**Harness 场景与自动评测** 以及 **多物理场与实时求解器**，三节专题相互独立，可按研究或工程需求单选学习。

:::{admonition} 课程上线进度
:class: note

特色 01–03 详细图文、配套交互式工程与示例场景将随课程进度同步上线；本页先列出三节专题的路线与目标。
:::

<div class="orca-shots">
  <figure class="orca-shot-fig">
    <img src="../_static/media/l4_scene_tabletop.jpg" alt="ORCA Lab 中智能体生成多物体交互工作台场景">
    <figcaption>ORCA Lab 中智能体生成多物体交互工作台</figcaption>
  </figure>
  <figure class="orca-shot-fig">
    <img src="../_static/media/l4_multiphys_fluid.jpg" alt="ORCA Lab 颗粒流体与刚体耦合多物理场实时仿真">
    <figcaption>ORCA Lab 颗粒流体与刚体耦合多物理场仿真</figcaption>
  </figure>
</div>

## 1. 本级适用与产出

<div class="orca-spec-grid-2">
  <div class="orca-spec-item"><strong>面向人群</strong>高阶具身开发者、自动化测试与仿真引擎研究员</div>
  <div class="orca-spec-item"><strong>前置知识</strong>Python 工程开发能力（特色 03 求解器方向需偏微分方程基础）</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>Ubuntu / Windows，RTX 40 系+、32 GB 及以上内存（特色 01 需配置大模型 API 密钥）</div>
  <div class="orca-spec-item"><strong>独立产出</strong>MCP 造景对比报告、Harness 评测模板、多物理场交互场景或自定义求解器</div>
  <div class="orca-spec-item"><strong>选修方式</strong>无需前置依赖，可按需任选其中一节或多节切入</div>
  <div class="orca-spec-item"><strong>后续项目</strong>大规模场景合成、持续回归评测平台与底层物理求解研发</div>
</div>

## 2. 三节独立专题

| 课次 | 主题 | 核心内容与独立产出 |
| --- | --- | --- |
| **特色 01** | **Agent 辅助造景与校验** | 接入 ORCA Lab 内置 MCP 工具链用自然语言生成 $\ge 8$ 物体交互工作台；对比手动搭建与 Agent 生成的耗时、人工干预次数与物理交互效果，自动检测并修正浮空与穿模 |
| **特色 02** | **Harness 场景与自动评测** | 基于 Harness 配置化定义任务初始化、成功判定、超时与自动复位；自主衍生 $\ge 2$ 个任务变体，自动连跑 10 轮输出成功率汇总与失败归因 |
| **特色 03** | **多物理场与实时求解器** | **实践 A**：从柔性机械臂、软体与柔体交互、流体交互中选一个场景，免 VR 脚本复现并做参数对照；**实践 B**：基于开放实时求解器仓库编写并验证简易热传导或电磁场求解器（任选其一达标） |

## 3. 特色 03：多物理场耦合的四个方向

ORCA Lab 自研多物理场耦合，让刚体机器人与柔体、流体在同一场景中相互作用。特色 03 按下面四个方向组织展示与实践：

| 方向 | 场景 | 对照参数与观察重点 |
| --- | --- | --- |
| **柔性机械臂** | 柔性连杆搬运与启停控制 | 改刚度与阻尼，看末端挠度与残余振动的衰减时间 |
| **软体机器人 / 柔体交互** | 双臂叠衣、软体夹持易变形物体 | 改拉伸刚度、弯曲刚度与夹爪摩擦，看布料是否滑脱、夹持形变是否过大 |
| **流体交互** | 试管或水壶倒水、机器人涉水 | 改粘性、密度与倾倒速度，看洒漏量；涉水时看水流对腿部受力与步态的影响 |
| **实时求解器扩展** | 热传导、电磁场等自定义方程 | 与解析解或细网格结果比对误差，并记录单步耗时 |

<div class="orca-doc-links">
  <span class="orca-doc-links-label">官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/MCP使用指南">MCP 使用指南</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/CLI使用指南">CLI 使用指南</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/物理仿真/软体">软体仿真</a>
</div>

## 4. 实践挑战

特色 01、02 采用「基础复现（作业清单）+ 独立实践」两级结构；特色 03 面向不同背景开发者，设为实践 A 与实践 B 二选一：

| 课次 | 第一档 · 基础复现（作业清单） | 第二档 · 独立实践 |
| --- | --- | --- |
| **特色 01** | 对 $\ge 8$ 物体工作台完成手动搭建与 Agent 生成双路径复现与穿模校验 | 自定义多物体交互工作台，提交两份场景文件、耗时与人工干预对比表及录屏 |
| **特色 02** | 注册 Harness 评测模板并自动连跑 10 轮，输出汇总日志 | 衍生 $\ge 2$ 个自定义任务变体并连跑 10 轮，提交配置、汇总日志与失败归因 |
| **特色 03** | **任选其一达标**：实践 A（复现非刚体场景并做三档参数对照，交脚本、同视角录屏与曲线）或实践 B（跑通自定义热传导 / 电磁场求解器，交源码、误差对比与单步耗时） | 在所选方向上扩展新工况参数或自定义边界条件，输出量化分析报告 |

## 5. 适用场景

- **批量场景合成**：用对话式智能体生成随机化工作台与房间布局，再用物理校验筛除穿模与浮空，省去逐个手摆的时间。
- **自动回归评测**：每次策略更新自动跑完多组场景变体，直接产出结构化成功率日志。
- **非刚体与底层求解扩展**：切入柔体操作、流体交互及自定义物理方程实时求解开发。

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>特色课上线后，可按社区规范整理作品提交评审并参与交流共创：</p>
  <ul>
    <li>整理场景配置文件、脚本代码、评测日志与演示录屏；</li>
    <li>在交流群与课程仓库 Issues 中交流造景、评测与多物理场问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">查看提交规范（开课开放）</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看项目作品库</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">答疑与交流方式</a>
  </div>
</div>
