"""入门 03（工具脚本）：将 SolidWorks / Blender 导出的 STL / OBJ 网格转为物理就绪的 OpenUSD (.usda)。

适用场景：
  - SolidWorks / Fusion 360 / Creo 导出的二进制或 ASCII .stl（通常为毫米单位）
  - Blender / MeshLab 导出的 .obj 或 .stl（支持 Y 轴朝上自动旋正为 Z 轴朝上）

脚本自动完成：
  1. 单位换算（mm / cm / m -> 标准米制 metersPerUnit = 1）与坐标系旋正（upAxis = "Z"）
  2. 水平居中并将底面贴齐 z = 0（可用 --keep-origin 保留原坐标）
  3. 基于封闭网格体积积分自动计算质心与主转动惯量（避免漏填回退到 1.0）
  4. 分离渲染网格（purpose = "render"）与物理碰撞网格（purpose = "guide" + convexDecomposition）

使用示例：
  uv run python level-01/scripts/mesh_to_usda.py level-01/assets/bowling_pin_sw_mm.stl \\
      --unit mm --up-axis Z --mass 0.10 --name BowlingPinSW \\
      --out level-01/assets/bowling_pin_sw_ready.usda
"""

from __future__ import annotations

import argparse
import re
import struct
from pathlib import Path

import numpy as np

UNIT_SCALE = {
    "mm": 1e-3,
    "cm": 1e-2,
    "m": 1.0,
}


def load_stl(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """读取二进制或 ASCII STL 文件，返回去重后的 (vertices[N,3], triangles[M,3])。"""
    raw = path.read_bytes()
    if len(raw) >= 84:
        n_tris = struct.unpack_from("<I", raw, 80)[0]
        if 84 + n_tris * 50 == len(raw):
            return _parse_binary_stl(raw, n_tris)
    return _parse_ascii_stl(raw.decode("utf-8", errors="ignore"))


def _parse_binary_stl(raw: bytes, n_tris: int) -> tuple[np.ndarray, np.ndarray]:
    dtype = np.dtype(
        [
            ("normal", "<f4", (3,)),
            ("v", "<f4", (3, 3)),
            ("attr", "<u2"),
        ]
    )
    records = np.frombuffer(raw, dtype=dtype, count=n_tris, offset=84)
    tri_verts = records["v"].astype(np.float64)  # (M, 3, 3)
    return _deduplicate_triangles(tri_verts)


def _parse_ascii_stl(text: str) -> tuple[np.ndarray, np.ndarray]:
    verts: list[tuple[float, float, float]] = []
    for line in text.splitlines():
        s = line.strip()
        if s.lower().startswith("vertex "):
            parts = s.split()
            if len(parts) >= 4:
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
    if len(verts) < 3 or len(verts) % 3 != 0:
        raise ValueError("ASCII STL 顶点数无效，请检查文件是否完整。")
    tri_verts = np.asarray(verts, dtype=np.float64).reshape(-1, 3, 3)
    return _deduplicate_triangles(tri_verts)


def load_obj(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """读取 Wavefront OBJ 网格，自动将四边形与多边形扇形三角化。"""
    verts: list[tuple[float, float, float]] = []
    tris: list[tuple[int, int, int]] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("v "):
            parts = s.split()
            verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
        elif s.startswith("f "):
            idxs: list[int] = []
            for tok in s.split()[1:]:
                raw_idx = int(tok.split("/")[0])
                idxs.append(raw_idx - 1 if raw_idx > 0 else len(verts) + raw_idx)
            for k in range(1, len(idxs) - 1):
                tris.append((idxs[0], idxs[k], idxs[k + 1]))
    if not verts or not tris:
        raise ValueError("OBJ 文件未包含有效顶点或面片。")
    v_arr = np.asarray(verts, dtype=np.float64)
    f_arr = np.asarray(tris, dtype=np.int64)
    return v_arr, f_arr


def _deduplicate_triangles(tri_verts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """将 STL 独立三角形顶点按 1e-6 精度合并去重，显著缩小 .usda 体积。"""
    flat = tri_verts.reshape(-1, 3)
    quant = np.round(flat * 1e6).astype(np.int64)
    _, unique_idx, inverse = np.unique(quant, axis=0, return_index=True, return_inverse=True)
    # 恢复首次出现的原始顺序，保证结果稳定可复现
    order = np.argsort(unique_idx)
    inv_remap = np.empty_like(order)
    inv_remap[order] = np.arange(len(order))
    verts = flat[unique_idx[order]]
    tris = inv_remap[inverse].reshape(-1, 3)
    return verts, tris


def compute_mass_properties(
    verts: np.ndarray,
    tris: np.ndarray,
    mass: float,
) -> tuple[np.ndarray, np.ndarray, float, bool]:
    """用有向四面体体积积分计算封闭网格的质心与对角转动惯量；开放网格回退到包围盒近似。"""
    v0 = verts[tris[:, 0]]
    v1 = verts[tris[:, 1]]
    v2 = verts[tris[:, 2]]
    cross = np.cross(v1, v2)
    signed_vol = np.einsum("ij,ij->i", v0, cross) / 6.0
    total_vol = float(np.sum(signed_vol))

    if abs(total_vol) > 1e-12:
        # 若网格面片整体法向朝内，翻转符号使体积为正
        sign = 1.0 if total_vol > 0 else -1.0
        vol = sign * total_vol
        w = sign * signed_vol
        com = np.sum(w[:, None] * (v0 + v1 + v2) / 4.0, axis=0) / vol

        # 将顶点平移到质心坐标系后再算二阶矩积分
        a = v0 - com
        b = v1 - com
        c = v2 - com
        c_xx = np.sum(w * (a[:, 0] ** 2 + b[:, 0] ** 2 + c[:, 0] ** 2 + a[:, 0] * b[:, 0] + b[:, 0] * c[:, 0] + c[:, 0] * a[:, 0])) / 10.0
        c_yy = np.sum(w * (a[:, 1] ** 2 + b[:, 1] ** 2 + c[:, 1] ** 2 + a[:, 1] * b[:, 1] + b[:, 1] * c[:, 1] + c[:, 1] * a[:, 1])) / 10.0
        c_zz = np.sum(w * (a[:, 2] ** 2 + b[:, 2] ** 2 + c[:, 2] ** 2 + a[:, 2] * b[:, 2] + b[:, 2] * c[:, 2] + c[:, 2] * a[:, 2])) / 10.0
        rho = mass / vol
        ixx = max(1e-6, rho * (c_yy + c_zz))
        iyy = max(1e-6, rho * (c_xx + c_zz))
        izz = max(1e-6, rho * (c_xx + c_yy))
        return com, np.array([ixx, iyy, izz], dtype=np.float64), vol, True

    # 开放网格回退：按包围盒均匀刚体近似
    vmin, vmax = verts.min(axis=0), verts.max(axis=0)
    size = np.maximum(vmax - vmin, 1e-3)
    com = 0.5 * (vmin + vmax)
    ixx = max(1e-6, mass * (size[1] ** 2 + size[2] ** 2) / 12.0)
    iyy = max(1e-6, mass * (size[0] ** 2 + size[2] ** 2) / 12.0)
    izz = max(1e-6, mass * (size[0] ** 2 + size[1] ** 2) / 12.0)
    return com, np.array([ixx, iyy, izz], dtype=np.float64), float(np.prod(size)), False


def sanitize_prim_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", name.strip())
    if not cleaned or cleaned[0].isdigit():
        cleaned = "Asset_" + cleaned
    return cleaned


def write_usda(
    out_path: Path,
    prim_name: str,
    verts: np.ndarray,
    tris: np.ndarray,
    mass: float,
    com: np.ndarray,
    inertia: np.ndarray,
    color: tuple[float, float, float],
    raw_mode: bool,
) -> None:
    """写出自包含的 OpenUSD ASCII (.usda) 文件，可直接通过 ORCA Lab 导入本地资产。"""
    pts_str = ", ".join(f"({p[0]:.5f}, {p[1]:.5f}, {p[2]:.5f})" for p in verts)
    cnts_str = ", ".join(["3"] * len(tris))
    idx_str = ", ".join(f"{int(t[0])}, {int(t[1])}, {int(t[2])}" for t in tris)
    vmin, vmax = verts.min(axis=0), verts.max(axis=0)
    ext_str = f"[({vmin[0]:.5f}, {vmin[1]:.5f}, {vmin[2]:.5f}), ({vmax[0]:.5f}, {vmax[1]:.5f}, {vmax[2]:.5f})]"
    r, g, b = color

    if raw_mode:
        content = f"""#usda 1.0
(
    defaultPrim = "{prim_name}"
    doc = "Raw CAD mesh export without physics rigid body or collider."
    metersPerUnit = 1
    upAxis = "Z"
)

def Xform "{prim_name}"
{{
    def Mesh "VisualMesh" (
        apiSchemas = ["MaterialBindingAPI"]
    )
    {{
        uniform token subdivisionScheme = "none"
        uniform token purpose = "default"
        point3f[] points = [{pts_str}]
        int[] faceVertexCounts = [{cnts_str}]
        int[] faceVertexIndices = [{idx_str}]
        float3[] extent = {ext_str}
        rel material:binding = </{prim_name}/Looks/SurfaceMat>
    }}

    def Scope "Looks"
    {{
        def Material "SurfaceMat"
        {{
            token outputs:surface.connect = </{prim_name}/Looks/SurfaceMat/Shader.outputs:surface>
            def Shader "Shader"
            {{
                uniform token info:id = "UsdPreviewSurface"
                color3f inputs:diffuseColor = ({r:.3f}, {g:.3f}, {b:.3f})
                float inputs:roughness = 0.35
                float inputs:metallic = 0.05
                token outputs:surface
            }}
        }}
    }}
}}
"""
    else:
        content = f"""#usda 1.0
(
    defaultPrim = "{prim_name}"
    doc = "Sim-ready OpenUSD asset converted by mesh_to_usda.py (meters, Z-up, rigid body + guide collider)."
    metersPerUnit = 1
    upAxis = "Z"
)

def Xform "{prim_name}" (
    apiSchemas = ["PhysicsRigidBodyAPI", "PhysicsMassAPI"]
)
{{
    bool physics:rigidBodyEnabled = 1
    float physics:mass = {mass:.5f}
    point3f physics:centerOfMass = ({com[0]:.5f}, {com[1]:.5f}, {com[2]:.5f})
    float3 physics:diagonalInertia = ({inertia[0]:.6f}, {inertia[1]:.6f}, {inertia[2]:.6f})

    def Mesh "VisualMesh" (
        apiSchemas = ["MaterialBindingAPI"]
    )
    {{
        uniform token subdivisionScheme = "none"
        uniform token purpose = "render"
        point3f[] points = [{pts_str}]
        int[] faceVertexCounts = [{cnts_str}]
        int[] faceVertexIndices = [{idx_str}]
        float3[] extent = {ext_str}
        rel material:binding = </{prim_name}/Looks/SurfaceMat>
    }}

    def Mesh "CollisionMesh" (
        apiSchemas = ["PhysicsCollisionAPI", "PhysicsMeshCollisionAPI"]
    )
    {{
        uniform token subdivisionScheme = "none"
        uniform token purpose = "guide"
        bool physics:collisionEnabled = 1
        uniform token physics:approximation = "convexDecomposition"
        point3f[] points = [{pts_str}]
        int[] faceVertexCounts = [{cnts_str}]
        int[] faceVertexIndices = [{idx_str}]
        float3[] extent = {ext_str}
    }}

    def Scope "Looks"
    {{
        def Material "SurfaceMat"
        {{
            token outputs:surface.connect = </{prim_name}/Looks/SurfaceMat/Shader.outputs:surface>
            def Shader "Shader"
            {{
                uniform token info:id = "UsdPreviewSurface"
                color3f inputs:diffuseColor = ({r:.3f}, {g:.3f}, {b:.3f})
                float inputs:roughness = 0.35
                float inputs:metallic = 0.05
                token outputs:surface
            }}
        }}
    }}
}}
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="将 SolidWorks/Blender 导出的 STL/OBJ 转为 ORCA Lab 可用 .usda")
    parser.add_argument("input", type=Path, help="输入的 .stl 或 .obj 网格文件路径")
    parser.add_argument("--out", "-o", type=Path, default=None, help="输出 .usda 路径（默认同名 .usda）")
    parser.add_argument("--name", default=None, help="USD 根 Prim 名称（默认取文件名）")
    parser.add_argument("--unit", choices=("mm", "cm", "m"), default="mm", help="源模型导出单位（SolidWorks 默认 mm）")
    parser.add_argument("--up-axis", choices=("Z", "Y"), default="Z", help="源模型朝上轴（选 Y 时自动旋正到 Z 轴朝上）")
    parser.add_argument("--mass", type=float, default=0.15, help="刚体质量（kg，默认 0.15）")
    parser.add_argument("--color", default="0.93,0.91,0.87", help="表面 RGB 颜色（0–1 逗号分隔）")
    parser.add_argument("--keep-origin", action="store_true", help="保留源模型原点，不做水平居中与底面贴齐 z=0")
    parser.add_argument("--raw", action="store_true", help="输出无刚体、无碰撞体的裸网格对照版")
    args = parser.parse_args()

    ext = args.input.suffix.lower()
    if ext == ".stl":
        verts, tris = load_stl(args.input)
    elif ext == ".obj":
        verts, tris = load_obj(args.input)
    else:
        raise ValueError(f"暂不支持格式 {ext}，请在 CAD/Blender 中导出为 .stl 或 .obj。")

    # 1. 单位换算为米
    verts = verts * UNIT_SCALE[args.unit]

    # 2. 若源模型为 Y 轴朝上，绕 +X 旋转 +90° 转为 Z 轴朝上：(x, y, z) -> (x, -z, y)
    if args.up_axis == "Y":
        verts = np.column_stack([verts[:, 0], -verts[:, 2], verts[:, 1]])

    # 3. 水平居中并将底面贴齐 z = 0，避免导入时半截插地或偏心
    if not args.keep_origin:
        vmin, vmax = verts.min(axis=0), verts.max(axis=0)
        cx = 0.5 * (vmin[0] + vmax[0])
        cy = 0.5 * (vmin[1] + vmax[1])
        verts = verts - np.array([cx, cy, vmin[2]], dtype=np.float64)

    # 4. 计算质心与主转动惯量
    com, inertia, vol, watertight = compute_mass_properties(verts, tris, args.mass)

    rgb = tuple(float(x) for x in args.color.split(","))
    if len(rgb) != 3:
        raise ValueError("--color 须为 3 个 0–1 浮点数，例如 0.93,0.91,0.87")

    out_path = args.out or args.input.with_suffix(".usda")
    prim_name = sanitize_prim_name(args.name or out_path.stem)
    write_usda(out_path, prim_name, verts, tris, args.mass, com, inertia, rgb, args.raw)

    size = verts.max(axis=0) - verts.min(axis=0)
    mode_tag = "裸网格对照版（无物理属性）" if args.raw else "物理就绪版（刚体 + guide 凸分解碰撞）"
    vol_note = f"封闭体积 {vol * 1e6:.1f} cm³" if watertight else "开放网格（已按包围盒估算惯量）"
    print(
        f"已生成 {out_path} [{mode_tag}]\n"
        f"  网格：{len(verts)} 顶点 / {len(tris)} 三角面 | 尺寸 (x,y,z) = ({size[0]:.3f}, {size[1]:.3f}, {size[2]:.3f}) m\n"
        f"  物理：mass = {args.mass:.3f} kg ({vol_note}) | COM = ({com[0]:.3f}, {com[1]:.3f}, {com[2]:.3f}) m\n"
        f"  惯量：diagonalInertia = ({inertia[0]:.6f}, {inertia[1]:.6f}, {inertia[2]:.6f}) kg·m²"
    )


if __name__ == "__main__":
    main()
