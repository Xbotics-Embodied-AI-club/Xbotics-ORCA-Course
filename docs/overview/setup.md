# 双系统环境准备（课前预备）

本页在正式开课前完成，不占用正课时间。完成后即可零障碍进入 [入门 01：物理仿真基础操作](../level-1/01-physics-basics.md)。

## 一、推荐硬件与系统

| 项目 | 入门级最低要求 | 中高级推荐配置 |
| --- | --- | --- |
| **操作系统** | Ubuntu 22.04 / 24.04 或 Windows 10 / 11（64 位） | 同左（高级训练推荐 Ubuntu） |
| <strong>显卡（GPU）</strong> | NVIDIA RTX 4060（8 GB 显存）及以上 | RTX 4070 / 4080 / 4090（12–24 GB 显存） |
| **内存与硬盘** | 32 GB 内存 · 预留 30 GB 可用空间 | 32–64 GB 内存 · 预留 80 GB 可用空间 |
| **显卡驱动** | 支持 Vulkan / CUDA 12.x 的最新官方驱动 | 同左 |

```{admonition} 不需要购买任何机器人硬件
:class: tip
本课程全部 12 节课均为纯仿真运行，只需要一台满足上述配置的个人电脑即可走通全部实操与作业。
```

## 二、安装 ORCA Lab 26.11.1

::::{tab-set}

:::{tab-item} Ubuntu（22.04 / 24.04）
:sync: ubuntu

1. 前往 [ORCA 官方下载页](https://www.orca3d.cn/download.html) 获取 **ORCA Lab 26.11.1** Linux 安装指引，确认已安装 NVIDIA 专有驱动（`nvidia-smi` 可正常输出显卡信息）。
2. 准备独立 Python 3.10–3.12 虚拟环境并按官方源安装锁定版本：

```bash
$ nvidia-smi
$ uv venv ~/.venv/orcalab --python 3.11
$ source ~/.venv/orcalab/bin/activate
```

3. 参考 [ORCA 产品文档 · 环境准备](https://docs.orca3d.cn/#/README) 安装 `orcalab` 与 `orca-gym` 组件，并启动图形界面验证主视口正常渲染棋盘格地面。
:::

:::{tab-item} Windows（10 / 11）
:sync: windows

1. 前往 [ORCA 官方下载页](https://www.orca3d.cn/download.html) 下载对应 **26.11.1** 版本的 Windows 安装包或 Python 安装流程。
2. 在 PowerShell 中确认 NVIDIA 驱动正常，并创建独立虚拟环境：

```powershell
PS> nvidia-smi
PS> uv venv $env:USERPROFILE\.venv\orcalab --python 3.11
PS> & "$env:USERPROFILE\.venv\orcalab\Scripts\Activate.ps1"
```

3. 按官方安装指引安装完成后启动 ORCA Lab，确认主视口能够流畅旋转视角。
:::

::::

## 三、注册云端资产库账号

1. 打开浏览器访问 [simassets.orca3d.cn](https://simassets.orca3d.cn/) 并注册免费开发者账号。
2. 在 ORCA Lab 顶部菜单 **用户 → 登录** 处登录同一账号。
3. <strong>「新手实例库配套资产」的订阅与同步将在 [入门 01](../level-1/01-physics-basics.md) 正课现场带着一步步完成</strong>，课前只需确保账号可以正常登录即可。

## 四、获取课程配套布局与代码

```bash
$ git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
$ cd Xbotics-ORCA-Course
```

## 五、常见问题排查

:::{dropdown} 现象：启动 ORCA Lab 后视口黑屏或闪退
- **可能原因**：系统默认走核显渲染，或显卡驱动过旧不支持当前 Vulkan 版本。
- **怎么查**：在终端运行 `nvidia-smi` 确认驱动版本正常；笔记本双显卡机型请在系统图形设置中将 ORCA Lab 指定为「高性能 NVIDIA 处理器」。
:::

:::{dropdown} 现象：软件内登录云端账号后看不到资产列表
- **可能原因**：本地网络代理阻断或尚未在浏览器中订阅对应免费资产包。
- **怎么查**：先在浏览器打开 `simassets.orca3d.cn` 确认连通性；订阅资产包后，在 ORCA Lab 菜单栏点击 **资产 → 同步资产**，等待右下角提示「资产同步：已完成」。
:::
