import json
import math
import resource
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri

# ---------------------------------------------------------------------------
# Global Dimensions & Mechanical Specifications (millimeters, converted via scale_length)
# ---------------------------------------------------------------------------
CASE_W_MM = 64.00          # X width
CASE_D_MM = 27.60          # Y depth
CASE_H_MM = 47.00          # Z closed height
SUPERELLIPSE_P = 3.4
RING_NX = 24               # 2 * (24 + 16) = 80 boundary segments
RING_NY = 16

BASE_BOT_INSET_X_MM = 8.50  # 64 - 2*8.5 = 47.00 mm flat seat
BASE_BOT_INSET_Y_MM = 6.30  # 27.6 - 2*6.3 = 15.00 mm flat seat
BASE_TRANS_H_MM = 8.50

LID_TOP_INSET_X_MM = 8.00   # 48.00 mm quad crown
LID_TOP_INSET_Y_MM = 6.00   # 15.60 mm quad crown
LID_DOME_START_Z_MM = 39.00

Z_SPLIT_MM = 29.00
BASE_TOP_Z_MM = 28.80
LID_BOT_Z_MM = 29.20

# Labyrinth joint cross-section (mm)
CHAMFER_W_MM = 0.45
CHAMFER_H_MM = 0.60
LID_SKIRT_INNER_INSET_MM = 1.10
LIP_OUTER_INSET_MM = 1.30
LIP_INNER_INSET_MM = 2.05
LIP_TOP_Z_MM = 30.30
LID_GROOVE_CEIL_Z_MM = 30.60
LINER_OUTER_INSET_MM = 2.45
LINER_INNER_INSET_MM = 3.10
LINER_CHEEK_BOT_Z_MM = 29.50
LINER_CEIL_Z_MM = 44.60

# Recessed front thumb-notch (sculpted into Base front wall; keeps >0.25 mm before inner lip)
NOTCH_HALF_W_MM = 7.50
NOTCH_Z_START_MM = 26.20
NOTCH_DEPTH_MM = 0.85

# Hinge & Pivot (World Space mm)
PIVOT_WORLD_MM = (0.0, 13.40, 29.10)
OPEN_ANGLE_DEG = -95.0

# Render config (lightweight diagnostics for M1 8GB)
RES_MAIN = (640, 360)
RES_DIAG = (480, 270)
CYCLES_SAMPLES = 32


# ---------------------------------------------------------------------------
# Unit Conversion & Guardrails
# ---------------------------------------------------------------------------
def assert_units(scene: bpy.types.Scene) -> float:
    us = scene.unit_settings
    if us.system != "METRIC":
        raise RuntimeError(f"Expected unit system 'METRIC', got {us.system!r}")
    if abs(us.scale_length - 1.0) > 1e-9:
        raise RuntimeError(f"Expected scale_length == 1.0, got {us.scale_length}")
    if us.length_unit != "MILLIMETERS":
        raise RuntimeError(f"Expected length_unit 'MILLIMETERS', got {us.length_unit!r}")
    return us.scale_length


def mm_to_bu(mm: float, scale_length: float = 1.0) -> float:
    return mm / (scale_length * 1000.0)


def bu_to_mm(bu: float, scale_length: float = 1.0) -> float:
    return bu * scale_length * 1000.0


# ---------------------------------------------------------------------------
# Collections & Neutral Grey Materials
# ---------------------------------------------------------------------------
def get_or_create_collection(name: str, parent: bpy.types.Collection) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        parent.children.link(col)
    return col


def link_to_collection(obj: bpy.types.Object, col: bpy.types.Collection) -> None:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_neutral_mat(name: str, val: float, roughness: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (val, val, val, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


# ---------------------------------------------------------------------------
# Superellipse Quad-Cap & Loft Geometry Primitives
# ---------------------------------------------------------------------------
def boundary_uv_loop(nx: int = RING_NX, ny: int = RING_NY) -> list[tuple[float, float]]:
    """Ordered (u, v) loop around [-1, 1]^2 boundary matching a (nx+1)x(ny+1) grid."""
    pts: list[tuple[float, float]] = []
    for i in range(nx):
        pts.append((-1.0 + 2.0 * i / nx, -1.0))
    for j in range(ny):
        pts.append((1.0, -1.0 + 2.0 * j / ny))
    for i in range(nx, 0, -1):
        pts.append((-1.0 + 2.0 * i / nx, 1.0))
    for j in range(ny, 0, -1):
        pts.append((-1.0, -1.0 + 2.0 * j / ny))
    return pts


def uv_to_superellipse_xy_mm(
    u: float,
    v: float,
    rx_mm: float,
    ry_mm: float,
    p: float = SUPERELLIPSE_P,
) -> tuple[float, float]:
    r_inf = max(abs(u), abs(v))
    if r_inf < 1e-12:
        return (0.0, 0.0)
    r_p = (abs(u) ** p + abs(v) ** p) ** (1.0 / p)
    scale = r_inf / r_p
    return (rx_mm * u * scale, ry_mm * v * scale)


def build_quad_cap(
    bm: bmesh.types.BMesh,
    boundary_verts: list[bmesh.types.BMVert],
    rx_mm: float,
    ry_mm: float,
    z_base_mm: float,
    dome_offset_mm: float,
    flip: bool,
    scale_length: float,
    nx: int = RING_NX,
    ny: int = RING_NY,
) -> None:
    """Fill a boundary loop with an all-quad grid mapped onto the superellipse."""
    grid: dict[tuple[int, int], bmesh.types.BMVert] = {}
    idx = 0
    for i in range(nx):
        grid[(i, 0)] = boundary_verts[idx]; idx += 1
    for j in range(ny):
        grid[(nx, j)] = boundary_verts[idx]; idx += 1
    for i in range(nx, 0, -1):
        grid[(i, ny)] = boundary_verts[idx]; idx += 1
    for j in range(ny, 0, -1):
        grid[(0, j)] = boundary_verts[idx]; idx += 1

    for i in range(1, nx):
        u = -1.0 + 2.0 * i / nx
        for j in range(1, ny):
            v = -1.0 + 2.0 * j / ny
            r_inf = max(abs(u), abs(v))
            x_mm, y_mm = uv_to_superellipse_xy_mm(u, v, rx_mm, ry_mm)
            z_mm = z_base_mm + dome_offset_mm * (1.0 - r_inf * r_inf)
            grid[(i, j)] = bm.verts.new((
                mm_to_bu(x_mm, scale_length),
                mm_to_bu(y_mm, scale_length),
                mm_to_bu(z_mm, scale_length),
            ))

    for i in range(nx):
        for j in range(ny):
            v00 = grid[(i, j)]
            v10 = grid[(i + 1, j)]
            v11 = grid[(i + 1, j + 1)]
            v01 = grid[(i, j + 1)]
            if flip:
                bm.faces.new((v00, v01, v11, v10))
            else:
                bm.faces.new((v00, v10, v11, v01))


def make_superellipse_ring_mm(
    inset_x_mm: float,
    inset_y_mm: float,
    z_mm: float,
    scale_length: float,
    front_notch_mm: float = 0.0,
    rear_boss_target_y_mm: float | None = None,
    origin_offset_mm: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> list[Vector]:
    rx = CASE_W_MM * 0.5 - inset_x_mm
    ry = CASE_D_MM * 0.5 - inset_y_mm
    ox, oy, oz = origin_offset_mm
    pts: list[Vector] = []
    for u, v in boundary_uv_loop():
        x_mm, y_mm = uv_to_superellipse_xy_mm(u, v, rx, ry)
        if front_notch_mm > 0.0 and y_mm < 0.0 and abs(x_mm) < NOTCH_HALF_W_MM:
            sx = 0.5 * (1.0 + math.cos(math.pi * x_mm / NOTCH_HALF_W_MM))
            y_mm += front_notch_mm * sx
        if rear_boss_target_y_mm is not None and y_mm > rear_boss_target_y_mm and abs(x_mm) < 16.0:
            ax = abs(x_mm)
            if ax <= 13.8:
                bx = 1.0
            else:
                t = (ax - 13.8) / (16.0 - 13.8)
                bx = 0.5 * (1.0 + math.cos(math.pi * t))
            y_mm = y_mm * (1.0 - bx) + rear_boss_target_y_mm * bx
        pts.append(Vector((
            mm_to_bu(x_mm - ox, scale_length),
            mm_to_bu(y_mm - oy, scale_length),
            mm_to_bu(z_mm - oz, scale_length),
        )))
    return pts


def loft_rings(bm: bmesh.types.BMesh, rings_pts: list[list[Vector]]) -> list[list[bmesh.types.BMVert]]:
    bm_rings = [[bm.verts.new(p) for p in ring] for ring in rings_pts]
    n = len(bm_rings[0])
    for r_i in range(len(bm_rings) - 1):
        r0 = bm_rings[r_i]
        r1 = bm_rings[r_i + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    return bm_rings


def finalize_mesh_obj(
    name: str,
    bm: bmesh.types.BMesh,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    smooth: bool = True,
) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    obj.data.materials.append(mat)
    return obj


def apply_boolean_cut(
    target_obj: bpy.types.Object,
    cutter_bm: bmesh.types.BMesh,
    col: bpy.types.Collection,
    cut_name: str,
    parent: bpy.types.Object | None = None,
) -> None:
    bmesh.ops.recalc_face_normals(cutter_bm, faces=cutter_bm.faces)
    cmesh = bpy.data.meshes.new(cut_name)
    cutter_bm.to_mesh(cmesh)
    cutter_bm.free()
    cutter = bpy.data.objects.new(cut_name, cmesh)
    link_to_collection(cutter, col)
    if parent is not None:
        cutter.parent = parent
        cutter.matrix_parent_inverse = Matrix.Identity(4)
        cutter.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()

    mod = target_obj.modifiers.new(name=cut_name, type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter

    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.modifier_apply(modifier=cut_name)

    bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.meshes.remove(cmesh)


# ---------------------------------------------------------------------------
# Case Shell & Hinge Builders (Step 1 Scope)
# ---------------------------------------------------------------------------
def build_case_base(
    col: bpy.types.Collection,
    mat_outer: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    rings: list[list[Vector]] = []

    # Bottom flat seat (z = 0) + quarter-ellipse transition (z = 0 -> 8.50 mm)
    n_trans = 10
    for k in range(n_trans + 1):
        ang = (k / n_trans) * (math.pi * 0.5)
        ix = BASE_BOT_INSET_X_MM * (1.0 - math.sin(ang))
        iy = BASE_BOT_INSET_Y_MM * (1.0 - math.sin(ang))
        z = BASE_TRANS_H_MM * (1.0 - math.cos(ang))
        rings.append(make_superellipse_ring_mm(ix, iy, z, scale_length))

    # Vertical band + sculpted front thumb-notch (z = 12 -> 28.20 mm)
    for z in (12.0, 16.0, 20.0, 24.0, 26.20, 26.80, 27.50, 28.20):
        notch = 0.0
        if z > NOTCH_Z_START_MM:
            t = (z - NOTCH_Z_START_MM) / (BASE_TOP_Z_MM - NOTCH_Z_START_MM)
            notch = NOTCH_DEPTH_MM * (t ** 1.35)
        rings.append(make_superellipse_ring_mm(0.0, 0.0, z, scale_length, front_notch_mm=notch))

    # Top outer chamfer (inset 0.00 -> 0.45) + outer flat (0.45 -> 1.30)
    rings.append(make_superellipse_ring_mm(CHAMFER_W_MM, CHAMFER_W_MM, BASE_TOP_Z_MM, scale_length, front_notch_mm=0.60))
    rings.append(make_superellipse_ring_mm(LIP_OUTER_INSET_MM, LIP_OUTER_INSET_MM, BASE_TOP_Z_MM, scale_length))

    # Rising inner lip (1.30 -> 2.05 mm, z = 28.80 -> 30.30 mm) with chamfered crest
    rings.append(make_superellipse_ring_mm(LIP_OUTER_INSET_MM, LIP_OUTER_INSET_MM, LIP_TOP_Z_MM - 0.25, scale_length))
    rings.append(make_superellipse_ring_mm(LIP_OUTER_INSET_MM + 0.18, LIP_OUTER_INSET_MM + 0.18, LIP_TOP_Z_MM, scale_length))
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM - 0.18, LIP_INNER_INSET_MM - 0.18, LIP_TOP_Z_MM, scale_length))
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM, LIP_INNER_INSET_MM, LIP_TOP_Z_MM - 0.25, scale_length))

    # Inner wall with internal rear hinge boss strictly below z = 28.50 mm (clears Liner at z >= 29.50 mm)
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM, LIP_INNER_INSET_MM, 28.80, scale_length))
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM, LIP_INNER_INSET_MM, 28.45, scale_length, rear_boss_target_y_mm=10.50))
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM, LIP_INNER_INSET_MM, 25.80, scale_length, rear_boss_target_y_mm=10.50))
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM, LIP_INNER_INSET_MM, 24.40, scale_length, rear_boss_target_y_mm=11.00))
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM, LIP_INNER_INSET_MM, 16.00, scale_length))
    rings.append(make_superellipse_ring_mm(LIP_INNER_INSET_MM, LIP_INNER_INSET_MM, 9.00, scale_length))

    # Inner floor transition (z = 9.00 -> 4.80 mm)
    n_in = 5
    for k in range(1, n_in + 1):
        ang = (k / n_in) * (math.pi * 0.5)
        ix = LIP_INNER_INSET_MM + (BASE_BOT_INSET_X_MM - LIP_INNER_INSET_MM) * (1.0 - math.cos(ang))
        iy = LIP_INNER_INSET_MM + (BASE_BOT_INSET_Y_MM - LIP_INNER_INSET_MM) * (1.0 - math.cos(ang))
        z = 9.00 - (9.00 - 4.80) * math.sin(ang)
        rings.append(make_superellipse_ring_mm(ix, iy, z, scale_length))

    bm = bmesh.new()
    bm_rings = loft_rings(bm, rings)
    build_quad_cap(
        bm, bm_rings[0],
        CASE_W_MM * 0.5 - BASE_BOT_INSET_X_MM,
        CASE_D_MM * 0.5 - BASE_BOT_INSET_Y_MM,
        0.0, 0.0, flip=True, scale_length=scale_length,
    )
    build_quad_cap(
        bm, bm_rings[-1],
        CASE_W_MM * 0.5 - BASE_BOT_INSET_X_MM,
        CASE_D_MM * 0.5 - BASE_BOT_INSET_Y_MM,
        4.80, 0.0, flip=False, scale_length=scale_length,
    )
    obj = finalize_mesh_obj("NOVA_Case_Base", bm, col, mat_outer, smooth=True)

    # Carve rear hinge niche (x in [-14, +14], y >= 11.65, z in [26.30, 31.20])
    cbm = bmesh.new()
    bmesh.ops.create_cube(cbm, size=1.0)
    bmesh.ops.scale(cbm, vec=(mm_to_bu(28.0, scale_length), mm_to_bu(4.0, scale_length), mm_to_bu(4.9, scale_length)), verts=cbm.verts)
    bmesh.ops.bevel(cbm, geom=list(cbm.edges), offset=mm_to_bu(0.25, scale_length), segments=2, affect="EDGES")
    bmesh.ops.translate(cbm, vec=Vector((0.0, mm_to_bu(13.65, scale_length), mm_to_bu(28.75, scale_length))), verts=cbm.verts)
    apply_boolean_cut(obj, cbm, col, "_tmp_base_hinge_niche")
    return obj


def build_case_lid(
    col: bpy.types.Collection,
    pivot: bpy.types.Object,
    mat_outer: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    off = PIVOT_WORLD_MM
    rings: list[list[Vector]] = []

    # Inner vault -> groove ceiling -> skirt -> outer wall -> dome (clockwise inside-to-outside)
    # 1. Inner ceiling rim at z = 45.00 mm
    n_in = 5
    for k in range(n_in, 0, -1):
        ang = (k / n_in) * (math.pi * 0.5)
        ix = LINER_OUTER_INSET_MM + (LID_TOP_INSET_X_MM - LINER_OUTER_INSET_MM) * (1.0 - math.cos(ang))
        iy = LINER_OUTER_INSET_MM + (LID_TOP_INSET_Y_MM - LINER_OUTER_INSET_MM) * (1.0 - math.cos(ang))
        z = 40.00 + (45.00 - 40.00) * math.sin(ang)
        rings.append(make_superellipse_ring_mm(ix, iy, z, scale_length, origin_offset_mm=off))

    rings.append(make_superellipse_ring_mm(LINER_OUTER_INSET_MM, LINER_OUTER_INSET_MM, 39.00, scale_length, origin_offset_mm=off))
    rings.append(make_superellipse_ring_mm(LINER_OUTER_INSET_MM, LINER_OUTER_INSET_MM, 34.00, scale_length, origin_offset_mm=off))
    rings.append(make_superellipse_ring_mm(LINER_OUTER_INSET_MM, LINER_OUTER_INSET_MM, LID_GROOVE_CEIL_Z_MM, scale_length, origin_offset_mm=off))

    # Groove ceiling -> outer skirt inner wall -> skirt bottom -> outer chamfer -> outer vertical band
    rings.append(make_superellipse_ring_mm(LID_SKIRT_INNER_INSET_MM, LID_SKIRT_INNER_INSET_MM, LID_GROOVE_CEIL_Z_MM, scale_length, origin_offset_mm=off))
    rings.append(make_superellipse_ring_mm(LID_SKIRT_INNER_INSET_MM, LID_SKIRT_INNER_INSET_MM, LID_BOT_Z_MM, scale_length, origin_offset_mm=off))
    rings.append(make_superellipse_ring_mm(CHAMFER_W_MM, CHAMFER_W_MM, LID_BOT_Z_MM, scale_length, origin_offset_mm=off))
    rings.append(make_superellipse_ring_mm(0.0, 0.0, LID_BOT_Z_MM + CHAMFER_H_MM, scale_length, origin_offset_mm=off))

    for z in (31.00, 33.00, 35.00, 37.50, LID_DOME_START_Z_MM):
        rings.append(make_superellipse_ring_mm(0.0, 0.0, z, scale_length, origin_offset_mm=off))

    # Top outer dome (z = 39.00 -> 46.60 mm + 0.40 mm quad-grid crown = 47.00 mm)
    n_top = 10
    for k in range(1, n_top + 1):
        ang = (k / n_top) * (math.pi * 0.5)
        ix = LID_TOP_INSET_X_MM * (1.0 - math.cos(ang))
        iy = LID_TOP_INSET_Y_MM * (1.0 - math.cos(ang))
        z = LID_DOME_START_Z_MM + (46.60 - LID_DOME_START_Z_MM) * math.sin(ang)
        rings.append(make_superellipse_ring_mm(ix, iy, z, scale_length, origin_offset_mm=off))

    bm = bmesh.new()
    bm_rings = loft_rings(bm, rings)
    build_quad_cap(
        bm, bm_rings[0],
        CASE_W_MM * 0.5 - LID_TOP_INSET_X_MM,
        CASE_D_MM * 0.5 - LID_TOP_INSET_Y_MM,
        45.00 - off[2], 0.35, flip=True, scale_length=scale_length,
    )
    # Shift quad cap in Y by -off[1] since build_quad_cap centers at (0,0)
    for v in bm.verts:
        pass  # Wait: cap needs offset by (-off[0], -off[1])! Fix below via dedicated helper!
    bm.free()

    # Rebuild cleanly with offset-aware cap
    bm = bmesh.new()
    bm_rings = loft_rings(bm, rings)
    add_offset_quad_cap(
        bm, bm_rings[0],
        CASE_W_MM * 0.5 - LID_TOP_INSET_X_MM,
        CASE_D_MM * 0.5 - LID_TOP_INSET_Y_MM,
        45.00, 0.35, flip=True, scale_length=scale_length, origin_offset_mm=off,
    )
    add_offset_quad_cap(
        bm, bm_rings[-1],
        CASE_W_MM * 0.5 - LID_TOP_INSET_X_MM,
        CASE_D_MM * 0.5 - LID_TOP_INSET_Y_MM,
        46.60, 0.40, flip=False, scale_length=scale_length, origin_offset_mm=off,
    )
    obj = finalize_mesh_obj("NOVA_Case_Lid", bm, col, mat_outer, smooth=True)
    obj.parent = pivot
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.scale = (1.0, 1.0, 1.0)

    # Carve rear hinge niche on Lid (local coords relative to pivot P, generous clearance)
    cbm = bmesh.new()
    bmesh.ops.create_cube(cbm, size=1.0)
    bmesh.ops.scale(cbm, vec=(mm_to_bu(28.4, scale_length), mm_to_bu(4.6, scale_length), mm_to_bu(3.6, scale_length)), verts=cbm.verts)
    bmesh.ops.bevel(cbm, geom=list(cbm.edges), offset=mm_to_bu(0.20, scale_length), segments=2, affect="EDGES")
    bmesh.ops.translate(
        cbm,
        vec=Vector((
            0.0,
            mm_to_bu(13.95 - off[1], scale_length),
            mm_to_bu(30.25 - off[2], scale_length),
        )),
        verts=cbm.verts,
    )
    apply_boolean_cut(obj, cbm, col, "_tmp_lid_hinge_niche", parent=pivot)
    return obj


def add_offset_quad_cap(
    bm: bmesh.types.BMesh,
    boundary_verts: list[bmesh.types.BMVert],
    rx_mm: float,
    ry_mm: float,
    z_base_mm: float,
    dome_offset_mm: float,
    flip: bool,
    scale_length: float,
    origin_offset_mm: tuple[float, float, float] = (0.0, 0.0, 0.0),
    nx: int = RING_NX,
    ny: int = RING_NY,
) -> None:
    ox, oy, oz = origin_offset_mm
    grid: dict[tuple[int, int], bmesh.types.BMVert] = {}
    idx = 0
    for i in range(nx):
        grid[(i, 0)] = boundary_verts[idx]; idx += 1
    for j in range(ny):
        grid[(nx, j)] = boundary_verts[idx]; idx += 1
    for i in range(nx, 0, -1):
        grid[(i, ny)] = boundary_verts[idx]; idx += 1
    for j in range(ny, 0, -1):
        grid[(0, j)] = boundary_verts[idx]; idx += 1

    for i in range(1, nx):
        u = -1.0 + 2.0 * i / nx
        for j in range(1, ny):
            v = -1.0 + 2.0 * j / ny
            r_inf = max(abs(u), abs(v))
            x_mm, y_mm = uv_to_superellipse_xy_mm(u, v, rx_mm, ry_mm)
            z_mm = z_base_mm + dome_offset_mm * (1.0 - r_inf * r_inf)
            grid[(i, j)] = bm.verts.new((
                mm_to_bu(x_mm - ox, scale_length),
                mm_to_bu(y_mm - oy, scale_length),
                mm_to_bu(z_mm - oz, scale_length),
            ))

    for i in range(nx):
        for j in range(ny):
            v00 = grid[(i, j)]
            v10 = grid[(i + 1, j)]
            v11 = grid[(i + 1, j + 1)]
            v01 = grid[(i, j + 1)]
            if flip:
                bm.faces.new((v00, v01, v11, v10))
            else:
                bm.faces.new((v00, v10, v11, v01))


def build_case_lid_liner(
    col: bpy.types.Collection,
    pivot: bpy.types.Object,
    mat_liner: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    off = PIVOT_WORLD_MM
    rings: list[list[Vector]] = []

    # Inner liner ceiling (z = 44.30 -> 44.60 mm) down to inner wall & cheek (z = 29.50 mm)
    n_in = 5
    for k in range(n_in, 0, -1):
        ang = (k / n_in) * (math.pi * 0.5)
        ix = LINER_INNER_INSET_MM + (LID_TOP_INSET_X_MM - LINER_INNER_INSET_MM) * (1.0 - math.cos(ang))
        iy = LINER_INNER_INSET_MM + (LID_TOP_INSET_Y_MM - LINER_INNER_INSET_MM) * (1.0 - math.cos(ang))
        z = 40.00 + (44.35 - 40.00) * math.sin(ang)
        rings.append(make_superellipse_ring_mm(ix, iy, z, scale_length, origin_offset_mm=off))

    for z in (39.00, 35.00, 31.20, 29.75):
        rings.append(make_superellipse_ring_mm(LINER_INNER_INSET_MM, LINER_INNER_INSET_MM, z, scale_length, origin_offset_mm=off))

    # Bottom bevel of inner cheek (z = 29.50 mm)
    rings.append(make_superellipse_ring_mm(LINER_INNER_INSET_MM - 0.15, LINER_INNER_INSET_MM - 0.15, LINER_CHEEK_BOT_Z_MM, scale_length, origin_offset_mm=off))
    rings.append(make_superellipse_ring_mm(LINER_OUTER_INSET_MM + 0.15, LINER_OUTER_INSET_MM + 0.15, LINER_CHEEK_BOT_Z_MM, scale_length, origin_offset_mm=off))
    rings.append(make_superellipse_ring_mm(LINER_OUTER_INSET_MM, LINER_OUTER_INSET_MM, 29.75, scale_length, origin_offset_mm=off))

    # Outer liner wall fitted snugly inside NOVA_Case_Lid (0.04 mm fit clearance)
    fit = 0.04
    for z in (30.65, 34.00, 39.00):
        rings.append(make_superellipse_ring_mm(LINER_OUTER_INSET_MM + fit, LINER_OUTER_INSET_MM + fit, z, scale_length, origin_offset_mm=off))

    for k in range(1, n_in + 1):
        ang = (k / n_in) * (math.pi * 0.5)
        ix = (LINER_OUTER_INSET_MM + fit) + (LID_TOP_INSET_X_MM - (LINER_OUTER_INSET_MM + fit)) * (1.0 - math.cos(ang))
        iy = (LINER_OUTER_INSET_MM + fit) + (LID_TOP_INSET_Y_MM - (LINER_OUTER_INSET_MM + fit)) * (1.0 - math.cos(ang))
        z = 40.00 + (44.92 - 40.00) * math.sin(ang)
        rings.append(make_superellipse_ring_mm(ix, iy, z, scale_length, origin_offset_mm=off))

    bm = bmesh.new()
    bm_rings = loft_rings(bm, rings)
    add_offset_quad_cap(
        bm, bm_rings[0],
        CASE_W_MM * 0.5 - LID_TOP_INSET_X_MM,
        CASE_D_MM * 0.5 - LID_TOP_INSET_Y_MM,
        44.35, 0.25, flip=True, scale_length=scale_length, origin_offset_mm=off,
    )
    add_offset_quad_cap(
        bm, bm_rings[-1],
        CASE_W_MM * 0.5 - LID_TOP_INSET_X_MM,
        CASE_D_MM * 0.5 - LID_TOP_INSET_Y_MM,
        44.92, 0.30, flip=False, scale_length=scale_length, origin_offset_mm=off,
    )
    obj = finalize_mesh_obj("NOVA_Case_Lid_Liner", bm, col, mat_liner, smooth=True)
    obj.parent = pivot
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.scale = (1.0, 1.0, 1.0)
    return obj


def add_box_to_bm(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, scale_length: float) -> None:
    sub = bmesh.new()
    bmesh.ops.create_cube(sub, size=1.0)
    bmesh.ops.scale(
        sub,
        vec=(mm_to_bu(x1 - x0, scale_length), mm_to_bu(y1 - y0, scale_length), mm_to_bu(z1 - z0, scale_length)),
        verts=sub.verts,
    )
    bmesh.ops.translate(
        sub,
        vec=Vector((
            mm_to_bu(0.5 * (x0 + x1), scale_length),
            mm_to_bu(0.5 * (y0 + y1), scale_length),
            mm_to_bu(0.5 * (z0 + z1), scale_length),
        )),
        verts=sub.verts,
    )
    tmp = bpy.data.meshes.new("_tmp_box")
    sub.to_mesh(tmp); sub.free()
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)


def add_x_cyl_to_bm(bm: bmesh.types.BMesh, x0: float, x1: float, cy: float, cz: float, r: float, segs: int, scale_length: float) -> None:
    sub = bmesh.new()
    bmesh.ops.create_cone(
        sub, cap_ends=True, cap_tris=False, segments=segs,
        radius1=mm_to_bu(r, scale_length), radius2=mm_to_bu(r, scale_length),
        depth=mm_to_bu(x1 - x0, scale_length),
        matrix=Matrix.Rotation(math.radians(90.0), 4, "Y"),
    )
    bmesh.ops.translate(
        sub,
        vec=Vector((
            mm_to_bu(0.5 * (x0 + x1), scale_length),
            mm_to_bu(cy, scale_length),
            mm_to_bu(cz, scale_length),
        )),
        verts=sub.verts,
    )
    tmp = bpy.data.meshes.new("_tmp_cyl")
    sub.to_mesh(tmp); sub.free()
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)


def build_hinge_base(
    col: bpy.types.Collection,
    mat_hinge: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    """Fixed hinge body in Base rear niche: bottom plate + 2 side arms + 2 outer knuckles + steel pin."""
    py, pz = PIVOT_WORLD_MM[1], PIVOT_WORLD_MM[2]
    bm = bmesh.new()
    # Lower plate inside Base niche (z = 26.60 -> 27.65 mm, well below center knuckle 28.00 mm)
    add_box_to_bm(bm, -13.60, 13.60, 12.00, 13.70, 26.60, 27.65, scale_length)
    # Two outer vertical arms supporting the outer knuckles
    add_box_to_bm(bm, -13.60, -6.40, 12.30, 13.70, 27.60, pz, scale_length)
    add_box_to_bm(bm, 6.40, 13.60, 12.30, 13.70, 27.60, pz, scale_length)
    # Two outer knuckles (r = 1.10 mm)
    add_x_cyl_to_bm(bm, -13.60, -6.40, py, pz, 1.10, 32, scale_length)
    add_x_cyl_to_bm(bm, 6.40, 13.60, py, pz, 1.10, 32, scale_length)
    # Central steel pivot pin (r = 0.55 mm)
    add_x_cyl_to_bm(bm, -13.40, 13.40, py, pz, 0.55, 24, scale_length)
    return finalize_mesh_obj("NOVA_Case_Hinge_Base", bm, col, mat_hinge, smooth=True)


def build_hinge_lid(
    col: bpy.types.Collection,
    pivot: bpy.types.Object,
    mat_hinge: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    """Mobile hinge clevis in Lid rear niche (local coords relative to PIVOT_WORLD_MM)."""
    ox, oy, oz = PIVOT_WORLD_MM
    bm = bmesh.new()
    # Upper plate inside Lid niche (world z = 30.55 -> 31.35 mm, clear of Lid niche and outer knuckles)
    add_box_to_bm(bm, -13.50 - ox, 13.50 - ox, 12.05 - oy, 13.60 - oy, 30.55 - oz, 31.35 - oz, scale_length)
    # Central arm connecting plate to central hollow knuckle (starts at z_local=0.85 mm, strictly outside 0.70 mm bore)
    add_box_to_bm(bm, -6.10 - ox, 6.10 - ox, 12.30 - oy, 13.60 - oy, 0.85, 30.60 - oz, scale_length)

    # Central hollow sleeve around (0, 0, 0) in local coords: r_out=1.10, r_in=0.70 (0.15 mm bore gap)
    segs = 32
    x0 = mm_to_bu(-6.10, scale_length)
    x1 = mm_to_bu(6.10, scale_length)
    r_out = mm_to_bu(1.10, scale_length)
    r_in = mm_to_bu(0.70, scale_length)
    ring_l_out, ring_l_in, ring_r_out, ring_r_in = [], [], [], []
    for i in range(segs):
        a = (2.0 * math.pi * i) / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_l_out.append(bm.verts.new((x0, r_out * ca, r_out * sa)))
        ring_l_in.append(bm.verts.new((x0, r_in * ca, r_in * sa)))
        ring_r_out.append(bm.verts.new((x1, r_out * ca, r_out * sa)))
        ring_r_in.append(bm.verts.new((x1, r_in * ca, r_in * sa)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ring_l_out[i], ring_l_out[j], ring_r_out[j], ring_r_out[i]))
        bm.faces.new((ring_r_in[i], ring_r_in[j], ring_l_in[j], ring_l_in[i]))
        bm.faces.new((ring_l_in[i], ring_l_in[j], ring_l_out[j], ring_l_out[i]))
        bm.faces.new((ring_r_out[i], ring_r_out[j], ring_r_in[j], ring_r_in[i]))

    obj = finalize_mesh_obj("NOVA_Case_Hinge_Lid", bm, col, mat_hinge, smooth=True)
    obj.parent = pivot
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.scale = (1.0, 1.0, 1.0)
    return obj


# ---------------------------------------------------------------------------
# Studio & Cameras
# ---------------------------------------------------------------------------
def build_studio(
    col_studio: bpy.types.Collection,
    col_cameras: bpy.types.Collection,
    mat_floor: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    # Continuous curved cyclorama floor + backdrop
    bm = bmesh.new()
    w = mm_to_bu(400.0, scale_length)
    prof_yz_mm = [
        (-280.0, 0.0), (-120.0, 0.0), (-20.0, 0.0), (80.0, 0.0), (160.0, 0.0),
        (205.0, 6.0), (240.0, 26.0), (270.0, 62.0), (290.0, 115.0), (295.0, 200.0), (295.0, 300.0),
    ]
    rows = []
    for y_mm, z_mm in prof_yz_mm:
        v_l = bm.verts.new((-w, mm_to_bu(y_mm, scale_length), mm_to_bu(z_mm, scale_length)))
        v_r = bm.verts.new((w, mm_to_bu(y_mm, scale_length), mm_to_bu(z_mm, scale_length)))
        rows.append((v_l, v_r))
    for i in range(len(rows) - 1):
        bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
    finalize_mesh_obj("Studio_Cyclorama", bm, col_studio, mat_floor, smooth=True)

    target = Vector((0.0, mm_to_bu(4.0, scale_length), mm_to_bu(29.0, scale_length)))
    lights = [
        ("Light_Key", (-220.0, -240.0, 300.0), (260.0, 180.0), 0.55, 90.0),
        ("Light_Fill", (280.0, -190.0, 160.0), (340.0, 240.0), 0.22, 110.0),
        ("Light_Rim", (-60.0, 280.0, 240.0), (280.0, 100.0), 0.55, 85.0),
        ("Light_Rear", (40.0, 260.0, 90.0), (240.0, 140.0), 0.25, 100.0),
    ]
    for lname, (lx, ly, lz), (sx, sy), energy, spread_deg in lights:
        ld = bpy.data.lights.new(name=lname, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = mm_to_bu(sx, scale_length)
        ld.size_y = mm_to_bu(sy, scale_length)
        ld.energy = energy
        ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        link_to_collection(lo, col_studio)
        lpos = Vector((mm_to_bu(lx, scale_length), mm_to_bu(ly, scale_length), mm_to_bu(lz, scale_length)))
        lo.location = lpos
        lo.rotation_euler = (target - lpos).to_track_quat("-Z", "Y").to_euler()

    cd = bpy.data.cameras.new(name="Camera_Main_3Q")
    cd.lens = 85.0
    cd.sensor_width = 36.0
    cd.clip_start = mm_to_bu(3.0, scale_length)
    cd.clip_end = mm_to_bu(50000.0, scale_length)
    co = bpy.data.objects.new(name="Camera_Main_3Q", object_data=cd)
    link_to_collection(co, col_cameras)
    cpos = Vector((mm_to_bu(195.0, scale_length), mm_to_bu(-335.0, scale_length), mm_to_bu(195.0, scale_length)))
    co.location = cpos
    co.rotation_euler = (target - cpos).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co
    return co


# ---------------------------------------------------------------------------
# Geometric & Kinematic Audit (World Space, Evaluated Meshes)
# ---------------------------------------------------------------------------
def eval_mesh_world(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph, scale_length: float):
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(eo.matrix_world)

    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)

    # Connected components for closed-volume containment testing
    visited: set[int] = set()
    comp_seeds: list[Vector] = []
    for v in bm.verts:
        if v.index in visited:
            continue
        comp_seeds.append(v.co.copy())
        stack = [v]
        while stack:
            cur = stack.pop()
            if cur.index in visited:
                continue
            visited.add(cur.index)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in visited:
                    stack.append(ov)

    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    verts = [v.co.copy() for v in bm.verts]
    tris = [[v.co.copy() for v in f.verts] for f in bm.faces]
    tri_meta = []
    for ta in tris:
        c = (ta[0] + ta[1] + ta[2]) / 3.0
        r = max((p - c).length for p in ta)
        tri_meta.append((c, r))
    bvh = BVHTree.FromBMesh(bm)

    xs = [bu_to_mm(v.x, scale_length) for v in verts]
    ys = [bu_to_mm(v.y, scale_length) for v in verts]
    zs = [bu_to_mm(v.z, scale_length) for v in verts]
    bbox_mm = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "dims": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }
    bm.free()
    eo.to_mesh_clear()
    return {
        "verts": verts,
        "tris": tris,
        "tri_meta": tri_meta,
        "bvh": bvh,
        "seeds": comp_seeds,
        "non_manifold": non_manifold,
        "bbox_mm": bbox_mm,
        "n_tris": len(tris),
    }


def seg_seg_dist(p1: Vector, p2: Vector, q1: Vector, q2: Vector) -> float:
    u = p2 - p1
    v = q2 - q1
    w = p1 - q1
    a = u.dot(u)
    b = u.dot(v)
    c = v.dot(v)
    d = u.dot(w)
    e = v.dot(w)
    denom = a * c - b * b
    eps = 1e-14
    if denom < eps:
        sn, sd = 0.0, 1.0
        tn, td = e, c
    else:
        sn, sd = (b * e - c * d), denom
        tn, td = (a * e - b * d), denom
        if sn < 0.0:
            sn, tn, td = 0.0, e, c
        elif sn > sd:
            sn, tn, td = sd, e + b, c
    if tn < 0.0:
        tn = 0.0
        if -d < 0.0:
            sn = 0.0
        elif -d > a:
            sn = sd
        else:
            sn, sd = -d, a
    elif tn > td:
        tn = td
        if (-d + b) < 0.0:
            sn = 0.0
        elif (-d + b) > a:
            sn = sd
        else:
            sn, sd = (-d + b), a
    sc = 0.0 if abs(sn) < eps else sn / sd
    tc = 0.0 if abs(tn) < eps else tn / td
    return (w + sc * u - tc * v).length


def tri_tri_dist(ta: list[Vector], tb: list[Vector]) -> float:
    best = float("inf")
    for v in ta:
        cp = closest_point_on_tri(v, tb[0], tb[1], tb[2])
        d = (v - cp).length
        if d < best:
            best = d
    for v in tb:
        cp = closest_point_on_tri(v, ta[0], ta[1], ta[2])
        d = (v - cp).length
        if d < best:
            best = d
    ea = ((ta[0], ta[1]), (ta[1], ta[2]), (ta[2], ta[0]))
    eb = ((tb[0], tb[1]), (tb[1], tb[2]), (tb[2], tb[0]))
    for a0, a1 in ea:
        for b0, b1 in eb:
            d = seg_seg_dist(a0, a1, b0, b1)
            if d < best:
                best = d
    return best


def is_point_inside_bvh(pt: Vector, bvh: BVHTree) -> bool:
    dirs = (
        Vector((1.0, 0.137, 0.293)).normalized(),
        Vector((-0.271, 1.0, 0.191)).normalized(),
        Vector((0.183, -0.311, 1.0)).normalized(),
    )
    votes = 0
    for d in dirs:
        hits = 0
        orig = pt.copy()
        for _ in range(64):
            loc, _, _, _ = bvh.ray_cast(orig, d)
            if loc is None:
                break
            hits += 1
            orig = loc + d * 1e-6
        if hits % 2 == 1:
            votes += 1
    return votes >= 2


def measure_pair(data_a: dict, data_b: dict, scale_length: float) -> dict:
    ov = data_a["bvh"].overlap(data_b["bvh"])
    if ov:
        return {"status": "OVERLAP", "dist_mm": 0.0, "overlap_pairs": len(ov), "contained": False}

    if data_a["non_manifold"] == 0 and data_b["non_manifold"] == 0:
        for seed in data_a["seeds"]:
            if is_point_inside_bvh(seed, data_b["bvh"]):
                return {"status": "CONTAINED", "dist_mm": -1.0, "overlap_pairs": 0, "contained": True}
        for seed in data_b["seeds"]:
            if is_point_inside_bvh(seed, data_a["bvh"]):
                return {"status": "CONTAINED", "dist_mm": -1.0, "overlap_pairs": 0, "contained": True}

    # Vertex-to-face upper bound
    d_vf = float("inf")
    for v in data_a["verts"]:
        _, _, _, d = data_b["bvh"].find_nearest(v)
        if d is not None and d < d_vf:
            d_vf = d
    for v in data_b["verts"]:
        _, _, _, d = data_a["bvh"].find_nearest(v)
        if d is not None and d < d_vf:
            d_vf = d

    # Edge-edge + triangle-triangle refinement via find_nearest_range (with exact triangle-inequality pruning)
    d_best = d_vf
    cand_pairs = 0
    if bu_to_mm(d_vf, scale_length) < 6.0:
        for ta, (center, rad) in zip(data_a["tris"], data_a["tri_meta"]):
            _, _, _, d_ca = data_b["bvh"].find_nearest(center)
            if d_ca is None or (d_ca - rad) >= d_best:
                continue
            hits = data_b["bvh"].find_nearest_range(center, rad + d_best + 1e-6)
            for _, _, idx_b, _ in hits:
                cb, rb = data_b["tri_meta"][idx_b]
                if ((center - cb).length - rad - rb) >= d_best:
                    continue
                cand_pairs += 1
                d_tt = tri_tri_dist(ta, data_b["tris"][idx_b])
                if d_tt < d_best:
                    d_best = d_tt

    return {
        "status": "SEPARATED",
        "dist_mm": round(bu_to_mm(d_best, scale_length), 4),
        "d_vf_mm": round(bu_to_mm(d_vf, scale_length), 4),
        "cand_pairs": cand_pairs,
        "overlap_pairs": 0,
        "contained": False,
    }


def compute_radii_mm(verts: list[Vector], p_world: Vector, u_world: Vector, scale_length: float) -> tuple[float, float]:
    r_axis_max = 0.0
    r_3d_max = 0.0
    for v in verts:
        w = v - p_world
        w_perp = w - w.dot(u_world) * u_world
        ra = w_perp.length
        r3 = w.length
        if ra > r_axis_max:
            r_axis_max = ra
        if r3 > r_3d_max:
            r_3d_max = r3
    return round(bu_to_mm(r_axis_max, scale_length), 4), round(bu_to_mm(r_3d_max, scale_length), 4)


def check_rigid_hierarchy(pivot: bpy.types.Object, children: list[bpy.types.Object], scale_length: float) -> dict:
    report = {"ok": True, "angles": {}, "children": [c.name for c in children]}
    ref_dists = None
    ref_raxis = None
    for deg in (0.0, -45.0, OPEN_ANGLE_DEG):
        pivot.rotation_euler = (math.radians(deg), 0.0, 0.0)
        bpy.context.view_layer.update()
        p_w = pivot.matrix_world.translation
        u_w = (pivot.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
        pts = [c.matrix_world @ c.data.vertices[0].co for c in children]
        dists = [(pts[0] - pts[1]).length, (pts[1] - pts[2]).length, (pts[0] - pts[2]).length]
        raxis = []
        for pt in pts:
            w = pt - p_w
            raxis.append((w - w.dot(u_w) * u_w).length)
        if ref_dists is None:
            ref_dists, ref_raxis = dists, raxis
        max_dd_mm = bu_to_mm(max(abs(a - b) for a, b in zip(dists, ref_dists)), scale_length)
        max_dr_mm = bu_to_mm(max(abs(a - b) for a, b in zip(raxis, ref_raxis)), scale_length)

        objs_info = {}
        for o in [pivot] + children:
            m3 = o.matrix_world.to_3x3()
            s = o.matrix_world.to_scale()
            det = m3.determinant()
            mtm = m3.transposed() @ m3
            ortho_err = max(abs(mtm[r][c] - (1.0 if r == c else 0.0)) for r in range(3) for c in range(3))
            scale_err = max(abs(s.x - 1.0), abs(s.y - 1.0), abs(s.z - 1.0))
            if scale_err > 1e-6 or abs(det - 1.0) > 1e-5 or ortho_err > 1e-5:
                report["ok"] = False
            objs_info[o.name] = {
                "scale": [round(s.x, 6), round(s.y, 6), round(s.z, 6)],
                "det": round(det, 6),
                "ortho_err": float(f"{ortho_err:.2e}"),
            }
        report["angles"][str(deg)] = {
            "max_rel_dist_err_mm": float(f"{max_dd_mm:.2e}"),
            "max_r_axis_err_mm": float(f"{max_dr_mm:.2e}"),
            "objects": objs_info,
        }
    return report


def run_optical_labyrinth_test(
    base_bvh: BVHTree,
    hinge_base_bvh: BVHTree,
    lid_bvh: BVHTree,
    hinge_lid_bvh: BVHTree,
    scale_length: float,
) -> dict:
    """Cast perimeter horizontal rays at joint heights into interior cavity to verify zero light leak."""
    total_rays = 0
    leaks = []
    angles_deg = list(range(0, 360, 5))
    # Add fine sampling around hinge shoulders (rear ~ 90 deg +/- 30 deg -> atan2)
    rx = CASE_W_MM * 0.5
    ry = CASE_D_MM * 0.5
    for z_mm in (28.90, 29.00, 29.10):
        for deg in angles_deg:
            rad = math.radians(deg)
            ox_mm = (rx + 5.0) * math.cos(rad)
            oy_mm = (ry + 5.0) * math.sin(rad)
            orig = Vector((mm_to_bu(ox_mm, scale_length), mm_to_bu(oy_mm, scale_length), mm_to_bu(z_mm, scale_length)))
            target = Vector((0.0, 0.0, mm_to_bu(z_mm, scale_length)))
            d = (target - orig).normalized()
            total_rays += 1

            best_dist = float("inf")
            blocker = None
            for bname, bvh in (
                ("NOVA_Case_Base", base_bvh),
                ("NOVA_Case_Hinge_Base", hinge_base_bvh),
                ("NOVA_Case_Lid", lid_bvh),
                ("NOVA_Case_Hinge_Lid", hinge_lid_bvh),
            ):
                loc, _, _, dist = bvh.ray_cast(orig, d)
                if loc is not None and dist < best_dist:
                    best_dist = dist
                    blocker = bname

            if blocker is None:
                leaks.append({"z_mm": z_mm, "deg": deg, "reason": "NO_HIT"})
            else:
                hit_pt = orig + d * best_dist
                hx = bu_to_mm(hit_pt.x, scale_length)
                hy = bu_to_mm(hit_pt.y, scale_length)
                # Verify hit happens before entering actual superellipse interior cavity (inset >= 2.15 mm)
                rx_in = rx - 2.15
                ry_in = ry - 2.15
                sup_val = (abs(hx) / rx_in) ** SUPERELLIPSE_P + (abs(hy) / ry_in) ** SUPERELLIPSE_P
                if sup_val < 1.0:
                    leaks.append({"z_mm": z_mm, "deg": deg, "hx_mm": round(hx, 2), "hy_mm": round(hy, 2), "blocker": blocker})
    return {"total_rays": total_rays, "leak_count": len(leaks), "leaks": leaks[:10]}


def run_trajectory_sweep(
    pivot: bpy.types.Object,
    base_data: dict,
    hinge_base_data: dict,
    lid_obj: bpy.types.Object,
    liner_obj: bpy.types.Object,
    hinge_lid_obj: bpy.types.Object,
    r_axis_map: dict[str, float],
    scale_length: float,
) -> dict:
    """Adaptive trajectory audit from 0 deg to -95 deg: 5 deg -> 1 deg -> 0.25 deg -> 0.10 deg."""
    pairs_spec = [
        ("NOVA_Case_Lid", lid_obj, "NOVA_Case_Base", base_data),
        ("NOVA_Case_Lid_Liner", liner_obj, "NOVA_Case_Base", base_data),
        ("NOVA_Case_Hinge_Lid", hinge_lid_obj, "NOVA_Case_Base", base_data),
        ("NOVA_Case_Hinge_Lid", hinge_lid_obj, "NOVA_Case_Hinge_Base", hinge_base_data),
    ]
    results: dict[str, dict] = {}
    cache: dict[tuple[str, float], dict] = {}

    def eval_at(angle_deg: float) -> dict[str, dict]:
        ang = round(angle_deg, 4)
        pivot.rotation_euler = (math.radians(ang), 0.0, 0.0)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        out = {}
        for mname, mobj in (("NOVA_Case_Lid", lid_obj), ("NOVA_Case_Lid_Liner", liner_obj), ("NOVA_Case_Hinge_Lid", hinge_lid_obj)):
            key = (mname, ang)
            if key not in cache:
                cache[key] = eval_mesh_world(mobj, dg, scale_length)
            out[mname] = cache[key]
        return out

    # Initial 5 deg grid
    base_angles = [float(-5 * k) for k in range(int(abs(OPEN_ANGLE_DEG) // 5) + 1)]
    if base_angles[-1] != OPEN_ANGLE_DEG:
        base_angles.append(OPEN_ANGLE_DEG)

    for mname, _, sname, sdata in pairs_spec:
        pkey = f"{mname} <-> {sname}"
        r_axis = r_axis_map[mname]
        pair_cache: dict[float, dict] = {}

        def get_m(ang: float) -> dict:
            a = round(ang, 4)
            if a not in pair_cache:
                evals = eval_at(a)
                pair_cache[a] = measure_pair(evals[mname], sdata, scale_length)
            return pair_cache[a]

        for a in base_angles:
            get_m(a)

        # Adaptive subdivision down to 0.10 deg
        for step_target in (1.0, 0.25, 0.10):
            sorted_a = sorted(pair_cache.keys(), reverse=True)  # 0.0 down to -95.0
            for idx in range(len(sorted_a) - 1):
                a0, a1 = sorted_a[idx], sorted_a[idx + 1]
                da_deg = abs(a0 - a1)
                if da_deg <= step_target + 1e-5:
                    continue
                m0, m1 = pair_cache[a0], pair_cache[a1]
                d0, d1 = m0["dist_mm"], m1["dist_mm"]
                delta_arc = 2.0 * r_axis * math.sin(math.radians(da_deg) * 0.5)
                certified = (m0["status"] == "SEPARATED" and m1["status"] == "SEPARATED" and (d0 + d1) > delta_arc)
                both_colliding = (m0["status"] != "SEPARATED" and m1["status"] != "SEPARATED")
                needs_refine = (not both_colliding) and (
                    (not certified)
                    or (min(d0, d1) < 1.0 and abs(d0 - d1) > 0.5)
                )
                if needs_refine:
                    n_sub = max(2, int(round(da_deg / step_target)))
                    for k in range(1, n_sub):
                        get_m(a0 + (a1 - a0) * (k / n_sub))

        # Final interval certification report
        sorted_a = sorted(pair_cache.keys(), reverse=True)
        intervals = []
        uncertified = []
        collisions = []
        min_dist = float("inf")
        min_angle = 0.0
        for a in sorted_a:
            m = pair_cache[a]
            if m["status"] != "SEPARATED":
                collisions.append({"angle": a, "status": m["status"], "overlap_pairs": m["overlap_pairs"]})
            if m["dist_mm"] < min_dist:
                min_dist = m["dist_mm"]
                min_angle = a

        for idx in range(len(sorted_a) - 1):
            a0, a1 = sorted_a[idx], sorted_a[idx + 1]
            da_deg = abs(a0 - a1)
            m0, m1 = pair_cache[a0], pair_cache[a1]
            d0, d1 = m0["dist_mm"], m1["dist_mm"]
            delta_arc = 2.0 * r_axis * math.sin(math.radians(da_deg) * 0.5)
            d_inf = 0.5 * (d0 + d1 - delta_arc)
            cert = (m0["status"] == "SEPARATED" and m1["status"] == "SEPARATED" and (d0 + d1) > delta_arc)
            rec = {
                "a0": a0, "a1": a1, "step_deg": round(da_deg, 4),
                "d0_mm": d0, "d1_mm": d1, "delta_arc_mm": round(delta_arc, 4),
                "d_inf_mm": round(d_inf, 4), "certified": cert,
            }
            intervals.append(rec)
            if not cert:
                uncertified.append(rec)

        results[pkey] = {
            "r_axis_mm": r_axis,
            "angles_tested_count": len(sorted_a),
            "key_angles": {str(a): pair_cache.get(a) for a in (0.0, -45.0, OPEN_ANGLE_DEG)},
            "min_dist_mm": round(min_dist, 4),
            "min_dist_angle_deg": min_angle,
            "collision_count": len(collisions),
            "collisions": collisions[:10],
            "intervals_total": len(intervals),
            "uncertified_count": len(uncertified),
            "uncertified_intervals": uncertified[:10],
        }
    return results


# ---------------------------------------------------------------------------
# Rendering & Cross-Section Diagnostics
# ---------------------------------------------------------------------------
def configure_render(scene: bpy.types.Scene) -> str:
    scene.render.engine = "CYCLES"
    device_used = "CPU"
    prefs = bpy.context.preferences
    if "cycles" not in prefs.addons:
        try:
            bpy.ops.preferences.addon_enable(module="cycles")
        except Exception:
            pass
    if "cycles" in prefs.addons:
        cp = prefs.addons["cycles"].preferences
        cp.compute_device_type = "METAL"
        cp.refresh_devices()
        metal = [d for d in cp.devices if d.type == "METAL"]
        for d in cp.devices:
            d.use = d.type == "METAL"
        if metal:
            scene.cycles.device = "GPU"
            device_used = f"METAL ({', '.join(d.name for d in metal)})"
        else:
            scene.cycles.device = "CPU"
    scene.cycles.samples = CYCLES_SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    return device_used


def render_view(
    scene: bpy.types.Scene,
    cam: bpy.types.Object,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    lens: float,
    res: tuple[int, int],
    out_path: Path,
    scale_length: float,
) -> None:
    cam.data.lens = lens
    pos = Vector((mm_to_bu(pos_mm[0], scale_length), mm_to_bu(pos_mm[1], scale_length), mm_to_bu(pos_mm[2], scale_length)))
    tgt = Vector((mm_to_bu(tgt_mm[0], scale_length), mm_to_bu(tgt_mm[1], scale_length), mm_to_bu(tgt_mm[2], scale_length)))
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def make_section_cut_x0(objs: list[bpy.types.Object], col: bpy.types.Collection, scale_length: float) -> None:
    """In-memory half-space cut at X > 0 for cross-section diagnostic renders (never saved to .blend)."""
    for o in objs:
        cbm = bmesh.new()
        bmesh.ops.create_cube(cbm, size=1.0)
        bmesh.ops.scale(cbm, vec=(mm_to_bu(80.0, scale_length), mm_to_bu(80.0, scale_length), mm_to_bu(120.0, scale_length)), verts=cbm.verts)
        bmesh.ops.translate(cbm, vec=Vector((mm_to_bu(40.0, scale_length), 0.0, mm_to_bu(25.0, scale_length))), verts=cbm.verts)
        # Transform cutter into object's local coords if parented
        inv = o.matrix_world.inverted()
        bmesh.ops.transform(cbm, matrix=inv, verts=cbm.verts)
        apply_boolean_cut(o, cbm, col, f"_sec_{o.name}", parent=o.parent)


# ---------------------------------------------------------------------------
# Main Execution
# ---------------------------------------------------------------------------
def main() -> None:
    t0 = time.perf_counter()

    base_dir = Path(__file__).resolve().parent.parent
    blend_path = base_dir / "Blender" / "NOVA_ONE_Greybox_v004_step1.blend"
    renders_dir = base_dir / "Renders"
    reports_dir = base_dir / "Reports"

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"
    scale_length = assert_units(scene)

    root_col = scene.collection
    col_case = get_or_create_collection("PRODUCT_CASE", root_col)
    col_studio = get_or_create_collection("STUDIO", root_col)
    col_cameras = get_or_create_collection("CAMERAS", root_col)

    # Strictly neutral grey clay materials
    mat_outer = make_neutral_mat("Grey_Case_Outer", 0.30, 0.42)
    mat_liner = make_neutral_mat("Grey_Case_Liner", 0.11, 0.56)
    mat_hinge_base = make_neutral_mat("Grey_Hinge_Base", 0.18, 0.45)
    mat_hinge_lid = make_neutral_mat("Grey_Hinge_Lid", 0.46, 0.40)
    mat_floor = make_neutral_mat("Grey_Studio_Floor", 0.020, 0.78)

    world = bpy.data.worlds.new(name="DarkNeutralWorld")
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs["Color"].default_value = (0.012, 0.012, 0.014, 1.0)
        bg.inputs["Strength"].default_value = 0.5
    scene.world = world

    # Pivot Empty
    pivot = bpy.data.objects.new("NOVA_Lid_Pivot", None)
    pivot.empty_display_type = "ARROWS"
    pivot.empty_display_size = mm_to_bu(5.0, scale_length)
    pivot.location = Vector((
        mm_to_bu(PIVOT_WORLD_MM[0], scale_length),
        mm_to_bu(PIVOT_WORLD_MM[1], scale_length),
        mm_to_bu(PIVOT_WORLD_MM[2], scale_length),
    ))
    pivot.scale = (1.0, 1.0, 1.0)
    link_to_collection(pivot, col_case)

    # Build Step 1 Case & Hinge Objects
    obj_base = build_case_base(col_case, mat_outer, scale_length)
    obj_lid = build_case_lid(col_case, pivot, mat_outer, scale_length)
    obj_liner = build_case_lid_liner(col_case, pivot, mat_liner, scale_length)
    obj_hinge_base = build_hinge_base(col_case, mat_hinge_base, scale_length)
    obj_hinge_lid = build_hinge_lid(col_case, pivot, mat_hinge_lid, scale_length)

    cam = build_studio(col_studio, col_cameras, mat_floor, scale_length)
    device_used = configure_render(scene)

    # --- Geometric & Kinematic Verification ---
    rigid_check = check_rigid_hierarchy(pivot, [obj_lid, obj_liner, obj_hinge_lid], scale_length)
    if not rigid_check["ok"]:
        raise RuntimeError("Non-rigid transformation detected on NOVA_Lid_Pivot hierarchy!")

    # Evaluate closed state (0 deg)
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eval_closed = {
        o.name: eval_mesh_world(o, dg, scale_length)
        for o in (obj_base, obj_lid, obj_liner, obj_hinge_base, obj_hinge_lid)
    }
    p_world = pivot.matrix_world.translation.copy()
    u_world = (pivot.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()

    r_axis_map = {}
    r_3d_map = {}
    for mname in ("NOVA_Case_Lid", "NOVA_Case_Lid_Liner", "NOVA_Case_Hinge_Lid"):
        ra, r3 = compute_radii_mm(eval_closed[mname]["verts"], p_world, u_world, scale_length)
        r_axis_map[mname] = ra
        r_3d_map[mname] = r3

    # Bottom flat seat check (verts with z <= 0.05 mm)
    seat_verts = [v for v in eval_closed["NOVA_Case_Base"]["verts"] if bu_to_mm(v.z, scale_length) <= 0.05]
    seat_dims_mm = {
        "width_x": round(bu_to_mm(max(v.x for v in seat_verts) - min(v.x for v in seat_verts), scale_length), 3),
        "depth_y": round(bu_to_mm(max(v.y for v in seat_verts) - min(v.y for v in seat_verts), scale_length), 3),
    }
    # Closed outer alignment |dX|, |dY|
    b_bb = eval_closed["NOVA_Case_Base"]["bbox_mm"]
    l_bb = eval_closed["NOVA_Case_Lid"]["bbox_mm"]
    closed_alignment_mm = {
        "dx_width": round(abs(b_bb["dims"][0] - l_bb["dims"][0]), 4),
        "dy_depth": round(abs(b_bb["dims"][1] - l_bb["dims"][1]), 4),
        "closed_total_height": round(l_bb["z"][1] - b_bb["z"][0], 4),
    }

    # Static / solidary pairs at 0 deg
    static_pairs = {
        "NOVA_Case_Lid <-> NOVA_Case_Lid_Liner": measure_pair(eval_closed["NOVA_Case_Lid"], eval_closed["NOVA_Case_Lid_Liner"], scale_length),
        "NOVA_Case_Lid <-> NOVA_Case_Hinge_Lid": measure_pair(eval_closed["NOVA_Case_Lid"], eval_closed["NOVA_Case_Hinge_Lid"], scale_length),
        "NOVA_Case_Hinge_Base <-> NOVA_Case_Base": measure_pair(eval_closed["NOVA_Case_Hinge_Base"], eval_closed["NOVA_Case_Base"], scale_length),
    }

    # Optical labyrinth check (0 deg)
    optical_test = run_optical_labyrinth_test(
        eval_closed["NOVA_Case_Base"]["bvh"],
        eval_closed["NOVA_Case_Hinge_Base"]["bvh"],
        eval_closed["NOVA_Case_Lid"]["bvh"],
        eval_closed["NOVA_Case_Hinge_Lid"]["bvh"],
        scale_length,
    )

    # Full adaptive trajectory 0 -> -95 deg
    traj_audit = run_trajectory_sweep(
        pivot,
        eval_closed["NOVA_Case_Base"],
        eval_closed["NOVA_Case_Hinge_Base"],
        obj_lid,
        obj_liner,
        obj_hinge_lid,
        r_axis_map,
        scale_length,
    )

    # Evaluate open state (-95 deg) for bbox & saving .blend
    pivot.rotation_euler = (math.radians(OPEN_ANGLE_DEG), 0.0, 0.0)
    bpy.context.view_layer.update()
    dg_open = bpy.context.evaluated_depsgraph_get()
    bbox_open = {
        o.name: eval_mesh_world(o, dg_open, scale_length)["bbox_mm"]
        for o in (obj_base, obj_lid, obj_liner, obj_hinge_base, obj_hinge_lid)
    }

    # Save intact .blend in open state (-95 deg)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # --- Render Diagnostic Views ---
    # Open state (-95 deg) views
    render_view(scene, cam, (185.0, -320.0, 185.0), (0.0, 6.0, 28.0), 85.0, RES_MAIN, renders_dir / "08_open_minus95.png", scale_length)
    render_view(scene, cam, (0.0, -145.0, 175.0), (0.0, 2.0, 22.0), 85.0, RES_DIAG, renders_dir / "07_interior_base_open.png", scale_length)

    # Closed state (0 deg) views
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    render_view(scene, cam, (165.0, -285.0, 145.0), (0.0, 0.0, 24.0), 85.0, RES_MAIN, renders_dir / "01_three_quarter_closed.png", scale_length)
    render_view(scene, cam, (0.0, -260.0, 28.0), (0.0, 0.0, 24.0), 85.0, RES_DIAG, renders_dir / "02_front_closed.png", scale_length)
    render_view(scene, cam, (260.0, 0.0, 28.0), (0.0, 0.0, 24.0), 85.0, RES_DIAG, renders_dir / "03_side_closed.png", scale_length)
    render_view(scene, cam, (0.0, 225.0, 34.0), (0.0, 0.0, 26.0), 85.0, RES_DIAG, renders_dir / "04_rear_hinge_closed.png", scale_length)

    # In-memory X=0 cross-section views (never saved to .blend)
    make_section_cut_x0([obj_base, obj_lid, obj_liner, obj_hinge_base, obj_hinge_lid], col_case, scale_length)
    bpy.context.view_layer.update()
    # Add subtle front-side fill for clear cross-section readability
    l_sec = bpy.data.lights.new(name="_SecFill", type="AREA")
    l_sec.energy = 0.25
    l_sec.size = mm_to_bu(120.0, scale_length)
    lo_sec = bpy.data.objects.new(name="_SecFill", object_data=l_sec)
    link_to_collection(lo_sec, col_studio)
    lo_sec.location = Vector((mm_to_bu(65.0, scale_length), 0.0, mm_to_bu(30.0, scale_length)))
    lo_sec.rotation_euler = (Vector((0.0, 0.0, mm_to_bu(29.0, scale_length))) - lo_sec.location).to_track_quat("-Z", "Y").to_euler()

    render_view(scene, cam, (42.0, -13.8, 29.5), (0.0, -12.5, 29.4), 85.0, RES_DIAG, renders_dir / "05_section_labyrinth_joint.png", scale_length)
    render_view(scene, cam, (42.0, 12.8, 29.5), (0.0, 12.6, 29.2), 85.0, RES_DIAG, renders_dir / "06_section_hinge.png", scale_length)

    t_total = time.perf_counter() - t0
    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)

    audit_payload = {
        "units": {
            "system": scene.unit_settings.system,
            "scale_length": scale_length,
            "length_unit": scene.unit_settings.length_unit,
        },
        "device": device_used,
        "pivot_world_mm": [round(bu_to_mm(x, scale_length), 4) for x in p_world],
        "axis_world": [round(x, 6) for x in u_world],
        "rigid_hierarchy": rigid_check,
        "radii_mm": {"R_axis": r_axis_map, "R_3D": r_3d_map},
        "seat_dims_mm": seat_dims_mm,
        "closed_alignment_mm": closed_alignment_mm,
        "bbox_closed_mm": {k: v["bbox_mm"] for k, v in eval_closed.items()},
        "bbox_open_mm": bbox_open,
        "non_manifold_edges": {k: v["non_manifold"] for k, v in eval_closed.items()},
        "tri_counts": {k: v["n_tris"] for k, v in eval_closed.items()},
        "static_pairs": static_pairs,
        "optical_labyrinth_test": optical_test,
        "trajectory_audit": traj_audit,
        "runtime_s": round(t_total, 3),
        "peak_rss_mb": round(peak_rss_mb, 2),
    }

    report_path = reports_dir / "step1_geometry_audit.json"
    report_path.write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")

    print("=== NOVA ONE v004 STEP 1 COMPLETE ===")
    print(f"BLEND_PATH: {blend_path}")
    print(f"AUDIT_JSON: {report_path}")
    print(f"DEVICE: {device_used}")
    print(f"SEAT_DIMS_MM: {seat_dims_mm}")
    print(f"CLOSED_ALIGNMENT_MM: {closed_alignment_mm}")
    print(f"R_AXIS_MM: {r_axis_map}")
    print(f"R_3D_MM: {r_3d_map}")
    print(f"OPTICAL_TEST: {optical_test}")
    for k, v in traj_audit.items():
        print(
            f"TRAJ [{k}]: min={v['min_dist_mm']}mm@{v['min_dist_angle_deg']}deg "
            f"collisions={v['collision_count']} uncertified={v['uncertified_count']}/{v['intervals_total']}"
        )
    print(f"RUNTIME_S: {t_total:.3f} | PEAK_RSS_MB: {peak_rss_mb:.2f}")


if __name__ == "__main__":
    main()
