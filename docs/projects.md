# 项目作品库

四个代表作品分别对应课程的四个阶段，每张卡片展示演示视频、项目难度、使用能力与可获取资源。

:::{admonition} 已开放项目的本地复现三步走
:class: note

1. 先按 [环境安装](setup.md) 注册账号、订阅「新手实例库配套资产」，完成 `uv sync` 并首次同步资产；
2. 按卡片提示导入所需的本地资产，打开场景配置文件，点击运行后选择 **「无仿真程序（手动启动）」**；
3. 另开一个终端，在课程仓库根目录运行卡片中的命令，单击三维视口后用方向键控球。
:::

## 1. 代表作品

<div class="orca-project-card">
  <div class="orca-project-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/l3-capstone-strike.jpg">
      <source src="_static/media/l3-capstone-strike.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-project-body">
    <span class="orca-kicker">第一级 · 入门 · 难度 <span class="orca-stars" role="img" aria-label="难度 1 星，满分 5 星">★☆☆☆☆</span><span class="orca-status-tag">已开放复现</span></span>
    <h3>滚球骨牌与自制保龄球瓶闯关赛道</h3>
    <p>从 90° 转弯骨牌链起步，逐步加入键盘控球、障碍块与自制保龄球瓶，最终一球推倒 12 块骨牌和终点的 3 只球瓶。</p>
    <div class="orca-tag-row">
      <span class="orca-tag">刚体碰撞</span>
      <span class="orca-tag">Python 控制</span>
      <span class="orca-tag">OpenUSD</span>
    </div>
    <ul class="orca-project-meta">
      <li><strong>使用能力</strong>场景搭建、物理参数配置、Python 脚本控制、三维资产导入</li>
      <li><strong>可获取资源</strong>5 份场景配置文件、控球脚本、球瓶 USD 模型</li>
      <li><strong>复现场景</strong>导入 <code>bowling_pin_ready.usda</code>，载入 <code>domino-capstone-scene.json</code></li>
      <li><strong>复现命令</strong><br><code>uv run python level-01/scripts/02_keyboard_ball.py --force 6.0</code></li>
    </ul>
    <div class="orca-actions">
      <a class="orca-btn orca-btn-primary" href="level-1/03-usd-import.html#capstone-repro">立即复现</a>
      <a class="orca-btn orca-btn-secondary" href="level-1/01-physics-basics.html">从入门 01 学起</a>
      <a class="orca-btn orca-btn-secondary" href="https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/archive/refs/heads/main.zip">下载工程</a>
      <a class="orca-btn orca-btn-secondary" href="community.html#submit">查看提交规范</a>
    </div>
  </div>
</div>

<div class="orca-project-card">
  <div class="orca-project-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-ducks.jpg">
      <source src="_static/media/case-ducks.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-project-body">
    <span class="orca-kicker">第二级 · 中级 · 难度 <span class="orca-stars" role="img" aria-label="难度 3 星，满分 5 星">★★★☆☆</span><span class="orca-status-tag">工程随中级课开放</span></span>
    <h3>MicroDuck 双足机器人复杂地形挑战</h3>
    <p>在 ORCA Lab 中搭建斜坡、粗糙地面与低摩擦组合地形，通过关节控制、多传感器观测与强化学习策略验证双足行走表现。视频为 ORCA Lab 中 16 台 MicroDuck 协同运动演示。</p>
    <div class="orca-tag-row">
      <span class="orca-tag">双足机器人</span>
      <span class="orca-tag">运动控制</span>
      <span class="orca-tag">传感器仿真</span>
      <span class="orca-tag">强化学习</span>
    </div>
    <ul class="orca-project-meta">
      <li><strong>使用能力</strong>地形搭建、关节控制、IMU 与足底接触力读取、强化学习训练与回放</li>
      <li><strong>可获取资源</strong>课程路线已发布；配套场景、控制与训练工程随中级课上线同步开放</li>
    </ul>
    <div class="orca-actions">
      <a class="orca-btn orca-btn-primary" href="routes/level-2.html">查看中级路线</a>
      <a class="orca-btn orca-btn-secondary" href="community.html#submit">查看提交规范</a>
    </div>
  </div>
</div>

<div class="orca-project-card">
  <div class="orca-project-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-manip.jpg">
      <source src="_static/media/case-manip.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-project-body">
    <span class="orca-kicker">第三级 · 高级 · 难度 <span class="orca-stars" role="img" aria-label="难度 4 星，满分 5 星">★★★★☆</span><span class="orca-status-tag">工程随高级课开放</span></span>
    <h3>双臂桌面药品分拣闭环（π0.5 + LoRA）</h3>
    <p>用脚本批量采集双臂示范数据，完成 π0.5 + LoRA 微调，依据实时画面与指令完成分拣，再用 20 回合评测定位失败原因。视频为 ORCA Lab 双臂桌面摆盘演示。</p>
    <div class="orca-tag-row">
      <span class="orca-tag">双臂操作</span>
      <span class="orca-tag">脚本数采</span>
      <span class="orca-tag">π0.5 + LoRA</span>
      <span class="orca-tag">闭环评测</span>
    </div>
    <ul class="orca-project-meta">
      <li><strong>使用能力</strong>仿真数据采集、VLA 与 LoRA 微调、闭环评测</li>
      <li><strong>可获取资源</strong>课程路线已发布；数据集、策略代码与评测脚本随高级课上线同步开放</li>
    </ul>
    <div class="orca-actions">
      <a class="orca-btn orca-btn-primary" href="routes/level-3.html">查看高级路线</a>
      <a class="orca-btn orca-btn-secondary" href="community.html#submit">查看提交规范</a>
    </div>
  </div>
</div>

<div class="orca-project-card">
  <div class="orca-project-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-multiphys.jpg">
      <source src="_static/media/case-multiphys.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-project-body">
    <span class="orca-kicker">特色课 · 前沿 · 难度 <span class="orca-stars" role="img" aria-label="难度 5 星，满分 5 星">★★★★★</span><span class="orca-status-tag">工程随特色课开放</span></span>
    <h3>多物理场耦合：柔性臂、软体与流体交互</h3>
    <p>在同一平台中计算柔性结构、软体形变、流体与刚体之间的相互作用，并拓展自定义实时求解器。视频依次展示颗粒流体推动刚体木块与刚球压缩软体形变。</p>
    <div class="orca-tag-row">
      <span class="orca-tag">柔性体</span>
      <span class="orca-tag">软体</span>
      <span class="orca-tag">流体</span>
      <span class="orca-tag">实时求解器</span>
    </div>
    <ul class="orca-project-meta">
      <li><strong>使用能力</strong>多物理场仿真、三维资产导入、实时求解器扩展</li>
      <li><strong>可获取资源</strong>课程路线已发布；示例场景与扩展代码随特色课上线同步开放</li>
    </ul>
    <div class="orca-actions">
      <a class="orca-btn orca-btn-primary" href="routes/level-4.html">查看特色专题</a>
      <a class="orca-btn orca-btn-secondary" href="community.html#submit">查看提交规范</a>
    </div>
  </div>
</div>

## 2. 官方示例与优秀开发者作品墙

本栏目将随开课持续收录 **ORCA Lab 官方代表示例工程** 以及通过评审的 **优秀开发者同题与自选作品**，集中展示演示视频、作者署名与复现链接。

<div class="orca-actions">
  <a class="orca-btn orca-btn-primary" href="community.html#submit">查看提交规范</a>
  <a class="orca-btn orca-btn-secondary" href="community.html#group">答疑与交流方式</a>
</div>
