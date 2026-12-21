# 特色课：智能造景、Harness 自动评测与多物理场

三节彼此独立的前沿专题，覆盖 **Agent 辅助场景生成与校验**、**Harness 自动化任务评测** 以及 **多物理场交互与自定义实时求解器**，按研究或工程需求单选学习。

<div class="orca-shots">
  <img src="../_static/media/l4_scene_tabletop.jpg" alt="AI 智能体生成多物体交互工作台场景">
  <img src="../_static/media/l4_multiphys_fluid.jpg" alt="颗粒流体与刚体耦合多物理场实时仿真">
</div>

## 1. 本级适用与产出

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>面向人群</strong>高阶具身开发者、自动化测试与仿真引擎研究员</div>
  <div class="orca-spec-item"><strong>前置知识</strong>Python 工程开发能力（特色 03 需偏微分方程基础）</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>Ubuntu / Windows，RTX 40 系+、32 GB 内存（特色 01 需 LLM API）</div>
  <div class="orca-spec-item"><strong>独立产出</strong>MCP 造景对比报告、Harness 多变体评测模板、多物理场或求解器</div>
  <div class="orca-spec-item"><strong>跳级条件</strong>三节专题互相独立，按需求单选学习</div>
  <div class="orca-spec-item"><strong>后续项目</strong>大规模场景合成、持续回归评测平台与底层物理求解研发</div>
</div>

## 2. 三节独立专题

| 课次 | 主题 | 核心内容与独立产出 |
| --- | --- | --- |
| **特色 01** | Agent 辅助场景生成与校验 | 接入 ORCA 内置 MCP 工具链用自然语言生成 $\ge 8$ 物体交互工作台；对比手动搭建与 Agent 生成的耗时、人工干预次数与物理交互效果，自动检测并修正浮空与穿模 |
| **特色 02** | Harness 场景搭建与任务执行 | 基于 Harness 配置化定义任务初始化、成功判定、超时与自动复位；自主衍生 $\ge 2$ 个任务变体，无人值守连跑 10 轮输出成功率汇总与失败归因 |
| **特色 03** | 多物理场交互与实时求解器 | **实践 A**：免 VR 脚本复现柔体叠衣服与流体试管倒水并做刚度、阻尼、粘性对照；**实践 B**：基于开放实时求解器仓库编写并验证简易热传导或电磁场求解器（任选其一达标） |

## 3. 适用场景

- **批量场景合成**：用对话式智能体生成随机化工作台与房间布局，再用物理校验筛除穿模与浮空，省去逐个手摆的时间。
- **无人值守回归测试**：每次策略更新自动跑完多组场景变体，直接产出结构化成功率日志。
- **非刚体与底层求解扩展**：切入柔体操作、流体交互及自定义物理方程实时求解开发。
