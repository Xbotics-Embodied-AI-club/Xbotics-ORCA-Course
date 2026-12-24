# 中级：机器人控制与学习

围绕 14 自由度双足机器人 **MicroDuck**，沿着「让机器人动起来 → 感知自身与环境 → 通过强化学习自主行走」三条主线，在 **ORCA Lab** 中通过 **OrcaGym** 接口打通关节 PD 控制、组合地形多传感器观测与强化学习策略训练和闭环回放验证。

:::{admonition} 课程上线进度
:class: note

中级 01–03 详细图文、配套交互式笔记本（Jupyter Notebook）与示例工程将随课程进度同步上线；本页先给出中级三课路线与阶段实践目标。
:::

<div class="orca-shots">
  <figure class="orca-shot-fig">
    <img src="../_static/media/l2_microduck_swarm.jpg" alt="ORCA Lab 中 16 台 MicroDuck 多机运动仿真">
    <figcaption>ORCA Lab 中 16 台 MicroDuck 协同运动仿真</figcaption>
  </figure>
  <figure class="orca-shot-fig">
    <img src="../_static/media/l2_microduck_parallel.jpg" alt="MicroDuck 并行强化学习多环境训练（外部训练环境画面）">
    <figcaption>并行强化学习多环境训练（外部训练环境画面）</figcaption>
  </figure>
</div>

## 1. 本级适用与产出

<div class="orca-spec-grid-2">
  <div class="orca-spec-item"><strong>面向人群</strong>机器人 / AI 方向学生、转型具身的算法工程师</div>
  <div class="orca-spec-item"><strong>前置知识</strong>完成入门级，熟悉 Python 与 NumPy</div>
  <div class="orca-spec-item"><strong>设备与软件环境</strong>Ubuntu / Windows，最低 16 GB、推荐 32 GB 内存；RTX 4060+（并行训练建议 16 GB 显存），ORCA Lab 26.11.1</div>
  <div class="orca-spec-item"><strong>独立产出</strong>MicroDuck 关节控制、多传感观测与复杂地形强化学习行走策略</div>
  <div class="orca-spec-item"><strong>跳级条件</strong>具备足式机器人强化学习经验可直接进入高级</div>
  <div class="orca-spec-item"><strong>后续项目</strong>高级双臂操作开发、足式运控科研与仿真竞赛</div>
</div>

## 2. 本级三课内容

| 课次 | 主题 | 核心内容与课堂演示 |
| --- | --- | --- |
| **中级 01** | **动起来：运动控制** | 拆解 14 自由度关节结构与限位，讲解位置、速度、力矩控制与 PD 刚度阻尼原理；演示 3 组 PD 参数对照（偏软、欠阻尼、平稳跟踪）曲线及基础动作控制 |
| **中级 02** | **感知世界：地形与传感** | 搭建斜坡、粗糙地面与低摩擦区组合地形，接入第一视角相机、IMU 与足底接触反力；切换地形多屏同步观察视觉、姿态与受力波形，对比正常与低摩擦打滑表现 |
| **中级 03** | **自主学习：RL 验证与训练** | 讲解观测、动作与奖励函数设计及常见奖励漏洞；对比异常与标准步态，在并行强化学习训练后将策略回 ORCA Lab 完成高保真闭环回放验证 |

## 3. 核心技术要点

:::{admonition} 双引擎支持与高保真闭环验证
:class: note

ORCA Lab 同时支持 MuJoCo 与自研欧拉（Euler）双物理引擎。中级课采用「并行强化学习训练 + 策略权重导出 + ORCA Lab / OrcaGym 高保真闭环回放验证」流程，兼顾训练吞吐与渲染、多传感器的闭环一致性。
:::

- **多传感器同步观测**：在组合地形切换过程中，同步记录第一视角视觉画面、机身 IMU 姿态与足底接触反力，用数据定位打滑与失稳原因。
- **交互式教学工程**：除实时键盘控制外，配套训练与分析代码按模块封装并以 Jupyter Notebook 形态提供，便于逐格运行、对比曲线与内嵌查看回放结果。

<div class="orca-doc-links">
  <span class="orca-doc-links-label">官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/机器人控制/关节控制">关节控制</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/教程/感知/传感器">传感器教程</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaGym/API参考/环境">OrcaGym 环境 API</a>
</div>

## 4. 实践挑战

每节单课采用**两级实践挑战**（第一档为对着前文逐项完成的基础复现清单，第二档为独立实践）；在此基础上，中级阶段综合挑战增设**高难度拓展档**，供希望深入打磨双足运控与强化学习策略的开发者挑战。

| 课次 | 第一档 · 基础复现（作业清单） | 第二档 · 独立实践 |
| --- | --- | --- |
| **中级 01** | 复现 3 组 PD 刚度阻尼对照与基础动作控制，输出跟踪曲线 | 自主调整 PD 参数与节拍，编排稳定的基础动作 |
| **中级 02** | 搭建斜坡、粗糙地面与低摩擦区组合地形，读出三路传感器数据 | 修改地形坡度或摩擦参数重新运行，对比前后传感波形与打滑现象 |
| **中级 03** | 跑通异常与标准步态回放对照，完成一次端到端策略训练与回放 | 修改奖励权重或训练配置重新训练，在 ORCA Lab 中对比回放表现 |

### 中级阶段综合挑战：MicroDuck 复杂地形行走

- **基础达标**：在包含斜坡、粗糙地面与低摩擦区域的组合地形中连续稳定行走 $\ge 10\ \mathrm{s}$，提交策略权重、地形与控制脚本以及多视角回放录屏。
- **高难度拓展**：在更高坡度、更低摩擦或外力推扰的组合地形下连续稳定行走 $\ge 15\ \mathrm{s}$，自主优化奖励函数与域随机化配置完成重新训练，提交训练曲线、前后对照实验数据与可复现工程。

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>中级课上线后，可按社区规范整理作品提交评审并参与交流共创：</p>
  <ul>
    <li>整理场景配置文件、控制与训练脚本、策略权重与回放录屏；</li>
    <li>在交流群与课程仓库 Issues 中交流调参、传感与训练问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">查看提交规范（开课开放）</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看项目作品库</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">答疑与交流方式</a>
  </div>
</div>
