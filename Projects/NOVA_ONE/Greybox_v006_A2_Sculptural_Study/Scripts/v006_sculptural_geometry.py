"""
NOVA ONE A2 v2 — Mission 06 Sculptural Refinement Geometry Builder (Variants A, B, C)
Version: 1.0.0

Implements three distinct sculptural interpretations of NOVA ONE A2 v2 while strictly
preserving nominal envelope dimensions (31.00 mm height, 12.80 x 15.00 x 14.00 mm head,
17.00 mm stem), Option B / Configuration B1 circular nozzle (no Ø5.30 mm rear shoulder),
and G1-corrected TIP_FREE (exact cubic Bezier nose dome tangency with R0.35 mm torus).
"""

from __future__ import annotations

import math
from typing import Any

import bmesh
import bpy
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Fixed Nominal Reference Constants (millimeters)
# ---------------------------------------------------------------------------
ORIGIN_R_WORLD_MM = (23.50, 0.50, 9.50)
ORIGIN_L_WORLD_MM = (-23.50, 0.50, 9.50)

BODY_TOTAL_H_MM = 31.00

# Micro-vent A1 (rear +Y head face, shifted slightly inward in X so it never clips profile silhouette)
VENT_X_CENTER_MM = -6.10
VENT_Z_CENTER_MM = 25.20
VENT_WIDTH_MM = 3.20
VENT_HEIGHT_MM = 0.65
VENT_DEPTH_MM = 0.45

# Option B / B1 Nozzle (Right local frame — strictly unchanged nominal pose & profile)
P_NOZZLE_LOC_R_MM = (-12.70, -0.70, 22.30)
NOZZLE_AZ_DEG = 10.0
NOZZLE_EL_DEG = -12.0

NOZZLE_L_MM = 3.60
NOZZLE_R_SHAFT_MM = 2.25
NOZZLE_R_FLANGE_MM = 2.45
NOZZLE_R_FILLET_MM = 0.08
NOZZLE_R_BORE_MM = 1.40
NOZZLE_ROOT_MIN_S_MM = -1.00

# TIP_FREE (Option B circular — nominal dimensions strictly preserved, G1 nose dome fixed)
TIP_S0_MM = 1.00
TIP_S1_MM = 8.30
TIP_L_MM = 7.30
TIP_T_PEAK = 0.30
TIP_S_PEAK_MM = TIP_S0_MM + TIP_T_PEAK * TIP_L_MM  # 3.190 mm
TIP_R_LIP_MM = 5.10
TIP_R_MAX_MM = 5.60
TIP_R_NOSE_MM = 2.75
TIP_R_BORE_MM = 2.05
TIP_R_CORE_EXT_MM = 2.90
TIP_WALL_BELL_MM = 0.70
TIP_R_TORUS_MM = 0.35
TIP_S_TORUS_CENTER_MM = 7.95

REVOLVE_SEGS = 64
BODY_RING_SEGS = 72  # Divisible by 4 (18x18 grid caps) & rich angular resolution for double facet

# ---------------------------------------------------------------------------
# Distinct Variant Sculptural Parameters (A = Organic, B = Balanced, C = Architectural)
# ---------------------------------------------------------------------------
VARIANT_SPECS: dict[str, dict[str, Any]] = {
    "A": {
        "label": "Organic Flow",
        "p_stem": 2.35,
        "p_head": 2.05,
        "camber_bottom_x_mm": -0.35,
        # Broadest, liquid waterfall transition (Z = 11.8 .. 23.8)
        "z_ctrl": [1.40, 5.50, 9.50, 12.20, 15.20, 18.00, 20.80, 23.00, 24.00, 25.80, 27.60, 29.20, 30.25, 30.80],
        "xin_ctrl": [-4.30, -4.62, -5.05, -5.68, -7.05, -9.35, -11.55, -12.60, -12.80, -12.48, -11.45, -9.85, -8.05, -6.55],
        "xout_ctrl": [-0.35, -0.25, -0.14, -0.06, -0.02, 0.00, 0.00, 0.00, 0.00, -0.09, -0.45, -1.32, -2.45, -3.55],
        "ry_ctrl": [2.50, 2.78, 3.12, 3.58, 4.35, 5.50, 6.66, 7.36, 7.50, 7.32, 6.68, 5.52, 4.02, 2.55],
        # Very subtle organic facet (4.5 deg, wide soft ridge, minimal shoulder inset)
        "facet_angle_deg": 4.5,
        "ridge_radius_head_mm": 1.35,
        "ridge_radius_stem_mm": 0.90,
        "shoulder_inset_mm": 0.04,
        "facet_w_head_mm": 4.40,
        "facet_w_stem_ratio": 0.70,
        "nozzle_collar_radius_mm": 4.80,
        "nozzle_collar_lift_mm": 0.42,
        "rear_shoulder_tuck_mm": 0.35,
    },
    "B": {
        "label": "Balanced A2",
        "p_stem": 2.75,
        "p_head": 2.45,
        "camber_bottom_x_mm": -0.22,
        # Fluid S-curve waterfall (Z = 12.8 .. 23.6)
        "z_ctrl": [1.40, 5.50, 9.50, 12.80, 15.80, 18.20, 20.60, 22.80, 24.00, 25.80, 27.60, 29.20, 30.25, 30.80],
        "xin_ctrl": [-4.30, -4.60, -4.96, -5.48, -6.80, -9.25, -11.48, -12.60, -12.80, -12.48, -11.45, -9.85, -8.05, -6.55],
        "xout_ctrl": [-0.22, -0.16, -0.09, -0.04, -0.01, 0.00, 0.00, 0.00, 0.00, -0.08, -0.42, -1.28, -2.40, -3.50],
        "ry_ctrl": [2.50, 2.76, 3.06, 3.46, 4.22, 5.42, 6.60, 7.36, 7.50, 7.32, 6.68, 5.52, 4.02, 2.55],
        # Clearly perceptible yet softened double facet (8.5 deg, progressive central ridge)
        "facet_angle_deg": 8.5,
        "ridge_radius_head_mm": 0.45,
        "ridge_radius_stem_mm": 0.34,
        "shoulder_inset_mm": 0.18,
        "facet_w_head_mm": 4.70,
        "facet_w_stem_ratio": 0.75,
        "nozzle_collar_radius_mm": 4.40,
        "nozzle_collar_lift_mm": 0.38,
        "rear_shoulder_tuck_mm": 0.45,
    },
    "C": {
        "label": "Architectural A2",
        "p_stem": 3.25,
        "p_head": 2.85,
        "camber_bottom_x_mm": -0.12,
        # Tauter architectural shoulder while remaining smoothly C1/C2 (Z = 13.5 .. 23.4)
        "z_ctrl": [1.40, 5.50, 9.50, 13.50, 16.20, 18.40, 20.60, 22.80, 24.00, 25.80, 27.60, 29.20, 30.25, 30.80],
        "xin_ctrl": [-4.30, -4.58, -4.90, -5.36, -6.55, -9.15, -11.45, -12.60, -12.80, -12.50, -11.50, -9.90, -8.10, -6.55],
        "xout_ctrl": [-0.12, -0.09, -0.05, -0.02, 0.00, 0.00, 0.00, 0.00, 0.00, -0.06, -0.36, -1.18, -2.32, -3.45],
        "ry_ctrl": [2.50, 2.74, 3.02, 3.38, 4.08, 5.34, 6.58, 7.36, 7.50, 7.34, 6.72, 5.58, 4.08, 2.58],
        # Crisp, technical double facet (12.5 deg, tighter softened ridge + clear perimeter chamfer)
        "facet_angle_deg": 12.5,
        "ridge_radius_head_mm": 0.22,
        "ridge_radius_stem_mm": 0.18,
        "shoulder_inset_mm": 0.32,
        "facet_w_head_mm": 5.10,
        "facet_w_stem_ratio": 0.80,
        "nozzle_collar_radius_mm": 4.00,
        "nozzle_collar_lift_mm": 0.34,
        "rear_shoulder_tuck_mm": 0.55,
    },
}


# ---------------------------------------------------------------------------
# Unit, Spline & Collection Helpers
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


def pchip_eval(xs: list[float], ys: list[float], x: float) -> float:
    """Fritsch-Carlson monotone piecewise cubic Hermite interpolation (C1 smooth, zero overshoot)."""
    n = len(xs)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    delta = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    d = [0.0] * n
    for i in range(1, n - 1):
        if delta[i - 1] * delta[i] > 0.0:
            w1 = 2.0 * h[i] + h[i - 1]
            w2 = h[i] + 2.0 * h[i - 1]
            d[i] = (w1 + w2) / (w1 / delta[i - 1] + w2 / delta[i])
        else:
            d[i] = 0.0
    d[0] = ((2.0 * h[0] + h[1]) * delta[0] - h[0] * delta[1]) / (h[0] + h[1])
    if d[0] * delta[0] <= 0.0:
        d[0] = 0.0
    elif abs(d[0]) > 3.0 * abs(delta[0]):
        d[0] = 3.0 * delta[0]
    d[-1] = ((2.0 * h[-1] + h[-2]) * delta[-1] - h[-1] * delta[-2]) / (h[-1] + h[-2])
    if d[-1] * delta[-1] <= 0.0:
        d[-1] = 0.0
    elif abs(d[-1]) > 3.0 * abs(delta[-1]):
        d[-1] = 3.0 * delta[-1]

    idx = 0
    for i in range(n - 1):
        if xs[i] <= x <= xs[i + 1]:
            idx = i
            break
    t = (x - xs[idx]) / h[idx]
    h00 = (1.0 + 2.0 * t) * ((1.0 - t) ** 2)
    h10 = t * ((1.0 - t) ** 2)
    h01 = (t ** 2) * (3.0 - 2.0 * t)
    h11 = (t ** 2) * (t - 1.0)
    return h00 * ys[idx] + h10 * h[idx] * d[idx] + h01 * ys[idx + 1] + h11 * h[idx] * d[idx + 1]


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


def mirror_bmesh_x(bm_src: bmesh.types.BMesh) -> bmesh.types.BMesh:
    bm_dst = bmesh.new()
    bm_src.verts.ensure_lookup_table()
    vert_map: dict[int, bmesh.types.BMVert] = {}
    for v in bm_src.verts:
        vert_map[v.index] = bm_dst.verts.new((-v.co.x, v.co.y, v.co.z))
    for f in bm_src.faces:
        bm_dst.faces.new([vert_map[v.index] for v in reversed(f.verts)])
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
# Sculptural Body A2 v2 (Variants A, B, C)
# ---------------------------------------------------------------------------
def body_section_params(z: float, variant: str) -> dict[str, float]:
    spec = VARIANT_SPECS[variant]
    z = max(0.0, min(BODY_TOTAL_H_MM, z))

    if z <= 1.40:
        u_d = max(0.0, (1.40 - z) / 1.40)
        p_d = 2.15
        s = (max(0.0, 1.0 - u_d ** p_d)) ** (1.0 / p_d)
        x_in_14 = spec["xin_ctrl"][0]
        x_out_14 = spec["xout_ctrl"][0]
        ry_14 = spec["ry_ctrl"][0]
        cx0 = 0.5 * (x_in_14 + x_out_14)
        dx0 = x_out_14 - x_in_14
        x_in = cx0 - 0.5 * dx0 * s
        x_out = cx0 + 0.5 * dx0 * s
        ry = ry_14 * s
        p_sec = spec["p_stem"]
        w_facet = spec["facet_w_stem_ratio"] * ry
        facet_strength = smootherstep(0.55, 1.40, z)
    else:
        z_ctrl = spec["z_ctrl"]
        x_in = pchip_eval(z_ctrl, spec["xin_ctrl"], z)
        x_out = pchip_eval(z_ctrl, spec["xout_ctrl"], z)
        ry = pchip_eval(z_ctrl, spec["ry_ctrl"], z)
        t_head = smootherstep(12.5, 23.0, z)
        p_sec = lerp(spec["p_stem"], spec["p_head"], t_head)

        # Continuous double-facet shield width from lower stem through head crown
        w_stem = spec["facet_w_stem_ratio"] * ry
        w_head = min(spec["facet_w_head_mm"], 0.72 * ry)
        w_facet = lerp(w_stem, w_head, t_head)
        facet_strength = 1.0 - smootherstep(27.5, 30.3, z)

    return {
        "x_in": x_in,
        "x_out": x_out,
        "ry": ry,
        "p": p_sec,
        "w_facet": w_facet,
        "facet_strength": facet_strength,
    }


def eval_body_ring_point(phi: float, z: float, params: dict[str, float], variant: str) -> tuple[float, float]:
    """Evaluate (x_mm, y_mm) on body ring with ergonomic concha asymmetry & variant A/B/C double facet."""
    spec = VARIANT_SPECS[variant]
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

    # Ergonomic concha sculpting on inner/rear upper ear side (c < 0, s > 0, Z > 21 mm):
    # gently slims rear antihelix contact while strictly preserving Y_loc in [-7.50, +7.50] mm
    if c < 0.0 and s > 0.0 and z > 20.5:
        t_ear = smootherstep(20.5, 25.5, z) * (1.0 - smootherstep(28.0, 30.8, z))
        t_quad = ((-c) ** 1.3) * (s ** 1.4)
        y -= spec["rear_shoulder_tuck_mm"] * t_ear * t_quad

    # Architectural double external facet (+X outer side, c > 0)
    if f_str > 1e-4 and c > 0.0 and w_f > 0.25:
        ay = abs(y)
        t_stem_head = smootherstep(12.5, 23.0, z)
        r_ridge = lerp(spec["ridge_radius_stem_mm"], spec["ridge_radius_head_mm"], t_stem_head)
        slope_tan = math.tan(math.radians(spec["facet_angle_deg"]))

        # Hyperbolic softened architectural ridge at Y = 0
        x_facet_plane = x_out - slope_tan * (math.sqrt(y * y + r_ridge * r_ridge) - r_ridge)

        u_lat = ay / max(w_f, 1e-4)
        w_blend = (1.0 - smootherstep(0.80, 1.15, u_lat)) * smoothstep(0.05, 0.35, c) * f_str
        # Never protrude > +0.04 mm past organic flank so Variant A stays shelf-free while B/C sharpen cleanly
        x_target = min(x + 0.04, x_facet_plane)
        x_blended = lerp(x, x_target, w_blend)

        # Architectural perimeter bevel defining the shield without sharp knife edge
        shoulder_band = math.exp(-((u_lat - 1.00) / 0.16) ** 2) * smoothstep(0.14, 0.52, c) * f_str
        shoulder_inset = spec["shoulder_inset_mm"] * lerp(0.45, 1.0, t_stem_head)
        x_blended -= shoulder_inset * shoulder_band

        x = max(x_in + 0.25, min(x_out, x_blended))

        # Kinematic guardrail for Lid_Liner (-22 deg): keep |Y_loc| <= 6.50 mm for X_loc >= -1.80 mm
        if x > -1.85 and abs(y) > 6.45:
            guard_t = smoothstep(-1.85, -1.20, x)
            y = math.copysign(min(abs(y), lerp(abs(y), 6.45, guard_t)), y)

    return (x, y)


def _body_z_levels() -> list[float]:
    """Uniform, curvature-adaptive Z rings (NO global tight rings around Z=25.20 mm!)."""
    zs = [
        0.22, 0.48, 0.82, 1.14, 1.40,
        2.05, 2.85, 3.75, 4.75, 5.80, 6.90, 8.00, 9.10, 10.20, 11.25, 12.25, 13.20, 14.10,
        14.95, 15.75, 16.50, 17.25, 18.00, 18.75, 19.50, 20.25, 21.00, 21.75, 22.50, 23.25, 24.00,
        24.75, 25.50, 26.25, 27.00, 27.75, 28.45, 29.10, 29.68, 30.18, 30.56, 30.80,
    ]
    return zs


def _add_body_quad_cap(
    bm: bmesh.types.BMesh,
    ring_verts: list[bmesh.types.BMVert],
    z_ring: float,
    z_apex: float,
    flip: bool,
    scale_length: float,
) -> None:
    n = len(ring_verts)
    assert n % 4 == 0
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
            v00, v10, v11, v01 = grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]
            if flip:
                bm.faces.new((v00, v01, v11, v10))
            else:
                bm.faces.new((v00, v10, v11, v01))


def _apply_organic_nozzle_collar(bm: bmesh.types.BMesh, variant: str, scale_length: float) -> dict[str, Any]:
    """Sculpt a gentle integrated acoustic neck / collar on the head shell around P_nozzle.

    Fills only the upper/side curved-shell gap where s_noz < 0.08 mm while strictly preserving
    the exact nominal X_loc >= -12.800 mm head bound and keeping B1 nozzle geometry untouched.
    """
    spec = VARIANT_SPECS[variant]
    r_col = spec["nozzle_collar_radius_mm"]
    lift_max = spec["nozzle_collar_lift_mm"]

    p0 = Vector(P_NOZZLE_LOC_R_MM)
    u_ax = nozzle_axis_r()

    lifted_verts = 0
    max_s_at_collar = -99.0
    for v in bm.verts:
        pt = Vector((bu_to_mm(v.co.x, scale_length), bu_to_mm(v.co.y, scale_length), bu_to_mm(v.co.z, scale_length)))
        rel = pt - p0
        s_noz = rel.dot(u_ax)
        rho = (rel - s_noz * u_ax).length
        if s_noz > -1.30 and rho < r_col:
            t_r = smootherstep(r_col, 2.25, rho)
            delta_s = min(lift_max * (t_r ** 1.35), max(0.0, 0.12 - s_noz))
            if delta_s > 1e-5:
                new_pt = pt + delta_s * u_ax
                # Strictly preserve nominal head min X = -12.800 mm
                if new_pt.x < -12.800:
                    new_pt.x = -12.800
                v.co = Vector((
                    mm_to_bu(new_pt.x, scale_length),
                    mm_to_bu(new_pt.y, scale_length),
                    mm_to_bu(new_pt.z, scale_length),
                ))
                lifted_verts += 1
                new_s = (new_pt - p0).dot(u_ax)
                if rho <= 2.35 and new_s > max_s_at_collar:
                    max_s_at_collar = new_s

    return {
        "collar_radius_mm": r_col,
        "collar_lift_mm": lift_max,
        "lifted_verts": lifted_verts,
        "max_s_near_shaft_mm": round(max_s_at_collar, 4),
    }


def _sculpt_isolated_micro_vent_a1(bm: bmesh.types.BMesh, scale_length: float) -> dict[str, Any]:
    """Carve horizontal A1 micro-vent on a single rear (+Y) 1-row quad strip (0 interior verts, 0 self-intersections)."""
    half_w = 0.5 * VENT_WIDTH_MM
    half_h = 0.5 * VENT_HEIGHT_MM
    x0 = VENT_X_CENTER_MM - half_w
    x1 = VENT_X_CENTER_MM + half_w
    z0 = VENT_Z_CENTER_MM - half_h
    z1 = VENT_Z_CENTER_MM + half_h

    # Select ONLY the single row of rear (+Y) quads spanning Z in [24.75, 25.50] and X in [x0-0.2, x1+0.2]
    patch_faces: list[bmesh.types.BMFace] = []
    for f in bm.faces:
        c = f.calc_center_median()
        cx = bu_to_mm(c.x, scale_length)
        cy = bu_to_mm(c.y, scale_length)
        cz = bu_to_mm(c.z, scale_length)
        if cy > 5.5 and (x0 - 0.15) <= cx <= (x1 + 0.15) and 24.80 <= cz <= 25.45:
            patch_faces.append(f)

    if not patch_faces:
        raise RuntimeError("Failed to locate rear (+Y) quad strip for isolated micro-vent A1!")

    # Step 1: Local isolation buffer inset strictly inside the 1-row quad strip
    bmesh.ops.inset_region(
        bm,
        faces=patch_faces,
        thickness=mm_to_bu(0.05, scale_length),
        depth=0.0,
        use_boundary=True,
        use_even_offset=True,
        use_interpolate=True,
        use_relative_offset=False,
    )

    # Shape boundary vertices cleanly into pill bounds [x0, x1] x [z0, z1] (keeping Y untouched on head!)
    patch_set = set(patch_faces)
    loop_verts: set[bmesh.types.BMVert] = set()
    for f in patch_faces:
        for e in f.edges:
            if any(lf not in patch_set for lf in e.link_faces):
                loop_verts.add(e.verts[0])
                loop_verts.add(e.verts[1])

    r_pill = half_h
    for v in loop_verts:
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

    # Step 2: Soft chamfer rim bevel (0.06 mm, shallow -0.05 mm)
    bmesh.ops.inset_region(
        bm,
        faces=patch_faces,
        thickness=mm_to_bu(0.06, scale_length),
        depth=mm_to_bu(-0.05, scale_length),
        use_boundary=True,
        use_even_offset=True,
        use_interpolate=True,
        use_relative_offset=False,
    )

    # Step 3: Side-wall loop + pure parallel -Y translation (0 self-intersections!)
    bmesh.ops.inset_region(
        bm,
        faces=patch_faces,
        thickness=mm_to_bu(0.02, scale_length),
        depth=0.0,
        use_boundary=True,
        use_even_offset=True,
        use_interpolate=True,
        use_relative_offset=False,
    )
    floor_verts = list({v for f in patch_faces for v in f.verts})
    bmesh.ops.translate(
        bm,
        verts=floor_verts,
        vec=Vector((0.0, -mm_to_bu(VENT_DEPTH_MM - 0.05, scale_length), 0.0)),
    )

    xs = [bu_to_mm(v.co.x, scale_length) for v in floor_verts]
    ys = [bu_to_mm(v.co.y, scale_length) for v in floor_verts]
    zs = [bu_to_mm(v.co.z, scale_length) for v in floor_verts]
    return {
        "width_x_mm": round(max(xs) - min(xs), 4),
        "height_z_mm": round(max(zs) - min(zs), 4),
        "floor_y_range_mm": [round(min(ys), 4), round(max(ys), 4)],
        "nominal_depth_mm": VENT_DEPTH_MM,
        "center_xz_mm": [round(0.5 * (min(xs) + max(xs)), 4), round(0.5 * (min(zs) + max(zs)), 4)],
        "recess_faces": len(patch_faces),
    }


def build_earbud_body_bmesh_r(variant: str, scale_length: float) -> tuple[bmesh.types.BMesh, dict[str, Any]]:
    z_levels = _body_z_levels()
    bm = bmesh.new()
    bm_rings: list[list[bmesh.types.BMVert]] = []

    for z_mm in z_levels:
        params = body_section_params(z_mm, variant)
        ring: list[bmesh.types.BMVert] = []
        for k in range(BODY_RING_SEGS):
            phi = (2.0 * math.pi * k) / BODY_RING_SEGS
            x_mm, y_mm = eval_body_ring_point(phi, z_mm, params, variant)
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
    collar_info = _apply_organic_nozzle_collar(bm, variant, scale_length)
    vent_info = _sculpt_isolated_micro_vent_a1(bm, scale_length)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)

    return bm, {"collar": collar_info, "micro_vent_A1": vent_info}


# ---------------------------------------------------------------------------
# Option B / B1 Circular Nozzle (Strictly Preserved)
# ---------------------------------------------------------------------------
def b1_nozzle_profile_mm() -> tuple[list[tuple[float, float]], dict[str, Any]]:
    r_sh = NOZZLE_R_SHAFT_MM
    r_fl = NOZZLE_R_FLANGE_MM
    R = NOZZLE_R_FILLET_MM
    r_bore = NOZZLE_R_BORE_MM

    t45 = R * math.tan(math.radians(22.5))
    t30 = R * math.tan(math.radians(15.0))

    s1_c, r1_c = 2.50 - t45, r_sh + R
    arc1 = [(s1_c + R * math.cos(math.radians(a)), r1_c + R * math.sin(math.radians(a))) for a in (-90.0, -78.75, -67.5, -56.25, -45.0)]

    s2_c, r2_c = 2.70 + t45, r_fl - R
    arc2 = [(s2_c + R * math.cos(math.radians(a)), r2_c + R * math.sin(math.radians(a))) for a in (135.0, 123.75, 112.5, 101.25, 90.0)]

    s3_c, r3_c = 3.25 - t30, r_fl - R
    arc3 = [(s3_c + R * math.cos(math.radians(a)), r3_c + R * math.sin(math.radians(a))) for a in (90.0, 82.5, 75.0, 67.5, 60.0)]

    s4_c = NOZZLE_L_MM - R
    r_line_at_s4c = r_fl - (s4_c - 3.25) * math.tan(math.radians(30.0))
    r4_c = r_line_at_s4c - R / math.cos(math.radians(30.0))
    arc4 = [(s4_c + R * math.cos(math.radians(a)), r4_c + R * math.sin(math.radians(a))) for a in (60.0, 45.0, 30.0, 15.0, 0.0)]

    arc_bore = [(NOZZLE_L_MM - R + R * math.cos(math.radians(a)), r_bore + R - R * math.sin(math.radians(a))) for a in (0.0, 30.0, 60.0, 90.0)]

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

    meta = {
        "D_shaft_mm": 2.0 * r_sh,
        "D_flange_mm": 2.0 * r_fl,
        "L_exposed_mm": NOZZLE_L_MM,
        "L_embedded_root_mm": abs(NOZZLE_ROOT_MIN_S_MM),
        "R_fillet_mm": R,
        "rear_shoulder_530_excluded": True,
    }
    return pts, meta


def build_nozzle_bmesh(scale_length: float) -> tuple[bmesh.types.BMesh, dict[str, Any]]:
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
# TIP_FREE Circular Ear Tip — Exact G1 Nose Dome Fix (All Nominal Specs Preserved)
# ---------------------------------------------------------------------------
NOSE_JOIN_ALPHA_RAD = math.radians(30.0)
NOSE_JOIN_S = TIP_S_TORUS_CENTER_MM + TIP_R_TORUS_MM * math.cos(NOSE_JOIN_ALPHA_RAD)  # 8.2531 mm
NOSE_JOIN_R = 2.40 + TIP_R_TORUS_MM * math.sin(NOSE_JOIN_ALPHA_RAD)                    # 2.5750 mm
# Anterior cubic Bezier tangents: horizontal at peak (3.19, 5.60), G1 exact on R0.35 torus at alpha=30 deg,
# and strictly convex everywhere (curvature k in [-0.195, -0.152])
_TX_JOIN = math.sin(NOSE_JOIN_ALPHA_RAD)
_TR_JOIN = -math.cos(NOSE_JOIN_ALPHA_RAD)
_BEZ_P0 = (TIP_S_PEAK_MM, TIP_R_MAX_MM)
_BEZ_P1 = (TIP_S_PEAK_MM + 1.80, TIP_R_MAX_MM)
_BEZ_P2 = (NOSE_JOIN_S - 2.40 * _TX_JOIN, NOSE_JOIN_R - 2.40 * _TR_JOIN)
_BEZ_P3 = (NOSE_JOIN_S, NOSE_JOIN_R)


def _eval_anterior_bezier(t: float) -> tuple[float, float, float, float]:
    """Return (s, r, ds/dt, dr/dt) along the G1-smooth anterior dome cubic Bezier."""
    t = max(0.0, min(1.0, t))
    u = 1.0 - t
    s = (u ** 3) * _BEZ_P0[0] + 3.0 * (u ** 2) * t * _BEZ_P1[0] + 3.0 * u * (t ** 2) * _BEZ_P2[0] + (t ** 3) * _BEZ_P3[0]
    r = (u ** 3) * _BEZ_P0[1] + 3.0 * (u ** 2) * t * _BEZ_P1[1] + 3.0 * u * (t ** 2) * _BEZ_P2[1] + (t ** 3) * _BEZ_P3[1]
    ds = 3.0 * (u ** 2) * (_BEZ_P1[0] - _BEZ_P0[0]) + 6.0 * u * t * (_BEZ_P2[0] - _BEZ_P1[0]) + 3.0 * (t ** 2) * (_BEZ_P3[0] - _BEZ_P2[0])
    dr = 3.0 * (u ** 2) * (_BEZ_P1[1] - _BEZ_P0[1]) + 6.0 * u * t * (_BEZ_P2[1] - _BEZ_P1[1]) + 3.0 * (t ** 2) * (_BEZ_P3[1] - _BEZ_P2[1])
    return s, r, ds, dr


def _tip_rear_outer_r(s: float) -> tuple[float, float]:
    """Return (r, dr/ds) on rear skirt s in [1.00, 3.190] mm."""
    t = max(0.0, min(1.0, (s - TIP_S0_MM) / TIP_L_MM))
    arg = 0.5 * math.pi * (t / TIP_T_PEAK)
    r = TIP_R_LIP_MM + (TIP_R_MAX_MM - TIP_R_LIP_MM) * math.sin(arg)
    dr_ds = (TIP_R_MAX_MM - TIP_R_LIP_MM) * math.cos(arg) * (0.5 * math.pi / (TIP_L_MM * TIP_T_PEAK))
    return r, dr_ds


def _tip_core_ext_r(s: float) -> float:
    if s <= 3.60:
        return TIP_R_CORE_EXT_MM
    if s >= 6.00:
        return TIP_R_NOSE_MM
    return lerp(TIP_R_CORE_EXT_MM, TIP_R_NOSE_MM, (s - 3.60) / (6.00 - 3.60))


def tip_free_profile_mm() -> tuple[list[tuple[float, float, str]], dict[str, Any]]:
    """Closed all-quad TIP_FREE profile with exact G1 tangency at nose torus R=0.35 mm."""
    pts: list[tuple[float, float, str]] = []

    # 1. Inner cylindrical bore Ø4.10 mm (s = 1.48 -> 7.95 mm)
    for s in (1.48, 1.80, 2.20, 2.50, 2.70, 3.00, 3.25, 3.60, 3.65, 4.20, 4.90, 5.60, 6.30, 7.10, 7.60, 7.95):
        pts.append((s, TIP_R_BORE_MM, "inner_bore"))

    # 2. Acoustic nose torus R=0.35 mm centered at (7.95, 2.40): from -90 deg (bore) to +30 deg (15 deg steps -> exact 0 deg!)
    n_tor = 8
    for k in range(1, n_tor + 1):
        ang = lerp(-0.5 * math.pi, NOSE_JOIN_ALPHA_RAD, k / n_tor)
        s_t = TIP_S_TORUS_CENTER_MM + TIP_R_TORUS_MM * math.cos(ang)
        r_t = 2.40 + TIP_R_TORUS_MM * math.sin(ang)
        pts.append((s_t, r_t, "bell"))

    # 3. G1-smooth anterior dome from t = 0.92 down to t = 0.0 (peak s = 3.19, r = 5.60)
    n_dome = 16
    dome_pts_forward: list[tuple[float, float, float, float]] = []
    for k in range(n_dome):
        t = k / n_dome
        dome_pts_forward.append(_eval_anterior_bezier(t))
    for s_d, r_d, _, _ in reversed(dome_pts_forward):
        pts.append((s_d, r_d, "bell"))

    # 4. Rear skirt going backward from s = 2.75 down to 1.35 mm
    for s in (2.75, 2.30, 1.85, 1.40, 1.35):
        r_s, _ = _tip_rear_outer_r(s)
        pts.append((s, r_s, "bell"))

    # 5. Rolled rear bead R = 0.35 mm reaching exact s = 1.000 mm
    r_outer_135, _ = _tip_rear_outer_r(1.35)
    r_bead_c = r_outer_135 - 0.35
    for deg in (112.5, 135.0, 157.5, 180.0, 202.5, 225.0, 247.5, 270.0):
        rad = math.radians(deg)
        pts.append((1.35 + 0.35 * math.cos(rad), r_bead_c + 0.35 * math.sin(rad), "bell"))

    # 6. Inner bell wall by exact 0.70 mm inward normal offset along rear skirt + anterior Bezier
    inner_bell: list[tuple[float, float]] = []
    for s in (1.40, 1.85, 2.30, 2.75):
        r0, dr = _tip_rear_outer_r(s)
        norm = math.hypot(dr, 1.0)
        inner_bell.append((s + TIP_WALL_BELL_MM * (dr / norm), r0 - TIP_WALL_BELL_MM / norm))
    for s_d, r_d, ds, dr in dome_pts_forward:
        norm = math.hypot(ds, dr)
        # Tangent is (ds, dr); inward normal toward smaller r is (dr, -ds) / norm
        si = s_d + TIP_WALL_BELL_MM * (dr / norm)
        ri = r_d - TIP_WALL_BELL_MM * (ds / norm)
        if ri >= TIP_R_NOSE_MM + 0.52 and si <= 7.25:
            inner_bell.append((si, ri))

    last_s = 1.35
    for si, ri in inner_bell:
        if si > last_s + 0.05:
            pts.append((si, ri, "bell"))
            last_s = si

    # Concave transition fillet from inner bell wall down to core exterior (6.00, 2.75)
    s_join_top, r_join_top = pts[-1][0], pts[-1][1]
    s_core_join = min(6.00, s_join_top - 0.12)
    for k in range(1, 5):
        ang = 0.5 * math.pi * (k / 5.0)
        pts.append((
            lerp(s_join_top, s_core_join, 1.0 - math.cos(ang)),
            lerp(r_join_top, TIP_R_NOSE_MM, math.sin(ang)),
            "bell",
        ))

    # 7. Core exterior Ø5.50 -> Ø5.80 mm (s = 6.00 -> 1.48 mm)
    for s in (6.00, 5.40, 4.80, 4.20, 3.60, 3.25, 2.70, 2.20, 1.80, 1.48):
        pts.append((s, _tip_core_ext_r(s), "core_exterior"))

    # 8. Rear core face at s = 1.40 mm
    pts.append((1.4234, 2.8766, "core_exterior"))
    pts.append((1.4000, 2.8200, "core_exterior"))
    pts.append((1.4000, 2.5500, "inner_bore"))
    pts.append((1.4000, 2.1300, "inner_bore"))
    pts.append((1.4234, 2.0734, "inner_bore"))

    # Compute exact G1 join angle jump at nose torus junction for audit verification
    join_idx = 16 + n_tor - 1  # point at NOSE_JOIN_S, NOSE_JOIN_R
    s_prev, r_prev, _ = pts[join_idx - 1]
    s_j, r_j, _ = pts[join_idx]
    s_next, r_next, _ = pts[join_idx + 1]
    ang_tor = math.degrees(math.atan2(r_j - r_prev, s_j - s_prev))
    ang_dome = math.degrees(math.atan2(r_next - r_j, s_next - s_j))
    ang_diff = abs(((ang_dome - ang_tor + 180.0) % 360.0) - 180.0)

    meta = {
        "s_min_mm": round(min(p[0] for p in pts), 4),
        "s_max_mm": round(max(p[0] for p in pts), 4),
        "L_tip_mm": round(max(p[0] for p in pts) - min(p[0] for p in pts), 4),
        "D_tip_ext_mm": round(2.0 * max(p[1] for p in pts), 4),
        "D_bore_mm": round(2.0 * TIP_R_BORE_MM, 4),
        "D_core_ext_mm": round(2.0 * TIP_R_CORE_EXT_MM, 4),
        "D_nose_mm": round(2.0 * TIP_R_NOSE_MM, 4),
        "nose_join_alpha_deg": round(math.degrees(NOSE_JOIN_ALPHA_RAD), 2),
        "nose_join_discrete_angle_diff_deg": round(ang_diff, 3),
        "profile_ring_count": len(pts),
    }
    return pts, meta


def build_tip_free_bmesh(
    scale_length: float,
) -> tuple[bmesh.types.BMesh, dict[str, list[int]], dict[str, Any]]:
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

    zone_face_indices: dict[str, list[int]] = {"inner_bore": [], "core_exterior": [], "bell": []}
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
            z_face = "inner_bore" if ((z0 == "core_exterior" and z1 == "inner_bore") or (z0 == "inner_bore" and z1 == "core_exterior")) else "core_exterior"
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
# Full Variant Assembly Builder
# ---------------------------------------------------------------------------
def build_earbuds_variant(
    scene: bpy.types.Scene,
    variant: str,
    materials: dict[str, bpy.types.Material],
) -> dict[str, Any]:
    if variant not in VARIANT_SPECS:
        raise ValueError(f"Unknown variant {variant!r}; expected one of {list(VARIANT_SPECS)}")
    scale_length = assert_units(scene)
    col_eb = get_or_create_collection("PRODUCT_EARBUDS", scene.collection)

    bm_body_r, body_meta = build_earbud_body_bmesh_r(variant, scale_length)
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
        "variant": variant,
        "variant_label": VARIANT_SPECS[variant]["label"],
        "objects": {
            "R_Body": obj_body_r,
            "R_Nozzle": obj_noz_r,
            "R_Tip": obj_tip_r,
            "L_Body": obj_body_l,
            "L_Nozzle": obj_noz_l,
            "L_Tip": obj_tip_l,
        },
        "tip_zones": {"R": tip_zones_r, "L": tip_zones_l},
        "design_meta": {
            "variant": variant,
            "variant_label": VARIANT_SPECS[variant]["label"],
            "body_features": body_meta,
            "nozzle_B1_analytical": noz_meta,
            "tip_free_analytical": tip_meta,
        },
    }
