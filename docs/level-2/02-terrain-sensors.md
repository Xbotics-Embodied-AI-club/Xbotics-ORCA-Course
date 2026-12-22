# 中级 02：感知世界——组合地形搭建与多传感器接入

机器人能按脚本站稳和深蹲后，下一步是走出纯平地板、真正「看见」并「感知」脚下的地形变化。这一课按 MicroDuck 的真实体尺程序化搭建**起终点门架 + 6° 琥珀缓坡桥 + 15 块陶土砂岩凸丘 + 冰川蓝低摩擦冰区**组合越野赛道（全程无台阶），同时接通 ORCA Lab 里的**第一视角头载相机、IMU 姿态与左右足底接触力**三路传感器，并定量对照正常地面与冰面打滑的物理波形。

<div class="orca-video">
  <video controls muted loop playsinline preload="metadata" poster="../_static/media/m2-hero.jpg">
    <source src="../_static/media/m2-hero.mp4" type="video/mp4">
  </video>
</div>

<div class="orca-goal-strip">
  <div class="orca-spec-item">
    <strong>学习成果</strong>
    <ul>
      <li>逐块严格凸体化的斜坡桥、15 块粗糙凸丘、蓝冰区与带起终点门架组合赛道资产</li>
      <li>一键切地形并同步采集头载相机、IMU 与双足反力的 Python 多传感脚本</li>
      <li>正常地面与低摩擦冰面四通道传感器实测对比图与同屏录屏</li>
    </ul>
  </div>
  <div class="orca-spec-item">
    <strong>先决条件（Ubuntu / Windows 通用）</strong>
    <ul>
      <li>完成 <a href="01-joint-pd-control.html">中级 01</a>，已同步 <code>robot_allcollisions_colour</code> 资产包</li>
      <li>了解 <a href="../level-1/03-usd-import.html">入门 03</a> 的本地 <code>.usda</code> 资产导入步骤</li>
      <li>仓库已内置预训标准行走策略，可直接检验地形起伏与传感波形</li>
    </ul>
  </div>
</div>

<div class="orca-spec-strip">
  <div class="orca-spec-item"><strong>组合赛道尺度</strong>橙蓝起点门架 → 6° 缓坡 → 15 块 6–7.5 mm 凸丘 → 4 mm 蓝冰区 → 绿终点门架（3.3 m，无台阶）</div>
  <div class="orca-spec-item"><strong>三路同步传感</strong>头载相机 640×480 RGB · 机身 IMU（角速度 / 投影重力）· 双足垂直反力 \(F_z\)</div>
  <div class="orca-spec-item"><strong>配套网页工具</strong>可打开 <a href="https://xbotics-embodied-ai-club.github.io/Xbotics-MiniDuck-Course/_static/web-sim/index.html">MiniDuck 网页仿真台</a> 实时对照五通道示波器</div>
</div>

## 1. 按 MicroDuck 尺码程序化搭建三类地形（无台阶）

直接把资产库里给人形机器人做的几十米大斜坡或高台阶拖给身高仅 $25\ \mathrm{cm}$、单步抬脚约 $1.5\ \mathrm{cm}$ 的 MicroDuck，要么画面里像一片平地，要么一步卡死在台阶棱角上。延续入门 03 的 OpenUSD（`.usda`）规范，[`level-02/scripts/03_build_terrains.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/03_build_terrains.py) 按 MicroDuck 真实体尺一键生成四份静态碰撞地形资产：

| 生成资产（`level-02/assets/terrains/`） | 几何尺寸与视觉分区 | 对双足行走的考验 |
| --- | --- | --- |
| `slope_6deg.usda` | 长 $1.00\ \mathrm{m}$、宽 $0.85\ \mathrm{m}$，上坡 $6^\circ$ + 平顶 $0.28\ \mathrm{m}$ + 下坡 $6^\circ$（顶高 $3.8\ \mathrm{cm}$），琥珀木色坡面 | 检验上坡重心前移补偿与下坡俯仰防前扑 |
| `rough_ground.usda` | 深岩灰底座 + 15 块交错排列的陶土/砂岩八棱凸丘（高 $6.0$–$7.5\ \mathrm{mm}$） | 每块独立凸体碰撞，杜绝凸包桥接，真实制造左右足落点高差 |
| `ice_pad.usda` | 长 $1.20\ \mathrm{m}$、厚 $4\ \mathrm{mm}$ 的冰川蓝高光薄冰台（两端 $4\ \mathrm{cm}$ 缓坡过渡） | 独立碰撞体名称，可与双足底同步降摩擦至 $\mu = 0.12$–$0.24$ |
| `combo_track.usda` | 共 30 个严格凸网格：橙蓝起点门架 → 缓坡桥与深蓝路肩 → 15 块凸丘区 → 蓝冰区与雪白边栏 → 翡翠绿终点门架 | 20 秒一镜走完全程，直接作为中级 03 综合挑战考场 |

<div class="orca-note">
  <p><strong>为什么粗糙地面要拆成 15 块独立凸丘，而不是一整张波浪网格？</strong>MuJoCo 底层默认对单个三角网格取<strong>凸包（Convex Hull）</strong>：如果把多峰起伏画成一个整网格，凸包会自动把所有波峰连成一块平坦天花板，脚底根本踩不到波谷。拆成 15 个严格凸多面体后，每一处峰谷在碰撞计算中都与视觉画面逐点一致。</p>
</div>

在仓库根目录运行脚本生成（或按需调坡角与凸丘高度重新生成）地形文件：

```bash
# 按默认参数生成 4 份 .usda 地形资产（6° 斜坡、7.5 mm 凸丘、蓝冰区与带门架组合赛道）
uv run python level-02/scripts/03_build_terrains.py

# 进阶：自行调整坡度与凸丘高度
uv run python level-02/scripts/03_build_terrains.py --slope-deg 8.0 --rough-mm 8.5
```

### 1.1 导入 `combo_track.usda` 并载入组合赛道布局

按入门 03 相同的本地导入步骤，将 `level-02/assets/terrains/combo_track.usda` 导入 ORCA Lab（保留默认命名空间 `combo_track`），再载入配好广角视角的 [`level-02/layouts/microduck-terrain.json`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/layouts/microduck-terrain.json)：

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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/m2-op-import-terrain.jpg">
        <source src="../_static/media/m2-op-import-terrain.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>资产 → 导入本地资产</button>
      <button type="button" class="orca-step-btn" data-t="4.5"><span>2</span>选 combo_track.usda</button>
      <button type="button" class="orca-step-btn" data-t="9.0"><span>3</span>核对 30 网格点导入</button>
      <button type="button" class="orca-step-btn" data-t="13.8"><span>4</span>打开组合赛道布局</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜点击菜单「资产 → 导入本地资产」</div>
        <img src="../_static/media/steps/m2-terr-1.jpg" alt="点击顶部菜单资产选择导入本地资产">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜选中 <code>combo_track.usda</code> 打开</div>
        <img src="../_static/media/steps/m2-terr-2.jpg" alt="选中 level-02/assets/terrains/combo_track.usda">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜核对 30 个凸碰撞网格并点击「导入」</div>
        <img src="../_static/media/steps/m2-terr-3.jpg" alt="确认 ComboTrack 包含 30 个严格凸网格并点击导入">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜载入 <code>microduck-terrain.json</code></div>
        <img src="../_static/media/steps/m2-terr-4.jpg" alt="载入组合赛道布局并确认门架、斜坡、粗糙凸丘与蓝冰区完整显示">
      </div>
    </div>
  </div>
</div>

## 2. 接通三类核心传感器：视觉、惯性与足底接触力

闭环控制和强化学习策略不能靠「上帝视角」作弊——它们只依赖机器人自己随身携带的传感器。ORCA Lab 里的 MicroDuck 已经内置了三类真实对应的传感通道：

<div class="orca-fig">
  <svg viewBox="0 0 920 220" role="img" aria-label="MicroDuck 三类传感器数据流与 61 维观测汇总">
    <rect x="0" y="0" width="920" height="220" rx="12" fill="#ffffff"/>
    <rect x="20" y="20" width="236" height="52" rx="8" fill="#eff6ff" stroke="#204f85" stroke-width="1.6"/>
    <text x="138" y="42" text-anchor="middle" font-size="13.5" font-weight="700" fill="#204f85">① 头载相机 head_camera</text>
    <text x="138" y="61" text-anchor="middle" font-size="11.5" fill="#334155">640×480 RGB 流 · 顺时针旋正 90°</text>
    <rect x="20" y="84" width="236" height="52" rx="8" fill="#fff7ed" stroke="#ea580c" stroke-width="1.6"/>
    <text x="138" y="106" text-anchor="middle" font-size="13.5" font-weight="700" fill="#c2410c">② 机身 IMU 惯性单元</text>
    <text x="138" y="125" text-anchor="middle" font-size="11.5" fill="#334155">角速度 ω · 线加速度 a · 投影重力 g_b</text>
    <rect x="20" y="148" width="236" height="52" rx="8" fill="#f0fdf4" stroke="#15803d" stroke-width="1.6"/>
    <text x="138" y="170" text-anchor="middle" font-size="13.5" font-weight="700" fill="#15803d">③ 双足底垂直反力 Fz</text>
    <text x="138" y="189" text-anchor="middle" font-size="11.5" fill="#334155">cfrc_ext[ankle, 5] · 左右支撑相位</text>
    <line x1="256" y1="46" x2="344" y2="92" stroke="#204f85" stroke-width="1.8"/>
    <line x1="256" y1="110" x2="344" y2="110" stroke="#ea580c" stroke-width="1.8"/>
    <line x1="256" y1="174" x2="344" y2="128" stroke="#15803d" stroke-width="1.8"/>
    <polygon points="342,104 354,110 342,116" fill="#204f85"/>
    <rect x="354" y="42" width="256" height="136" rx="10" fill="#f6f8fc" stroke="#204f85" stroke-width="1.8"/>
    <text x="482" y="68" text-anchor="middle" font-size="14" font-weight="700" fill="#204f85">04_terrain_sensors.py</text>
    <text x="372" y="96" font-size="12" fill="#1e293b">· start_streaming("head_camera")</text>
    <text x="372" y="118" font-size="12" fill="#1e293b">· query_sensor_data(imu_ang_vel)</text>
    <text x="372" y="140" font-size="12" fill="#1e293b">· quat_rotate_inverse → g_b</text>
    <text x="372" y="162" font-size="12" fill="#1e293b">· get_cfrc_ext() → L/R 足底反力</text>
    <line x1="610" y1="110" x2="660" y2="110" stroke="#204f85" stroke-width="2"/>
    <polygon points="660,104 672,110 660,116" fill="#204f85"/>
    <rect x="672" y="32" width="228" height="156" rx="10" fill="#eff6ff" stroke="#204f85" stroke-width="1.6"/>
    <text x="786" y="60" text-anchor="middle" font-size="13.5" font-weight="700" fill="#204f85">同步观测与下游接入</text>
    <text x="688" y="88" font-size="12" fill="#1e293b">· 第一视角前方地形画面</text>
    <text x="688" y="112" font-size="12" fill="#1e293b">· 实时倾角、偏航与打滑诊断</text>
    <text x="688" y="136" font-size="12" fill="#1e293b">· 61 维策略观测直接喂给中级 03</text>
    <text x="688" y="160" font-size="12" fill="#204f85" font-weight="600">· 与网页仿真台 5 通道示波器对齐</text>
  </svg>
</div>

### 2.1 IMU 投影重力：为什么策略不用欧拉角而用 $\mathbf{g}_b$

把世界坐标系下的单位重力向量 $\mathbf{g}_w = (0,\ 0,\ -1)^T$ 用机身四元数 $\mathbf{q}$ 的逆旋入机身坐标系，就得到**投影重力向量 $\mathbf{g}_b$**。它既没有万向节死锁，又对机身绕竖直轴转向（偏航角）完全不变，是足式强化学习策略最核心的姿态观测：

$$
\begin{aligned}
\mathbf{g}_b &= \mathbf{q}^{-1} \odot \begin{bmatrix}0 \\ 0 \\ -1\end{bmatrix} \\
\text{上坡抬头 }\theta = -6^\circ\text{ 时：}\quad \mathbf{g}_b &= \begin{bmatrix}-\sin(-6^\circ) \\ 0 \\ -\cos(-6^\circ)\end{bmatrix} = \begin{bmatrix}+0.105 \\ 0.000 \\ -0.995\end{bmatrix}
\end{aligned}
$$

- **平地直立行走**：$g_{b,z} \approx -1.00$，水平分量 $g_{b,x} \approx 0$、$g_{b,y} \approx 0$。
- **爬坡或侧倾失衡**：$g_{b,x}$ 或 $g_{b,y}$ 立即偏离零，策略在 $20\ \mathrm{ms}$ 内即可据此补偿重心与落脚点。

### 2.2 第一视角相机与双足底反力的读取代码

在 [`level-02/scripts/04_terrain_sensors.py`](https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course/blob/main/level-02/scripts/04_terrain_sensors.py) 中，读取这三路传感只需不到二十行公开接口：

```python
# 1. 启动内置头载相机 RGB 流（MicroDuck 镜头竖装，顺时针旋 90° 恢复水平地平线）
env.start_streaming("head_camera", capture_rgb=True)
frame = env.get_recorder_manager().get_last_decoded_frame("head_camera")
upright_rgb = np.rot90(np.asarray(frame, dtype=np.uint8), -1)

# 2. 读取 IMU 角速度、四元数投影重力与左右足底垂直接触反力 Fz（单位：N）
gyro = env.query_sensor_data([duck.gyro_sensor])[duck.gyro_sensor]
proj_g = quat_rotate_inverse(env.data.body_xquat(duck.trunk_body), np.array([0.0, 0.0, -1.0]))
cfrc = env.get_cfrc_ext()  # 每行 [mx, my, mz, fx, fy, fz]
left_fz, right_fz = max(0.0, float(cfrc[duck.left_ankle_body_id, 5])), max(0.0, float(cfrc[duck.right_ankle_body_id, 5]))
```

## 3. 一键切地形与三路传感器实时观察

在 ORCA Lab 载入 `microduck-terrain.json` 并以「无仿真程序（手动启动）」启动仿真后，运行脚本即可用数字键一键把 MicroDuck 切到四块不同地形区，在终端实时看到姿态角、投影重力、双足底反力与相机流状态：

```bash
uv run python level-02/scripts/04_terrain_sensors.py
```

| 按键 | 切换区域 | 观察重点 |
| --- | --- | --- |
| `1` | 平地参考区（$x = -0.65\ \mathrm{m}$） | $g_{b,z} \approx -1.00$，左右足 $F_z$ 均匀交替，合力均值 $\approx 7.20\ \mathrm{N}$ |
| `2` | $6^\circ$ 琥珀缓坡区（$x = +0.20\ \mathrm{m}$） | 机身高度从 $12.0\ \mathrm{cm}$ 爬升至 $15.8\ \mathrm{cm}$，俯仰角呈现上坡负、下坡正 |
| `3` | 起伏粗糙区（$x = +1.26\ \mathrm{m}$） | 踩过 15 块陶土凸丘时横滚角在 $\pm 6^\circ$ 间波动，头载相机画面清晰拍到凸丘边界 |
| `4` | 冰川蓝低摩擦区（$x = +2.42\ \mathrm{m}$） | 踏入冰区自动把冰面与双足底摩擦同步降为 $\mu = 0.15$，观察足底打滑与偏航漂移 |
| `5` | 组合赛道全程（$x = 0.00\ \mathrm{m}$） | 连续穿过起点门架 → 缓坡 → 粗糙凸丘 → 蓝冰区，为中级 03 挑战热身 |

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
      <video controls muted loop playsinline preload="metadata" poster="../_static/media/m2-op-sensors.jpg">
        <source src="../_static/media/m2-op-sensors.mp4" type="video/mp4">
      </video>
    </div>
    <div class="orca-step-bar">
      <button type="button" class="orca-step-btn is-active" data-t="0"><span>1</span>按 1 平地基准</button>
      <button type="button" class="orca-step-btn" data-t="4.3"><span>2</span>按 2 爬 6° 缓坡</button>
      <button type="button" class="orca-step-btn" data-t="8.3"><span>3</span>按 3 走粗糙凸丘</button>
      <button type="button" class="orca-step-btn" data-t="12.3"><span>4</span>按 4 进低摩擦冰区</button>
    </div>
  </div>
  <div class="orca-pane-image" hidden>
    <div class="orca-step-shots orca-step-shots-1610">
      <div class="orca-step-card">
        <div class="orca-step-head">第 1 步｜按 <code>1</code> 在平地建立 IMU 与足力基准</div>
        <img src="../_static/media/steps/m2-sens-1.jpg" alt="按 1 键在平地观察 MicroDuck 正常步态与传感器基线">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 2 步｜按 <code>2</code> 切至 6° 缓坡观察俯仰与爬升</div>
        <img src="../_static/media/steps/m2-sens-2.jpg" alt="按 2 键切换到 6 度缓坡观察机身爬升与俯仰角变化">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 3 步｜按 <code>3</code> 切至粗糙凸丘观察横滚波动</div>
        <img src="../_static/media/steps/m2-sens-3.jpg" alt="按 3 键切换到 15 块凸丘粗糙地面观察左右足高差">
      </div>
      <div class="orca-step-card">
        <div class="orca-step-head">第 4 步｜按 <code>4</code> 切至蓝冰低摩擦区观察打滑</div>
        <img src="../_static/media/steps/m2-sens-4.jpg" alt="按 4 键切换到蓝冰低摩擦区观察足底打滑与航向漂移">
      </div>
    </div>
  </div>
</div>

## 4. 正常地面与低摩擦冰面定量对照

延续入门 01 学过的 MuJoCo 接触摩擦规则：两物体接触时默认取双方摩擦系数的较大值 $\mu_{\text{eff}} = \max(\mu_{\text{足底}},\ \mu_{\text{地面}})$。因此脚本在低摩擦对照中通过 `env.set_geom_friction()` **同步将冰面与双足底（`left_foot_collision`、`right_foot_collision`）的摩擦系数从 `1.00` 降为 `0.12`**，运行下面一行命令即可复现 6 秒双组对照并出图：

```bash
uv run python level-02/scripts/04_terrain_sensors.py \
    --compare-friction --vx 0.35 --duration 6.0 --ice-mu 0.12 \
    --save-plot friction_compare.png
```

<div class="orca-compare">
  <div class="orca-compare-item">
    <div class="orca-compare-head">正常地面（\(\mu = 1.00\)）｜稳步推进 \(\Delta x = +0.86\ \mathrm{m}\)</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/m2-fric-normal.jpg">
      <source src="../_static/media/m2-fric-normal.mp4" type="video/mp4">
    </video>
  </div>
  <div class="orca-compare-item">
    <div class="orca-compare-head">低摩擦冰面（\(\mu = 0.12\)）｜足底侧滑翻倒</div>
    <video controls muted loop playsinline preload="metadata" poster="../_static/media/m2-fric-ice.jpg">
      <source src="../_static/media/m2-fric-ice.mp4" type="video/mp4">
    </video>
  </div>
</div>

<div class="orca-fig">
  <img src="../_static/media/l2-02-friction-compare.png" alt="正常地面与低摩擦冰面四通道传感器实测对比图：前进位移、航向漂移、横滚倾角与双足垂直反力">
</div>

四张实测曲线把「抓地 → 打滑 → 失稳」的物理链条分成两条清晰对照：

- **正常地面（$\mu = 1.00$）**：左右足底垂直反力以约 $2.8\ \mathrm{Hz}$ 规律交替，双足均值之和约 $7.2\ \mathrm{N}$ 恰好等于整机重力 $mg$，6 秒稳健前进 $+0.86\ \mathrm{m}$，横滚角始终压在 $4.3^\circ$ 以内。
- **低摩擦冰面（$\mu = 0.12$）**：支撑脚蹬地切向力超过最大静摩擦 $\mu F_z$，足底瞬间侧滑空转，航向角持续漂移并迅速横滚翻倒。

<div class="orca-note">
  <p>想在浏览器里随时拖拽滑块观察 IMU 姿态与左右足底力曲线，可打开配套的 <a href="https://xbotics-embodied-ai-club.github.io/Xbotics-MiniDuck-Course/_static/web-sim/index.html">MiniDuck 网页仿真台</a>，与 ORCA Lab 的三维地形实测互相对照。</p>
</div>

## 5. 本课小练与下一课预告

- **寻找防滑临界值**：把 `--ice-mu` 依次改成 `0.30`、`0.20`、`0.12`，实测找出标准行走策略不摔倒的临界摩擦系数。
- **采集头载视觉数据**：运行 `--zone combo --duration 20 --dump-dir ./my_sensor_run` 导出一整段组合赛道的第一视角头载相机帧与 JSON 波形，对比爬坡顶与踩凸丘瞬间的画面和 IMU 峰值。
- **下一课**：地形与传感观测全部打通之后，[中级 03：自主学习——多技能强化学习、AI 编舞与复杂地形挑战](03-rl-locomotion.md) 将演示如何用同一套策略接口玩转踢球、前滚翻、倒地起身与在线编舞齐舞，并在 5 分钟内从零训出自己的行走策略完成复杂地形综合验收。
