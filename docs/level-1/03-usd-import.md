# 入门 03：外部三维资产导入

本课把自己在 **SolidWorks** 中设计的零件导出，转换成带物理属性的 OpenUSD 文件（`.usda`）并导入 **ORCA Lab**，预计学时约 75 分钟。随后用一只双红纹保龄球瓶逐项验证单位缩放、刚体与碰撞体，最后把它放到骨牌赛道终点，用入门 02 的脚本控球完成撞击。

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
      <li>将 SolidWorks 自建零件导出并转为 <code>.usda</code> 的完整流程与工具</li>
      <li>未校准与物理标定两版 3D 保龄球瓶道具文件及通关赛道配置</li>
      <li>独立校准外部 3D 模型的单位、刚体惯量与碰撞体，并完成跌落检验</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-physics-basics.html">入门 01</a> 与 <a href="02-script-control.html">入门 02</a>，具备基础 Python 语法</li>
      <li>仓库 <code>level-01/assets/</code> 已包含 STL 与对照 <code>.usda</code> 示例，无 SolidWorks 也能完成</li>
      <li><code>uv sync</code> 环境与 <code>02_keyboard_ball.py</code> 可正常运行</li>
    </ul>
  </div>
</div>

机器人任务里的零件、工装和道具，往往先在机械设计软件中完成建模。这类文件只描述外形，直接放进仿真会出现尺寸错误、悬空不落或互相穿过。本课用到 ORCA Lab 的 **本地 USD 资产导入**、**属性栏缩放** 和 **仿真运行检验**，把一个外形模型变成可以参与物理计算的资产：

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>CAD 导出转 USD</strong>SolidWorks <code>.stl</code> → 物理就绪 <code>.usda</code></div>
  <div class="orca-spec-item"><strong>米制物理标定</strong>高 \(H = 0.381\ \mathrm{m}\) · 质量 \(m = 0.10\ \mathrm{kg}\) · 质心 \(z = 0.145\ \mathrm{m}\)</div>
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
    <span class="orca-guide-hint">视频版与图文版二选一，点击截图可放大</span>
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
| **输出坐标** | 勾选 `Do not translate STL output data to positive space`（不将 STL 输出数据转换到正坐标空间） | 保留模型原始原点，防止导出时自动平移 |

### 3.2 用一行命令转换为 `.usda`

仓库提供了转换脚本 [`level-01/scripts/mesh_to_usda.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/scripts/mesh_to_usda.py)（无需安装额外插件），以及毫米单位的示例文件 [`level-01/assets/bowling_pin_sw_mm.stl`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_sw_mm.stl)。SolidWorks 默认坐标系通常为 **Y 轴朝上**，转换自己导出的零件时加上 **`--up-axis Y`**，脚本会自动旋正为 ORCA Lab 使用的 Z 轴朝上；仓库示例已经是 Z 轴朝上（以下为单行命令，Ubuntu 与 Windows PowerShell 均可直接复制执行）：

```bash
# 转换自己从 SolidWorks 默认坐标系（mm、Y 轴朝上）导出的零件：
uv run python level-01/scripts/mesh_to_usda.py my_part.stl --unit mm --up-axis Y --mass 0.10 --name MyPart --out level-01/assets/my_part_ready.usda

# 或直接试跑仓库自带的 Z 轴朝上毫米示例：
uv run python level-01/scripts/mesh_to_usda.py level-01/assets/bowling_pin_sw_mm.stl --unit mm --up-axis Z --mass 0.10 --name BowlingPinSW --out level-01/assets/bowling_pin_sw_ready.usda
```

运行示例后，终端会打印换算后的尺寸 `(0.120, 0.120, 0.381) m`、按均匀密度体积积分算出的质心 $z = 0.161\ \mathrm{m}$ 与主转动惯量（仓库内置的双红纹标定版 `bowling_pin_ready.usda` 进一步把质心微调到 $z = 0.145\ \mathrm{m}$ 以模拟加重底座，落地更稳）。需要「无刚体、无碰撞体」的对照文件时，在命令末尾追加 `--raw`。

:::{admonition} 没有 SolidWorks 模型，或需要导入多关节机器人整机？
:class: tip

- **没有自建模型时**：可以直接使用仓库里的 `bowling_pin_sw_mm.stl` 完成转换，也可以在松应资产库（[simassets.orca3d.cn](https://simassets.orca3d.cn/)）用文生 3D / 图生 3D 生成单件道具，导出后再处理。
- **带多个关节的机器人整机**：在 SolidWorks 中使用 `SW2URDF` 插件导出 URDF，再通过松应资产库网页端「工具中心」转换为机器人仿真资产。
:::

### 3.3 在 ORCA Lab 中导入本地 USD 资产

仓库 `level-01/assets/` 准备了同一只双红纹保龄球瓶的两个版本，用来对比校准前后的差别：

- [`bowling_pin_raw.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_raw.usda)：未经校准的外部导出（厘米尺寸 $H = 38.1$，无刚体、无碰撞体）。
- [`bowling_pin_ready.usda`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/assets/bowling_pin_ready.usda)：米制标定（$H = 0.381\ \mathrm{m}$）、配置刚体与质量惯量，并拆分出 `guide` 专用凸分解碰撞网格。

通过菜单 **`资产 → 导入本地资产…`** 导入 `.usda` 文件，保持默认勾选的 **`过滤 Guide 网格`**：

<div class="orca-step-player" data-mode="video">
  <div class="orca-guide-bar">
    <span class="orca-guide-hint">视频版与图文版二选一，点击截图可放大</span>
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

按相同步骤导入对照用的 `bowling_pin_raw.usda`，以及你在第 3.2 节自己转换的 `.usda`。接下来在 `domino-scene.json` 中依次检验单位缩放、刚体与碰撞体。

### 3.4 检验一：单位缩放

打开 [`level-01/layouts/domino-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-scene.json)，把未校准的 `bowling_pin_raw.usda` 拖到骨牌终点 `(3.06, 0, 0.002)`。原文件按厘米导出，高度数值为 `38.1`，在默认的 `uniformScale = 1.0` 下会显示为 $38.1\ \mathrm{m}$ 高的柱体。把属性栏的 `uniformScale` 改为 `0.01`，球瓶恢复为 $0.381\ \mathrm{m}$，与 $0.36\ \mathrm{m}$ 高的骨牌相匹配：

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

:::{admonition} 建议在转换阶段统一为米制与 Z 轴朝上
:class: note

在属性栏改 `uniformScale = 0.01` 只对当前场景生效。更稳妥的做法是在第 3.2 节的转换阶段直接统一为**米制（$1\ \mathrm{unit} = 1\ \mathrm{m}$）且 $Z$ 轴朝上**，保证每次导入直接按 1:1 使用。
:::

### 3.5 检验二：刚体与跌落稳定性

新导入的物理资产放进任务之前，先做一次**跌落稳定性检验**：在空地或 `domino-scene.json` 旁把物体抬高到 $z = 0.25\ \mathrm{m}$ 后运行 **`Empty Loop Simulation`**，确认它受重力正常下落、触地不穿过地面，落地后稳定站立不抖动。下面将两版球瓶与参考小球同时从 $z = 0.25\ \mathrm{m}$ 释放：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">无刚体（<code>bowling_pin_raw</code>）｜小球落地、球瓶悬空</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-drop-broken-poster.jpg">
      <source src="../_static/media/l3-drop-broken.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">刚体 + 凸分解（<code>bowling_pin_ready</code>）｜稳稳落地站立</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-drop-stable-poster.jpg">
      <source src="../_static/media/l3-drop-stable.mp4" type="video/mp4">
    </video>
  </div>
</div>

### 3.6 检验三：碰撞体与撞击

在 `domino-scene.json` 的 12 块骨牌终点摆放球瓶并运行斜坡骨牌赛道：左图在 `(3.06, 0, 0.002)` 放置缩放后的未校准球瓶，末块骨牌直接穿过瓶身；右图在 `(3.06, 0, 0.002)` 与 `(3.22, ±0.068, 0.002)` 呈三角形摆放 3 只标定球瓶，末块骨牌撞倒首瓶并带动后两只依次倒下：

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">无碰撞体（<code>bowling_pin_raw</code>）｜末块骨牌直接穿模</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-strike-ghost-poster.jpg">
      <source src="../_static/media/l3-strike-ghost.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">凸分解碰撞体（<code>bowling_pin_ready</code>）｜连锁撞倒 3 只球瓶</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/l3-strike-real-poster.jpg">
      <source src="../_static/media/l3-strike-real.mp4" type="video/mp4">
    </video>
  </div>
</div>

(capstone-repro)=
### 3.7 组合成完整闯关赛道

把入门 01 的骨牌赛道、入门 02 的键盘控球脚本与本课的保龄球瓶放进同一个场景，就能复现本页开头的完整演示：

1. 确认第 3.3 节已按默认命名空间 **`bowling_pin_ready`** 导入 `level-01/assets/bowling_pin_ready.usda`（本地导入栏中已有时无需重复导入）。
2. 通过 **文件 → 打开布局** 载入 [`level-01/layouts/domino-capstone-scene.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-01/layouts/domino-capstone-scene.json)，以 **`无仿真程序（手动启动）`** 启动仿真。
3. 在仓库根目录运行控球脚本：

```bash
uv run python level-01/scripts/02_keyboard_ball.py --force 6.0
```

4. 单击视口后，按方向键 `↑ / ↓ / ← / →` 绕过红色障碍块，推倒 12 块骨牌与终点的 3 只保龄球瓶；按 `R` 键，云端资产与本地导入的球瓶一起回到初始位置。

## 4. 实践挑战

<div class="orca-challenge-grid">
  <div class="orca-tier orca-tier-basic">
    <span class="orca-kicker">第一档 · 基础复现</span>
    <h3>完成球瓶转换、导入与三项检验</h3>
    <ul>
      <li>用 <code>mesh_to_usda.py</code> 转换示例 <code>bowling_pin_sw_mm.stl</code>，生成 <code>.usda</code> 文件</li>
      <li>核对终端打印的球瓶高度约为 \(0.381\ \mathrm{m}\)</li>
      <li>导入 <code>bowling_pin_raw.usda</code> 与 <code>bowling_pin_ready.usda</code>，本地导入栏能看到两个资产</li>
      <li>把未校准球瓶的 <code>uniformScale</code> 改为 <code>0.01</code>，恢复正常大小</li>
      <li>两版球瓶从 \(z = 0.25\ \mathrm{m}\) 释放，标定版落地后稳定站立</li>
      <li>两版球瓶放到骨牌终点，标定版被末块骨牌撞倒</li>
      <li>载入 <code>domino-capstone-scene.json</code>，键盘控球撞倒 3 只球瓶并按 <code>R</code> 复位</li>
    </ul>
  </div>
  <div class="orca-tier orca-tier-adv">
    <span class="orca-kicker">第二档 · 独立实践</span>
    <h3>把自己的模型放进闯关赛道</h3>
    <p>自选一件简单的刚体道具（如自己绘制的保龄球瓶、奖杯或积木靶标），导出 <code>.stl</code> 并转换为 <code>.usda</code>，修正单位缩放与碰撞体，再放到个人骨牌障碍赛道的终点。</p>
    <p><strong>完成作品包含</strong></p>
    <ul>
      <li>原始 <code>.stl</code> 与转换后的 <code>.usda</code> 文件，道具通过 \(z = 0.25\ \mathrm{m}\) 跌落稳定性检验</li>
      <li>最终赛道的场景配置文件与所用控制脚本</li>
      <li>一段短录屏：方向键绕障 → 撞倒骨牌链 → 撞倒自制道具 → 按 <code>R</code> 一键复位</li>
    </ul>
  </div>
</div>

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

### 5.3 下一阶段

入门级三课到此完成：你已经能够搭建场景、用脚本控制物体，并导入自己的三维模型。下一阶段从中级 01 开始，在 14 自由度双足机器人 MicroDuck 上学习 PD 关节控制，再逐步接入多种传感器与强化学习训练，详见 [中级：机器人控制与学习](../routes/level-2.md)。

## 6. 学习支持

:::{dropdown} SolidWorks 导出的模型转完后太大（大 1000 倍）或躺倒在地上
:icon: question
- **原因**：SolidWorks 默认按毫米导出，或建模时将 Y 轴设为竖直方向；若未勾选「不将 STL 输出数据转换到正坐标空间」，原点也会偏移。
- **处理**：导出 STL 时勾选该项，运行 `mesh_to_usda.py` 时对应指定 `--unit mm`（毫米）或 `--up-axis Y`（自动旋正到 Z 轴朝上），并核对终端打印的米制尺寸后再导入。
:::

:::{dropdown} 导入对话框提示「命名空间已被占用」
:icon: question
- **原因**：同名资产已导入过，本地缓存目录 `assets/_runtime/<命名空间>` 仍存在。
- **处理**：在导入对话框中更换新的命名空间（如 `bowling_pin_v2`），或在资产栏右键删除旧的本地资产并重启 ORCA Lab 后重新导入。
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

:::{dropdown} 打开 domino-capstone-scene.json 提示找不到 bowling_pin_ready
:icon: question
- **原因**：本地导入资产保存在当前机器的运行时缓存中，尚未执行导入。
- **处理**：先按第 3.3 节导入 `level-01/assets/bowling_pin_ready.usda` 并保持命名空间为 `bowling_pin_ready`，再重新打开布局。
:::

<div class="orca-community-cta">
  <span class="orca-kicker">ORCA Lab 开发者社区</span>
  <h3>完成挑战，加入 ORCA Lab 开发者社区</h3>
  <p>完成本节实践后，可按社区规范整理作品，开课后统一提交并参与交流共创：</p>
  <ul>
    <li>整理仿真场景配置文件、脚本代码、自制模型与演示录屏；</li>
    <li>在交流群与课程仓库 Issues 中交流仿真与排障问题；</li>
    <li>浏览更多官方示例与优秀开发者作品；</li>
    <li>参与后续技术挑战、高校仿真赛事与开源共创。</li>
  </ul>
  <div class="orca-actions">
    <a class="orca-btn orca-btn-primary" href="../community.html#submit">查看提交规范（开课开放）</a>
    <a class="orca-btn orca-btn-secondary" href="../projects.html">查看项目作品库</a>
    <a class="orca-btn orca-btn-secondary" href="../community.html#group">答疑与交流方式</a>
  </div>
</div>
