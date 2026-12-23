# 课程总览

**ORCA Lab** 物理 AI 仿真课程共 12 节，分为入门、中级、高级、特色课四个阶段，每一级都完成一套可运行的作品。具备基础电脑操作即可从入门 01 起步，入门 02 起需要入门 Python 基础。

<div class="orca-actions">
  <a class="orca-btn orca-btn-primary" href="setup.html">环境安装</a>
  <a class="orca-btn orca-btn-secondary" href="quickstart.html">10 分钟 Quick Start</a>
  <a class="orca-btn orca-btn-secondary" href="capability-map.html">开发能力地图</a>
  <a class="orca-btn orca-btn-secondary" href="projects.html">项目作品库</a>
</div>

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/l1_domino_turn.jpg">
      <source src="_static/media/turn.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">第一级 · 入门：物理仿真基础（3 课）</span>
    <h3><a href="level-1/01-physics-basics.html">滚球骨牌物理闯关赛道</a></h3>
    <p>掌握碰撞、重量与摩擦，再编写脚本控球并导入外部 3D 道具。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> <a href="level-1/01-physics-basics.html">物理仿真基础操作</a>：90° 转弯赛道与物理对照</li>
      <li><strong>02</strong> <a href="level-1/02-script-control.html">仿真程序与脚本控制</a>：Python 接管循环与键盘绕障</li>
      <li><strong>03</strong> <a href="level-1/03-usd-import.html">外部三维资产导入</a>：3D 模型缩放与碰撞体修复</li>
    </ul>
  </div>
</div>

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-ducks.jpg">
      <source src="_static/media/case-ducks.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">第二级 · 中级：机器人控制与学习（3 课）</span>
    <h3><a href="routes/level-2.html">MicroDuck 双足运控与强化学习行走</a></h3>
    <p>围绕 14 自由度双足机器人 MicroDuck，从关节 PD 控制起步，接入组合地形多传感器，最终跑通强化学习训练与闭环验证。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> <a href="routes/level-2.html">动起来：运动控制</a>：14 关节限位、3 组 PD 参数对照曲线与基础动作控制</li>
      <li><strong>02</strong> <a href="routes/level-2.html">感知世界：地形与传感</a>：斜坡、粗糙地面与低摩擦组合地形，接入相机、IMU 与足底反力</li>
      <li><strong>03</strong> <a href="routes/level-2.html">自主学习：RL 验证与训练</a>：观测与奖励设计、并行策略训练及 ORCA Lab 闭环回放验证</li>
    </ul>
  </div>
</div>

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-manip.jpg">
      <source src="_static/media/case-manip.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">第三级 · 高级：具身智能应用开发（3 课）</span>
    <h3><a href="routes/level-3.html">双臂药品分拣数采、模仿学习与闭环评测</a></h3>
    <p>用脚本批量采集双臂数据，训练轻量 ACT 视觉闭环抓放策略，再按评测结果归因优化。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> <a href="routes/level-3.html">操作基础与分拣数采</a>：免 VR 脚本采集清洗 ≥50 条轨迹</li>
      <li><strong>02</strong> <a href="routes/level-3.html">轻量 ACT 策略与闭环</a>：轻量 ACT 策略本地训练与纯实时视觉闭环</li>
      <li><strong>03</strong> <a href="routes/level-3.html">20 种子评测与提分</a>：20 组随机种子评测、失败归因与同种子复测</li>
    </ul>
  </div>
</div>

<div class="orca-stage">
  <div class="orca-stage-media">
    <video controls muted loop playsinline preload="metadata" poster="_static/media/case-multiphys.jpg">
      <source src="_static/media/case-multiphys.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-stage-body">
    <span class="orca-kicker">特色课 · 前沿拓展：智能场景与多物理场（3 课）</span>
    <h3><a href="routes/level-4.html">AI 自动造景、自动评测与多物理场</a></h3>
    <p>三节独立专题，按研究或工程需求单选学习，拓展 ORCA Lab 的智能造景、批量评测与多物理场能力。</p>
    <ul class="orca-stage-list">
      <li><strong>01</strong> <a href="routes/level-4.html">Agent 辅助造景与校验</a>：自然语言生成桌面场景并自动校验穿模</li>
      <li><strong>02</strong> <a href="routes/level-4.html">Harness 场景与自动评测</a>：一套配置连跑多变体无人自动评测</li>
      <li><strong>03</strong> <a href="routes/level-4.html">多物理场与实时求解器</a>：柔性机械臂、软体与水流流体交互，或实时求解器扩展</li>
    </ul>
  </div>
</div>
