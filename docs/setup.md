# 环境安装与硬件配置

本课程全程在 **ORCA Lab 26.11.1** 纯仿真环境中运行，无需购买机器人硬件。先注册账号并订阅免费资产包，再用一行 `uv sync` 配置环境，首次启动完成浏览器登录后即可同步资产开始学习。

## 1. 硬件与系统要求

按学习阶段参考以下硬件配置（完整支持清单见 [ORCA Lab 硬件与显卡要求](https://docs.orca3d.cn/#/OrcaLab/环境与安装/系统及显卡支持/硬件要求) 与 [安装环境 FAQ](https://docs.orca3d.cn/#/FAQ/OrcaLab常见问题/01-安装环境)）：

| 组件 | 入门级（基础体验） | 中级开发（控制与仿真） | 高级与并行训练（数采 / 训练 / 多物理场） |
| --- | --- | --- | --- |
| **操作系统** | Ubuntu 22.04 / 24.04 LTS 或 Windows 10 / 11（64 位） | Ubuntu 22.04 / 24.04 LTS 或 Windows 10 / 11 | 推荐 Ubuntu 22.04 / 24.04 LTS（64 位） |
| **处理器（CPU）** | Intel i5 / AMD Ryzen 5（6 核 12 线程以上） | Intel i7 / AMD Ryzen 7 及以上 | Intel i7 / i9 或 AMD Ryzen 7 / 9 |
| **内存（RAM）** | **最低 8 GB**（仅适合小型简单场景，多任务易遇瓶颈），**建议 16 GB 及以上** | **最低 16 GB，推荐 32 GB 及以上**（单个仿真与多传感器流畅运行） | **32 GB 及以上**（并行训练、批量数采与多物理场仿真） |
| **可用存储** | 50 GB 以上 SSD（基础课程与资产缓存） | 100 GB 以上 SSD | 200 GB 以上 NVMe SSD（资产库与数据集存储） |
| **显卡（GPU）** | NVIDIA RTX 4060 及以上（8 GB+ 显存），或官方文档列出的其他支持显卡 | NVIDIA RTX 4060+（并行训练建议 16 GB 显存，如 RTX 4070 Ti SUPER / 4080 / 5080 及以上） | NVIDIA RTX 4070 Ti SUPER / 4080 / 4090 / 5080 / 5090（建议 16 GB+ 显存） |
| **显卡驱动** | NVIDIA 40 系推荐 $535.00$–$580.00$（实测 $595$ 可用）；50 系按官方文档 $550.00$–$580.00$（Linux 建议 $\ge 570$，支持 Vulkan） | 同左，支持 Vulkan 与 CUDA 12.x | 同左，支持 Vulkan 与 CUDA 12.x |

:::{admonition} 显卡兼容与选型说明
:class: important

除 NVIDIA RTX 40/50 系列（含 5090 / 5080 / 5070 / 4090 / 4080 / 4070 / 4060）及 RTX 3090 外，ORCA Lab 也支持 AMD Radeon RX 9070 XT / 7900 XTX 与国产显卡（砺算科技 LX ULTRA / LX MAX / LX Pro、摩尔线程 MTT S80，具体系统支持以 [官方文档](https://docs.orca3d.cn/#/OrcaLab/环境与安装/系统及显卡支持/硬件要求) 为准）。

课程中的强化学习并行训练与高级课轻量 `ACT` 策略训练依赖 CUDA 环境，建议使用 NVIDIA RTX 显卡（消费级 16 GB 及以上显存即可完成本地训练）。使用其他架构显卡体验 ORCA Lab 时，请先按官方文档核对系统与驱动版本。
:::

(asset-sync)=
## 2. 注册账号并订阅免费云端资产包

ORCA Lab 首次启动会在打开主窗口前要求登录账号。先完成网页注册与资产包订阅，下一步启动软件后就能直接登录并同步资产：

1. 访问 [simassets.orca3d.cn](https://simassets.orca3d.cn/) 注册免费开发者账号。
2. 登录后在网页端切换到「资产包」，搜索并免费订阅 **「新手实例库配套资产」**（含 39 个基础三维物体，约 737 MB）。

## 3. 一键安装与首次启动登录

仓库根目录的 [`pyproject.toml`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/pyproject.toml) 已锁定 Python 3.12、`orca-lab==26.11.1` 与 `orca-gym==26.11.1`：ORCA 核心包从松应官方源 `pypi.orca3d.cn` 拉取，其余通用 Python 依赖来自 PyPI。执行 `uv sync` 即可自动配齐对应系统的 Python 3.12 与全部基础依赖，无需手工逐个下载安装包。

::::{tab-set}

:::{tab-item} Ubuntu（22.04 / 24.04 LTS）
:sync: ubuntu

```bash
# 1. 核对显卡与驱动版本
nvidia-smi

# 2. 安装系统基础工具与视频编码库（新装 Ubuntu 桌面版通常默认不含 curl 与 git）
sudo apt-get update && sudo apt-get install -y curl git build-essential libx265-dev

# 3. 安装 uv 并立即刷新当前终端 PATH（已安装可跳过）
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"

# 4. 克隆课程仓库并一键同步 ORCA Lab 26.11.1 环境
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync

# 5. 启动 ORCA Lab（首次启动会自动弹出浏览器登录第 2 节注册的账号）
uv run orcalab
```
:::

:::{tab-item} Windows（10 / 11 PowerShell）
:sync: windows

```powershell
# 1. 核对显卡与驱动版本（如未安装 Git，请先从 https://git-scm.com/downloads/win 安装）
nvidia-smi

# 2. 安装 uv（已安装可跳过；安装完成后请关闭并重新打开 PowerShell 窗口）
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 3. 克隆课程仓库并一键同步 ORCA Lab 26.11.1 环境
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync

# 4. 启动 ORCA Lab（首次启动会自动弹出浏览器登录第 2 节注册的账号）
uv run orcalab
```
:::

::::

运行 `uv run orcalab` 后按以下三步完成首次就绪：

1. **浏览器登录**：首次启动会在主窗口出现前自动打开浏览器登录页，使用第 2 节注册的账号登录；授权完成后 ORCA Lab 主编辑器自动打开并显示棋盘格地面。
2. **切换中文界面（如需要）**：系统语言非中文时软件默认显示英文界面，可点击顶部菜单 **Settings → Settings** 将语言改为简体中文，重启 ORCA Lab 生效。
3. **同步云端资产**：点击顶部菜单 **资产 → 同步资产**，等待下载「新手实例库配套资产」（约 737 MB，首次同步通常需要几分钟）；待底部资产栏加载出新资产且右下角显示「资产同步：已完成」，即可先花 10 分钟跑通 [10 分钟 Quick Start](quickstart.md)，或直接进入 [入门 01：物理仿真基础操作](level-1/01-physics-basics.md)。

## 4. 常见问题

:::{dropdown} 启动 ORCA Lab 后视口黑屏或闪退
:icon: question
- **原因**：双显卡笔记本默认启用了集成显卡，或显卡驱动过旧不支持当前 Vulkan。
- **处理**：运行 `nvidia-smi` 核对驱动版本是否达到官方要求；笔记本请在系统图形设置中将 ORCA Lab 指定为独立显卡运行。
:::

:::{dropdown} 8 GB 内存机器运行复杂场景卡顿或报错退出
:icon: question
- **原因**：8 GB 为官方最低体验配置，同时打开编辑器、大场景资产与 Python 脚本易触及内存瓶颈。
- **处理**：关闭无关后台应用并先使用轻量场景（如入门 01 滚球骨牌）体验；进入中高级课程与多物体仿真建议升级至 16 GB–32 GB 内存。
:::

:::{dropdown} 登录后看不到云端资产列表或同步较慢
:icon: question
- **原因**：尚未在资产库网页订阅对应免费资产包，或网络代理拦截了下载请求；首次同步 39 个基础资产约 737 MB，耗时取决于带宽。
- **处理**：确认浏览器可正常打开 `simassets.orca3d.cn` 且已订阅「新手实例库配套资产」，回到软件点击 **资产 → 同步资产** 并等待右下角提示完成。
:::
