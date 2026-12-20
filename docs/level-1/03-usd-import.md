# 入门 03：外部三维资产导入与配置

**内置资产库覆盖不了每个新场景——这一课我们从外部 OpenUSD 模型出发，亲手解决单位缩放错位、缺少刚体与缺少碰撞体三大问题，把自制红纹保龄球瓶放到骨牌赛道终点，收官入门级完整作品。**

先看入门 01–03 串通后的最终闭环——用入门 02 的键盘脚本操控小球绕过红色障碍物，推倒 12 块骨牌，最后撞倒我们自己导入的 3 只红纹保龄球瓶，并按 `R` 键全体复位：

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-capstone-strike.jpg">
    <source src="../_static/media/l3-capstone-strike.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>自制 USD 道具</strong><code>bowling_pin_ready.usda</code>（双红纹球瓶）</div>
  <div class="orca-spec-item"><strong>米制物理标定</strong>高 \(H = 0.381\ \mathrm{m}\)，质量 \(m = 0.10\ \mathrm{kg}\)，质心 \(z = 0.145\ \mathrm{m}\)</div>
  <div class="orca-spec-item"><strong>碰撞体分离</strong>视觉渲染网格 + <code>guide</code> 凸分解碰撞网格</div>
</div>

## 1. 为什么外部三维模型不能直接拿来仿真

从 Blender、SolidWorks 或建模网站导出的普通 3D 文件，默认只关心「看起来像什么」，往往缺少物理引擎必需的三项定义：

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 1 · 单位错位</span>
      <span class="orca-card-title">厘米 / 毫米直出变巨物</span>
      <p>CAD 常用厘米或毫米建模，直接按米制导入会放大 \(100\times\) 或 \(1000\times\)，把桌面道具变成几十米高楼。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 2 · 缺少刚体</span>
      <span class="orca-card-title">悬空静止不受重力</span>
      <p>未声明 <code>PhysicsRigidBodyAPI</code> 与质量属性时，引擎把它当静态背景，放高处也不会下落。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 3 · 缺少碰撞体</span>
      <span class="orca-card-title">物体直接穿模而过</span>
      <p>没有 <code>PhysicsCollisionAPI</code> 或凸分解碰撞网格时，视觉上看得见，骨牌撞上来却像穿过空气。</p>
    </div>
  </div>
</div>

仓库的 `level-01/assets/` 下准备了同一只保龄球瓶的两个对照版本，方便你逐项拆解差异：

- [`bowling_pin_raw.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_raw.usda)：模拟未经校准的外部 CAD 导出（厘米尺寸 $H = 38.1$，无刚体、无碰撞体）。
- [`bowling_pin_ready.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_ready.usda)：完成米制缩放（$H = 0.381\ \mathrm{m}$）、挂好刚体与质量，并拆分出 `guide` 专用凸分解碰撞网格。

核心物理声明只需十几行 OpenUSD 文本：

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
    float3 physics:diagonalInertia = (0.0012, 0.0012, 0.00015) # 转动惯量（勿漏填，否则默认 1.0 导致推不倒）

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

ORCA Lab 26.11.1 内置了本地 USD 运行时导入管线（`资产 → 导入本地资产…`），会自动解析层级大纲、材质与物理碰撞体，并默认勾选 **`过滤 Guide 网格`**（让 `purpose = "guide"` 的碰撞网格只参与物理计算，不与视觉网格重叠渲染）。

按下方全宽分段视频的 4 个步骤完成导入：

<div class="orca-step-player">
  <div class="orca-video">
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-op-import-usd.jpg">
      <source src="../_static/media/l3-op-import-usd.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-step-bar">
    <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>资产 → 导入本地资产</button>
    <button type="button" class="orca-step-btn" data-t="6.5"><span>2</span>选中 bowling_pin_ready</button>
    <button type="button" class="orca-step-btn" data-t="11.2"><span>3</span>核对 Guide 过滤并导入</button>
    <button type="button" class="orca-step-btn" data-t="25.5"><span>4</span>本地导入栏查看资产</button>
  </div>
</div>

## 3. 排雷对照一：单位缩放校准（100× 巨物 vs 0.38 m）

先试试直接导入未校准的 `bowling_pin_raw.usda` 并拖入赛道终点：由于原文件按厘米导出（高度数值 `38.1`）却未折算米制，在默认 `uniformScale = 1.0` 下它会瞬间变成 $38.1\ \mathrm{m}$ 高的巨型柱体；将属性栏的 `uniformScale` 改为 `0.01` 后，才恢复为与骨牌高度（$0.36\ \mathrm{m}$）匹配的 $0.381\ \mathrm{m}$ 球瓶：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">未校准原始导入（<code>scale = 1.0</code>）｜\(38\ \mathrm{m}\) 巨物</div>
    <img src="../_static/media/l3-scale-raw.jpg" alt="未校准厘米单位导致保龄球瓶放大 100 倍遮天蔽日">
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">米制校准（<code>scale = 0.01</code>）｜还原 \(0.381\ \mathrm{m}\) 比例</div>
    <img src="../_static/media/l3-scale-fixed.jpg" alt="校准缩放后保龄球瓶与骨牌等高">
  </div>
</div>

<div class="orca-note">
  <p><strong>工程建议：</strong>在属性栏改 <code>uniformScale = 0.01</code> 虽然能临时救场，但每次复用或换场景都要重复改一遍。最省心的做法是直接在建模导出或 USD 源文件里统一到<strong>米制（\(1\ \mathrm{unit} = 1\ \mathrm{m}\)）且 \(Z\) 轴朝上</strong>，保证导入即 1:1 可用。</p>
</div>

## 4. 排雷对照二：刚体自由度与跌落稳定性检验

新导入一个带物理属性的资产后，正式摆进复杂任务前必须先做一次**跌落稳定性检验**：把物体抬高 $0.25\ \mathrm{m}$ 后直接运行仿真，检查三件事——**受重力正常下落、触地不穿透地面、落地后不抖动不弹飞**。

下面将两版保龄球瓶与一颗参考小球并排抬高到 $z = 0.25\ \mathrm{m}$ 释放：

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

保龄球瓶属于典型的**非凸外形**（底部平整、腰腹鼓起、瓶颈收细）。若直接用单个凸包（`convexHull`）包裹，瓶颈处的内凹会被填平；在 `CollisionMesh` 上设置 `physics:approximation = "convexDecomposition"` 后，求解器把非凸几何自动拆成一组紧密贴合的凸体，既保持碰撞精度又维持高速求解。

<div class="orca-note">
  <p><strong>质心与转动惯量勿漏填：</strong>在 <code>PhysicsMassAPI</code> 中只写 <code>physics:mass</code> 而省略 <code>centerOfMass</code> 与 <code>diagonalInertia</code> 时，部分导出器会回退到单位惯量 \((1, 1, 1)\ \mathrm{kg\cdot m^2}\)——比真实小道具大出近千倍，导致物体被撞后只平动滑动、几乎无法翻倒。按几何尺寸一并填入质心与惯量主轴，撞击翻滚才会真实。</p>
</div>

## 5. 排雷对照三：无碰撞体穿模 vs 终点撞飞保龄球瓶

把两版保龄球瓶放到 12 块骨牌的终点（$x = 3.06\ \mathrm{m}$），运行斜坡骨牌链做碰撞检验：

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

## 6. 串通入门级终极作品：控球绕障撞倒自导球瓶

现在把三节课的成果全部合在一起——入门 01 的骨牌赛道、入门 02 的 Python 键盘控球脚本、入门 03 的自制 USD 保龄球瓶——只需两步即可在自己电脑上跑通页面顶部的完整演示：

1. 在 ORCA Lab 中通过 `资产 → 导入本地资产…` 导入仓库内的 `level-01/assets/bowling_pin_ready.usda`（保持默认命名空间 **`bowling_pin_ready`**）。
2. 通过 `文件 → 打开布局` 载入 [`level-01/layouts/domino-capstone-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-capstone-scene.json)，以 **`无仿真程序（手动启动）`** 启动仿真，并在终端直接运行入门 02 的同一个控球脚本：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

单击视口后用 `W/A/S/D` 绕过红色障碍块推倒 12 块骨牌与终点 3 只保龄球瓶，按 `R` 键可以看到**内置资产与你自导的外部 USD 资产一起无损复位**。

<div class="orca-note">
  <p><strong>入门级收官，下一步进入中级课：</strong>到这里，你已经掌握了物理仿真最底层的四块拼图——<strong>时间步长与物理参数、Python 主循环与实时外力、外部 USD 建模与碰撞体配置</strong>。下一阶段（<a href="../routes/level-2.html">中级 · 双足控制与强化学习</a>），我们将把这里的单刚体小球升级为 14 自由度双足机器人 MicroDuck，让它在复杂地形上通过并行强化学习自己学会行走。</p>
</div>

## 7. 常见问题

:::{dropdown} 导入对话框提示「命名空间已被占用」
- **原因**：同名资产之前已经导入过，磁盘产物目录（`assets/_runtime/<命名空间>`）仍存在。
- **处理**：在导入对话框的「命名空间」栏换一个新名字（如 `bowling_pin_v2`），或先在资产栏右键删除旧的本地导入资产并重启 ORCA Lab 后再同命名空间导入。
:::

:::{dropdown} 导入后视口里看到双层重叠网格、表面闪烁
- **原因**：导入时取消勾选了「过滤 Guide 网格」，导致原本只给物理用的 `CollisionMesh` 也作为视觉网格渲染出来，与高精外观发生重叠。
- **处理**：保持默认勾选 **`过滤 Guide 网格`**，并在 USD 源文件中给纯碰撞网格标注 `uniform token purpose = "guide"`。
:::

:::{dropdown} 自己导入的物体一启动仿真就弹飞或持续抖动
- **原因**：物体初始位置嵌进了地面（底面 $z < 0$），或非凸模型未设置凸分解、底面过尖导致重心不稳。
- **处理**：先将初始高度抬高至 $z \ge 0.002\ \mathrm{m}$ 做跌落测试；确认碰撞体启用了 `convexDecomposition` 且底面网格平整。
:::

:::{dropdown} 打开 domino-capstone-scene.json 提示找不到 bowling_pin_ready
- **原因**：本地导入资产按机器保存在本地运行时缓存中，尚未执行过导入步骤。
- **处理**：先按第 2 节执行一次 `资产 → 导入本地资产…`，导入 `level-01/assets/bowling_pin_ready.usda` 并保持命名空间为 `bowling_pin_ready`，再重新打开布局即可。
:::
