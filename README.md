# ORCA 物理 AI 仿真课程（Xbotics × 松应科技）

面向高校学生与具身智能开发者的 12 节纯仿真课程，基于 **ORCA Lab 26.11.1** 与免费云端资产库构建，支持 Ubuntu 22.04/24.04 与 Windows 10/11 双系统，从物理仿真基础到强化学习、模仿学习闭环与多物理场求解逐级推进。

- **在线结构化教程**：https://xbotics-embodied-ai-club.github.io/Xbotics-ORCA-Course/
- **锁定软件版本**：ORCA Lab 26.11.1（官方下载：<https://www.orca3d.cn/download.html>）
- **云端资产库**：<https://simassets.orca3d.cn/>

## 课程体系

| 级别 | 主题 | 课次 | 阶段独立产出 |
| --- | --- | --- | --- |
| **第一级 · 入门** | 物理仿真基础 | 入门 01–03 | 滚球撞骨牌闯关赛道（零代码对照 → 键盘绕障 → 自导保龄球瓶通关复位） |
| **第二级 · 中级** | 机器人控制与学习 | 中级 01–03 | MicroDuck 双足机器人复杂地形强化学习行走策略（配合 MiniDuck 网页仿真台） |
| **第三级 · 高级** | 具身智能应用开发 | 高级 01–03 | 双臂药品分拣数据集、纯实时闭环 ACT 策略与 20 回合评测提分报告 |
| **特色课 · 前沿** | 智能场景与多物理场 | 特色 01–03 | MCP 智能体自然语言造景、Harness 自动评测框架与柔体/流体/自研求解器 |

## 一键安装 ORCA Lab 26.11.1

仓库已通过 `pyproject.toml` 与 `uv.lock` 锁定 Python 3.12、`orca-lab==26.11.1`、`orca-gym==26.11.1` 及国内官方源 `pypi.orca3d.cn`（支持 Ubuntu x86_64 与 Windows 64 位）：

```bash
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync
uv run orcalab
```

## 仓库目录

- `pyproject.toml` / `uv.lock`：一键同步 ORCA Lab 26.11.1 所需的全部依赖与国内安装源。
- `docs/`：Sphinx 结构化课程文档源码（MyST Markdown + `sphinx-book-theme`），推送至 `main` 后由 GitHub Actions 自动构建并发布至 GitHub Pages。
- `level-01/layouts/`：入门 01–03 实测场景布局（`domino-scene.json`、`domino-ice-scene.json`、`domino-turn-scene.json`、`domino-obstacle-scene.json`、`domino-capstone-scene.json`）。
- `level-01/scripts/`：入门 02 可运行控制脚本（`01_minimal_loop.py` 最小主循环与步长对照、`02_keyboard_ball.py` 键盘绕障控球与一键复位）。
- `level-01/assets/`：入门 03 外部 OpenUSD 保龄球瓶模型对照（`bowling_pin_raw.usda` 未校准原件与 `bowling_pin_ready.usda` 物理标定件）。
- `level-02/layouts/`：中级 01–03 实测 MicroDuck 场景布局（`microduck-flat.json`、`microduck-arena.json`、`microduck-terrain.json`、`microduck-skills.json`）。
- `level-02/scripts/`：中级 01–03 公共模块与实测脚本（`duck_common.py`、`01_pd_tuning.py`、`02_keyboard_pose.py`、`03_build_terrains.py`、`04_terrain_sensors.py`、`05_play_onnx.py`、`06_train_ppo.py`、`07_dance_mimic.py`）。
- `level-02/assets/`、`level-02/policies/` 与 `level-02/motions/`：MicroDuck MJCF 模型、严格凸体化组合地形 `.usda`、行走/多技能/SuperMimic ONNX 策略权重与 `.mdm` 舞蹈编排曲目。

## 本地构建文档

```bash
uv run --no-project --python 3.12 --with-requirements docs/requirements.txt \
  sphinx-build -E -a -b html docs docs/_build/html
```
