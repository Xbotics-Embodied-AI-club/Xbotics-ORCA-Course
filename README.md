# ORCA Lab 物理 AI 仿真课程（Xbotics × 松应科技）

面向高校学生、机器人研发人员与具身智能开发者的 12 节纯仿真课程，基于 **ORCA Lab 26.11.1** 与免费云端 Sim-Ready 资产库构建，支持 Ubuntu 22.04/24.04 LTS 与 Windows 10/11 双系统。课程从 10 分钟快速体验与物理仿真基础起步，逐步推进到双足强化学习控制、双臂视觉模仿学习闭环与多物理场前沿实践。

- **在线结构化教程**：<https://xbotics-embodied-ai-club.github.io/Xbotics-ORCA-Course/>
- **当前实测版本**：ORCA Lab **26.11.1**（[官方下载](https://www.orca3d.cn/download.html) · [产品文档](https://docs.orca3d.cn/#/README)）
- **免费云端资产库**：<https://simassets.orca3d.cn/>

## 课程体系与学习路径

| 级别 | 主题 | 课次 | 阶段独立产出 |
| --- | --- | --- | --- |
| **快速开始** | 10 分钟上手体验 | Quick Start | 载入预制滚球骨牌场景，实操修改密度并保存配置 |
| **第一级 · 入门** | 物理仿真基础 | 入门 01–03 | 滚球撞骨牌闯关赛道（物理参数对照 → 脚本绕障 → 外部 USD 模型标定通关） |
| **第二级 · 中级** | 机器人控制与学习 | 中级 01–03 | MicroDuck 14 自由度双足关节控制、组合地形多传感观测与复杂地形强化学习策略 |
| **第三级 · 高级** | 具身智能应用开发 | 高级 01–03 | 免 VR 脚本数采双臂药品分拣数据集、实时视觉闭环 π0.5 + LoRA 微调策略与 20 组随机种子评测优化报告 |
| **特色课 · 前沿** | 智能场景与多物理场 | 特色 01–03 | MCP 智能体自然语言造景、Harness 自动回归评测框架与柔性机械臂 / 软体 / 流体多物理场交互 |

## 硬件要求摘要（完整分档见 `docs/setup.md`）

- **内存**：入门级最低 8 GB（仅适合小型简单场景），建议 **16 GB 及以上**；中级最低 16 GB、推荐 **32 GB 及以上**；高级与特色课推荐 **32 GB 及以上**（对齐 [ORCA Lab 官方文档](https://docs.orca3d.cn/#/OrcaLab/环境与安装/系统及显卡支持/硬件要求)）。
- **显卡**：入门级推荐 NVIDIA RTX 4060 及以上（8 GB+ 显存），或官方已验证的 AMD / 国产 GPU；中级并行强化学习建议 16 GB 及以上显存，高级 π0.5 + LoRA 微调建议单卡 24 GB 及以上显存（如 RTX 4090 / 5090 或云端单卡，具体微调参数由松应确认）。

## 一键安装 ORCA Lab 26.11.1

仓库已通过 `pyproject.toml` 与 `uv.lock` 锁定 Python 3.12、`orca-lab==26.11.1` 与 `orca-gym==26.11.1`（ORCA 核心包来自官方源 `pypi.orca3d.cn`，其余通用 Python 依赖来自 PyPI，支持 Ubuntu x86_64 与 Windows 64 位）。

1. 先在 [simassets.orca3d.cn](https://simassets.orca3d.cn/) 注册免费开发者账号，并订阅 **「新手实例库配套资产」**（约 737 MB）。
2. 确保本机已安装 `git` 与 `uv`（新装系统完整前置安装命令见 [环境安装与硬件配置](docs/setup.md)；Linux 安装 `uv` 后需执行 `source "$HOME/.local/bin/env"`，Windows 需重开终端）。
3. 克隆仓库、同步环境并启动 ORCA Lab（首次启动会自动打开浏览器登录账号）：

```bash
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync
mkdir my-works   # 存放自己保存的场景与作品
uv run orcalab
```

以后每次使用，进入 `Xbotics-ORCA-Course` 文件夹运行 `uv run orcalab` 即可。

## 开始学习

1. 点击 **资产 → 同步资产**，等待「新手实例库配套资产」下载完成。
2. 用 [10 分钟 Quick Start](https://xbotics-embodied-ai-club.github.io/Xbotics-ORCA-Course/quickstart.html) 跑通第一个骨牌场景。
3. 从 [入门 01：物理仿真基础操作](https://xbotics-embodied-ai-club.github.io/Xbotics-ORCA-Course/level-1/01-physics-basics.html) 开始逐课学习。
4. 完成每课第二档挑战后，按 [作品提交与评审](https://xbotics-embodied-ai-club.github.io/Xbotics-ORCA-Course/community.html#submit) 整理作品包。

## 目录说明

- `pyproject.toml` / `uv.lock`：一键同步 ORCA Lab 26.11.1 所需的全部基础依赖与安装源配置。
- `docs/`：Sphinx 结构化课程文档源码（含首页产品介绍、10 分钟 Quick Start、13 项开发能力地图、项目作品库、开发者社区与入门 01–03 完整教程；中级、高级与特色课路线页已发布，详细教程随课程进度陆续上线）。
- `level-01/`：入门 01–03 的场景配置文件（`layouts/`）、Python 控制脚本（`scripts/`）与三维资产（`assets/`）。
- `my-works/`：自己保存的场景与作品，由学员在本地新建，不会上传到仓库。

## 本地构建文档

```bash
uv run --no-project --python 3.12 --with-requirements docs/requirements.txt \
  sphinx-build -E -a -b html docs docs/_build/html
```
