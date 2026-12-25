# 环境安装与硬件配置

本课程全程在 **ORCA Lab 26.11.1** 纯仿真环境中运行，无需购买机器人硬件。开课前按顺序做三件事：核对电脑配置，注册账号并订阅免费资产包，安装 ORCA Lab 并完成首次启动。

## 1. 硬件与系统要求

按学习阶段参考以下硬件配置（完整支持清单见 [ORCA Lab 硬件与显卡要求](https://docs.orca3d.cn/#/OrcaLab/环境与安装/系统及显卡支持/硬件要求) 与 [安装环境 FAQ](https://docs.orca3d.cn/#/FAQ/OrcaLab常见问题/01-安装环境)）：

| 组件 | 入门级（基础体验） | 中级开发（控制与仿真） | 高级与并行训练（数采 / 训练 / 多物理场） |
| --- | --- | --- | --- |
| **操作系统** | Ubuntu 22.04 / 24.04 LTS 或 Windows 10 / 11（64 位） | Ubuntu 22.04 / 24.04 LTS 或 Windows 10 / 11 | 推荐 Ubuntu 22.04 / 24.04 LTS（64 位） |
| **处理器（CPU）** | Intel i5 / AMD Ryzen 5（6 核 12 线程以上） | Intel i7 / AMD Ryzen 7 及以上 | Intel i7 / i9 或 AMD Ryzen 7 / 9 |
| **内存（RAM）** | **最低 8 GB**（仅适合小型简单场景，多任务易遇瓶颈），**建议 16 GB 及以上** | **最低 16 GB，推荐 32 GB 及以上**（单个仿真与多传感器流畅运行） | **32 GB 及以上**（并行训练、批量数采与多物理场仿真） |
| **可用存储** | 50 GB 以上 SSD（基础课程与资产缓存） | 100 GB 以上 SSD | 200 GB 以上 NVMe SSD（资产库与数据集存储） |
| **显卡（GPU）** | NVIDIA RTX 4060 及以上（8 GB+ 显存），或官方文档列出的其他支持显卡 | NVIDIA RTX 4060+（并行训练建议 16 GB 显存，如 RTX 4070 Ti SUPER / 4080 / 5080 及以上） | NVIDIA RTX 4090 / 5090 或云端单卡（高级 π0.5 + LoRA 微调建议 24 GB+ 显存，具体微调参数与显存占用以松应确认配置为准） |
| **显卡驱动** | NVIDIA 40 系推荐 535–580，595 同样可用；50 系为 550–580，Linux 建议 570 及以上；需支持 Vulkan | 版本与入门级相同，需支持 Vulkan 与 CUDA 12.x | 版本与入门级相同，需支持 Vulkan 与 CUDA 12.x |

:::{admonition} 显卡兼容与选型说明
:class: important

除 NVIDIA RTX 40/50 系列（含 5090 / 5080 / 5070 / 4090 / 4080 / 4070 / 4060）及 RTX 3090 外，ORCA Lab 也支持 AMD Radeon RX 9070 XT / 7900 XTX 与国产显卡（砺算科技 LX ULTRA / LX MAX / LX Pro、摩尔线程 MTT S80，具体系统支持以 [官方文档](https://docs.orca3d.cn/#/OrcaLab/环境与安装/系统及显卡支持/硬件要求) 为准）。

课程中的强化学习并行训练与高级课 `π0.5 + LoRA` 策略微调依赖 CUDA 环境，建议使用 NVIDIA RTX 显卡（中级并行训练建议 16 GB+ 显存，高级 `π0.5 + LoRA` 微调建议单卡 24 GB+ 显存或云端单卡，具体微调参数由松应确认锁定）。使用其他架构显卡体验 ORCA Lab 时，请先按官方文档核对系统与驱动版本。
:::

(asset-sync)=
## 2. 注册账号并订阅免费云端资产包

课程用到的斜坡、小球、骨牌等 39 个三维物体都在一个免费资产包里，ORCA Lab 首次启动时也要登录账号。先在网页上完成注册和订阅：

1. 打开 [simassets.orca3d.cn](https://simassets.orca3d.cn/)，点击「登录 / 注册」，用手机号或邮箱接收验证码登录，也可以使用微信或 GitHub 账号。
2. 把搜索框左侧的下拉框切换到「资产包」，搜索「新手实例库」，打开 **「新手实例库配套资产」**（39 个三维物体，约 737 MB）。
3. 点击「订阅资产包」，在确认窗口中点击「订阅」，全程免费。

<div class="orca-step-shots orca-step-shots-3 orca-step-shots-1610">
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">切到「资产包」再搜索</span></div>
    <img src="_static/media/steps/op-subscribe-2.jpg" alt="在资产库搜索框左侧切换到资产包并搜索新手实例库" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">点击「订阅资产包」</span></div>
    <img src="_static/media/steps/op-subscribe-3.jpg" alt="在新手实例库配套资产页面查看 39 个资产并点击订阅资产包" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">确认窗口点「订阅」</span></div>
    <img src="_static/media/steps/op-subscribe-4.jpg" alt="在确认订阅资产包窗口点击订阅" loading="lazy">
  </div>
</div>

## 3. 安装 ORCA Lab 并首次启动

### 3.1 安装

课程用 **uv** 管理 Python 环境。它读取课程仓库里的 [`pyproject.toml`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/pyproject.toml)，一条 `uv sync` 就能装好 Python 3.12、ORCA Lab 26.11.1、OrcaGym 26.11.1 和其余依赖，不需要另外下载安装包。打开终端（Windows 使用 PowerShell），按自己的系统依次执行：

::::{tab-set}

:::{tab-item} Ubuntu 22.04 / 24.04
:sync: ubuntu

```bash
# 1. 核对显卡与驱动版本
nvidia-smi

# 2. 安装系统基础工具与视频编码库（新装 Ubuntu 桌面版通常默认不含 curl 与 git）
sudo apt-get update && sudo apt-get install -y curl git build-essential libx265-dev

# 3. 安装 uv 并立即刷新当前终端 PATH（已安装可跳过）
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"

# 4. 下载课程仓库，安装 ORCA Lab 26.11.1
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync

# 5. 新建 my-works 文件夹存放自己的作品，然后启动 ORCA Lab
mkdir my-works
uv run orcalab
```
:::

:::{tab-item} Windows 10 / 11
:sync: windows

```powershell
# 1. 核对显卡与驱动版本（如未安装 Git，请先从 https://git-scm.com/downloads/win 安装）
nvidia-smi

# 2. 安装 uv（已安装可跳过；安装完成后请关闭并重新打开 PowerShell 窗口）
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 3. 下载课程仓库，安装 ORCA Lab 26.11.1
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync

# 4. 新建 my-works 文件夹存放自己的作品，然后启动 ORCA Lab
mkdir my-works
uv run orcalab
```
:::

::::

### 3.2 首次启动

第一次运行 `uv run orcalab`，按下面的顺序完成登录与资产同步：

1. **浏览器登录**：主窗口出现前会先弹出「DataLink 用户认证」小窗，并自动打开浏览器登录页。用第 2 节的账号登录，授权完成后主窗口自动打开，视口里显示棋盘格地面。
2. **选择是否发送统计数据**：第一次进入时会询问，按自己的意愿选择，两种选择都能正常使用软件。
3. **切换为中文界面**：界面显示英文时，点击 **Settings → Settings**，把语言改为简体中文，重启 ORCA Lab 后生效。
4. **同步资产**：点击 **资产 → 同步资产**，等待「新手实例库配套资产」下载完成，首次同步通常需要几分钟。
5. **核对结果**：右下角显示「资产同步：已完成」后，在资产栏左侧点选「新手实例库配套资产」，右上角显示 `39 / … 个资产`，环境就准备好了。

<div class="orca-step-shots orca-step-shots-3 orca-step-shots-1610">
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点「资产 → 同步资产」</span></div>
    <img src="_static/media/steps/op-sync-2.jpg" alt="在资产下拉菜单点击同步资产" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">等待资产包下载完成</span></div>
    <img src="_static/media/steps/op-sync-3.jpg" alt="资产包同步窗口显示新手实例库配套资产已是最新" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">右下角显示已完成</span></div>
    <img src="_static/media/steps/op-sync-4.jpg" alt="资产栏加载出新资产，右下角显示资产同步已完成" loading="lazy">
  </div>
</div>

### 3.3 以后每次启动

软件只需安装一次。以后打开终端，进入课程仓库再启动：

```bash
cd Xbotics-ORCA-Course
uv run orcalab
```

`Xbotics-ORCA-Course` 就是各课所说的 **课程仓库根目录**，教程里的命令都在这里运行：

- `level-01/`：课程自带的场景、脚本与三维资产，按原样使用。
- `my-works/`：自己保存的场景与作品，提交作品时也从这里打包。

ORCA Lab 运行期间会一直占用启动它的终端；需要再运行 Python 脚本时，另开一个终端并进入同一个文件夹。

环境准备好以后，先用 [10 分钟 Quick Start](quickstart.md) 跑通第一个场景，再进入 [入门 01：物理仿真基础操作](level-1/01-physics-basics.md)。

## 4. 常见问题

:::{dropdown} 终端提示找不到 uv 命令
:icon: question
- **原因**：uv 刚装好，当前终端还没有读到它的安装路径。
- **处理**：Ubuntu 运行 `source "$HOME/.local/bin/env"`；Windows 关闭并重新打开 PowerShell，再进入课程仓库继续执行。
:::

:::{dropdown} uv sync 下载很慢或中途断开
:icon: question
- **原因**：ORCA Lab 与 OrcaGym 从松应官方源 `pypi.orca3d.cn` 下载，其余依赖来自 PyPI，耗时取决于网络。
- **处理**：重新运行 `uv sync`，已经下载好的包不会重复下载。
:::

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
