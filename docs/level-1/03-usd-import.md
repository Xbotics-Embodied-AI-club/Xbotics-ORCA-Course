# 入门 03：外部三维资产导入与配置

建模软件导出的三维文件直接放进物理仿真器，常见三种失效：厘米单位放大百倍变成几十米巨物、缺少刚体悬在半空、缺少碰撞体直接穿模。本课以一只双红纹保龄球瓶逐项修复这三处问题，放进骨牌赛道终点，用入门 02 的键盘脚本绕障全倒并一键复位。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-capstone-strike.jpg">
    <source src="../_static/media/l3-capstone-strike.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>未校准与物理标定两版 3D 保龄球瓶道具文件</li>
      <li>入门综合通关赛道场景配置文件</li>
      <li>修复任意外部 3D 模型缩放、刚体与碰撞体的完整方法</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-physics-basics.html">入门 01</a> 与 <a href="02-script-control.html">入门 02</a></li>
      <li>仓库 <code>level-01/assets/</code> 已包含对照用 <code>.usda</code> 资产</li>
      <li><code>uv sync</code> 环境与 <code>02_keyboard_ball.py</code> 可正常运行</li>
    </ul>
  </div>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>自制 USD 道具</strong><code>bowling_pin_ready.usda</code>（双红纹球瓶）</div>
  <div class="orca-spec-item"><strong>米制物理标定</strong>高 \(H = 0.381\ \mathrm{m}\)，质量 \(m = 0.10\ \mathrm{kg}\)，质心 \(z = 0.145\ \mathrm{m}\)</div>
  <div class="orca-spec-item"><strong>碰撞体分离</strong>视觉渲染网格 + <code>guide</code> 凸分解碰撞网格</div>
</div>

## 1. 外部三维模型为何不能直接用于仿真

从 Blender、SolidWorks 或模型网站导出的三维文件通常只包含外观几何，缺少物理求解器必需的三项定义：

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 1 · 单位错位</span>
      <span class="orca-card-title">厘米 / 毫米直出变巨物</span>
      <p>CAD 常用厘米或毫米建模，按米制直接导入会放大 \(100\times\) 或 \(1000\times\)，把桌面道具拉成几十米柱体。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 2 · 缺少刚体</span>
      <span class="orca-card-title">悬空静止不受重力</span>
      <p>未声明 <code>PhysicsRigidBodyAPI</code> 与质量属性时，引擎把它当作静态背景，放高处也不会下落。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 3 · 缺少碰撞体</span>
      <span class="orca-card-title">骨牌撞上直接穿模</span>
      <p>没有 <code>PhysicsCollisionAPI</code> 或凸分解碰撞网格时，画面上看得见，骨牌撞来却直接穿过。</p>
    </div>
  </div>
</div>

`level-01/assets/` 下提供同一只保龄球瓶的两个 OpenUSD 文本格式三维资产文件（`.usda`）用于对照：

- [`bowling_pin_raw.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_raw.usda)：未经校准的外部导出（厘米尺寸 $H = 38.1$，无刚体、无碰撞体）。
- [`bowling_pin_ready.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_ready.usda)：米制标定（$H = 0.381\ \mathrm{m}$）、配置刚体与质量惯量，并拆分出 `guide` 专用凸分解碰撞网格。

核心 OpenUSD 物理声明如下：

```usda
#usda 1.0
(
    defaultPrim = "BowlingPin"
    metersPerUnit = 1    # 显式声明米制单位
    upAxis = "Z"         # 与 ORCA Lab 世界坐标系一致（Z 轴朝上）
)

def Xform "BowlingPin" (
    apiSchemas = ["PhysicsRigidBodyAPI", "PhysicsMassAPI"]  # 启用刚体自由度与质量
)
{
    bool physics:rigidBodyEnabled = 1
    float physics:mass = 0.10                                  # 质量 0.10 kg
    point3f physics:centerOfMass = (0.0, 0.0, 0.145)           # 质心高度 0.145 m
    float3 physics:diagonalInertia = (0.0012, 0.0012, 0.00015) # 转动惯量（漏填会回退到 1.0 导致难以翻倒）

    # 1. 高精视觉网格（只负责渲染，不参与碰撞）
    def Mesh "BodyMesh"    { uniform token purpose = "render" ... }
    def Mesh "NeckStripes" { uniform token purpose = "render" ... }

    # 2. 简化物理碰撞网格（purpose="guide" 隐藏渲染，采用凸分解贴合瓶颈凹面）
    def Mesh "CollisionMesh" (
        apiSchemas = ["PhysicsCollisionAPI", "PhysicsMeshCollisionAPI"]
    )
    {
        uniform token purpose = "guide"
        bool physics:collisionEnabled = 1
        uniform token physics:approximation = "convexDecomposition"
    }
}
```

## 2. 在 ORCA Lab 中导入本地 USD 资产

通过菜单 **`资产 → 导入本地资产…`** 导入 `.usda` 文件时，ORCA Lab 26.11.1 会解析层级、材质和物理碰撞体，并默认勾选 **`过滤 Guide 网格`**，使 `purpose = "guide"` 的碰撞网格只参与物理计算而不参与渲染：

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <span class="orca-guide-hint">操作指引（按阅读习惯二选一）</span>
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-op-import-usd.jpg">
        <source src="../_static/media/l3-op-import-usd.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>导入本地资产</button>
      <button type="button" class="orca-step-btn" data-t="6.5"><span>2</span>选球瓶文件</button>
      <button type="button" class="orca-step-btn" data-t="11.2"><span>3</span>核对过滤并导入</button>
      <button type="button" class="orca-step-btn" data-t="25.5"><span>4</span>本地导入栏查看</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜点顶部菜单「资产 → 导入本地资产」</div>
        <img src="../_static/media/steps/l3-import-1.jpg" alt="点击顶部菜单资产选择导入本地资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜选中 <code>bowling_pin_ready.usda</code> 打开</div>
        <img src="../_static/media/steps/l3-import-2.jpg" alt="在文件选择窗口选中 bowling_pin_ready.usda 并打开" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜核对「过滤 Guide 网格」并点导入</div>
        <img src="../_static/media/steps/l3-import-3.jpg" alt="确认场景大纲、命名空间与过滤 Guide 网格勾选后点击导入" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜在底部「本地导入」栏查看球瓶资产</div>
        <img src="../_static/media/steps/l3-import-4.jpg" alt="在底部资产栏本地导入分类下找到 bowling_pin_ready 资产" loading="lazy">
      </div>
    </div>
  </div>
</div>

按相同步骤把对照用的 `bowling_pin_raw.usda` 也导入本地导入栏，接下来依次对比单位缩放、刚体与碰撞体三项配置的作用。

## 3. 单位缩放校准（38 m 巨物与 0.381 m 实尺对照）

直接导入未校准的 `bowling_pin_raw.usda` 并拖入赛道终点，由于原文件按厘米导出（高度 `38.1`），默认 `uniformScale = 1.0` 下会显示为 $38.1\ \mathrm{m}$ 的巨型柱体。把属性栏的 `uniformScale` 改为 `0.01`，才能恢复为与 $0.36\ \mathrm{m}$ 骨牌匹配的 $0.381\ \mathrm{m}$ 球瓶：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">未校准原始导入（<code>scale = 1.0</code>）｜\(38\ \mathrm{m}\) 巨物</div>
    <img src="../_static/media/l3-scale-raw.jpg" alt="未校准厘米单位导致保龄球瓶放大 100 倍">
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">米制校准（<code>scale = 0.01</code>）｜还原 \(0.381\ \mathrm{m}\) 比例</div>
    <img src="../_static/media/l3-scale-fixed.jpg" alt="校准缩放后保龄球瓶与骨牌等高">
  </div>
</div>

<div class="orca-note">
  <p>在属性栏改 <code>uniformScale = 0.01</code> 只对当前场景生效。更稳妥的做法是在建模导出或 USD 源文件里统一为<strong>米制（\(1\ \mathrm{unit} = 1\ \mathrm{m}\)）且 \(Z\) 轴朝上</strong>，保证每次导入直接按 1:1 使用。</p>
</div>

## 4. 刚体属性与跌落稳定性检验

新导入的物理资产摆进任务前，先做一次**跌落稳定性检验**：将物体抬高至 $z = 0.25\ \mathrm{m}$ 后运行仿真，确认它受重力正常下落、触地不穿地，且落地后稳定站立不抖动。

下面将两版球瓶与参考小球同时从 $z = 0.25\ \mathrm{m}$ 释放：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">无刚体（<code>bowling_pin_raw</code>）｜小球落地、球瓶悬空</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l3-drop-broken.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">刚体 + 凸分解（<code>bowling_pin_ready</code>）｜稳稳落地站立</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l3-drop-stable.mp4" type="video/mp4">
    </video>
  </div>
</div>

保龄球瓶属于非凸外形（底平、腰鼓、瓶颈收细）。单个凸包（`convexHull`）会把瓶颈凹面填平；为 `CollisionMesh` 设置 `physics:approximation = "convexDecomposition"` 后，求解器把模型拆成一组贴合外形的凸体，兼顾碰撞精度与求解速度。

<div class="orca-note">
  <p><strong>质心与转动惯量不要漏填：</strong>在 <code>PhysicsMassAPI</code> 中只写 <code>physics:mass</code> 而省略 <code>centerOfMass</code> 和 <code>diagonalInertia</code> 时，部分导出器会回退到单位惯量 \((1, 1, 1)\ \mathrm{kg\cdot m^2}\)，比小型道具真实惯量大近千倍，物体被撞后只会平动滑动而难以翻倒。</p>
</div>

## 5. 碰撞体对照：穿模与正常撞击

将两版球瓶摆到 12 块骨牌终点（$x = 3.06\ \mathrm{m}$），用斜坡骨牌链检验接触效果：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">无碰撞体（<code>bowling_pin_raw</code>）｜末块骨牌直接穿模</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l3-strike-ghost.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">凸分解碰撞体（<code>bowling_pin_ready</code>）｜撞倒 3 只球瓶</div>
    <video controls muted loop playsinline preload="metadata">
      <source src="../_static/media/l3-strike-real.mp4" type="video/mp4">
    </video>
  </div>
</div>

## 6. 串通入门综合作品

将入门 01 的骨牌赛道、入门 02 的键盘控球脚本与本课的保龄球瓶合在同一场景中，两步即可复现页面顶部的完整演示：

1. 确认第 2 节已按默认命名空间 **`bowling_pin_ready`** 导入 `level-01/assets/bowling_pin_ready.usda`（若已在本地导入栏中，无需重复导入）。
2. 通过 `文件 → 打开布局` 载入 [`level-01/layouts/domino-capstone-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-capstone-scene.json)，以 **`无仿真程序（手动启动）`** 启动仿真，并在终端运行：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

单击视口后按 `W/A/S/D` 绕过红色障碍块，推倒 12 块骨牌与终点 3 只保龄球瓶；按 `R` 键后内置资产与本地导入的 USD 资产一同无损复位。

## 7. 挑战任务：设计自己的物理仿真闯关赛道

独立完成入门级综合作品，串联三课技能：

- **外部道具配置**：自选 1 件外部简单三维道具（如保龄球瓶、奖杯或积木靶标），完成米制校准、刚体质量惯量与凸分解碰撞体配置，并通过 $z = 0.25\ \mathrm{m}$ 跌落稳定性检验。
- **完整闯关链路**：将该道具融入个人骨牌障碍赛道终点，实现「键盘控球绕障 → 撞倒骨牌链 → 撞倒自导终点道具 → 按 `R` 一键复位」。
- **交付清单**：最终赛道场景配置文件、自导 3D 道具文件、控制脚本与完整通关录屏。

完成入门级后，可进入下一阶段：[中级 · 双足控制与强化学习](../routes/level-2.md)，在 14 自由度双足机器人 MicroDuck 上完成 PD 关节控制、多传感器接入与并行强化学习训练。

## 8. 常见问题

:::{dropdown} 导入对话框提示「命名空间已被占用」
- **原因**：同名资产已导入过，本地缓存目录 `assets/_runtime/<命名空间>` 仍存在。
- **处理**：在导入对话框中更换新的命名空间（如 `bowling_pin_v2`），或在资产栏右键删除旧的本地资产并重启 ORCA Lab 后重新导入。
:::

:::{dropdown} 导入后视口出现双层重叠网格与表面闪烁
- **原因**：导入时取消了「过滤 Guide 网格」，使 `CollisionMesh` 与视觉网格同时渲染。
- **处理**：保持勾选 **`过滤 Guide 网格`**，并在 USD 中为纯碰撞网格设置 `uniform token purpose = "guide"`。
:::

:::{dropdown} 自己导入的物体启动仿真即弹飞或抖动
- **原因**：初始位置嵌进地面（底面 $z < 0$），或非凸模型未启用凸分解、底面不平整。
- **处理**：将初始高度抬高至 $z \ge 0.002\ \mathrm{m}$ 做跌落检验，确认启用 `convexDecomposition` 且底面平整。
:::

:::{dropdown} 打开 domino-capstone-scene.json 提示找不到 bowling_pin_ready
- **原因**：本地导入资产保存在当前机器的运行时缓存中，尚未执行导入。
- **处理**：先按第 2 节导入 `level-01/assets/bowling_pin_ready.usda` 并保持命名空间为 `bowling_pin_ready`，再重新打开布局。
:::
