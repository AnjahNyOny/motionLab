"""
NOVA ONE A2 v2 — Greybox Blender Geometry Builders (Option B / Canule B1 / TIP_FREE)
Version: 1.0.0

Strict Conventions:
- Units: METRIC, scale_length = 1.0, length_unit = MILLIMETERS (1 BU = 1000 mm).
- Right earbud local origin: Origin_R_world = (+23.50, +0.50, +9.50) mm, rot=(0,0,0), scale=(1,1,1).
- Left earbud local origin:  Origin_L_world = (-23.50, +0.50, +9.50) mm, rot=(0,0,0), scale=(1,1,1).
- Left earbud built via true geometric mirror (X -> -X, reversed face winding, recalculated normals),
  independent mesh data-blocks, scale = (1, 1, 1), det = +1.0.
"""

from __future__ import annotations

import math
from typing import Any

import bmesh
import bpy
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Specification Constants (millimeters)
# ---------------------------------------------------------------------------
ORIGIN_R_WORLD_MM = (23.50, 0.50, 9.50)
ORIGIN_L_WORLD_MM = (-23.50, 0.50, 9.50)

# Earbud Body A2 v2 nominal dimensions (Right local frame)
BODY_TOTAL_H_MM = 31.00
HEAD_DX_MM = 12.80      # X_loc in [-12.80, 0.00]
HEAD_DY_MM = 15.00      # Y_loc in [-7.50, +7.50]
HEAD_DZ_MM = 14.00      # Z_loc in [17.00, 31.00]
STEM_LEN_MM = 17.00     # Z_loc in [0.00, 17.00]

# Horizontal Micro-vent A1 (rear +Y face of head)
VENT_X_CENTER_MM = -6.40
VENT_Z_CENTER_MM = 25.20
VENT_WIDTH_MM = 3.20
VENT_HEIGHT_MM = 0.65
VENT_DEPTH_MM = 0.45

# Nozzle Option B / Configuration B1 (Right local frame)
P_NOZZLE_LOC_R_MM = (-12.70, -0.70, 22.30)
NOZZLE_AZ_DEG = 10.0    # towards -Y
NOZZLE_EL_DEG = -12.0   # towards -Z

NOZZLE_L_MM = 3.60
NOZZLE_R_SHAFT_MM = 2.25     # Ø 4.50 mm
NOZZLE_R_FLANGE_MM = 2.45    # Ø 4.90 mm
NOZZLE_R_FILLET_MM = 0.08
NOZZLE_R_BORE_MM = 1.40      # Ø 2.80 mm internal acoustic bore
NOZZLE_ROOT_MIN_S_MM = -1.00 # Embedded inside head to avoid curved-shell gap

# Tip TIP_FREE (Option B circular)
TIP_S0_MM = 1.00
TIP_S1_MM = 8.30
TIP_L_MM = 7.30
TIP_T_PEAK = 0.30
TIP_S_PEAK_MM = TIP_S0_MM + TIP_T_PEAK * TIP_L_MM  # 3.190 mm
TIP_R_LIP_MM = 5.10
TIP_R_MAX_MM = 5.60          # Ø 11.20 mm
TIP_R_NOSE_MM = 2.75         # Ø 5.50 mm
TIP_R_BORE_MM = 2.05         # Ø 4.10 mm
TIP_R_CORE_EXT_MM = 2.90     # Ø 5.80 mm (wall 0.85 mm)
TIP_WALL_BELL_MM = 0.70
TIP_R_TORUS_MM = 0.35
TIP_S_TORUS_CENTER_MM = 7.95
TIP_S_CORE_START_MM = 1.40

REVOLVE_SEGS = 64
BODY_RING_SEGS = 64


# ---------------------------------------------------------------------------
# Unit & Math Helpers
# ---------------------------------------------------------------------------
def assert_units(scene: bpy.types.Scene) -> float:
    us = scene.unit_settings
    if us.system != "METRIC":
        raise RuntimeError(f"Expected METRIC unit system, got {us.system!r}")
    if abs(us.scale_length - 1.0) > 1e-9:
        raise RuntimeError(f"Expected scale_length == 1.0, got {us.scale_length}")
    if us.length_unit != "MILLIMETERS":
        raise RuntimeError(f"Expected MILLIMETERS display unit, got {us.length_unit!r}")
    return us.scale_length


def mm_to_bu(mm: float, scale_length: float = 1.0) -> float:
    return mm / (scale_length * 1000.0)


def bu_to_mm(bu: float, scale_length: float = 1.0) -> float:
    return bu * scale_length * 1000.0


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(e0: float, e1: float, x: float) -> float:
    if abs(e1 - e0) < 1e-12:
        return 0.0 if x < e0 else 1.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def smootherstep(e0: float, e1: float, x: float) -> float:
    if abs(e1 - e0) < 1e-12:
        return 0.0 if x < e0 else 1.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def smin(a: float, b: float, k: float) -> float:
    if k <= 1e-12:
        return min(a, b)
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def smax(a: float, b: float, k: float) -> float:
    return -smin(-a, -b, k)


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


# ---------------------------------------------------------------------------
# Nozzle Orthonormal Coordinate Frames (det = +1.0 for both R and L)
# ---------------------------------------------------------------------------
def nozzle_axis_r() -> Vector:
    az = math.radians(NOZZLE_AZ_DEG)
    el = math.radians(NOZZLE_EL_DEG)
    return Vector((
        -math.cos(el) * math.cos(az),
        -math.cos(el) * math.sin(az),
        math.sin(el),
    )).normalized()


def nozzle_basis_matrices() -> tuple[Matrix, Matrix]:
    """Return proper right-handed 4x4 rotation matrices (det = +1) for Right and Left nozzles.

    Local +Z = nozzle axis u. Left basis ensures exact X -> -X discrete ring symmetry
    for even REVOLVE_SEGS while maintaining det = +1.0.
    """
    ez_r = nozzle_axis_r()
    ex_r = Vector((0.0, 0.0, 1.0)).cross(ez_r).normalized()
    ey_r = ez_r.cross(ex_r).normalized()

    rot_r = Matrix((
        (ex_r.x, ey_r.x, ez_r.x, 0.0),
        (ex_r.y, ey_r.y, ez_r.y, 0.0),
        (ex_r.z, ey_r.z, ez_r.z, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    ))

    ez_l = Vector((-ez_r.x, ez_r.y, ez_r.z)).normalized()
    ey_l = Vector((-ey_r.x, ey_r.y, ey_r.z)).normalized()
    ex_l = ey_l.cross(ez_l).normalized()

    rot_l = Matrix((
        (ex_l.x, ey_l.x, ez_l.x, 0.0),
        (ex_l.y, ey_l.y, ez_l.y, 0.0),
        (ex_l.z, ey_l.z, ez_l.z, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    ))
    return rot_r, rot_l


# ---------------------------------------------------------------------------
# True Geometric Mirror (X -> -X, reversed winding, recalculated normals)
# ---------------------------------------------------------------------------
def mirror_bmesh_x(bm_src: bmesh.types.BMesh) -> bmesh.types.BMesh:
    """Create an independent geometric X-mirrored copy with consistent outward normals."""
    bm_dst = bmesh.new()
    bm_src.verts.ensure_lookup_table()
    vert_map: dict[int, bmesh.types.BMVert] = {}
    for v in bm_src.verts:
        vert_map[v.index] = bm_dst.verts.new((-v.co.x, v.co.y, v.co.z))
    for f in bm_src.faces:
        new_vs = [vert_map[v.index] for v in reversed(f.verts)]
        bm_dst.faces.new(new_vs)
    bmesh.ops.recalc_face_normals(bm_dst, faces=bm_dst.faces)
    if bm_dst.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm_dst, faces=bm_dst.faces)
    return bm_dst


def finalize_mesh_obj(
    name: str,
    bm: bmesh.types.BMesh,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    location_mm: tuple[float, float, float] = (0.0, 0.0, 0.0),
    scale_length: float = 1.0,
    smooth: bool = True,
) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector((
        mm_to_bu(location_mm[0], scale_length),
        mm_to_bu(location_mm[1], scale_length),
        mm_to_bu(location_mm[2], scale_length),
    ))
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    link_to_collection(obj, col)
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# A2 v2 Earbud Body Parametric Definition (Right Local Frame mm)
# ---------------------------------------------------------------------------
def _stem_dx_dy(z: float) -> tuple[float, float]:
    """Smooth stem width (dx along X) and depth (dy along Y) for z >= 1.40 mm."""
    t = max(0.0, min(1.25, (z - 1.40) / (17.00 - 1.40)))
    dx = 4.30 + 1.28 * t + 0.02 * t * t
    dy = 5.00 + 1.98 * t + 0.42 * t * t
    return dx, dy


def body_section_params(z: float) -> dict[str, float]:
    """C2-smooth cross-section parameters for NOVA ONE A2 v2 Right earbud body."""
    z = max(0.0, min(31.0, z))

    if z <= 1.40:
        u_d = max(0.0, (1.40 - z) / 1.40)
        p_d = 2.15
        s = (max(0.0, 1.0 - u_d ** p_d)) ** (1.0 / p_d)
        dx0, dy0 = 4.30, 5.00
        cx0 = -0.5 * dx0
        dx = dx0 * s
        dy = dy0 * s
        x_in = cx0 - 0.5 * dx
        x_out = cx0 + 0.5 * dx
        ry = 0.5 * dy
        p_sec = 2.60
        w_facet = 0.74 * ry
        facet_strength = smootherstep(0.65, 1.40, z)
    elif z <= 24.00:
        dx_st, dy_st = _stem_dx_dy(min(z, 17.0))
        if z > 17.0:
            dz_ext = z - 17.0
            dx_st = 5.60 + 0.20 * dz_ext
            dy_st = 7.40 + 0.30 * dz_ext

        if z > 17.0:
            u_h = max(0.0, (24.0 - z) / 7.0)
            s_h = (max(0.0, 1.0 - u_h ** 2.15)) ** (1.0 / 2.15)
            dx_hd = 12.80 * s_h
            dy_hd = 15.00 * s_h
        else:
            dx_hd = 0.0
            dy_hd = 0.0

        t_x = smootherstep(15.2, 23.6, z)
        t_y = smootherstep(14.8, 23.6, z)

        dx_blend = smax(dx_st, dx_hd, 1.65)
        dy_blend = smax(dy_st, dy_hd, 1.65)

        flare_x = lerp(dx_st, dx_blend, smootherstep(15.6, 19.2, z))
        flare_y = lerp(dy_st, dy_blend, smootherstep(15.4, 19.0, z))

        dx = min(12.80, max(dx_st, flare_x))
        dy = min(15.00, max(dy_st, flare_y))
        x_out = 0.0
        x_in = -dx
        ry = 0.5 * dy
        p_sec = lerp(2.60, 2.20, t_x)

        w_stem = 0.74 * (0.5 * dy_st)
        w_head = min(5.10, 0.68 * ry)
        w_facet = lerp(w_stem, w_head, t_y)
        facet_strength = 1.0
    else:
        u_t = min(1.0, (z - 24.0) / 7.0)
        p_top = 2.25
        s_top = (max(0.0, 1.0 - u_t ** p_top)) ** (1.0 / p_top)
        ry = 7.50 * s_top

        cx_crown = lerp(-6.40, -5.00, u_t ** 1.65)
        rx_crown = 6.40 * s_top
        x_in = max(-12.80, cx_crown - rx_crown)
        x_out_raw = cx_crown + rx_crown
        x_out = min(0.0, smin(0.0, x_out_raw, 0.35))
        if x_out <= x_in + 1e-4:
            mid = 0.5 * (x_in + x_out)
            x_in = mid - 5e-5
            x_out = mid + 5e-5
        p_sec = 2.20
        w_facet = min(5.10 * s_top, 0.68 * ry)
        facet_strength = 1.0 - smootherstep(27.8, 30.2, z)

    return {
        "x_in": x_in,
        "x_out": x_out,
        "ry": ry,
        "p": p_sec,
        "w_facet": w_facet,
        "facet_strength": facet_strength,
    }


def eval_body_ring_point(phi: float, z: float, params: dict[str, float]) -> tuple[float, float]:
    """Evaluate (x_mm, y_mm) on the body cross-section at angle phi (0 = +X outer center, pi = -X inner)."""
    x_in = params["x_in"]
    x_out = params["x_out"]
    ry = params["ry"]
    p = params["p"]
    w_f = params["w_facet"]
    f_str = params["facet_strength"]

    if ry < 1e-5 or (x_out - x_in) < 1e-5:
        return (0.5 * (x_in + x_out), 0.0)

    cx = 0.5 * (x_in + x_out)
    rx = 0.5 * (x_out - x_in)

    c = math.cos(phi)
    s = math.sin(phi)
    denom = (abs(c) ** p + abs(s) ** p) ** (1.0 / p)
    nx = c / denom
    ny = s / denom

    x = cx + rx * nx
    y = ry * ny

    if f_str > 1e-4 and c > 0.0 and w_f > 0.25:
        ay = abs(y)
        r_ridge = lerp(0.55, 1.00, smootherstep(14.0, 24.0, z))
        slope_tan = math.tan(math.radians(6.5))

        x_facet_plane = x_out - slope_tan * (math.sqrt(y * y + r_ridge * r_ridge) - r_ridge)

        u_lat = ay / max(w_f, 1e-4)
        w_blend = (1.0 - smootherstep(0.84, 1.18, u_lat)) * smoothstep(0.05, 0.38, c) * f_str
        x_blended = lerp(x, x_facet_plane, w_blend)

        shoulder_band = math.exp(-((u_lat - 1.02) / 0.16) ** 2) * smoothstep(0.15, 0.55, c) * f_str
        shoulder_inset = 0.22 * lerp(0.45, 1.0, smootherstep(15.0, 23.0, z))
        x_blended -= shoulder_inset * shoulder_band

        x = max(x_in + 0.2, min(x_out, x_blended))

        if x > -1.85 and abs(y) > 6.45:
            guard_t = smoothstep(-1.85, -1.20, x)
            y = math.copysign(min(abs(y), lerp(abs(y), 6.45, guard_t)), y)

    return (x, y)


def _body_z_levels() -> list[float]:
    """Curvature-adaptive Z rings from 0.22 mm to 30.80 mm (quad caps finish exact 0.00 and 31.00 mm)."""
    return [
        0.22, 0.48, 0.82, 1.14, 1.40,
        2.10, 3.20, 4.50, 6.00, 7.50, 8.50, 10.00, 11.50, 13.00, 14.20,
        15.10, 15.90, 16.50, 17.00, 17.55, 18.15, 18.80, 19.50, 20.25, 21.05, 21.90, 22.80,
        23.55, 24.00, 24.52, 24.75, 24.875, 25.0375, 25.20, 25.3625, 25.525, 25.68, 25.95,
        26.55, 27.20, 27.85, 28.45, 29.00, 29.50, 29.95, 30.32, 30.60, 30.80,
    ]


def _add_body_quad_cap(
    bm: bmesh.types.BMesh,
    ring_verts: list[bmesh.types.BMVert],
    z_ring: float,
    z_apex: float,
    flip: bool,
    scale_length: float,
) -> None:
    """Close a 64-vertex ring with a clean all-quad grid cap (zero poles on visible crown/tip)."""
    n = len(ring_verts)
    assert n % 4 == 0, "Ring vertex count must be divisible by 4 for quad grid cap"
    nx = n // 4
    ny = n // 4
    offset = nx // 2
    bverts = [ring_verts[(i + offset) % n] for i in range(n)]

    grid: dict[tuple[int, int], bmesh.types.BMVert] = {}
    idx = 0
    for k in range(nx):
        grid[(nx - k, ny)] = bverts[idx]; idx += 1
    for k in range(ny):
        grid[(0, ny - k)] = bverts[idx]; idx += 1
    for k in range(nx):
        grid[(k, 0)] = bverts[idx]; idx += 1
    for k in range(ny):
        grid[(nx, k)] = bverts[idx]; idx += 1

    ring_pts_mm = [
        Vector((bu_to_mm(v.co.x, scale_length), bu_to_mm(v.co.y, scale_length), bu_to_mm(v.co.z, scale_length)))
        for v in ring_verts
    ]
    cx_mm = 0.5 * (min(p.x for p in ring_pts_mm) + max(p.x for p in ring_pts_mm))
    cy_mm = 0.5 * (min(p.y for p in ring_pts_mm) + max(p.y for p in ring_pts_mm))
    rx_mm = 0.5 * (max(p.x for p in ring_pts_mm) - min(p.x for p in ring_pts_mm))
    ry_mm = 0.5 * (max(p.y for p in ring_pts_mm) - min(p.y for p in ring_pts_mm))

    for i in range(1, nx):
        u = i / nx
        for j in range(1, ny):
            v = j / ny
            p_b = grid[(i, 0)].co
            p_t = grid[(i, ny)].co
            p_l = grid[(0, j)].co
            p_r = grid[(nx, j)].co
            p_00 = grid[(0, 0)].co
            p_10 = grid[(nx, 0)].co
            p_01 = grid[(0, ny)].co
            p_11 = grid[(nx, ny)].co

            xy_coons = (
                (1.0 - v) * p_b + v * p_t
                + (1.0 - u) * p_l + u * p_r
                - (1.0 - u) * (1.0 - v) * p_00
                - u * (1.0 - v) * p_10
                - (1.0 - u) * v * p_01
                - u * v * p_11
            )
            x_mm = bu_to_mm(xy_coons.x, scale_length)
            y_mm = bu_to_mm(xy_coons.y, scale_length)

            dx_n = (x_mm - cx_mm) / max(rx_mm, 1e-4)
            dy_n = (y_mm - cy_mm) / max(ry_mm, 1e-4)
            r2 = min(1.0, dx_n * dx_n + dy_n * dy_n)
            dome = math.sqrt(max(0.0, 1.0 - r2))
            z_mm = z_ring + (z_apex - z_ring) * dome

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


def _sculpt_horizontal_micro_vent_a1(
    bm: bmesh.types.BMesh,
    scale_length: float,
) -> dict[str, Any]:
    """Create the horizontal A1 micro-vent (3.20 x 0.65 x 0.45 mm) on the rear (+Y) head face."""
    half_w = 0.5 * VENT_WIDTH_MM
    half_h = 0.5 * VENT_HEIGHT_MM
    x0 = VENT_X_CENTER_MM - half_w
    x1 = VENT_X_CENTER_MM + half_w
    z0 = VENT_Z_CENTER_MM - half_h
    z1 = VENT_Z_CENTER_MM + half_h

    vent_faces: list[bmesh.types.BMFace] = []
    for f in bm.faces:
        c = f.calc_center_median()
        cx = bu_to_mm(c.x, scale_length)
        cy = bu_to_mm(c.y, scale_length)
        cz = bu_to_mm(c.z, scale_length)
        if cy > 5.0 and (x0 - 0.15) <= cx <= (x1 + 0.15) and (z0 - 0.01) <= cz <= (z1 + 0.01):
            vent_faces.append(f)

    if not vent_faces:
        raise RuntimeError("Failed to locate rear (+Y) quad patch for horizontal micro-vent A1!")

    vent_face_set = set(vent_faces)
    boundary_verts: set[bmesh.types.BMVert] = set()
    for f in vent_faces:
        for e in f.edges:
            if any(lf not in vent_face_set for lf in e.link_faces):
                boundary_verts.add(e.verts[0])
                boundary_verts.add(e.verts[1])

    r_pill = half_h
    for v in boundary_verts:
        vx = bu_to_mm(v.co.x, scale_length)
        vz = bu_to_mm(v.co.z, scale_length)
        vx_c = max(x0, min(x1, vx))
        vz_c = max(z0, min(z1, vz))
        dx_end = abs(vx_c - VENT_X_CENTER_MM) - (half_w - r_pill)
        if dx_end > 0.0:
            dz_rel = vz_c - VENT_Z_CENTER_MM
            d_rad = math.hypot(dx_end, dz_rel)
            if d_rad > r_pill:
                sc = r_pill / d_rad
                vx_c = VENT_X_CENTER_MM + math.copysign((half_w - r_pill) + dx_end * sc, vx_c - VENT_X_CENTER_MM)
                vz_c = VENT_Z_CENTER_MM + dz_rel * sc
        v.co.x = mm_to_bu(vx_c, scale_length)
        v.co.z = mm_to_bu(vz_c, scale_length)

    bmesh.ops.inset_region(
        bm,
        faces=vent_faces,
        thickness=mm_to_bu(0.06, scale_length),
        depth=mm_to_bu(-0.05, scale_length),
        use_boundary=True,
        use_even_offset=True,
        use_interpolate=True,
        use_relative_offset=False,
    )

    # Second inset with tiny border & full inward depth avoids extrude/delete manifold artifacts
    bmesh.ops.inset_region(
        bm,
        faces=vent_faces,
        thickness=mm_to_bu(0.015, scale_length),
        depth=mm_to_bu(-(VENT_DEPTH_MM - 0.05), scale_length),
        use_boundary=True,
        use_even_offset=True,
        use_interpolate=True,
        use_relative_offset=False,
    )

    floor_verts = list({v for f in vent_faces for v in f.verts})
    xs = [bu_to_mm(v.co.x, scale_length) for v in floor_verts]
    ys = [bu_to_mm(v.co.y, scale_length) for v in floor_verts]
    zs = [bu_to_mm(v.co.z, scale_length) for v in floor_verts]
    return {
        "width_x_mm": round(max(xs) - min(xs), 4),
        "height_z_mm": round(max(zs) - min(zs), 4),
        "floor_y_range_mm": [round(min(ys), 4), round(max(ys), 4)],
        "nominal_depth_mm": VENT_DEPTH_MM,
        "center_xz_mm": [round(0.5 * (min(xs) + max(xs)), 4), round(0.5 * (min(zs) + max(zs)), 4)],
        "recess_faces": len(vent_faces),
    }


def build_earbud_body_bmesh_r(scale_length: float) -> tuple[bmesh.types.BMesh, dict[str, Any]]:
    """Construct Right earbud body A2 v2 in local coordinates (Origin_R_world)."""
    z_levels = _body_z_levels()
    bm = bmesh.new()
    bm_rings: list[list[bmesh.types.BMVert]] = []

    for z_mm in z_levels:
        params = body_section_params(z_mm)
        ring: list[bmesh.types.BMVert] = []
        for k in range(BODY_RING_SEGS):
            phi = (2.0 * math.pi * k) / BODY_RING_SEGS
            x_mm, y_mm = eval_body_ring_point(phi, z_mm, params)
            ring.append(bm.verts.new((
                mm_to_bu(x_mm, scale_length),
                mm_to_bu(y_mm, scale_length),
                mm_to_bu(z_mm, scale_length),
            )))
        bm_rings.append(ring)

    n = BODY_RING_SEGS
    for r_i in range(len(bm_rings) - 1):
        r0, r1 = bm_rings[r_i], bm_rings[r_i + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    _add_body_quad_cap(bm, bm_rings[0], z_levels[0], 0.000, flip=True, scale_length=scale_length)
    _add_body_quad_cap(bm, bm_rings[-1], z_levels[-1], BODY_TOTAL_H_MM, flip=False, scale_length=scale_length)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    vent_info = _sculpt_horizontal_micro_vent_a1(bm, scale_length)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, vent_info


# ---------------------------------------------------------------------------
# Option B / Configuration B1 Circular Nozzle Builder
# ---------------------------------------------------------------------------
def b1_nozzle_profile_mm() -> tuple[list[tuple[float, float]], dict[str, Any]]:
    """Exact mathematical Option B / B1 meridian profile (s_mm, r_mm) with R=0.08 mm tangent arcs."""
    r_sh = NOZZLE_R_SHAFT_MM
    r_fl = NOZZLE_R_FLANGE_MM
    R = NOZZLE_R_FILLET_MM
    r_bore = NOZZLE_R_BORE_MM

    t45 = R * math.tan(math.radians(22.5))
    t30 = R * math.tan(math.radians(15.0))

    s1_c = 2.50 - t45
    r1_c = r_sh + R
    arc1 = [
        (s1_c + R * math.cos(math.radians(a)), r1_c + R * math.sin(math.radians(a)))
        for a in (-90.0, -78.75, -67.5, -56.25, -45.0)
    ]

    s2_c = 2.70 + t45
    r2_c = r_fl - R
    arc2 = [
        (s2_c + R * math.cos(math.radians(a)), r2_c + R * math.sin(math.radians(a)))
        for a in (135.0, 123.75, 112.5, 101.25, 90.0)
    ]

    s3_c = 3.25 - t30
    r3_c = r_fl - R
    arc3 = [
        (s3_c + R * math.cos(math.radians(a)), r3_c + R * math.sin(math.radians(a)))
        for a in (90.0, 82.5, 75.0, 67.5, 60.0)
    ]

    s4_c = NOZZLE_L_MM - R
    r_line_at_s4c = r_fl - (s4_c - 3.25) * math.tan(math.radians(30.0))
    r4_c = r_line_at_s4c - R / math.cos(math.radians(30.0))
    arc4 = [
        (s4_c + R * math.cos(math.radians(a)), r4_c + R * math.sin(math.radians(a)))
        for a in (60.0, 45.0, 30.0, 15.0, 0.0)
    ]

    arc_bore = [
        (NOZZLE_L_MM - R + R * math.cos(math.radians(a)), r_bore + R - R * math.sin(math.radians(a)))
        for a in (0.0, 30.0, 60.0, 90.0)
    ]

    pts: list[tuple[float, float]] = [
        (NOZZLE_ROOT_MIN_S_MM, 0.0),
        (NOZZLE_ROOT_MIN_S_MM, 2.10),
        (-0.60, r_sh),
        (0.00, r_sh),
        (0.70, r_sh),
        (1.40, r_sh),
        (1.95, r_sh),
    ]
    pts.extend(arc1)
    pts.extend(arc2)
    pts.append((0.5 * (arc2[-1][0] + arc3[0][0]), r_fl))
    pts.extend(arc3)
    pts.extend(arc4)
    pts.extend(arc_bore)
    pts.append((2.20, r_bore))
    pts.append((0.80, r_bore))
    pts.append((0.80, 0.0))

    ramp45_angle = math.degrees(math.atan2(arc2[0][1] - arc1[-1][1], arc2[0][0] - arc1[-1][0]))
    ramp30_angle = math.degrees(math.atan2(arc3[-1][1] - arc4[0][1], arc4[0][0] - arc3[-1][0]))
    meta = {
        "D_shaft_mm": 2.0 * r_sh,
        "D_flange_mm": 2.0 * r_fl,
        "L_exposed_mm": NOZZLE_L_MM,
        "L_embedded_root_mm": abs(NOZZLE_ROOT_MIN_S_MM),
        "R_fillet_mm": R,
        "rear_shoulder_530_excluded": True,
        "rear_shaft_flat_s_mm": [0.0, round(arc1[0][0], 6)],
        "rear_ramp_45_tangent_s_mm": [round(arc1[-1][0], 6), round(arc2[0][0], 6)],
        "rear_ramp_angle_deg": round(ramp45_angle, 4),
        "plateau_nominal_s_mm": [2.70, 3.25],
        "plateau_flat_s_mm": [round(arc2[-1][0], 6), round(arc3[0][0], 6)],
        "plateau_flat_len_mm": round(arc3[0][0] - arc2[-1][0], 6),
        "front_ramp_30_tangent_s_mm": [round(arc3[-1][0], 6), round(arc4[0][0], 6)],
        "front_ramp_angle_deg": round(ramp30_angle, 4),
        "front_face_s_mm": round(arc4[-1][0], 6),
        "front_face_outer_r_mm": round(arc4[-1][1], 6),
        "acoustic_bore_D_mm": 2.0 * r_bore,
    }
    return pts, meta


def build_nozzle_bmesh(scale_length: float) -> tuple[bmesh.types.BMesh, dict[str, Any]]:
    """Build circular Option B / B1 nozzle in nozzle local frame (+Z = s axis)."""
    profile, meta = b1_nozzle_profile_mm()
    bm = bmesh.new()
    rings: list[list[bmesh.types.BMVert]] = []

    for s_mm, r_mm in profile:
        if r_mm <= 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, mm_to_bu(s_mm, scale_length)))])
        else:
            ring = []
            for k in range(REVOLVE_SEGS):
                a = (2.0 * math.pi * k) / REVOLVE_SEGS
                ring.append(bm.verts.new((
                    mm_to_bu(r_mm * math.cos(a), scale_length),
                    mm_to_bu(r_mm * math.sin(a), scale_length),
                    mm_to_bu(s_mm, scale_length),
                )))
            rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r0) == 1:
            c = r0[0]
            for k in range(REVOLVE_SEGS):
                kn = (k + 1) % REVOLVE_SEGS
                bm.faces.new((c, r1[kn], r1[k]))
        elif len(r1) == 1:
            c = r1[0]
            for k in range(REVOLVE_SEGS):
                kn = (k + 1) % REVOLVE_SEGS
                bm.faces.new((r0[k], r0[kn], c))
        else:
            for k in range(REVOLVE_SEGS):
                kn = (k + 1) % REVOLVE_SEGS
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm, meta


# ---------------------------------------------------------------------------
# TIP_FREE Circular Silicone Ear Tip Builder (100% All-Quad Toroidal Manifold)
# ---------------------------------------------------------------------------
def _tip_outer_r(s: float) -> float:
    """Exact A2 v2 Option B outer bell radius R_ext(s) for s in [1.00, 7.95] mm."""
    if s <= TIP_S_PEAK_MM:
        t = max(0.0, (s - TIP_S0_MM) / TIP_L_MM)
        return TIP_R_LIP_MM + (TIP_R_MAX_MM - TIP_R_LIP_MM) * math.sin(0.5 * math.pi * (t / TIP_T_PEAK))
    u = max(0.0, min(1.0, (s - TIP_S_PEAK_MM) / (TIP_S_TORUS_CENTER_MM - TIP_S_PEAK_MM)))
    return TIP_R_NOSE_MM + (TIP_R_MAX_MM - TIP_R_NOSE_MM) * ((1.0 - u ** 1.80) ** (1.0 / 1.80))


def _tip_core_ext_r(s: float) -> float:
    """Free silicone core outer radius: 2.90 mm on [1.40, 3.60], smooth cone -> 2.75 mm on [3.60, 6.00]."""
    if s <= 3.60:
        return TIP_R_CORE_EXT_MM
    if s >= 6.00:
        return TIP_R_NOSE_MM
    t = (s - 3.60) / (6.00 - 3.60)
    return lerp(TIP_R_CORE_EXT_MM, TIP_R_NOSE_MM, t)


def tip_free_profile_mm() -> tuple[list[tuple[float, float, str]], dict[str, Any]]:
    """Build closed toroidal meridian loop (s_mm, r_mm, zone_label) for TIP_FREE."""
    pts: list[tuple[float, float, str]] = []

    bore_s = [1.48, 1.80, 2.20, 2.50, 2.70, 3.00, 3.25, 3.60, 3.65, 4.20, 4.90, 5.60, 6.30, 7.10, 7.60, 7.95]
    for s in bore_s:
        pts.append((s, TIP_R_BORE_MM, "inner_bore"))

    n_tor = 10
    for k in range(1, n_tor + 1):
        ang = -0.5 * math.pi + math.pi * (k / n_tor)
        s_t = TIP_S_TORUS_CENTER_MM + TIP_R_TORUS_MM * math.cos(ang)
        r_t = 2.40 + TIP_R_TORUS_MM * math.sin(ang)
        pts.append((s_t, r_t, "bell"))

    dome_s = [
        7.82, 7.62, 7.35, 7.00, 6.55, 6.05, 5.50, 4.90, 4.30, 3.75, 3.19,
        2.75, 2.30, 1.85, 1.40, 1.35,
    ]
    for s in dome_s:
        pts.append((s, _tip_outer_r(s), "bell"))

    r_outer_135 = _tip_outer_r(1.35)
    r_bead_c = r_outer_135 - 0.35
    s_bead_c = 1.35
    for deg in (112.5, 135.0, 157.5, 180.0, 202.5, 225.0, 247.5, 270.0):
        rad = math.radians(deg)
        pts.append((s_bead_c + 0.35 * math.cos(rad), r_bead_c + 0.35 * math.sin(rad), "bell"))

    inner_bell_pts: list[tuple[float, float]] = []
    s_samples = [1.40, 1.85, 2.30, 2.75, 3.19, 3.75, 4.30, 4.90, 5.50, 6.00, 6.45, 6.85, 7.20]
    ds = 1e-4
    for s in s_samples:
        r0 = _tip_outer_r(s)
        dr_ds = (_tip_outer_r(min(7.949, s + ds)) - _tip_outer_r(max(1.001, s - ds))) / (
            min(7.949, s + ds) - max(1.001, s - ds)
        )
        norm = math.hypot(dr_ds, 1.0)
        n_s = dr_ds / norm
        n_r = -1.0 / norm
        si = s + TIP_WALL_BELL_MM * n_s
        ri = r0 + TIP_WALL_BELL_MM * n_r
        if ri >= TIP_R_NOSE_MM + 0.55:
            inner_bell_pts.append((si, ri))

    last_s = 1.35
    for si, ri in inner_bell_pts:
        if si > last_s + 0.05:
            pts.append((si, ri, "bell"))
            last_s = si

    s_join_top, r_join_top = pts[-1][0], pts[-1][1]
    s_core_join = min(6.00, s_join_top - 0.15)
    for k in range(1, 5):
        t = k / 5.0
        ang = 0.5 * math.pi * t
        s_b = lerp(s_join_top, s_core_join, 1.0 - math.cos(ang))
        r_b = lerp(r_join_top, TIP_R_NOSE_MM, math.sin(ang))
        pts.append((s_b, r_b, "bell"))

    core_ext_s = [6.00, 5.40, 4.80, 4.20, 3.60, 3.25, 2.70, 2.20, 1.80, 1.48]
    for s in core_ext_s:
        pts.append((s, _tip_core_ext_r(s), "core_exterior"))

    pts.append((1.4234, 2.8766, "core_exterior"))
    pts.append((1.4000, 2.8200, "core_exterior"))
    pts.append((1.4000, 2.5500, "inner_bore"))
    pts.append((1.4000, 2.1300, "inner_bore"))
    pts.append((1.4234, 2.0734, "inner_bore"))

    meta = {
        "s_min_mm": round(min(p[0] for p in pts), 4),
        "s_max_mm": round(max(p[0] for p in pts), 4),
        "L_tip_mm": round(max(p[0] for p in pts) - min(p[0] for p in pts), 4),
        "D_tip_ext_mm": round(2.0 * max(p[1] for p in pts), 4),
        "D_bore_mm": round(2.0 * TIP_R_BORE_MM, 4),
        "D_core_ext_mm": round(2.0 * TIP_R_CORE_EXT_MM, 4),
        "D_nose_mm": round(2.0 * TIP_R_NOSE_MM, 4),
        "wall_core_nominal_mm": round(TIP_R_CORE_EXT_MM - TIP_R_BORE_MM, 4),
        "wall_bell_nominal_mm": TIP_WALL_BELL_MM,
        "R_torus_mm": TIP_R_TORUS_MM,
        "t_peak": TIP_T_PEAK,
        "R_bell_in_at_140_mm": round(_tip_outer_r(1.40) - TIP_WALL_BELL_MM, 4),
        "profile_ring_count": len(pts),
    }
    return pts, meta


def build_tip_free_bmesh(
    scale_length: float,
) -> tuple[bmesh.types.BMesh, dict[str, list[int]], dict[str, Any]]:
    """Build closed all-quad manifold TIP_FREE in nozzle local frame (+Z = s axis)."""
    profile, meta = tip_free_profile_mm()
    bm = bmesh.new()
    rings: list[list[bmesh.types.BMVert]] = []

    for s_mm, r_mm, _ in profile:
        ring = []
        for k in range(REVOLVE_SEGS):
            a = (2.0 * math.pi * k) / REVOLVE_SEGS
            ring.append(bm.verts.new((
                mm_to_bu(r_mm * math.cos(a), scale_length),
                mm_to_bu(r_mm * math.sin(a), scale_length),
                mm_to_bu(s_mm, scale_length),
            )))
        rings.append(ring)

    zone_face_indices: dict[str, list[int]] = {
        "inner_bore": [],
        "core_exterior": [],
        "bell": [],
    }

    n_rings = len(rings)
    f_idx = 0
    for i in range(n_rings):
        i_next = (i + 1) % n_rings
        r0, r1 = rings[i], rings[i_next]
        z0, z1 = profile[i][2], profile[i_next][2]
        if z0 == "inner_bore" and z1 == "inner_bore":
            z_face = "inner_bore"
        elif z0 == "bell" or z1 == "bell":
            z_face = "bell"
        else:
            if (z0 == "core_exterior" and z1 == "inner_bore") or (z0 == "inner_bore" and z1 == "core_exterior"):
                z_face = "inner_bore"
            else:
                z_face = "core_exterior"

        for k in range(REVOLVE_SEGS):
            kn = (k + 1) % REVOLVE_SEGS
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
            zone_face_indices[z_face].append(f_idx)
            f_idx += 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm, zone_face_indices, meta


# ---------------------------------------------------------------------------
# Assembly Builder (Creates all 6 Earbud Objects in PRODUCT_EARBUDS)
# ---------------------------------------------------------------------------
def build_all_earbuds_a2_v2(
    scene: bpy.types.Scene,
    materials: dict[str, bpy.types.Material],
) -> dict[str, Any]:
    """Build Right and Left NOVA ONE A2 v2 earbuds (Body, B1 Nozzle, TIP_FREE) with clean transforms."""
    scale_length = assert_units(scene)
    col_eb = get_or_create_collection("PRODUCT_EARBUDS", scene.collection)

    bm_body_r, vent_info_r = build_earbud_body_bmesh_r(scale_length)
    bm_body_l = mirror_bmesh_x(bm_body_r)

    obj_body_r = finalize_mesh_obj(
        "NOVA_Earbud_R_Body", bm_body_r, col_eb, materials["body"],
        location_mm=ORIGIN_R_WORLD_MM, scale_length=scale_length, smooth=True,
    )
    obj_body_l = finalize_mesh_obj(
        "NOVA_Earbud_L_Body", bm_body_l, col_eb, materials["body"],
        location_mm=ORIGIN_L_WORLD_MM, scale_length=scale_length, smooth=True,
    )

    rot_r, rot_l = nozzle_basis_matrices()
    bm_noz_r, noz_meta = build_nozzle_bmesh(scale_length)
    bm_noz_l, _ = build_nozzle_bmesh(scale_length)

    obj_noz_r = finalize_mesh_obj(
        "NOVA_Earbud_R_Nozzle", bm_noz_r, col_eb, materials["nozzle"],
        location_mm=(0.0, 0.0, 0.0), scale_length=scale_length, smooth=True,
    )
    obj_noz_r.parent = obj_body_r
    obj_noz_r.matrix_parent_inverse = Matrix.Identity(4)
    obj_noz_r.matrix_basis = Matrix.Translation(Vector((
        mm_to_bu(P_NOZZLE_LOC_R_MM[0], scale_length),
        mm_to_bu(P_NOZZLE_LOC_R_MM[1], scale_length),
        mm_to_bu(P_NOZZLE_LOC_R_MM[2], scale_length),
    ))) @ rot_r
    obj_noz_r.scale = (1.0, 1.0, 1.0)

    obj_noz_l = finalize_mesh_obj(
        "NOVA_Earbud_L_Nozzle", bm_noz_l, col_eb, materials["nozzle"],
        location_mm=(0.0, 0.0, 0.0), scale_length=scale_length, smooth=True,
    )
    obj_noz_l.parent = obj_body_l
    obj_noz_l.matrix_parent_inverse = Matrix.Identity(4)
    obj_noz_l.matrix_basis = Matrix.Translation(Vector((
        mm_to_bu(-P_NOZZLE_LOC_R_MM[0], scale_length),
        mm_to_bu(P_NOZZLE_LOC_R_MM[1], scale_length),
        mm_to_bu(P_NOZZLE_LOC_R_MM[2], scale_length),
    ))) @ rot_l
    obj_noz_l.scale = (1.0, 1.0, 1.0)

    bm_tip_r, tip_zones_r, tip_meta = build_tip_free_bmesh(scale_length)
    bm_tip_l, tip_zones_l, _ = build_tip_free_bmesh(scale_length)

    obj_tip_r = finalize_mesh_obj(
        "NOVA_Earbud_R_Tip", bm_tip_r, col_eb, materials["tip"],
        location_mm=(0.0, 0.0, 0.0), scale_length=scale_length, smooth=True,
    )
    obj_tip_r.parent = obj_noz_r
    obj_tip_r.matrix_parent_inverse = Matrix.Identity(4)
    obj_tip_r.location = (0.0, 0.0, 0.0)
    obj_tip_r.rotation_euler = (0.0, 0.0, 0.0)
    obj_tip_r.scale = (1.0, 1.0, 1.0)

    obj_tip_l = finalize_mesh_obj(
        "NOVA_Earbud_L_Tip", bm_tip_l, col_eb, materials["tip"],
        location_mm=(0.0, 0.0, 0.0), scale_length=scale_length, smooth=True,
    )
    obj_tip_l.parent = obj_noz_l
    obj_tip_l.matrix_parent_inverse = Matrix.Identity(4)
    obj_tip_l.location = (0.0, 0.0, 0.0)
    obj_tip_l.rotation_euler = (0.0, 0.0, 0.0)
    obj_tip_l.scale = (1.0, 1.0, 1.0)

    bpy.context.view_layer.update()

    return {
        "objects": {
            "R_Body": obj_body_r,
            "R_Nozzle": obj_noz_r,
            "R_Tip": obj_tip_r,
            "L_Body": obj_body_l,
            "L_Nozzle": obj_noz_l,
            "L_Tip": obj_tip_l,
        },
        "tip_zones": {
            "R": tip_zones_r,
            "L": tip_zones_l,
        },
        "design_meta": {
            "micro_vent_A1_R": vent_info_r,
            "nozzle_B1_analytical": noz_meta,
            "tip_free_analytical": tip_meta,
            "nozzle_axis_R": [round(c, 6) for c in nozzle_axis_r()],
            "nozzle_origin_R_loc_mm": list(P_NOZZLE_LOC_R_MM),
            "origin_R_world_mm": list(ORIGIN_R_WORLD_MM),
            "origin_L_world_mm": list(ORIGIN_L_WORLD_MM),
        },
    }
