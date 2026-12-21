# 入门 03：外部三维资产导入与配置

建模软件导出的三维文件直接放进物理仿真器，常见三种失效：厘米或毫米单位放大百倍变成巨物、缺少刚体悬在半空、缺少碰撞体直接穿模。本课先带你把自己在 **SolidWorks / Blender** 里建好的模型导出并转成带物理属性的 `.usda` 文件，再以一只双红纹保龄球瓶逐项验证缩放、刚体与碰撞体，放进骨牌赛道终点通关。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-capstone-strike.jpg">
    <source src="../_static/media/l3-capstone-strike.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>将 SolidWorks / Blender 自建模型导出并转为 <code>.usda</code> 的工具与流程</li>
      <li>未校准与物理标定两版 3D 保龄球瓶道具文件及通关赛道配置</li>
      <li>独立校准外部 3D 模型单位、刚体惯量与碰撞体并通过跌落验收的能力</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-physics-basics.html">入门 01</a> 与 <a href="02-script-control.html">入门 02</a></li>
      <li>仓库 <code>level-01/assets/</code> 已包含 STL 与对照用 <code>.usda</code> 示例</li>
      <li><code>uv sync</code> 环境与 <code>02_keyboard_ball.py</code> 可正常运行</li>
    </ul>
  </div>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>CAD 导出转 USD</strong>SolidWorks <code>.stl</code> / Blender <code>.obj</code> / <code>.usda</code> → 物理就绪 <code>.usda</code></div>
  <div class="orca-spec-item"><strong>米制物理标定</strong>高 \(H = 0.381\ \mathrm{m}\)，质量 \(m = 0.10\ \mathrm{kg}\)，质心 \(z = 0.145\ \mathrm{m}\)</div>
  <div class="orca-spec-item"><strong>碰撞体分离</strong>视觉渲染网格 + <code>guide</code> 凸分解碰撞网格</div>
</div>

## 1. 外部三维模型为何不能直接用于仿真

从 SolidWorks、Blender 或模型网站导出的三维文件通常只包含外观几何，缺少物理求解器必需的三项定义：

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 1 · 单位错位</span>
      <span class="orca-card-title">厘米 / 毫米直出变巨物</span>
      <p>CAD 常用毫米或厘米建模，按米制直接导入会放大 \(1000\times\) 或 \(100\times\)，把桌面道具拉成几十米柱体。</p>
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

ORCA Lab 26.11.1 的本地导入功能接收 OpenUSD 资产（`.usda` 为可直接阅读和修改的文本格式）。一个物理就绪的 `.usda` 必须包含三段核心声明：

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

## 2. 把自己的模型导出并生成 `.usda`（SolidWorks / Blender 全流程）

**SolidWorks、Fusion 360、Creo** 等机械 CAD 不支持直接保存 `.usda`，而 **Blender** 直接导出的 `.usda` 默认也不带刚体与碰撞声明。要把自己画的零件真正放进 ORCA Lab 跑物理仿真，只需走下面这条标准转换链：

<div class="orca-fig">
  <svg viewBox="0 0 920 185" role="img" aria-label="从 SolidWorks 或 Blender 导出并转为物理就绪 usda 再导入 ORCA Lab 的完整流程">
    <rect x="0" y="0" width="920" height="185" rx="12" fill="#ffffff"/>
    <rect x="10" y="16" width="210" height="152" rx="10" fill="#f6f8fc" stroke="#cbd5e1" stroke-width="1.5"/>
    <text x="115" y="42" text-anchor="middle" font-size="14" font-weight="700" fill="#204f85">① 建模软件导出网格</text>
    <rect x="26" y="56" width="178" height="44" rx="6" fill="#ffffff" stroke="#204f85" stroke-width="1.4"/>
    <text x="115" y="75" text-anchor="middle" font-size="13" font-weight="700" fill="#1e293b">SolidWorks / CAD</text>
    <text x="115" y="92" text-anchor="middle" font-size="11.5" fill="#526071">另存为 .stl（保留原点）</text>
    <rect x="26" y="110" width="178" height="44" rx="6" fill="#ffffff" stroke="#204f85" stroke-width="1.4"/>
    <text x="115" y="129" text-anchor="middle" font-size="13" font-weight="700" fill="#1e293b">Blender 4.x / 网模</text>
    <text x="115" y="146" text-anchor="middle" font-size="11.5" fill="#526071">导出 .obj 或原生 .usda</text>
    <line x1="220" y1="92" x2="262" y2="92" stroke="#204f85" stroke-width="2"/>
    <polygon points="262,86 274,92 262,98" fill="#204f85"/>
    <rect x="274" y="16" width="256" height="152" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="1.8"/>
    <text x="402" y="42" text-anchor="middle" font-size="14" font-weight="700" fill="#c2410c">② 一行脚本补全物理属性</text>
    <text x="402" y="65" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1e293b">mesh_to_usda.py（零额外依赖）</text>
    <text x="292" y="92" font-size="12" fill="#334155">· mm / cm 自动换算为米制、旋正 Z 轴</text>
    <text x="292" y="114" font-size="12" fill="#334155">· 水平居中、底面贴齐 z = 0</text>
    <text x="292" y="136" font-size="12" fill="#334155">· 体积积分算出质心与主转动惯量</text>
    <text x="292" y="158" font-size="12" fill="#334155">· 拆出 render 视觉与 guide 凸分解碰撞</text>
    <line x1="530" y1="92" x2="572" y2="92" stroke="#204f85" stroke-width="2"/>
    <polygon points="572,86 584,92 572,98" fill="#204f85"/>
    <rect x="584" y="34" width="128" height="116" rx="10" fill="#eff6ff" stroke="#204f85" stroke-width="1.8"/>
    <text x="648" y="72" text-anchor="middle" font-size="14" font-weight="700" fill="#204f85">物理就绪</text>
    <text x="648" y="98" text-anchor="middle" font-size="15" font-weight="700" fill="#1e293b">.usda</text>
    <text x="648" y="124" text-anchor="middle" font-size="11.5" fill="#526071">单文件自包含</text>
    <line x1="712" y1="92" x2="754" y2="92" stroke="#204f85" stroke-width="2"/>
    <polygon points="754,86 766,92 754,98" fill="#204f85"/>
    <rect x="766" y="16" width="144" height="152" rx="10" fill="#f6f8fc" stroke="#cbd5e1" stroke-width="1.5"/>
    <text x="838" y="48" text-anchor="middle" font-size="14" font-weight="700" fill="#204f85">③ ORCA Lab</text>
    <text x="838" y="80" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1e293b">导入本地资产</text>
    <text x="838" y="106" text-anchor="middle" font-size="11.5" fill="#526071">勾选过滤 Guide</text>
    <text x="838" y="132" text-anchor="middle" font-size="11.5" fill="#526071">跌落与撞击验收</text>
  </svg>
</div>

按你使用的建模软件选择对应步骤：

::::{tab-set}

:::{tab-item} ① SolidWorks / CAD 导出 STL 转 USDA
**第 1 步｜在 SolidWorks 中导出 `.stl`**（点击任意步骤图可放大查看）

<div class="orca-step-shots orca-step-shots-1610">
  <div class="orca-step-card">
    <div class="orca-step-head">第 1 步｜File → Save As（文件 → 另存为）</div>
    <img src="../_static/media/steps/sw-export-1.jpg" alt="在 SolidWorks 中打开零件并点击 File 菜单下的 Save As" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head">第 2 步｜类型选 STL (*.stl)，点 Options…</div>
    <img src="../_static/media/steps/sw-export-2.jpg" alt="在另存为窗口将保存类型切换为 STL 并点击 Options 按钮" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head">第 3 步｜设 Binary / 毫米 / Fine 与原点选项</div>
    <img src="../_static/media/steps/sw-export-3.jpg" alt="在 STL 输出选项中设置 Binary、Millimeters、Fine 并勾选不转换到正坐标空间" loading="lazy">
  </div>
  <div class="orca-step-card">
    <div class="orca-step-head">第 4 步｜核对三角面数与二进制格式后点 Yes</div>
    <img src="../_static/media/steps/sw-export-4.jpg" alt="在 SolidWorks STL 网格预览弹窗中核对三角面数与二进制格式后点击 Yes 保存" loading="lazy">
  </div>
</div>

按上图第 3 步核对四项关键导出设置（中英文界面对应）：

| SolidWorks STL 选项 | 推荐设置 | 原因 |
| --- | --- | --- |
| **输出为（Output as）** | `Binary`（二进制） | 体积小、读取快（转换脚本同样兼容 ASCII） |
| **单位（Unit）** | `Millimeters`（毫米）或 `Meters`（米） | 记住所选单位，下一步用 `--unit mm` / `--unit m` 精确换算 |
| **分辨率（Resolution）** | `Fine`（精细） | 曲面圆滑，单件约数千面，凸分解耗时短 |
| **输出坐标** | 勾选 **`Do not translate STL output data to positive space`**（不将 STL 输出数据转换到正坐标空间） | 保留模型原始原点，防止导出时自动平移 |

**第 2 步｜一行命令转为物理就绪 `.usda`**

仓库已提供纯 Python 转换脚本 [`level-01/scripts/mesh_to_usda.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/mesh_to_usda.py)（零额外插件依赖），以及毫米级示例文件 [`level-01/assets/bowling_pin_sw_mm.stl`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_sw_mm.stl)。SolidWorks 默认建模坐标系通常为 **Y 轴朝上**（如图左下角坐标系），转换自己导出的零件时传入 **`--up-axis Y`** 即可自动旋正为 ORCA Lab 的 Z 轴朝上；仓库示例 `bowling_pin_sw_mm.stl` 已预先设为 Z 轴朝上：

```bash
# 转换自己从 SolidWorks 默认坐标系（mm、Y 轴朝上）导出的零件：
uv run python level-01/scripts/mesh_to_usda.py my_part.stl \
    --unit mm --up-axis Y --mass 0.10 --name MyPart \
    --out level-01/assets/my_part_ready.usda

# 或直接试跑仓库自带的 Z 轴朝上毫米示例：
uv run python level-01/scripts/mesh_to_usda.py level-01/assets/bowling_pin_sw_mm.stl \
    --unit mm --up-axis Z --mass 0.10 --name BowlingPinSW \
    --out level-01/assets/bowling_pin_sw_ready.usda
```

运行后终端会打印换算后的真实米制尺寸、封闭体积、质心坐标与主转动惯量，方便立即核对比例是否正确。如果希望同时生成一个「无刚体、无碰撞体」的对照文件，在命令末尾追加 `--raw` 即可。

> **带多个电机关节的完整机器人装配体**：单件道具直接按上面导出 `.stl` 最快；如果是多连杆带关节的机器人整机，需在 SolidWorks 中使用 **`SW2URDF`** 插件导出 URDF，再通过松应资产库网页端「工具中心」一键转换为机器人仿真资产（中级课程继续展开）。
:::

:::{tab-item} ② Blender 4.x 导出 .usda / .obj
**第 1 步｜在 Blender 中统一单位并归零变换**

1. 在 Blender 中直接建模，或通过 `File → Import` 导入 `.stl` / `.obj` / `.fbx` / `.glb`。
2. 在右侧 **`Scene Properties → Units`** 确认 `Unit System = Metric`、`Unit Scale = 1.0`。
3. 选中模型，按 **`Ctrl + A → All Transforms`** 将缩放归为 `1.0`、旋转归为 `0°`，并把物体底面移至 $Z = 0$。

**第 2 步｜导出并补全物理属性（二选一）**

- **方式 A（单色刚体最省事）**：点击 `File → Export → Wavefront (.obj)`（勾选 `Triangulated Mesh`，设 `Up Axis = Z`），再用仓库脚本一键生成带质量、惯量与 `guide` 碰撞体的 `.usda`：

```bash
uv run python level-01/scripts/mesh_to_usda.py my_model.obj \
    --unit m --up-axis Z --mass 0.15 --out my_model_ready.usda
```

- **方式 B（保留复杂多材质与贴图）**：点击 **`File → Export → Universal Scene Description (.usd)`**，文件名**直接写 `.usda` 后缀**（Blender 自动输出可读文本版），右侧勾选 **`Export Materials`** 与 **`Triangulate Meshes`**，确认 **`Up Axis = Z`**。导出后用 VS Code 打开该 `.usda`，对照第 1 节模板在根 `Xform` 补上 `PhysicsRigidBodyAPI`、`PhysicsMassAPI` 以及一份 `purpose = "guide"` 的碰撞网格。
:::

::::

<div class="orca-note">
  <p>手里暂无自建模型时，既可以直接拿仓库里的 <code>bowling_pin_sw_mm.stl</code> 体验完整转换，也可以在松应资产库（<code>simassets.orca3d.cn</code>）使用文生 3D / 图生 3D 生成单件道具后再导出处理。</p>
</div>

## 3. 在 ORCA Lab 中导入本地 USD 资产

为了直观演示「未校准原始导出」与「物理标定成品」的差异，仓库 `level-01/assets/` 还准备了同一只双红纹保龄球瓶的两个对照文件：

- [`bowling_pin_raw.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_raw.usda)：未经校准的外部导出（厘米尺寸 $H = 38.1$，无刚体、无碰撞体）。
- [`bowling_pin_ready.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_ready.usda)：米制标定（$H = 0.381\ \mathrm{m}$）、配置刚体与质量惯量，并拆分出 `guide` 专用凸分解碰撞网格。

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

按相同步骤把对照用的 `bowling_pin_raw.usda`（以及你在第 2 节自己转换出的 `.usda`）导入本地导入栏，接下来依次验证单位缩放、刚体与碰撞体三项配置的作用。

## 4. 单位缩放校准（38 m 巨物与 0.381 m 实尺对照）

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
  <p>在属性栏改 <code>uniformScale = 0.01</code> 只对当前场景生效。更稳妥的做法是在第 2 节转换或导出阶段直接统一为<strong>米制（\(1\ \mathrm{unit} = 1\ \mathrm{m}\)）且 \(Z\) 轴朝上</strong>，保证每次导入直接按 1:1 使用。</p>
</div>

## 5. 刚体属性与跌落稳定性检验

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
  <p><strong>质心与转动惯量不要漏填：</strong>在 <code>PhysicsMassAPI</code> 中只写 <code>physics:mass</code> 而省略 <code>centerOfMass</code> 和 <code>diagonalInertia</code> 时，部分导出器会回退到单位惯量 \((1, 1, 1)\ \mathrm{kg\cdot m^2}\)，比小型道具真实惯量大近千倍，物体被撞后只会平动滑动而难以翻倒。使用第 2 节的 <code>mesh_to_usda.py</code> 会自动按体积积分算出并写入。</p>
</div>

## 6. 碰撞体对照：穿模与正常撞击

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

## 7. 串通入门综合作品

将入门 01 的骨牌赛道、入门 02 的键盘控球脚本与本课的保龄球瓶合在同一场景中，两步即可复现页面顶部的完整演示：

1. 确认第 3 节已按默认命名空间 **`bowling_pin_ready`** 导入 `level-01/assets/bowling_pin_ready.usda`（若已在本地导入栏中，无需重复导入）。
2. 通过 `文件 → 打开布局` 载入 [`level-01/layouts/domino-capstone-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-capstone-scene.json)，以 **`无仿真程序（手动启动）`** 启动仿真，并在终端运行：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

单击视口后按方向键 `↑ / ↓ / ← / →` 绕过红色障碍块，推倒 12 块骨牌与终点 3 只保龄球瓶；按 `R` 键后内置资产与本地导入的 USD 资产一同无损复位。

## 8. 挑战任务：把自己的 SolidWorks / Blender 模型放进闯关赛道

独立完成入门级综合作品，串联三课技能：

- **导出并转换自建道具**：在 SolidWorks 或 Blender 中自选 1 件简单刚体道具（如自画保龄球瓶、奖杯或积木靶标），按第 2 节导出 `.stl` / `.obj` 并用 `mesh_to_usda.py` 转成物理就绪 `.usda`，导入 ORCA Lab 通过 $z = 0.25\ \mathrm{m}$ 跌落稳定性检验。
- **完整闯关链路**：将该道具融入个人骨牌障碍赛道终点，实现「方向键控球绕障 → 撞倒骨牌链 → 撞倒自导终点道具 → 按 `R` 一键复位」。
- **交付清单**：原始 `.stl`/`.obj` 与转换后的 `.usda` 文件、最终赛道场景配置文件、控制脚本与完整通关录屏。

完成入门级后，可进入下一阶段：[中级 · 双足控制与强化学习](../routes/level-2.md)，在 14 自由度双足机器人 MicroDuck 上完成 PD 关节控制、多传感器接入与并行强化学习训练。

## 9. 常见问题

:::{dropdown} SolidWorks 导出的模型转完后太大（大 1000 倍）或躺倒在地上
- **原因**：SolidWorks 默认按毫米导出，或建模时将 Y 轴设为竖直方向；若未勾选「不将 STL 输出数据转换到正坐标空间」，原点也会偏移。
- **处理**：导出 STL 时勾选该项，运行 `mesh_to_usda.py` 时对应指定 `--unit mm`（毫米）或 `--up-axis Y`（自动旋正到 Z 轴朝上），并核对终端打印的米制尺寸后再导入。
:::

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
- **处理**：转换时不要加 `--keep-origin`（默认自动底面贴齐 $z=0$），摆放时将初始高度抬高至 $z \ge 0.002\ \mathrm{m}$ 做跌落检验。
:::

:::{dropdown} 打开 domino-capstone-scene.json 提示找不到 bowling_pin_ready
- **原因**：本地导入资产保存在当前机器的运行时缓存中，尚未执行导入。
- **处理**：先按第 3 节导入 `level-01/assets/bowling_pin_ready.usda` 并保持命名空间为 `bowling_pin_ready`，再重新打开布局。
:::
