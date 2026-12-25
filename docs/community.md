# ORCA Lab 开发者社区

在这里了解每课作品交什么、怎样打包与评审，以及技术答疑、直播互动、赛事与开源共创安排。

(submit)=
## 1. 作品提交与评审

入门级每课有两档任务：第一档用来自查，不用交文件；第二档是需要提交的作品。三课各交一个 `.zip` 压缩包，做完哪一课就可以先交哪一课。提交入口开课后在本节开放，现在可以先按下面的清单整理好文件。

### 1.1 入门三课各交什么

<div class="orca-pack">

| 课次 | 压缩包 | 包里的文件 | 合格标准 |
| --- | --- | --- | --- |
| **入门 01**<br>转弯赛道 | `L1-01-turn-track-昵称.zip` | `layouts/turn-track.json`<br>`layouts/low-friction.json`<br>`demo.mp4` 或 `demo.webm`<br>`README.md` | {ref}`第 4.2 节 <submit-l1-01>` |
| **入门 02**<br>绕障与刹车 | `L1-02-brake-track-昵称.zip` | `layouts/obstacle-turn-track.json`<br>`scripts/keyboard_brake.py`<br>`demo.mp4` 或 `demo.webm`<br>`README.md` | {ref}`第 4.2 节 <submit-l1-02>` |
| **入门 03**<br>自制道具闯关 | `L1-03-prop-track-昵称.zip` | `assets/my_prop.stl`<br>`assets/my_prop_ready.usda`<br>`layouts/final-track.json`<br>`scripts/keyboard_brake.py`<br>`demo.mp4` 或 `demo.webm`<br>`README.md` | {ref}`第 4.2 节 <submit-l1-03>` |

</div>

### 1.2 文件放在哪里，怎么打包

自己的文件都放在课程仓库的 `my-works/` 文件夹里，一课一个作品文件夹，文件夹名与压缩包同名。昵称使用英文、数字或短横线，三课保持一致。以入门 03、昵称 `alex` 为例：

```{code-block} text
:caption: 作品文件夹的位置与结构

Xbotics-ORCA-Course/
├── level-01/
└── my-works/
    └── L1-03-prop-track-alex/
        ├── README.md
        ├── demo.mp4
        ├── assets/
        │   ├── my_prop.stl
        │   └── my_prop_ready.usda
        ├── layouts/
        │   └── final-track.json
        └── scripts/
            └── keyboard_brake.py
```

`level-01/` 是课程自带的文件，不用放进压缩包。打包时右键点击 `L1-03-prop-track-alex` 这一层文件夹：Ubuntu 选「压缩」并把格式设为 `.zip`；Windows 11 选「压缩为 ZIP 文件」；Windows 10 选「发送到 → 压缩(zipped)文件夹」。评审会把压缩包解压到同样的位置，`README.md` 里的命令不用改路径就能运行。

(readme-template)=
### 1.3 README.md 写什么

选择对应的课次，复制模板，把昵称、电脑配置、自查结果和复盘换成自己的：

::::{tab-set}

:::{tab-item} 入门 01
```{code-block} markdown
:caption: README.md

# L1-01 16 块骨牌转弯赛道

- 昵称：alex
- 电脑：Ubuntu 24.04，NVIDIA RTX 4060
- 软件：ORCA Lab 26.11.1

## 复现步骤

1. 打开 my-works/L1-01-turn-track-alex/layouts/turn-track.json，选择 Empty Loop Simulation 启动，16 块骨牌一次全部倒下。
2. 点击停止，打开同一文件夹里的 low-friction.json，用同样的方式启动，整排骨牌站着向前滑动，滑出地板边缘才倒下。

## 第一档自查

7 项全部完成。

## 复盘

写两三句话：遇到了什么问题，怎样找到原因，怎样解决。
```
:::

:::{tab-item} 入门 02
```{code-block} markdown
:caption: README.md

# L1-02 转弯赛道绕障与刹车

- 昵称：alex
- 电脑：Ubuntu 24.04，NVIDIA RTX 4060
- 软件：ORCA Lab 26.11.1

## 复现步骤

1. 打开 my-works/L1-02-brake-track-alex/layouts/obstacle-turn-track.json，选择「无仿真程序（手动启动）」启动。
2. 在课程仓库根目录运行：
   uv run python my-works/L1-02-brake-track-alex/scripts/keyboard_brake.py --force 6.0
3. 单击三维视口，用方向键绕过障碍，按住 Space 停住一次，再推倒 16 块骨牌，最后按 R 复位。

## 第一档自查

7 项全部完成。

## 复盘

写两三句话：遇到了什么问题，怎样找到原因，怎样解决。
```
:::

:::{tab-item} 入门 03
```{code-block} markdown
:caption: README.md

# L1-03 自制道具闯关赛道

- 昵称：alex
- 电脑：Ubuntu 24.04，NVIDIA RTX 4060
- 软件：ORCA Lab 26.11.1，建模软件 SolidWorks 2025

## 复现步骤

1. 在课程仓库根目录转换模型：
   uv run python level-01/scripts/mesh_to_usda.py my-works/L1-03-prop-track-alex/assets/my_prop.stl --unit mm --up-axis Y --mass 0.10 --name MyProp --out my-works/L1-03-prop-track-alex/assets/my_prop_ready.usda
2. 点击「资产 → 导入本地资产…」，导入 my_prop_ready.usda，命名空间保持 my_prop_ready。
3. 打开 my-works/L1-03-prop-track-alex/layouts/final-track.json，选择「无仿真程序（手动启动）」启动。
4. 在课程仓库根目录运行：
   uv run python my-works/L1-03-prop-track-alex/scripts/keyboard_brake.py --force 6.0
5. 单击三维视口，用方向键绕过障碍，推倒骨牌链和终点的道具，最后按 R 复位。

## 第一档自查

6 项全部完成。

## 复盘

写两三句话：遇到了什么问题，怎样找到原因，怎样解决。
```
:::

::::

入门 02、03 命令里的 `--force` 填录屏时选定的推力；第一档没有做完时，写出还没完成的是哪几项。

(record-demo)=
### 1.4 录屏怎么录

录 ORCA Lab 的完整窗口，标题栏能看到场景文件名；一段视频从头录到尾，不用剪辑和配音，2 分钟以内。

| 系统 | 开始与停止 | 文件 |
| --- | --- | --- |
| **Ubuntu 22.04 / 24.04** | 按 `PrtSc`，点摄像机图标切换到录屏，用选区框住 ORCA Lab 窗口后点击录制按钮；录完点屏幕右上角的停止按钮 | 保存在「视频 → 录屏」文件夹，改名为 `demo.webm` |
| **Windows 10 / 11** | 选中 ORCA Lab 窗口，按 `Win + Alt + R` 开始，再按一次结束 | 保存在「视频 → 捕获」文件夹，改名为 `demo.mp4` |

### 1.5 怎样评审

评审按 `README.md` 的步骤在 ORCA Lab 26.11.1 中复现作品，再逐项对照该课第 4.2 节的合格标准。通过评审的作品收录到 [项目作品库](projects.md)。

### 1.6 中级、高级与特色课

| 阶段 | 挑战作品 | 提交材料 |
| --- | --- | --- |
| **中级** | MicroDuck 复杂地形行走 | 策略权重、地形与控制脚本、多视角回放录屏（参加高难度拓展者另附训练曲线、对照数据与可复现工程） |
| **高级** | 双臂药品分拣 | 不少于 50 条清洗后的数据及统计、π0.5 + LoRA 微调权重与配置、优化前后各 20 回合的评测对比表、失败归因报告与回放录屏 |
| **特色课** | 三节专题任选 | 可运行工程、对照或评测报告、演示录屏 |

文件夹结构与入门级相同，压缩包开头依次写 `L2`（中级）、`L3`（高级）、`L4`（特色课）。策略权重放进 `assets/`，清洗后的数据与统计放进 `datasets/`，训练曲线、失败归因或评测对比写成 `report.pdf`。

(group)=
## 2. 技术答疑与直播互动

课程采用录播自学与直播答疑结合的方式：

- **录播自学**：配套讲解视频随开课陆续发布，可按个人进度观看、随时暂停跟做。
- **直播答疑**：在交流群中以接龙方式收集问题，直播时集中解答。
- **前沿演示**：由官方团队展示 ORCA Lab 的新功能与前沿示例。

| 渠道 | 适合的问题 | 入口 |
| --- | --- | --- |
| 技术交流群 | 课程学习、作品讨论、直播通知 | 社群二维码随开课在本节公布 |
| 课程仓库 Issues | 课程脚本报错、文档勘误 | [提交 Issue](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/issues) |
| ORCA Lab 官方文档 | 软件安装、界面操作、接口说明 | [docs.orca3d.cn](https://docs.orca3d.cn/#/README) |

:::{admonition} 高效提问清单
:class: tip

在交流群或 Issues 提问时，请一次附上以下四项信息，便于讲师与其他开发者快速复现定位：

1. 所在课次与操作步骤；
2. 操作系统版本、显卡型号与驱动版本（`nvidia-smi`）；
3. 实际执行的完整终端命令；
4. 完整的报错文本或界面截图。
:::

## 3. 赛事、算力支持与开发者共创

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-card-title">高校仿真赛事</span>
      <p>以课程挑战作品为基础，打磨策略与评测结果，参加高校机器人仿真赛事。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-card-title">算力支持</span>
      <p>完成三级主线并达到当期评审标准（如综合评分 ≥ 75 分）的学员，可申请课程算力支持。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-card-title">开源共创</span>
      <p>向课程仓库提交场景、脚本与教程改进，共建开放示例工程。</p>
    </div>
  </div>
</div>
