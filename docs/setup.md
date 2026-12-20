# 环境安装

本课程全部在 **ORCA Lab 26.11.1** 纯仿真环境中运行，无需购买机器人硬件。按下面三步完成环境准备后，即可开始 [入门 01：物理仿真基础操作](level-1/01-physics-basics.md)。

## 1. 硬件与系统要求

| 项目 | 最低配置（入门级） | 推荐配置（中高级训练） |
| --- | --- | --- |
| **操作系统** | Ubuntu 22.04/24.04 或 Windows 10/11 | Ubuntu 22.04 / 24.04（64 位） |
| **显卡** | NVIDIA RTX 4060（8 GB 显存） | NVIDIA RTX 4070 / 4080 / 4090（12–24 GB） |
| **内存与硬盘** | 32 GB 内存，30 GB 可用空间 | 32–64 GB 内存，80 GB 可用空间 |
| **显卡驱动** | 支持 Vulkan 与 CUDA 12.x 的官方驱动 | 支持 Vulkan 与 CUDA 12.x 的最新官方驱动 |

## 2. 安装 ORCA Lab 26.11.1

::::{tab-set}

:::{tab-item} Ubuntu（22.04 / 24.04）
:sync: ubuntu

1. 在终端运行 `nvidia-smi` 确认 NVIDIA 专有驱动工作正常。
2. 前往 [ORCA 官方下载页](https://www.orca3d.cn/download.html) 下载 **ORCA Lab 26.11.1**，并按 [ORCA 产品文档](https://docs.orca3d.cn/#/README) 创建独立环境：

```bash
$ nvidia-smi
$ uv venv ~/.venv/orcalab --python 3.11
$ source ~/.venv/orcalab/bin/activate
```

3. 完成安装后启动 ORCA Lab，确认主视口正常显示棋盘格地面。
:::

:::{tab-item} Windows（10 / 11）
:sync: windows

1. 在 PowerShell 中运行 `nvidia-smi` 确认显卡驱动工作正常。
2. 前往 [ORCA 官方下载页](https://www.orca3d.cn/download.html) 下载 **26.11.1** 对应版本，并创建独立虚拟环境：

```powershell
PS> nvidia-smi
PS> uv venv $env:USERPROFILE\.venv\orcalab --python 3.11
PS> & "$env:USERPROFILE\.venv\orcalab\Scripts\Activate.ps1"
```

3. 完成安装后启动 ORCA Lab，确认主视口可流畅旋转视角。
:::

::::

## 3. 注册资产库与获取课程文件

1. 访问 [simassets.orca3d.cn](https://simassets.orca3d.cn/) 注册免费开发者账号。
2. 打开 ORCA Lab，在顶部菜单 **用户 → 登录** 处登录同一账号。
3. 克隆课程仓库，获取实测场景布局与代码：

```bash
$ git clone https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course.git
$ cd Xbotics-ORCA-Course
```

## 4. 常见问题

:::{dropdown} 启动 ORCA Lab 后视口黑屏或闪退
- **原因**：默认走了集成显卡，或驱动版本过旧不支持当前 Vulkan。
- **处理**：运行 `nvidia-smi` 核对驱动；双显卡笔记本在系统图形设置中将 ORCA Lab 指定为高性能 NVIDIA 显卡。
:::

:::{dropdown} 登录后看不到云端资产列表
- **原因**：网络代理阻断，或尚未在网页端订阅免费资产包。
- **处理**：先确认浏览器可打开 `simassets.orca3d.cn`；在网页订阅免费资产包后，回到软件点击 **资产 → 同步资产**。
:::
