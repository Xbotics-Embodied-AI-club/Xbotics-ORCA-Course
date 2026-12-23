# 环境安装与硬件配置

本课程全程在 **ORCA Lab 26.11.1** 纯仿真环境中运行，无需购买机器人硬件。课程仓库已锁定官方安装源与全部依赖，克隆后一行 `uv sync` 即可完成环境配置。

## 1. 硬件与系统要求（对照官方分档）

以下配置严格对照 [ORCA Lab 官方《硬件与显卡要求》](https://docs.orca3d.cn/#/OrcaLab/环境与安装/系统及显卡支持/硬件要求) 与 [《安装环境 FAQ》](https://docs.orca3d.cn/#/FAQ/OrcaLab常见问题/01-安装环境) 整理，便于开发者按自身学习阶段准确选型：

| 组件 | 入门级（基础体验） | 标准推荐（中级开发） | 进阶推荐（并行训练与数采） |
| --- | --- | --- | --- |
| **操作系统** | Ubuntu 22.04 / 24.04 LTS 或 Windows 10 / 11（64 位） | Ubuntu 22.04 / 24.04 LTS 或 Windows 10 / 11 | Ubuntu 22.04 / 24.04 LTS（64 位） |
| **处理器（CPU）** | Intel i5 / AMD Ryzen 5（6 核 12 线程以上） | Intel i7 / AMD Ryzen 7 及以上 | Intel i7 / i9 或 AMD Ryzen 7 / 9 |
| **内存（RAM）** | **最低 8 GB**（仅适合小型简单场景，多任务易遇瓶颈），**建议 16 GB 及以上** | **16 GB – 32 GB**（单个仿真与基础资产流畅运行） | **32 GB 及以上**（大型复杂场景、多仿真并行与批量数采） |
| **可用存储** | 50 GB 以上 SSD（基础课程与资产缓存） | 100 GB 以上 SSD | 200 GB 以上 NVMe SSD（资产库与数据集存储） |
| **显卡（GPU）** | NVIDIA RTX 4060 及以上（8 GB+ 显存），或官方已验证的异构算力显卡 | NVIDIA RTX 4070 / 4080 / 5070 / 5080（12–16 GB 显存） | NVIDIA RTX 4080 / 4090 / 5080 / 5090（16–24 GB+ 显存） |
| **显卡驱动** | NVIDIA 40 系 $\ge 535.00$；50 系 $\ge 550.00$（实测 595 驱动也可正常运行） | 同左，推荐驱动区间 $\le 580.00$ 或经实测新版 | 同左，需支持 Vulkan 与 CUDA 12.x |

<div class="orca-note">
  <p><strong>异构算力支持与课程实测边界说明</strong>：ORCA Lab 官方已验证支持异构算力，除 NVIDIA RTX 40/50 系列（含 5090 / 5080 / 5070 / 4090 / 4080 / 4070 / 4060）及 RTX 3090 外，亦包含 AMD Radeon RX 9070 XT / 7900 XTX 与国产显卡（砺算科技 LX ULTRA / LX MAX / LX Pro、摩尔线程 MTT S80，具体支持系统以 <a href="https://docs.orca3d.cn/#/OrcaLab/环境与安装/系统及显卡支持/硬件要求">官方文档</a> 为准）。<br/>
  <strong>重要提示</strong>：本课程全部教学脚本、强化学习并行训练与高级课轻量 <code>ACT</code> 策略训练均在 <strong>NVIDIA RTX 显卡</strong>上全流程实测通过（讲师侧仅保障 NVIDIA 显卡环境复现）；使用 AMD 或国产显卡运行 ORCA Lab 时，如遇驱动版本或底层算子兼容问题，请联系松应官方技术支持协助排查。高级课拓展选修（如 VLA 大模型全量微调）需 80 GB 显存云端算力，必修主线采用轻量 <code>ACT</code>，消费级 16 GB 显存即可跑通。</p>
</div>

## 2. 一键安装与启动（`uv sync`）

仓库根目录的 [`pyproject.toml`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/pyproject.toml) 已锁定 Python 3.12、`orca-lab==26.11.1`、`orca-gym==26.11.1` 及国内官方源 `pypi.orca3d.cn`，执行 `uv sync` 即可自动拉取对应系统的 Python 3.12 与全部基础依赖，无需手工逐个下载安装包。

::::{tab-set}

:::{tab-item} Ubuntu（22.04 / 24.04 LTS）
:sync: ubuntu

```bash
# 1. 核对显卡与驱动版本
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

# 5. （中级 03 并行强化学习训练按需加装，入门与策略回放无需此步）
uv sync --extra rl
```
:::

:::{tab-item} Windows（10 / 11 PowerShell）
:sync: windows

```powershell
# 1. 核对显卡与驱动版本
nvidia-smi

# 2. 安装 uv（已安装可跳过；安装后重开终端生效）
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 3. 克隆课程仓库并一键同步 ORCA Lab 26.11.1 环境
git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
cd Xbotics-ORCA-Course
uv sync

# 4. 启动 ORCA Lab（主视口可流畅旋转视角即安装成功）
uv run orcalab

# 5. （中级 03 并行强化学习训练按需加装，入门与策略回放无需此步）
uv sync --extra rl
```
:::

::::

## 3. 登录免费云端资产库

1. 访问 [simassets.orca3d.cn](https://simassets.orca3d.cn/) 注册免费开发者账号。
2. 在 ORCA Lab 顶部菜单 **用户 → 登录** 处登录同一账号，订阅免费基础资产包后即可先花 10 分钟跑通 [快速开始](quickstart.md)，或直接进入 [入门 01：物理仿真基础操作](level-1/01-physics-basics.md)。

## 4. 站点双渠道访问说明（解决视频播放卡顿）

本课程文档站与全部实录短视频采用 **纯静态双渠道同步部署**，两边页面内容、代码链接与视频素材完全一致：

- **中国大陆学员**：优先通过**松应官方国内站点**访问，页面与短视频直接走国内自有带宽，避免跨境播放卡顿；
- **港澳台及海外学员**：可直接访问 [GitHub Pages 公开站点](https://xbotics-embodied-ai-club.github.io/Xbotics-ORCA-Course/)，每次仓库更新后由 GitHub Actions 自动构建发布，松应侧同步镜像全部静态产物与素材文件。

## 5. 常见问题

:::{dropdown} 启动 ORCA Lab 后视口黑屏或闪退
- **原因**：双显卡笔记本默认启用了集成显卡，或显卡驱动过旧不支持当前 Vulkan。
- **处理**：运行 `nvidia-smi` 核对驱动版本是否达到官方要求；笔记本请在系统图形设置中将 ORCA Lab 指定为独立显卡运行。
:::

:::{dropdown} 8 GB 内存机器运行复杂场景卡顿或报错退出
- **原因**：8 GB 为官方最低体验配置，同时打开编辑器、大场景资产与 Python 脚本易触及内存瓶颈。
- **处理**：关闭无关后台应用并先使用轻量场景（如入门 01 滚球骨牌）体验；进入中高级课程与多物体仿真建议升级至 16 GB–32 GB 内存。
:::

:::{dropdown} 登录后看不到云端资产列表
- **原因**：网络代理拦截，或尚未在资产库网页点击订阅对应免费资产包。
- **处理**：确认浏览器可正常打开 `simassets.orca3d.cn`；在网页订阅免费资产包后，回到软件点击 **资产 → 同步资产**。
:::
