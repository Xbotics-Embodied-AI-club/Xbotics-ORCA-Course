# ORCA Lab 开发能力地图

已有明确的项目需求时，从下表找到需要的能力，直接进入对应的课程、官方文档与仓库示例。

## 1. 13 项开发能力

<div class="orca-map-wrap">

| 开发能力 | 阶段 | 课程教程 | 官方文档 | 仓库示例 |
| --- | --- | --- | --- | --- |
| **场景搭建** | 入门 01 | [物理仿真基础操作](level-1/01-physics-basics.md) | [拖入资产与修改布局](https://docs.orca3d.cn/#/OrcaLab/场景与资产使用/拖入资产与修改布局) | [`level-01/layouts/`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/layouts) |
| **物理参数配置** | 入门 01 | [物理仿真基础操作](level-1/01-physics-basics.md) | [递归显示与编辑](https://docs.orca3d.cn/#/OrcaLab/操作指南/编辑器/递归显示与编辑) | [`domino-ice-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-ice-scene.json) |
| **Python 脚本控制** | 入门 02 | [仿真程序与脚本控制](level-1/02-script-control.md) | [仿真程序配置](https://docs.orca3d.cn/#/OrcaLab/仿真运行/仿真程序配置) · [什么是 OrcaGym](https://docs.orca3d.cn/#/OrcaGym/简介/什么是OrcaGym) | [`level-01/scripts/`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/scripts) |
| **三维资产导入** | 入门 03 | [外部三维资产导入](level-1/03-usd-import.md) | [USD 资产导入](https://docs.orca3d.cn/#/OrcaLab/场景与资产使用/USD资产导入) | [`level-01/assets/`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/tree/main/level-01/assets) |
| **机器人运动控制** | 中级 01 | [关节与 PD 运动控制](routes/level-2.md) | [关节控制](https://docs.orca3d.cn/#/OrcaGym/教程/机器人控制/关节控制) | [`01_pd_tuning.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/01_pd_tuning.py) |
| **传感器仿真** | 中级 02 | [组合地形与多传感器](routes/level-2.md) | [传感器教程](https://docs.orca3d.cn/#/OrcaGym/教程/感知/传感器) · [OrcaSensorSDK](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/OrcaSensorSDK说明) | [`04_terrain_sensors.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/04_terrain_sensors.py) |
| **强化学习** | 中级 03 | [多技能强化学习与编舞](routes/level-2.md) | [OrcaGym 环境 API](https://docs.orca3d.cn/#/OrcaGym/API参考/环境) · [RLlib 适配器](https://docs.orca3d.cn/#/OrcaGym/教程/工具/RLlib适配器) | [`05_play_onnx.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/05_play_onnx.py) |
| **仿真数据采集** | 高级 01 | [操作基础与分拣数采](routes/level-3.md) | [数采环境准备](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/数采软硬件环境准备) | 双臂分拣脚本数采 {bdg-secondary-line}`即将开放` |
| **模仿学习** | 高级 02 | [ACT 策略训练与闭环](routes/level-3.md) | [Robomimic 适配器](https://docs.orca3d.cn/#/OrcaGym/教程/工具/Robomimic适配器) | 轻量 ACT 策略闭环 {bdg-secondary-line}`即将开放` |
| **闭环评测** | 高级 03 | [批量评测、归因与优化](routes/level-3.md) | [Gymnasium 接口](https://docs.orca3d.cn/#/OrcaGym/核心概念/Gymnasium接口) | 20 组随机种子评测 {bdg-secondary-line}`即将开放` |
| **Agent 应用** | 特色 01 | [Agent 辅助场景生成](routes/level-4.md) | [MCP 使用指南](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/MCP使用指南) | MCP 造景与穿模校验 {bdg-secondary-line}`即将开放` |
| **自动化评测** | 特色 02 | [Harness 任务评测](routes/level-4.md) | [CLI 使用指南](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/CLI使用指南) | Harness 无人回归 {bdg-secondary-line}`即将开放` |
| **多物理场仿真** | 特色 03 | [多物理场交互](routes/level-4.md) | [软体仿真](https://docs.orca3d.cn/#/OrcaGym/教程/物理仿真/软体) | 柔体与流体耦合 {bdg-secondary-line}`即将开放` |

</div>

:::{admonition} 找不到对应能力或需要更多示例？
:class: hint

可前往 [ORCA Lab 官方文档](https://docs.orca3d.cn/#/README) 检索完整 API，或在 [课程仓库 Issues](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/issues) 提出你想看到的课程案例。
:::

## 2. 按背景选择路线

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">初次接触物理仿真</span>
      <h3><a href="quickstart.html">Quick Start → 入门 01–03</a></h3>
      <p>先用 10 分钟看清改参数带来的变化，再依次学习搭场景、写脚本和导入模型。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">足式运控与强化学习</span>
      <h3><a href="level-1/02-script-control.html">入门 02 → 中级 01–03</a></h3>
      <p>熟悉 Python 即可从脚本控制起步，沿关节控制、传感器、策略训练依次推进。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">桌面操作与多物理场研发</span>
      <h3><a href="routes/level-3.html">高级 01–03 → 特色课</a></h3>
      <p>具备 PyTorch 与模仿学习基础可直接进入高级；三节特色课互相独立，按项目选学。</p>
    </div>
  </div>
</div>
