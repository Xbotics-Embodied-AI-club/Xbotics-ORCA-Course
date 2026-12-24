# 入门 03：外部三维资产导入

本课把自己在 **SolidWorks** 中设计的零件导出，转换成带物理属性的 OpenUSD 文件（`.usda`）并导入 **ORCA Lab**，预计学时约 75 分钟（不含第 4 节作品）。随后用一只双红纹保龄球瓶逐项验证单位缩放、刚体与碰撞体，最后把它放到骨牌赛道终点，用入门 02 的脚本控球完成撞击。

## 1. 课程概览

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-capstone-strike.jpg">
    <source src="../_static/media/l3-capstone-strike.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>把三维零件转换成带单位、刚体与碰撞体的 <code>.usda</code>，并导入 ORCA Lab</li>
      <li>用缩放、跌落、撞击三项检验，判断外部模型能否参与仿真</li>
      <li>本课作品：自制道具模型、终点放着道具的闯关赛道与录屏（<a href="#submit-l1-03">提交清单</a>）</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-physics-basics.html">入门 01</a> 与 <a href="02-script-control.html">入门 02</a>，具备基础 Python 语法</li>
      <li>第 3 节的示例文件都在 <code>level-01/assets/</code>，没有 SolidWorks 也能完成</li>
      <li><code>uv sync</code> 环境与 <code>02_keyboard_ball.py</code> 可正常运行</li>
    </ul>
  </div>
</div>

机器人任务里的零件、工装和道具，往往先在机械设计软件中完成建模。这类文件只描述外形，直接放进仿真会出现尺寸错误、悬空不落或互相穿过。本课用到 ORCA Lab 的 **本地 USD 资产导入**、**属性栏缩放** 和 **仿真运行检验**，把一个外形模型变成可以参与物理计算的资产：

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>CAD 导出转 USD</strong>SolidWorks <code>.stl</code> → 物理就绪 <code>.usda</code></div>
  <div class="orca-spec-item"><strong>米制物理标定</strong>高 \(H = 0.381\ \mathrm{m}\)<br>质量 \(m = 0.10\ \mathrm{kg}\)<br>质心 \(z = 0.145\ \mathrm{m}\)</div>
  <div class="orca-spec-item"><strong>碰撞体分离</strong>视觉渲染网格 + <code>guide</code> 凸分解碰撞网格</div>
</div>

## 2. 技术与产品能力

### 2.1 外部三维模型缺少哪些物理定义

从 SolidWorks 等机械 CAD 软件导出的三维文件通常只包含外观几何，缺少物理求解器需要的三项定义：

<div class="orca-grid-3">
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 1 · 单位错位</span>
      <span class="orca-card-title">毫米直出变巨物</span>
      <p>CAD 常用毫米或厘米建模，按米制直导会放大百倍至千倍。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 2 · 缺少刚体</span>
      <span class="orca-card-title">悬空静止不下落</span>
      <p>缺少 <code>PhysicsRigidBodyAPI</code> 与质量定义时，物体不受重力。</p>
    </div>
  </div>
  <div class="orca-card">
    <div class="orca-card-body">
      <span class="orca-kicker">问题 3 · 缺少碰撞体</span>
      <span class="orca-card-title">撞上直接穿模</span>
      <p>没有 <code>PhysicsCollisionAPI</code> 碰撞网格时，物体看得见却挡不住。</p>
    </div>
  </div>
</div>

### 2.2 物理就绪的 `.usda` 文件包含什么

OpenUSD 是三维软件之间通用的场景与资产格式，`.usda` 是其中可以直接阅读和修改的文本格式。一个物理就绪的 `.usda` 需要写明三部分内容：单位与坐标轴、刚体与质量属性、碰撞网格。以保龄球瓶为例：

```{code-block} text
:caption: level-01/assets/bowling_pin_ready.usda（物理与碰撞属性节选）

#usda 1.0
(
    defaultPrim = "BowlingPin"
    metersPerUnit = 1    # 显式声明米制单位
    upAxis = "Z"         # 与 ORCA Lab 世界坐标系一致（Z 轴朝上）
)

def Xform "BowlingPin" (
    apiSchemas = ["PhysicsRigidBodyAPI", "PhysicsMassAPI"]  # 启用刚体与质量
)
{
    bool physics:rigidBodyEnabled = 1
    float physics:mass = 0.10                                  # 质量 0.10 kg
    point3f physics:centerOfMass = (0.0, 0.0, 0.145)           # 质心高度 0.145 m
    float3 physics:diagonalInertia = (0.0012, 0.0012, 0.00015) # 转动惯量（漏填难翻倒）

    # 1. 高精视觉网格（只负责渲染，不参与碰撞）
    def Mesh "BodyMesh"    { uniform token purpose = "render" ... }
    def Mesh "NeckStripes" { uniform token purpose = "render" ... }

    # 2. 简化碰撞网格（purpose="guide" 隐藏渲染，凸分解贴合瓶颈凹面）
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

### 2.3 从 CAD 零件到仿真资产的转换流程

SolidWorks 不能直接保存 `.usda`，需要先导出三角网格 `.stl`，再由脚本换算单位、补全物理属性：

<div class="orca-fig">
  <svg viewBox="0 0 920 192" role="img" aria-label="从 SolidWorks 导出 STL 并转为物理就绪 usda 再导入 ORCA Lab 的完整流程">
    <rect x="0" y="0" width="920" height="192" rx="12" fill="#ffffff"/>
    <rect x="10" y="16" width="210" height="160" rx="10" fill="#f6f8fc" stroke="#cbd5e1" stroke-width="1.5"/>
    <text x="115" y="44" text-anchor="middle" font-size="14.5" font-weight="700" fill="#204f85">① SolidWorks 导出网格</text>
    <rect x="24" y="60" width="182" height="98" rx="8" fill="#ffffff" stroke="#204f85" stroke-width="1.4"/>
    <text x="115" y="84" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1e293b">另存为 Binary .stl</text>
    <text x="115" y="109" text-anchor="middle" font-size="12.5" fill="#334155">单位 Millimeters · Fine</text>
    <text x="115" y="133" text-anchor="middle" font-size="12.5" fill="#334155">勾选不转换正坐标空间</text>
    <line x1="220" y1="96" x2="262" y2="96" stroke="#204f85" stroke-width="2"/>
    <polygon points="262,90 274,96 262,102" fill="#204f85"/>
    <rect x="274" y="16" width="256" height="160" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="1.8"/>
    <text x="402" y="44" text-anchor="middle" font-size="14.5" font-weight="700" fill="#c2410c">② 一行脚本补全物理属性</text>
    <text x="402" y="68" text-anchor="middle" font-size="13" font-weight="600" fill="#1e293b">mesh_to_usda.py（零额外依赖）</text>
    <text x="290" y="95" font-size="12.5" fill="#334155">· mm / cm 自动换算米制、旋正 Z 轴</text>
    <text x="290" y="118" font-size="12.5" fill="#334155">· 水平居中、底面贴齐 z = 0</text>
    <text x="290" y="141" font-size="12.5" fill="#334155">· 体积积分算出质心与主转动惯量</text>
    <text x="290" y="164" font-size="12.5" fill="#334155">· 拆出 render 视觉与 guide 凸分解</text>
    <line x1="530" y1="96" x2="572" y2="96" stroke="#204f85" stroke-width="2"/>
    <polygon points="572,90 584,96 572,102" fill="#204f85"/>
    <rect x="584" y="36" width="128" height="120" rx="10" fill="#eff6ff" stroke="#204f85" stroke-width="1.8"/>
    <text x="648" y="75" text-anchor="middle" font-size="14.5" font-weight="700" fill="#204f85">物理就绪</text>
    <text x="648" y="102" text-anchor="middle" font-size="15.5" font-weight="700" fill="#1e293b">.usda</text>
    <text x="648" y="128" text-anchor="middle" font-size="12.5" fill="#526071">单文件自包含</text>
    <line x1="712" y1="96" x2="754" y2="96" stroke="#204f85" stroke-width="2"/>
    <polygon points="754,90 766,96 754,102" fill="#204f85"/>
    <rect x="766" y="16" width="144" height="160" rx="10" fill="#f6f8fc" stroke="#cbd5e1" stroke-width="1.5"/>
    <text x="838" y="50" text-anchor="middle" font-size="14.5" font-weight="700" fill="#204f85">③ ORCA Lab</text>
    <text x="838" y="84" text-anchor="middle" font-size="13" font-weight="600" fill="#1e293b">导入本地资产</text>
    <text x="838" y="112" text-anchor="middle" font-size="12.5" fill="#526071">勾选过滤 Guide</text>
    <text x="838" y="138" text-anchor="middle" font-size="12.5" fill="#526071">跌落与撞击验收</text>
  </svg>
</div>

### 2.4 凸分解碰撞体与转动惯量

保龄球瓶的瓶底平、瓶身鼓、瓶颈细，属于非凸外形。用单个凸包（`convexHull`）包裹时，瓶颈处的凹面会被填平，画面上空着的位置也会发生碰撞。为 `CollisionMesh` 设置 `physics:approximation = "convexDecomposition"` 后，模型被拆成一组贴合外形的凸体，兼顾碰撞精度与求解速度：

<div class="orca-fig">
  <svg viewBox="0 0 920 290" role="img" aria-label="保龄球瓶外观网格、单凸包与凸分解碰撞体对照图">
    <rect x="0" y="0" width="920" height="290" rx="12" fill="#ffffff"/>
    <defs>
      <path id="pinShape" d="M -22,224 C -28,194 -34,174 -34,154 C -34,132 -16,118 -13,100 C -11,88 -19,78 -19,68 C -19,58 -11,52 0,52 C 11,52 19,58 19,68 C 19,78 11,88 13,100 C 16,118 34,132 34,154 C 34,174 28,194 22,224 Z"/>
    </defs>
    <rect x="10" y="12" width="284" height="266" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="152" y="39" text-anchor="middle" font-size="14.5" font-weight="700" fill="#204f85">① 视觉网格（render）</text>
    <g transform="translate(152,0)">
      <use href="#pinShape" fill="#ffffff" stroke="#204f85" stroke-width="2"/>
      <rect x="-13.5" y="96" width="27" height="5.5" rx="2" fill="#dc2626"/>
      <rect x="-15" y="106" width="30" height="5.5" rx="2" fill="#dc2626"/>
    </g>
    <text x="152" y="248" text-anchor="middle" font-size="13" font-weight="600" fill="#1e293b">高精光滑曲面与双红纹</text>
    <text x="152" y="268" text-anchor="middle" font-size="12.5" fill="#526071">仅用于渲染，不参与物理碰撞</text>
    <rect x="318" y="12" width="284" height="266" rx="10" fill="#fffaf5" stroke="#fed7aa" stroke-width="1.4"/>
    <text x="460" y="39" text-anchor="middle" font-size="14.5" font-weight="700" fill="#c2410c">② 单凸包（convexHull）</text>
    <g transform="translate(432,0)">
      <polygon points="-19,64 -11,52 11,52 19,64 34,154 22,224 -22,224 -34,154" fill="rgba(234,88,12,0.16)" stroke="#ea580c" stroke-width="2.2" stroke-dasharray="6 4"/>
      <use href="#pinShape" fill="#ffffff" stroke="#94a3b8" stroke-width="1.5"/>
      <line x1="25" y1="100" x2="62" y2="92" stroke="#ea580c" stroke-width="1.6"/>
      <circle cx="23" cy="100" r="3.5" fill="#ea580c"/>
      <text x="68" y="90" font-size="12.5" font-weight="700" fill="#c2410c">空气区</text>
      <text x="68" y="110" font-size="12.5" fill="#c2410c">误触发碰撞</text>
    </g>
    <text x="460" y="248" text-anchor="middle" font-size="13" font-weight="600" fill="#1e293b">瓶颈凹陷处被直接拉平</text>
    <text x="460" y="268" text-anchor="middle" font-size="12.5" fill="#526071">骨牌尚未碰到瓶身即发生弹开</text>
    <rect x="626" y="12" width="284" height="266" rx="10" fill="#f8fafc" stroke="#dce4ef" stroke-width="1.4"/>
    <text x="768" y="39" text-anchor="middle" font-size="14.5" font-weight="700" fill="#065f46">③ 凸分解（convexDecomposition）</text>
    <g transform="translate(736,0)">
      <use href="#pinShape" fill="#ffffff" stroke="#94a3b8" stroke-width="1.4"/>
      <polygon points="-18,68 -11,52 11,52 18,68 13,92 -13,92" fill="rgba(15,157,88,0.14)" stroke="#0f9d58" stroke-width="1.8"/>
      <polygon points="-13,92 13,92 18,120 -18,120" fill="rgba(32,79,133,0.14)" stroke="#204f85" stroke-width="1.8"/>
      <polygon points="-18,120 18,120 34,154 22,224 -22,224 -34,154" fill="rgba(15,157,88,0.14)" stroke="#0f9d58" stroke-width="1.8"/>
      <circle cx="0" cy="160" r="5" fill="#ea580c" stroke="#ffffff" stroke-width="1.8"/>
      <line x1="6" y1="160" x2="50" y2="160" stroke="#ea580c" stroke-width="1.5"/>
      <text x="56" y="156" font-size="12.5" font-weight="700" fill="#c2410c">质心</text>
      <text x="56" y="175" font-size="12" fill="#526071">z = 0.145 m</text>
    </g>
    <text x="768" y="248" text-anchor="middle" font-size="13" font-weight="600" fill="#1e293b">多块凸体贴合瓶颈 + 真实惯量</text>
    <text x="768" y="268" text-anchor="middle" font-size="12.5" fill="#526071">撞击点准确，落地与翻倒自然</text>
  </svg>
</div>

:::{admonition} 质心与转动惯量不要漏填
:class: warning

在 `PhysicsMassAPI` 中只写 `physics:mass` 而省略 `centerOfMass` 和 `diagonalInertia` 时，部分导出器会回退到单位惯量 $(1, 1, 1)\ \mathrm{kg\cdot m^2}$，比小型道具真实惯量大近千倍，物体被撞后只会平动滑动而难以翻倒。第 3.2 节使用的 `mesh_to_usda.py` 会自动按体积积分算出并写入。
:::

### 2.5 ORCA Lab 在本课提供的能力

| 能力 | 本课怎么用 | 作用 |
| --- | --- | --- |
| **OpenUSD 本地导入** | 导入 `.usda` 文件，自动解析层级、材质与物理属性 | 外部软件制作的模型无需在 ORCA Lab 中重新搭建 |
| **视觉与碰撞网格分离** | 默认勾选「过滤 Guide 网格」 | 碰撞网格只参与计算、不显示，画面中不会出现重叠网格 |
| **属性栏即时缩放** | 修改 `uniformScale` 对照厘米与米制单位 | 尺寸错误可以在场景中直接看出并修正 |
| **场景组合与脚本复用** | 把球瓶放进骨牌赛道，继续使用入门 02 的脚本 | 导入的资产与云端资产在同一场景中参与碰撞与复位 |

<div class="orca-doc-links">
  <span class="orca-doc-links-label">ORCA Lab 官方文档</span>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/场景与资产使用/USD资产导入">USD 资产导入</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/资产库/快速入门">资产库快速入门</a>
  <a class="orca-doc-pill" href="https://docs.orca3d.cn/#/OrcaLab/操作指南/编辑器/递归显示与编辑">递归显示与编辑</a>
</div>

## 3. 动手实践

操作顺序：SolidWorks 导出 `.stl` → 转换为 `.usda` → 导入 ORCA Lab → 依次检验缩放、刚体与碰撞体 → 组合成完整闯关赛道。没有 SolidWorks 的学员可以跳过第 3.1 节，从第 3.2 节的示例文件开始。

### 3.1 从 SolidWorks 导出 `.stl`

打开你的 SolidWorks 零件（以保龄球瓶 `bowling_pin.SLDPRT` 为例），按下面 4 步将模型另存为二进制 `.stl`：

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <div class="orca-mode-switch" role="tablist" aria-label="切换视频版或图文版">
      <button type="button" class="orca-mode-btn is-active" data-view="video" role="tab" aria-selected="true">视频版</button>
      <button type="button" class="orca-mode-btn" data-view="image" role="tab" aria-selected="false">图文版</button>
    </div>
  </div>
  <div class="orca-pane-video">
    <div class="orca-video">
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-op-sw-export.jpg">
        <source src="../_static/media/l3-op-sw-export.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>文件 → 另存为</button>
      <button type="button" class="orca-step-btn" data-t="5.7"><span>2</span>选 STL 点 Options</button>
      <button type="button" class="orca-step-btn" data-t="15.7"><span>3</span>设毫米与原点选项</button>
      <button type="button" class="orca-step-btn" data-t="25.0"><span>4</span>核对网格点 Yes</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">File → Save As（文件 → 另存为）</span></div>
        <img src="../_static/media/steps/sw-export-1.jpg" alt="在 SolidWorks 中打开零件并点击 File 菜单下的 Save As" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">类型选 STL (*.stl)，点 Options…</span></div>
        <img src="../_static/media/steps/sw-export-2.jpg" alt="在另存为窗口将保存类型切换为 STL 并点击 Options 按钮" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">设 Binary / 毫米 / Fine 与原点选项</span></div>
        <img src="../_static/media/steps/sw-export-3.jpg" alt="在 STL 输出选项中设置 Binary、Millimeters、Fine 并勾选不转换到正坐标空间" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title">核对三角面数与二进制格式后点 Yes</span></div>
        <img src="../_static/media/steps/sw-export-4.jpg" alt="在 SolidWorks STL 网格预览弹窗中核对三角面数与二进制格式后点击 Yes 保存" loading="lazy">
      </div>
    </div>
  </div>
</div>

第 3 步中有四项设置需要核对：

| SolidWorks STL 选项 | 推荐设置 | 原因 |
| --- | --- | --- |
| **输出为（Output as）** | `Binary`（二进制） | 体积小、读取快（转换脚本同样兼容 ASCII） |
| **单位（Unit）** | `Millimeters`（毫米）或 `Meters`（米） | 记住所选单位，下一步用 `--unit mm` / `--unit m` 精确换算 |
| **分辨率（Resolution）** | `Fine`（精细） | 曲面圆滑，单件约数千面，凸分解耗时短 |
| **输出坐标** | 勾选「Do not translate STL output data to positive space」（不将 STL 输出数据转换到正坐标空间） | 保留模型原始原点，防止导出时自动平移 |

### 3.2 用一行命令转换为 `.usda`

课程仓库提供了转换脚本 [`level-01/scripts/mesh_to_usda.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/mesh_to_usda.py)，用 `uv sync` 装好的环境就能运行。先在仓库根目录转换自带的示例 [`level-01/assets/bowling_pin_sw_mm.stl`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_sw_mm.stl)，它的单位是毫米、Z 轴朝上。命令是完整的一行，Ubuntu 与 Windows PowerShell 都可以直接复制执行：

```bash
uv run python level-01/scripts/mesh_to_usda.py level-01/assets/bowling_pin_sw_mm.stl --unit mm --up-axis Z --mass 0.10 --name BowlingPinSW --out my-works/bowling_pin_sw_ready.usda
```

终端打印换算后的尺寸、质量、质心（COM）与转动惯量。先核对尺寸：保龄球瓶高 $0.381\ \mathrm{m}$，单位换算正确：

```text
已生成 my-works/bowling_pin_sw_ready.usda [物理就绪版（刚体 + guide 凸分解碰撞）]
  网格：338 顶点 / 672 三角面 | 尺寸 (x,y,z) = (0.120, 0.120, 0.381) m
  物理：mass = 0.100 kg (封闭体积 2218.9 cm³) | COM = (0.000, -0.000, 0.161) m
  惯量：diagonalInertia = (0.000920, 0.000920, 0.000118) kg·m²
```

质心 $z = 0.161\ \mathrm{m}$ 是按均匀密度算出的；仓库里做好的双红纹球瓶 `bowling_pin_ready.usda` 把质心设在 $z = 0.145\ \mathrm{m}$，相当于底座加重，落地更稳。

转换自己的零件时，换掉命令里的输入文件、名称和输出文件，再按导出时的设置填写两个参数：`--unit` 与导出单位一致；SolidWorks 默认坐标系通常是 Y 轴朝上，填 `--up-axis Y`，脚本会把模型旋正为 ORCA Lab 使用的 Z 轴朝上：

```bash
uv run python level-01/scripts/mesh_to_usda.py my-works/my_part.stl --unit mm --up-axis Y --mass 0.10 --name MyPart --out my-works/my_part_ready.usda
```

命令末尾加上 `--raw`，会输出没有刚体和碰撞体的版本，适合做对照。

:::{admonition} 没有 SolidWorks 模型，或需要导入多关节机器人整机？
:class: tip

- **没有自建模型时**：直接使用仓库里的 `bowling_pin_sw_mm.stl` 完成转换；也可以在松应资产库（[simassets.orca3d.cn](https://simassets.orca3d.cn/)）用文生 3D / 图生 3D 生成单件道具，下载得到的 `.usdz` 不经过转换脚本，按第 3.3 节导入后同样要做第 3.4–3.6 节的三项检验。
- **带多个关节的机器人整机**：在 SolidWorks 中使用 `SW2URDF` 插件导出 URDF，再通过松应资产库网页端「工具中心」转换为机器人仿真资产。
:::

### 3.3 在 ORCA Lab 中导入本地 USD 资产

`level-01/assets/` 里有同一只双红纹保龄球瓶的两个版本，用来对比校准前后的差别：

- [`bowling_pin_raw.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_raw.usda)：未经校准的外部导出（厘米尺寸 $H = 38.1$，无刚体、无碰撞体）。
- [`bowling_pin_ready.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_ready.usda)：米制标定（$H = 0.381\ \mathrm{m}$）、配置刚体与质量惯量，并拆分出 `guide` 专用凸分解碰撞网格。

点击 **资产 → 导入本地资产…**，先导入 `bowling_pin_ready.usda`。导入窗口里的 **命名空间** 是资产在本机的名字，默认取文件名；它和勾选的 **过滤 Guide 网格** 都保持不变。点击导入，弹出「导入完成」后点确定：

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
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
        <div class="orca-step-head"><span class="orca-step-num">1</span><span class="orca-step-title">点顶部菜单「资产 → 导入本地资产」</span></div>
        <img src="../_static/media/steps/l3-import-1.jpg" alt="点击顶部菜单资产选择导入本地资产" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">2</span><span class="orca-step-title">选中 <code>bowling_pin_ready.usda</code> 打开</span></div>
        <img src="../_static/media/steps/l3-import-2.jpg" alt="在文件选择窗口选中 bowling_pin_ready.usda 并打开" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">3</span><span class="orca-step-title">核对「过滤 Guide 网格」并点导入</span></div>
        <img src="../_static/media/steps/l3-import-3.jpg" alt="确认场景大纲、命名空间与过滤 Guide 网格勾选后点击导入" loading="lazy">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head"><span class="orca-step-num">4</span><span class="orca-step-title">在底部「本地导入」栏查看球瓶资产</span></div>
        <img src="../_static/media/steps/l3-import-4.jpg" alt="在底部资产栏本地导入分类下找到 bowling_pin_ready 资产" loading="lazy">
      </div>
    </div>
  </div>
</div>

按同样的步骤，再导入 `level-01/assets/bowling_pin_raw.usda` 和自己转换的 `my-works/bowling_pin_sw_ready.usda`。「本地导入」分类下出现 `bowling_pin_ready`、`bowling_pin_raw`、`bowling_pin_sw_ready` 三个资产后，开始下面三项检验。

### 3.4 检验一：单位缩放

打开 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)，按下面三步检验 `bowling_pin_raw` 的尺寸：

1. 把「本地导入」里的 `bowling_pin_raw` 拖入视口，`Translate` 填 `(3.06, 0, 0.002)`，它就站在最后一块骨牌后面 0.2 m 处。
2. 这个文件按厘米导出，高度数值是 `38.1`，在默认的 `uniformScale = 1.0` 下成了 38.1 m 高的巨物，镜头和整条赛道都被罩在瓶身里，四周只看得到白色的内壁。
3. 在大纲中选中它，把 `uniformScale` 改为 `0.01`，球瓶恢复为 0.381 m，与 0.36 m 高的骨牌相匹配。

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head"><code>uniformScale = 1.0</code>｜赛道被罩在瓶身里</div>
    <img src="../_static/media/l3-scale-raw.jpg" alt="球瓶放大 100 倍，镜头与骨牌赛道都被罩在白色瓶身内">
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head"><code>uniformScale = 0.01</code>｜球瓶与骨牌等高</div>
    <img src="../_static/media/l3-scale-fixed.jpg" alt="缩放改为 0.01 后，球瓶站在最后一块骨牌后面，与骨牌等高">
  </div>
</div>

:::{admonition} 建议在转换阶段统一为米制与 Z 轴朝上
:class: note

在属性栏改 `uniformScale = 0.01` 只对当前场景生效。更稳妥的做法是在第 3.2 节的转换阶段直接统一为**米制（$1\ \mathrm{unit} = 1\ \mathrm{m}$）且 $Z$ 轴朝上**，保证每次导入直接按 1:1 使用。
:::

### 3.5 检验二：刚体与跌落稳定性

新导入的物理资产放进任务之前，先做一次**跌落稳定性检验**：受重力正常下落、触地不穿过地面、落地后稳定站立，三条都满足才能继续使用。

1. 点击 **文件 → 新建布局…**，把文件命名为 `my-works/drop-test.json`，得到一个只有地面的空场景。
2. 把 `bowling_pin_raw`、`bowling_pin_ready` 和 `bowling_pin_sw_ready` 各拖入一只，左右间隔约 0.5 m，`Translate z` 都填 `0.25`；`bowling_pin_raw` 的 `uniformScale` 还要改为 `0.01`。
3. 以 **`Empty Loop Simulation`** 运行。带刚体的两只落到地面后稳定站立，没有刚体的 `bowling_pin_raw` 停在半空不动。

下面的演示在球瓶旁边放了一颗小球，作为下落的参照：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head"><code>bowling_pin_raw</code>｜小球落地，球瓶悬空</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-drop-broken-poster.jpg">
      <source src="../_static/media/l3-drop-broken.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head"><code>bowling_pin_ready</code>｜落地后稳定站立</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-drop-stable-poster.jpg">
      <source src="../_static/media/l3-drop-stable.mp4" type="video/mp4">
    </video>
  </div>
</div>

### 3.6 检验三：碰撞体与撞击

回到 `domino-scene.json`，在骨牌终点先后放两种球瓶，各用 `Empty Loop Simulation` 运行一次：

1. **第一轮放未校准球瓶**：`bowling_pin_raw` 放在 `(3.06, 0, 0.002)`，`uniformScale` 改为 `0.01`。最后一块骨牌直接穿过瓶身。
2. **第二轮换成标定球瓶**：停止仿真，选中上一只按 `Delete` 删除，再拖入 3 只 `bowling_pin_ready`，`Translate` 分别填 `(3.06, 0, 0.002)`、`(3.22, 0.068, 0.002)`、`(3.22, -0.068, 0.002)`，摆成三角形。最后一块骨牌撞倒首瓶，首瓶再带倒后面两只。

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head"><code>bowling_pin_raw</code>｜末块骨牌穿过瓶身</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-strike-ghost-poster.jpg">
      <source src="../_static/media/l3-strike-ghost.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head"><code>bowling_pin_ready</code>｜连锁撞倒 3 只球瓶</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-strike-real-poster.jpg">
      <source src="../_static/media/l3-strike-real.mp4" type="video/mp4">
    </video>
  </div>
</div>

(capstone-repro)=
### 3.7 组合成完整闯关赛道

把入门 01 的骨牌赛道、入门 02 的键盘控球脚本与本课的保龄球瓶放进同一个场景，就能复现本页开头的完整演示：

1. 确认第 3.3 节已按默认命名空间 **`bowling_pin_ready`** 导入 `level-01/assets/bowling_pin_ready.usda`（本地导入栏中已有时无需重复导入）。
2. 打开 [`level-01/layouts/domino-capstone-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-capstone-scene.json)，以 **`无仿真程序（手动启动）`** 启动仿真。
3. 另开一个终端，在课程仓库根目录运行控球脚本：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

4. 单击视口后，按方向键 `↑ / ↓ / ← / →` 绕过红色障碍块，推倒 12 块骨牌与终点的 3 只保龄球瓶；按 `R` 键，云端资产与本地导入的球瓶一起回到初始位置。

## 4. 实践挑战

第一档用来自查，逐项做到即可，不用交文件；第二档是本课作品，完成后按 {ref}`第 4.2 节的提交清单 <submit-l1-03>` 打包提交。

### 4.1 两档任务

<div class="orca-challenge-grid">
  <div class="orca-tier orca-tier-basic">
    <span class="orca-kicker">第一档 · 基础复现<span class="orca-status-tag">自查，不用提交</span></span>
    <h3>完成球瓶转换、导入与三项检验</h3>
    <ul class="orca-checklist">
      <li>用 <code>mesh_to_usda.py</code> 转换示例 <code>bowling_pin_sw_mm.stl</code>，终端打印的高度为 \(0.381\ \mathrm{m}\)（3.2）</li>
      <li>导入三个 <code>.usda</code> 文件，「本地导入」分类下能看到三个资产（3.3）</li>
      <li>把 <code>bowling_pin_raw</code> 的 <code>uniformScale</code> 改为 <code>0.01</code>，恢复正常大小（3.4）</li>
      <li>三只球瓶从 \(z = 0.25\ \mathrm{m}\) 释放，带刚体的两只落地后稳定站立（3.5）</li>
      <li>未校准球瓶被骨牌穿过，标定球瓶被骨牌撞倒（3.6）</li>
      <li>打开 <code>domino-capstone-scene.json</code>，键盘控球撞倒 3 只球瓶并按 <code>R</code> 复位（3.7）</li>
    </ul>
  </div>
  <div class="orca-tier orca-tier-adv">
    <span class="orca-kicker">第二档 · 独立实践<span class="orca-status-tag orca-status-tag-submit">本课作品，需要提交</span></span>
    <h3>把自己的模型放进闯关赛道</h3>
    <p>自己设计一件简单的道具，例如奖杯、球瓶或积木靶标，把它变成能参与碰撞的仿真资产，放到赛道终点，再用键盘控球把它撞倒。</p>
    <ol>
      <li><strong>建文件夹</strong>：在 <code>my-works/</code> 下新建 <code>L1-03-prop-track-昵称</code>，里面建 <code>assets</code>、<code>layouts</code> 和 <code>scripts</code> 三个文件夹。</li>
      <li><strong>做模型</strong>：用 SolidWorks、FreeCAD、Tinkercad 等任意能导出 <code>.stl</code> 的软件，做一件底面平整、宽约 \(0.1\ \mathrm{m}\)、高 \(0.2\)–\(0.4\ \mathrm{m}\) 的道具，导出为 <code>assets/my_prop.stl</code>。</li>
      <li><strong>转换</strong>：用下面的转换命令生成 <code>assets/my_prop_ready.usda</code>，核对终端打印的尺寸与设计一致。</li>
      <li><strong>导入与检验</strong>：导入 ORCA Lab，命名空间保持默认的 <code>my_prop_ready</code>；按第 3.5 节从 \(z = 0.25\ \mathrm{m}\) 释放，落地后稳定站立。</li>
      <li><strong>放进赛道</strong>：打开入门 02 完成的 <code>obstacle-turn-track.json</code>，另存为作品文件夹里的 <code>layouts/final-track.json</code>；拖入道具，<code>Translate</code> 填 <code>(2.23, 2.03, 0.002)</code>，按 <code>Ctrl+S</code> 保存。改用课程自带的直排赛道 <code>domino-obstacle-scene.json</code> 时，道具填 <code>(3.06, 0, 0.002)</code>。</li>
      <li><strong>跑完全程</strong>：把入门 02 写的 <code>keyboard_brake.py</code> 复制到 <code>scripts</code> 文件夹，以手动模式启动后运行下面的控球命令，绕过障碍、推倒骨牌链、撞倒道具，最后按 <code>R</code> 复位。</li>
    </ol>
  </div>
</div>

第二档的完成效果，终点的奖杯是自制道具：

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-challenge.jpg">
    <source src="../_static/media/l3-challenge.mp4" type="video/mp4">
  </video>
</div>

转换命令如下，把 `alex` 换成自己的昵称。`--unit` 和 `--up-axis` 按自己的建模软件填写：SolidWorks 默认 Y 轴朝上，FreeCAD 与 Tinkercad 默认 Z 轴朝上；道具导入后躺倒在地，说明朝上的轴填反了，换成另一个轴重新转换。

```bash
uv run python level-01/scripts/mesh_to_usda.py my-works/L1-03-prop-track-alex/assets/my_prop.stl --unit mm --up-axis Y --mass 0.10 --name MyProp --out my-works/L1-03-prop-track-alex/assets/my_prop_ready.usda
```

控球命令如下，运行前先以手动模式启动 `final-track.json`：

```bash
uv run python my-works/L1-03-prop-track-alex/scripts/keyboard_brake.py --force 6.0
```

(submit-l1-03)=
### 4.2 提交清单

作品文件夹里放齐下面 6 个文件，再把整个文件夹压缩成同名的 `.zip`。例如昵称是 `alex`，交的就是 `L1-03-prop-track-alex.zip`：

<div class="orca-submit">

| 文件 | 放什么 | 合格标准 |
| --- | --- | --- |
| `assets/my_prop.stl` | 建模软件导出的原始网格 | 自己设计的单件道具，用 `README.md` 里的转换命令能重新生成 `.usda` |
| `assets/my_prop_ready.usda` | 转换得到的仿真资产 | 高 0.2–0.4 m，从 0.25 m 高处释放，落地后稳定站立 |
| `layouts/final-track.json` | 终点放着道具的障碍骨牌赛道 | 导入道具后打开，障碍、骨牌与道具齐全，最后一块骨牌能撞倒道具 |
| `scripts/keyboard_brake.py` | 录屏时使用的控球脚本；没有写刹车时，把 `02_keyboard_ball.py` 复制过来并改成这个名字 | 用 `README.md` 里的运行命令可以直接控球 |
| `demo.mp4` 或 `demo.webm` | 一段连续录屏 | 依次看到方向键绕过障碍、骨牌全部倒下、道具被撞倒、按 `R` 全部复位，标题栏能看到场景文件名 |
| `README.md` | 按 {ref}`README 模板 <readme-template>` 填写 | 写明电脑配置、转换命令、命名空间 `my_prop_ready`、运行命令、第一档自查结果和一条复盘 |

</div>

提交入口开课后在社区页开放。录屏与打包的具体操作见 {ref}`作品提交与评审 <submit>`。

## 5. 总结与拓展

### 5.1 本课回顾

- **学会的技术**：把 CAD 零件转换为带单位、刚体、质量惯量和碰撞网格的 `.usda` 资产，并用缩放、跌落和撞击三项检验确认它能正常参与仿真。
- **ORCA Lab 解决的问题**：外部软件制作的模型通过 OpenUSD 格式直接导入，和云端资产放在同一个场景中运行，不需要在仿真平台里重新建模。
- **可迁移的场景**：科研中导入自制夹具与实验对象，竞赛中按赛题图纸制作道具与场地，工程中在加工之前检查零件的接触与稳定性。

### 5.2 可复用工程文件

- [`level-01/scripts/mesh_to_usda.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/mesh_to_usda.py)：STL / OBJ 网格转物理就绪 `.usda` 的脚本
- [`level-01/assets/bowling_pin_sw_mm.stl`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_sw_mm.stl)：毫米单位的转换示例
- [`level-01/assets/bowling_pin_raw.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_raw.usda) 与 [`level-01/assets/bowling_pin_ready.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_ready.usda)：校准前后的对照资产
- [`level-01/layouts/domino-capstone-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-capstone-scene.json)：入门级综合闯关赛道
- 你的作品文件夹 `my-works/L1-03-prop-track-昵称/`：自制道具、最终赛道与录屏

### 5.3 下一阶段

入门级三课到此完成：你已经能够搭建场景、用脚本控制物体，并导入自己的三维模型。下一阶段从中级 01 开始，在 14 自由度双足机器人 MicroDuck 上学习 PD 关节控制，再逐步接入多种传感器与强化学习训练，详见 [中级：机器人控制与学习](../routes/level-2.md)。

## 6. 学习支持

:::{dropdown} SolidWorks 导出的模型转完后太大（大 1000 倍）或躺倒在地上
:icon: question
- **原因**：SolidWorks 默认按毫米导出，或建模时将 Y 轴设为竖直方向；若未勾选「不将 STL 输出数据转换到正坐标空间」，原点也会偏移。
- **处理**：导出 STL 时勾选该项，运行 `mesh_to_usda.py` 时对应指定 `--unit mm`（毫米）或 `--up-axis Y`（自动旋正到 Z 轴朝上），并核对终端打印的米制尺寸后再导入。
:::

:::{dropdown} 导入窗口提示「默认命名空间已被占用，已自动改为…」
:icon: question
- **原因**：同名文件已经导入过一次，软件自动换了一个名字，课程赛道按原名查找球瓶，就会找不到。
- **处理**：「本地导入」分类里已有这个资产时直接使用，不用再次导入。要换成新版本时，在该分类中右键旧的命名空间，选择 **删除该命名空间下的全部资产（重启后生效）**，重启 ORCA Lab 后重新导入。
:::

:::{dropdown} 导入后视口出现双层重叠网格与表面闪烁
:icon: question
- **原因**：导入时取消了「过滤 Guide 网格」，使 `CollisionMesh` 与视觉网格同时渲染。
- **处理**：保持勾选 **`过滤 Guide 网格`**，并在 USD 中为纯碰撞网格设置 `uniform token purpose = "guide"`。
:::

:::{dropdown} 自己导入的物体启动仿真即弹飞或抖动
:icon: question
- **原因**：初始位置嵌进地面（底面 $z < 0$），或非凸模型未启用凸分解、底面不平整。
- **处理**：转换时不要加 `--keep-origin`（默认自动底面贴齐 $z=0$），摆放时将初始高度抬高至 $z \ge 0.002\ \mathrm{m}$ 做跌落检验。
:::

:::{dropdown} 打开赛道时提示「跳过 /pin_01，资产…不存在」
:icon: question
- **原因**：场景文件只记录资产的名字，本地导入的资产保存在导入它的那台电脑上，这台电脑还没有导入过。
- **处理**：先按第 3.3 节导入 `level-01/assets/bowling_pin_ready.usda`，命名空间必须正好是 `bowling_pin_ready`，再重新打开赛道。自己的 `final-track.json` 换电脑打开时，同样要先导入 `my_prop_ready.usda`。
:::

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>按提交清单整理好作品包，开课后在社区页统一提交：</p>
  <ul>
    <li>提交内容：<code>L1-03-prop-track-昵称.zip</code>，包含道具的 <code>.stl</code> 与 <code>.usda</code>、1 份场景配置文件、1 个控球脚本、1 段录屏和 1 份 <code>README.md</code>；</li>
    <li>在交流群与课程仓库 Issues 中交流仿真与排障问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">作品提交与评审</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看项目作品库</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">答疑与交流方式</a>
  </div>
</div>
