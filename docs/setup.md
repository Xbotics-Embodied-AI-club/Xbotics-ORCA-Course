# 环境安装

本课程全程在 **ORCA Lab 26.11.1** 纯仿真环境中运行，无需购买机器人硬件。课程仓库已锁定松应官方国内源与全部依赖，克隆后一行 `uv sync` 即可完成环境安装。

## 1. 硬件与系统要求

| 项目 | 最低配置（入门级） | 推荐配置（中高级训练） |
| --- | --- | --- |
| **操作系统** | Ubuntu 22.04/24.04 或 Windows 10/11 | Ubuntu 22.04 / 24.04（64 位） |
| **显卡** | NVIDIA RTX 4060（8 GB 显存） | NVIDIA RTX 4070 / 4080 / 4090（12–24 GB） |
| **内存与硬盘** | 32 GB 内存，30 GB 可用空间 | 32–64 GB 内存，80 GB 可用空间 |
| **显卡驱动** | 支持 Vulkan 与 CUDA 12.x 的官方驱动 | 支持 Vulkan 与 CUDA 12.x 的最新官方驱动 |

## 2. 一键安装与启动（`uv sync`）

仓库根目录的 [`pyproject.toml`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/pyproject.toml) 已锁定 Python 3.12、`orca-lab==26.11.1`、`orca-gym==26.11.1` 及国内官方源 `pypi.orca3d.cn`，`uv sync` 会自动拉取对应系统的 Python 3.12 与全部组件，无需手动下载安装包。

::::{tab-set}

:::{tab-item} Ubuntu（22.04 / 24.04）
:sync: ubuntu

```bash
# 1. 确认 NVIDIA 专有驱动正常
nvidia-smi

# 2. 安装 uv（已安装可跳过）与视频编码基础库
curl -LsSf https://astral.sh/uv/install.sh | sh
sudo apt-get update && sudo apt-get install -y libx265-dev

# 3. 克隆课程仓库并一键同步 ORCA Lab 26.11.1 环境
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync

# 4. 启动 ORCA Lab（主视口显示棋盘格地面即安装成功）
uv run orcalab

# 5. （中级 03 并行强化学习训练按需加装，入门与回放无需此步）
uv sync --extra rl
```
:::

:::{tab-item} Windows（10 / 11 PowerShell）
:sync: windows

```powershell
# 1. 确认 NVIDIA 显卡驱动正常
nvidia-smi

# 2. 安装 uv（已安装可跳过；安装后重开终端生效）
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 3. 克隆课程仓库并一键同步 ORCA Lab 26.11.1 环境
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync

# 4. 启动 ORCA Lab（主视口可流畅旋转视角即安装成功）
uv run orcalab

# 5. （中级 03 并行强化学习训练按需加装，入门与回放无需此步）
uv sync --extra rl
```
:::

::::

## 3. 登录免费云端资产库

1. 访问 [simassets.orca3d.cn](https://simassets.orca3d.cn/) 注册免费开发者账号。
2. 在 ORCA Lab 顶部菜单 **用户 → 登录** 处登录同一账号，即可进入 [入门 01：物理仿真基础操作](level-1/01-physics-basics.md)。

## 4. 常见问题

:::{dropdown} 启动 ORCA Lab 后视口黑屏或闪退
- **原因**：双显卡机型默认走了集成显卡，或驱动过旧不支持当前 Vulkan。
- **处理**：运行 `nvidia-smi` 核对驱动；笔记本请在系统图形设置中将 ORCA Lab 指定为高性能 NVIDIA 显卡。
:::

:::{dropdown} 登录后看不到云端资产列表
- **原因**：本地代理阻断，或尚未在网页订阅免费资产包。
- **处理**：确认浏览器可打开 `simassets.orca3d.cn`；在网页订阅免费资产包后，回到软件点击 **资产 → 同步资产**。
:::
