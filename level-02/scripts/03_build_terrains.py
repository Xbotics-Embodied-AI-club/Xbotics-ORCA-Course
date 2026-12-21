"""中级 02（脚本 1）：程序化生成 MicroDuck 组合地形 OpenUSD 资产（斜坡、粗糙地面、低摩擦区，无台阶）。

直接延续入门 03 的 OpenUSD (.usda) 静态碰撞体规范，按 MicroDuck 25 cm 身高与约 1.5 cm 抬脚高度
设计三类无台阶、逐块严格凸体化（MuJoCo 碰撞网格与视觉网格完全一致，不发生凸包桥接）的地形资产：
  1. slope_6deg.usda   — 6° 缓坡坡道（上坡 + 平顶 + 下坡，严格凸棱柱）
  2. rough_ground.usda — 12 块交错排列的 6–8 mm 平缓凸丘（每块独立碰撞体，真实触发左右脚高差与 IMU 晃动）
  3. ice_pad.usda      — 浅蓝色 4 mm 薄冰面平台（独立碰撞体，支持在 ORCA Lab 或脚本中单独改低摩擦 μ=0.15）
  4. combo_track.usda  — 将三类地形沿 +X 连续排成约 3.3 m 闯关赛道，12–15 秒即可一镜走完全程

运行：
    uv run python level-02/scripts/03_build_terrains.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np


def prism_from_profile(
    xz_top: list[tuple[float, float]],
    y_min: float,
    y_max: float,
    base_z: float = -0.015,
) -> tuple[np.ndarray, np.ndarray]:
    """将凸二维轮廓 (x, z_top) 沿 Y 轴挤出成封闭严格凸三角网格。"""
    n = len(xz_top)
    # 按逆时针围出单侧凸多边形：顶面左→右，再从底面右→左闭合
    poly = [(x, z) for x, z in xz_top] + [(xz_top[-1][0], base_z), (xz_top[0][0], base_z)]
    m = len(poly)
    verts = []
    for y in (y_min, y_max):
        for x, z in poly:
            verts.append((x, y, z))
    verts_arr = np.asarray(verts, dtype=np.float64)

    tris: list[tuple[int, int, int]] = []
    # y = y_min 端面（法线 -Y）与 y = y_max 端面（法线 +Y）
    for i in range(1, m - 1):
        tris.append((0, i, i + 1))
        tris.append((m, m + i + 1, m + i))
    # 侧面环绕闭合
    for i in range(m):
        j = (i + 1) % m
        a0, b0 = i, j
        a1, b1 = m + i, m + j
        tris.append((a0, a1, b1))
        tris.append((a0, b1, b0))
    return verts_arr, np.asarray(tris, dtype=np.int32)


def convex_bump_mesh(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    height_m: float,
    base_z: float = -0.012,
    n_sides: int = 8,
) -> tuple[np.ndarray, np.ndarray]:
    """生成单个八棱平顶缓坡凸丘（严格凸多面体，MuJoCo 碰撞与视觉几何 100% 一致）。"""
    angles = np.linspace(0.0, 2.0 * np.pi, n_sides, endpoint=False) + np.pi / n_sides
    ca, sa = np.cos(angles), np.sin(angles)

    # 三层：底面 (base_z)、贴地裙边 (0.001 m)、缓坡平顶 (height_m，顶部半径收至 0.42 倍)
    bot = np.stack([cx + rx * ca, cy + ry * sa, np.full(n_sides, base_z)], axis=-1)
    mid = np.stack([cx + rx * ca, cy + ry * sa, np.full(n_sides, 0.001)], axis=-1)
    top = np.stack([cx + 0.42 * rx * ca, cy + 0.42 * ry * sa, np.full(n_sides, height_m)], axis=-1)
    c_bot = np.array([[cx, cy, base_z]])
    c_top = np.array([[cx, cy, height_m]])

    verts = np.vstack([bot, mid, top, c_bot, c_top]).astype(np.float64)
    ib_c = 3 * n_sides
    it_c = 3 * n_sides + 1

    tris: list[tuple[int, int, int]] = []
    for i in range(n_sides):
        j = (i + 1) % n_sides
        b0, b1 = i, j
        m0, m1 = n_sides + i, n_sides + j
        t0, t1 = 2 * n_sides + i, 2 * n_sides + j
        # 底盖（-Z）
        tris.append((ib_c, b1, b0))
        # 下裙侧壁
        tris.extend([(b0, b1, m1), (b0, m1, m0)])
        # 缓坡斜面
        tris.extend([(m0, m1, t1), (m0, t1, t0)])
        # 顶盖（+Z）
        tris.append((it_c, t0, t1))
    return verts, np.asarray(tris, dtype=np.int32)


def write_static_terrain_usda(
    out_path: Path,
    prim_name: str,
    sections: list[tuple[str, np.ndarray, np.ndarray, tuple[float, float, float], float]],
) -> None:
    """将一段或多段严格凸静态碰撞地形写入单个自包含 .usda（米制、Z 轴朝上）。"""
    lines = [
        "#usda 1.0",
        "(",
        f'    defaultPrim = "{prim_name}"',
        "    metersPerUnit = 1",
        '    upAxis = "Z"',
        ")",
        "",
        f'def Xform "{prim_name}"',
        "{",
        '    def Scope "Looks"',
        "    {",
    ]
    # 相同材质参数去重，减小文件体积
    mat_map: dict[tuple[tuple[float, float, float], float], str] = {}
    for mname, _, _, rgb, rough in sections:
        key = (tuple(round(c, 3) for c in rgb), round(rough, 2))
        if key not in mat_map:
            mat = f"Mat_{len(mat_map)}"
            mat_map[key] = mat
            lines.extend(
                [
                    f'        def Material "{mat}"',
                    "        {",
                    f'            token outputs:surface.connect = </{prim_name}/Looks/{mat}/Shader.outputs:surface>',
                    '            def Shader "Shader"',
                    "            {",
                    '                uniform token info:id = "UsdPreviewSurface"',
                    f"                color3f inputs:diffuseColor = ({key[0][0]:.3f}, {key[0][1]:.3f}, {key[0][2]:.3f})",
                    f"                float inputs:roughness = {key[1]:.2f}",
                    "                token outputs:surface",
                    "            }",
                    "        }",
                ]
            )
    lines.append("    }")

    for mname, verts, tris, rgb, rough in sections:
        key = (tuple(round(c, 3) for c in rgb), round(rough, 2))
        mat = mat_map[key]
        counts = ", ".join(["3"] * len(tris))
        indices = ", ".join(str(int(i)) for i in tris.reshape(-1))
        pts = ", ".join(f"({v[0]:.5f}, {v[1]:.5f}, {v[2]:.5f})" for v in verts)
        lines.extend(
            [
                f'    def Mesh "{mname}" (',
                '        prepend apiSchemas = ["MaterialBindingAPI", "PhysicsCollisionAPI", "PhysicsMeshCollisionAPI"]',
                "    )",
                "    {",
                "        bool physics:collisionEnabled = 1",
                '        uniform token physics:approximation = "convexHull"',
                f"        rel material:binding = </{prim_name}/Looks/{mat}>",
                f"        int[] faceVertexCounts = [{counts}]",
                f"        int[] faceVertexIndices = [{indices}]",
                f"        point3f[] points = [{pts}]",
                '        uniform token subdivisionScheme = "none"',
                "    }",
            ]
        )
    lines.append("}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_slope_section(
    name: str = "SlopeZone",
    x_offset: float = 0.0,
    length: float = 1.00,
    width: float = 0.85,
    angle_deg: float = 6.0,
) -> tuple[str, np.ndarray, np.ndarray, tuple[float, float, float], float]:
    """构造 6° 缓坡（上坡 0.36 m + 平顶 0.28 m + 下坡 0.36 m，严格凸棱柱）。"""
    ramp = 0.36
    peak = ramp * float(np.tan(np.radians(angle_deg)))
    profile = [
        (x_offset, 0.0),
        (x_offset + ramp, peak),
        (x_offset + length - ramp, peak),
        (x_offset + length, 0.0),
    ]
    verts, tris = prism_from_profile(profile, -width / 2.0, width / 2.0)
    return (name, verts, tris, (0.86, 0.54, 0.24), 0.72)


def build_rough_sections(
    prefix: str = "RoughBump",
    x_offset: float = 0.0,
    length: float = 1.00,
    width: float = 0.85,
    max_height_m: float = 0.0075,
) -> list[tuple[str, np.ndarray, np.ndarray, tuple[float, float, float], float]]:
    """构造交错排布的 15 块 6–7.5 mm 独立凸丘（无台阶、无凸包桥接，真实触发左右足高差）。"""
    sections: list[tuple[str, np.ndarray, np.ndarray, tuple[float, float, float], float]] = []
    # 底层薄垫板（厚 1.5 mm，标示粗糙地形区域边界，方便视觉辨认）
    base_prof = [
        (x_offset, 0.0),
        (x_offset + 0.03, 0.0015),
        (x_offset + length - 0.03, 0.0015),
        (x_offset + length, 0.0),
    ]
    vb, tb = prism_from_profile(base_prof, -width / 2.0, width / 2.0, base_z=-0.015)
    sections.append((f"{prefix}_Base", vb, tb, (0.44, 0.49, 0.54), 0.86))

    # 5 列 × 3 行交错凸丘，半轴 9.5 cm × 11.5 cm，高 5.5–7.5 mm
    nx, ny = 5, 3
    xs = np.linspace(x_offset + 0.12, x_offset + length - 0.12, nx)
    idx = 0
    for ix, x in enumerate(xs):
        y_shift = 0.06 if (ix % 2 == 1) else -0.06
        ys = np.linspace(-width * 0.30, width * 0.30, ny) + y_shift * 0.5
        for iy, y in enumerate(ys):
            h = max_height_m * (0.78 + 0.22 * (((ix * 3 + iy * 2) % 3) / 2.0))
            shade = 0.53 + 0.05 * ((ix + iy) % 2)
            v, t = convex_bump_mesh(float(x), float(y), rx=0.095, ry=0.115, height_m=float(h))
            sections.append((f"{prefix}_{idx:02d}", v, t, (shade, shade + 0.03, shade + 0.06), 0.84))
            idx += 1
    return sections


def build_ice_section(
    name: str = "IceZone",
    x_offset: float = 0.0,
    length: float = 1.20,
    width: float = 0.85,
    thickness: float = 0.004,
) -> tuple[str, np.ndarray, np.ndarray, tuple[float, float, float], float]:
    """构造 4 mm 厚浅蓝光滑冰面平台（两端 4 cm 缓坡进出，独立碰撞体支持低摩擦设定）。"""
    profile = [
        (x_offset, 0.0),
        (x_offset + 0.04, thickness),
        (x_offset + length - 0.04, thickness),
        (x_offset + length, 0.0),
    ]
    verts, tris = prism_from_profile(profile, -width / 2.0, width / 2.0)
    return (name, verts, tris, (0.52, 0.80, 0.96), 0.10)


def main() -> None:
    parser = argparse.ArgumentParser(description="程序化生成 MicroDuck 三类地形 .usda 资产")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "assets" / "terrains",
        help="输出目录（默认 level-02/assets/terrains）",
    )
    parser.add_argument("--slope-deg", type=float, default=6.0, help="斜坡最大坡角（度）")
    parser.add_argument("--rough-mm", type=float, default=7.5, help="粗糙凸丘最大高度（毫米）")
    args = parser.parse_args()

    out = args.out_dir
    slope_sec = build_slope_section(angle_deg=args.slope_deg)
    rough_secs = build_rough_sections(max_height_m=args.rough_mm * 1e-3)
    ice_sec = build_ice_section()

    write_static_terrain_usda(out / "slope_6deg.usda", "Slope6Deg", [slope_sec])
    write_static_terrain_usda(out / "rough_ground.usda", "RoughGround", rough_secs)
    write_static_terrain_usda(out / "ice_pad.usda", "IcePad", [ice_sec])

    # 组合赛道：平地起步 (0..0.28m) → 6° 斜坡 (0.28..1.28m) → 粗糙凸丘 (1.33..2.33m) → 蓝冰区 (2.38..3.58m)
    combo_secs = [
        build_slope_section("SlopeZone", x_offset=0.28, angle_deg=args.slope_deg),
        *build_rough_sections("RoughBump", x_offset=1.33, max_height_m=args.rough_mm * 1e-3),
        build_ice_section("IceZone", x_offset=2.38),
    ]
    write_static_terrain_usda(out / "combo_track.usda", "ComboTrack", combo_secs)

    print(f"已生成 4 份严格凸碰撞地形资产于 {out}:")
    for fn in ["slope_6deg.usda", "rough_ground.usda", "ice_pad.usda", "combo_track.usda"]:
        p = out / fn
        print(f"  - {fn:20s} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
