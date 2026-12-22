"""中级 02（脚本 1）：程序化生成 MicroDuck 越野组合赛道 OpenUSD 资产（斜坡、粗糙凸丘、低摩擦冰面，无台阶）。

直接延续入门 03 的 OpenUSD (.usda) 静态碰撞体规范，按 MicroDuck 25 cm 身高与约 1.5 cm 抬脚高度
生成色彩鲜明、逐块严格凸体化（MuJoCo 碰撞与视觉几何 100% 一致，不发生凸包桥接）的赛道资产：
  1. slope_6deg.usda   — 6° 琥珀色缓坡桥（上坡 + 平顶 + 下坡，带深蓝侧缘路肩）
  2. rough_ground.usda — 深岩灰底座 + 15 块交错陶土/砂岩八棱凸丘（每块独立凸体，真实触发左右足高差）
  3. ice_pad.usda      — 4 mm 冰川蓝高光薄冰台（带雪白侧栏，支持同步降摩擦 μ=0.12–0.24）
  4. combo_track.usda  — 橙色起点门架 → 6° 缓坡桥 → 15 块凸丘粗糙区 → 蓝冰区 → 翡翠绿终点门架（全长 3.3 m）

运行：
    uv run python level-02/scripts/03_build_terrains.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np


def box_mesh(
    x0: float, x1: float, y0: float, y1: float, z0: float, z1: float
) -> tuple[np.ndarray, np.ndarray]:
    """生成轴对齐严格凸长方体三角网格（用于门架立柱、横梁与赛道边栏）。"""
    verts = np.array(
        [
            [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
            [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
        ],
        dtype=np.float64,
    )
    tris = np.array(
        [
            [0, 2, 1], [0, 3, 2],  # -Z
            [4, 5, 6], [4, 6, 7],  # +Z
            [0, 1, 5], [0, 5, 4],  # -Y
            [2, 3, 7], [2, 7, 6],  # +Y
            [0, 4, 7], [0, 7, 3],  # -X
            [1, 2, 6], [1, 6, 5],  # +X
        ],
        dtype=np.int32,
    )
    return verts, tris


def prism_from_profile(
    xz_top: list[tuple[float, float]],
    y_min: float,
    y_max: float,
    base_z: float = -0.015,
) -> tuple[np.ndarray, np.ndarray]:
    """将凸二维轮廓 (x, z_top) 沿 Y 轴挤出成封闭严格凸三角网格。"""
    poly = [(x, z) for x, z in xz_top] + [(xz_top[-1][0], base_z), (xz_top[0][0], base_z)]
    m = len(poly)
    verts = [(x, y, z) for y in (y_min, y_max) for x, z in poly]
    verts_arr = np.asarray(verts, dtype=np.float64)

    tris: list[tuple[int, int, int]] = []
    for i in range(1, m - 1):
        tris.append((0, i, i + 1))
        tris.append((m, m + i + 1, m + i))
    for i in range(m):
        j = (i + 1) % m
        a0, b0, a1, b1 = i, j, m + i, m + j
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
        tris.append((ib_c, b1, b0))
        tris.extend([(b0, b1, m1), (b0, m1, m0)])
        tris.extend([(m0, m1, t1), (m0, t1, t0)])
        tris.append((it_c, t0, t1))
    return verts, np.asarray(tris, dtype=np.int32)


Section = tuple[str, np.ndarray, np.ndarray, tuple[float, float, float], float]


def write_static_terrain_usda(out_path: Path, prim_name: str, sections: list[Section]) -> None:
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
    mat_map: dict[tuple[tuple[float, float, float], float], str] = {}
    for _, _, _, rgb, rough in sections:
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


def build_gate_arch(
    prefix: str,
    x_pos: float,
    width: float,
    pillar_rgb: tuple[float, float, float],
    bar_rgb: tuple[float, float, float],
) -> list[Section]:
    """构造赛道门架（立柱位于赛道外侧 y=±(width/2+0.03)，横梁离地 0.42 m，零遮挡干涉）。"""
    pw = 0.045
    hy = width / 2.0 + 0.03
    h = 0.44
    vl, tl = box_mesh(x_pos - pw / 2, x_pos + pw / 2, -hy - pw, -hy, 0.0, h)
    vr, tr = box_mesh(x_pos - pw / 2, x_pos + pw / 2, hy, hy + pw, 0.0, h)
    vt, tt = box_mesh(x_pos - pw / 2, x_pos + pw / 2, -hy - pw, hy + pw, h - 0.045, h + 0.015)
    return [
        (f"{prefix}_PillarL", vl, tl, pillar_rgb, 0.40),
        (f"{prefix}_PillarR", vr, tr, pillar_rgb, 0.40),
        (f"{prefix}_TopBar", vt, tt, bar_rgb, 0.35),
    ]


def build_side_curbs(
    prefix: str,
    x0: float,
    x1: float,
    width: float,
    rgb: tuple[float, float, float],
    height: float = 0.022,
    rough: float = 0.45,
) -> list[Section]:
    """沿赛道左右外侧铺设低矮导引路肩，增强视觉纵深与第一视角速度感。"""
    hy = width / 2.0
    cw = 0.032
    vl, tl = box_mesh(x0, x1, -hy - cw, -hy, 0.0, height)
    vr, tr = box_mesh(x0, x1, hy, hy + cw, 0.0, height)
    return [
        (f"{prefix}_CurbL", vl, tl, rgb, rough),
        (f"{prefix}_CurbR", vr, tr, rgb, rough),
    ]


def build_slope_section(
    name: str = "SlopeZone",
    x_offset: float = 0.0,
    length: float = 1.00,
    width: float = 0.85,
    angle_deg: float = 6.0,
) -> Section:
    """构造 6° 琥珀木色缓坡桥（上坡 0.36 m + 平顶 0.28 m + 下坡 0.36 m，严格凸棱柱）。"""
    ramp = 0.36
    peak = ramp * float(np.tan(np.radians(angle_deg)))
    profile = [
        (x_offset, 0.0),
        (x_offset + ramp, peak),
        (x_offset + length - ramp, peak),
        (x_offset + length, 0.0),
    ]
    verts, tris = prism_from_profile(profile, -width / 2.0, width / 2.0)
    return (name, verts, tris, (0.88, 0.56, 0.20), 0.65)


def build_rough_sections(
    prefix: str = "RoughBump",
    x_offset: float = 0.0,
    length: float = 1.00,
    width: float = 0.85,
    max_height_m: float = 0.0075,
) -> list[Section]:
    """构造深岩灰底座 + 15 块高对比度陶土/砂岩凸丘（无台阶、无凸包桥接，真实触发左右足高差）。"""
    sections: list[Section] = []
    base_prof = [
        (x_offset, 0.0),
        (x_offset + 0.03, 0.0015),
        (x_offset + length - 0.03, 0.0015),
        (x_offset + length, 0.0),
    ]
    vb, tb = prism_from_profile(base_prof, -width / 2.0, width / 2.0, base_z=-0.015)
    sections.append((f"{prefix}_Base", vb, tb, (0.20, 0.24, 0.30), 0.85))

    palette = [
        (0.84, 0.64, 0.42),  # 暖砂岩
        (0.74, 0.42, 0.28),  # 陶土红
        (0.68, 0.56, 0.44),  # 浅砾石
    ]
    nx, ny = 5, 3
    xs = np.linspace(x_offset + 0.12, x_offset + length - 0.12, nx)
    idx = 0
    for ix, x in enumerate(xs):
        y_shift = 0.06 if (ix % 2 == 1) else -0.06
        ys = np.linspace(-width * 0.30, width * 0.30, ny) + y_shift * 0.5
        for iy, y in enumerate(ys):
            h = max_height_m * (0.78 + 0.22 * (((ix * 3 + iy * 2) % 3) / 2.0))
            rgb = palette[(ix + iy) % len(palette)]
            v, t = convex_bump_mesh(float(x), float(y), rx=0.095, ry=0.115, height_m=float(h))
            sections.append((f"{prefix}_{idx:02d}", v, t, rgb, 0.80))
            idx += 1
    return sections


def build_ice_section(
    name: str = "IceZone",
    x_offset: float = 0.0,
    length: float = 1.20,
    width: float = 0.85,
    thickness: float = 0.004,
) -> Section:
    """构造 4 mm 厚冰川蓝高光冰面平台（两端 4 cm 缓坡进出，独立碰撞体支持低摩擦设定）。"""
    profile = [
        (x_offset, 0.0),
        (x_offset + 0.04, thickness),
        (x_offset + length - 0.04, thickness),
        (x_offset + length, 0.0),
    ]
    verts, tris = prism_from_profile(profile, -width / 2.0, width / 2.0)
    return (name, verts, tris, (0.34, 0.76, 0.98), 0.06)


def main() -> None:
    parser = argparse.ArgumentParser(description="程序化生成 MicroDuck 越野组合赛道 .usda 资产")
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

    # 组合越野赛道：起点橙蓝门架 → 6° 琥珀坡桥 → 15 块陶土凸丘 → 冰川蓝冰区 → 翡翠终点门架
    combo_secs: list[Section] = [
        *build_gate_arch("StartGate", x_pos=0.22, width=0.85, pillar_rgb=(0.12, 0.24, 0.44), bar_rgb=(0.95, 0.45, 0.12)),
        build_slope_section("SlopeZone", x_offset=0.28, angle_deg=args.slope_deg),
        *build_side_curbs("SlopeRail", 0.28, 1.28, 0.85, rgb=(0.12, 0.24, 0.44), height=0.025),
        *build_rough_sections("RoughBump", x_offset=1.33, max_height_m=args.rough_mm * 1e-3),
        *build_side_curbs("RoughRail", 1.33, 2.33, 0.85, rgb=(0.86, 0.46, 0.16), height=0.022),
        build_ice_section("IceZone", x_offset=2.38),
        *build_side_curbs("IceRail", 2.38, 3.58, 0.85, rgb=(0.92, 0.96, 1.00), height=0.024, rough=0.18),
        *build_gate_arch("FinishGate", x_pos=3.58, width=0.85, pillar_rgb=(0.10, 0.56, 0.34), bar_rgb=(0.95, 0.97, 0.99)),
    ]
    write_static_terrain_usda(out / "combo_track.usda", "ComboTrack", combo_secs)

    print(f"已生成 4 份严格凸碰撞赛道资产于 {out}（含起点/终点门架与导引路肩）:")
    for fn in ["slope_6deg.usda", "rough_ground.usda", "ice_pad.usda", "combo_track.usda"]:
        p = out / fn
        print(f"  - {fn:20s} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
