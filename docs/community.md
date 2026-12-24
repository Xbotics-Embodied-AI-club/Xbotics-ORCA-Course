# ORCA Lab 开发者社区

在这里了解挑战作品提交规范、技术答疑与直播互动方式，以及赛事、算力支持与开源共创安排。

(submit)=
## 1. 作品提交与评审

各阶段的挑战作品统一提交至课程作品提交后台，提交入口在开课后于本节开放；现在可以先按下面的清单整理作品文件。

| 阶段 | 挑战作品 | 提交材料 |
| --- | --- | --- |
| **入门** | 滚球骨牌闯关赛道 | 场景配置文件 `.json`、控制脚本 `.py`、自制道具 `.stl/.usda` 与通关录屏 |
| **中级** | MicroDuck 复杂地形行走 | 策略权重、地形与控制脚本、多视角回放录屏（参加高难度拓展者另附训练曲线、对照数据与可复现工程） |
| **高级** | 双臂药品分拣 | 不少于 50 条清洗后的数据及统计、ACT 策略权重、优化前后各 20 回合的评测对比表、失败归因报告与回放录屏 |
| **特色课** | 三节专题任选 | 可运行工程、对照或评测报告、演示录屏 |

作品打包为一个 `.zip` 文件，按「课次-作品名-昵称」命名，使用英文、数字与短横线：

```{code-block} text
:caption: 提交压缩包目录结构（示例：L1-03-bowling-track-alex.zip）

L1-03-bowling-track-alex.zip
├── README.md      # 作品说明、运行命令、软件版本与显卡型号
├── layouts/       # 场景配置文件 .json
├── scripts/       # Python 脚本
├── assets/        # 自制模型或策略权重
├── datasets/      # 可选：清洗数据集与统计（高级课）
├── report.pdf     # 可选：训练曲线、失败归因或评测对比报告
└── demo.mp4       # 演示录屏，建议 15–30 秒
```

课次写法依次为 `L1`（入门）、`L2`（中级）、`L3`（高级）、`L4`（特色课）。评审按 `README.md` 中的命令复现作品，再对照该课的达标标准核对结果；通过评审的作品收录到 [项目作品库](projects.md)。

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
