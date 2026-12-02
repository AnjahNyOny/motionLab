import json
import math
import resource
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

# Reuse validated Step 1 unit/audit helpers without modifying Step 1 files
STEP1_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "Greybox_v004" / "Scripts"
sys.path.insert(0, str(STEP1_SCRIPTS_DIR))
import nova_one_greybox_v004_step1 as s1  # noqa: E402

# ---------------------------------------------------------------------------
# Earbud Dimensions & Placement (mm, converted via scale_length)
# ---------------------------------------------------------------------------
EARBUD_CENTER_X_MM = 14.80  # +/- 14.80 mm (29.60 mm center-to-center)

# Continuous monobloc body profile (z from 11.00 to 42.50 mm)
EB_NX = 8
EB_NY = 6  # 2 * (8 + 6) = 28 verts per ring -> smooth all-quad loft
EB_P_STEM = 3.0
EB_P_HEAD = 2.4

# Nozzle & Tip parameters (Right earbud; Left is exact X-mirror)
NOZZLE_ORIGIN_MM = (11.15, -1.15, 36.20)
NOZZLE_YAW_DEG = 24.0
NOZZLE_PITCH_DEG = 8.0

RES_MAIN = (640, 360)
RES_DIAG = (480, 270)
CYCLES_SAMPLES = 32


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def nozzle_aim_dir(side_sign: float) -> Vector:
    yaw = math.radians(NOZZLE_YAW_DEG)
    pitch = math.radians(NOZZLE_PITCH_DEG)
    return Vector((
        -side_sign * math.cos(pitch) * math.cos(yaw),
        -math.cos(pitch) * math.sin(yaw),
        math.sin(pitch),
    )).normalized()


def uv_to_asymmetric_superellipse(
    u: float,
    v: float,
    x_in_mm: float,
    x_out_mm: float,
    y_front_mm: float,
    y_back_mm: float,
    p: float,
    outer_flat_factor: float = 0.80,
) -> tuple[float, float]:
    """Map (u, v) in [-1, 1]^2 smoothly onto an asymmetric rounded profile (u->Y, v->X)."""
    r_inf = max(abs(u), abs(v))
    if r_inf < 1e-12:
        return (0.5 * (x_in_mm + x_out_mm), 0.5 * (y_front_mm + y_back_mm))
    r_p = (abs(u) ** p + abs(v) ** p) ** (1.0 / p)
    s = r_inf / r_p
    su = u * s
    sv = v * s

    # Tactile flat on outer (+v) face
    if sv > 0.55:
        sv = 0.55 + (sv - 0.55) * outer_flat_factor

    cx = 0.5 * (x_in_mm + x_out_mm)
    rx = 0.5 * (x_out_mm - x_in_mm)
    cy = 0.5 * (y_front_mm + y_back_mm)
    ry = 0.5 * (y_back_mm - y_front_mm)
    return (cx + rx * sv, cy + ry * su)


def earbud_section_spec(z_mm: float) -> dict:
    """Smooth continuous cross-section from stem tip (11.20 mm) to head crown (42.00 mm)."""
    # Bottom stem tip (11.20 -> 13.00 mm)
    # Main stem (12.00 -> 27.50 mm): leans gently forward (-Y) and inward (-X)
    # Shoulder neck transition (27.50 -> 32.80 mm): continuous S-curve into acoustic head
    # Acoustic head (32.80 -> 42.00 mm): ergonomic pebble tapering to top dome (42.50 mm)

    if z_mm <= 27.50:
        t_stem = (z_mm - 11.20) / (27.50 - 11.20)
        t_stem = max(0.0, min(1.0, t_stem))
        cx = lerp(17.70, 17.05, t_stem)
        cy = lerp(1.30, -0.35, t_stem)
        rx = lerp(1.25, 1.65, t_stem)
        ry = lerp(1.65, 2.25, t_stem)
        # Taper bottom tip smoothly
        if z_mm < 13.00:
            tip_t = (z_mm - 11.20) / (13.00 - 11.20)
            scale_tip = lerp(0.58, 1.0, math.sin(tip_t * math.pi * 0.5))
            rx *= scale_tip
            ry *= scale_tip
        x_in = cx - rx
        x_out = cx + rx
        y_front = cy - ry
        y_back = cy + ry
        p = EB_P_STEM
        flat = 0.78
    else:
        # Smooth continuous blend from stem top (27.50) to head widest plane (35.80), then ellipsoid crown (42.10)
        t_sh = smoothstep(27.50, 35.20, z_mm)

        # Stem baseline
        s_x_in, s_x_out = 15.40, 18.70
        s_y_front, s_y_back = -2.60, 1.90

        # Head widest profile around z = 35.80 mm (10.4 x 12.4 mm)
        h_x_in, h_x_out = 10.60, 21.00
        h_y_front, h_y_back = -6.40, 6.00

        if z_mm <= 35.80:
            x_in = lerp(s_x_in, h_x_in, t_sh)
            x_out = lerp(s_x_out, h_x_out, t_sh)
            y_front = lerp(s_y_front, h_y_front, t_sh)
            y_back = lerp(s_y_back, h_y_back, t_sh)
        else:
            # Smooth quarter-ellipsoid crown from z=35.80 to z=42.10 (+0.40 mm cap -> 42.50 mm)
            u_z = min(1.0, (z_mm - 35.80) / (42.05 - 35.80))
            ang = u_z * (math.pi * 0.41)  # ends smoothly with ~74 deg tangent into curved quad cap
            c_ang = math.cos(ang)
            s_ang = 1.0 - c_ang
            h_cx, h_cy = 0.5 * (h_x_in + h_x_out), 0.5 * (h_y_front + h_y_back)
            h_rx, h_ry = 0.5 * (h_x_out - h_x_in), 0.5 * (h_y_back - h_y_front)
            # Subtle inward tilt of crown center for natural ergonomic silhouette
            cx_d = lerp(h_cx, 16.00, s_ang)
            cy_d = lerp(h_cy, -0.10, s_ang)
            rx_d = h_rx * c_ang
            ry_d = h_ry * c_ang
            x_in = cx_d - rx_d
            x_out = cx_d + rx_d
            y_front = cy_d - ry_d
            y_back = cy_d + ry_d

        p = lerp(EB_P_STEM, EB_P_HEAD, t_sh)
        flat = lerp(0.78, 0.86, t_sh)

    return {
        "x_in": x_in,
        "x_out": x_out,
        "y_front": y_front,
        "y_back": y_back,
        "p": p,
        "flat": flat,
    }


def apply_nozzle_boss_recess(pt_mm: Vector) -> Vector:
    """Create a subtle planar recessed seat on the inner-front face of the head for the nozzle."""
    noz_org = Vector(NOZZLE_ORIGIN_MM)
    aim = nozzle_aim_dir(1.0)
    rel = pt_mm - noz_org
    axial = rel.dot(aim)
    radial_vec = rel - axial * aim
    rad = radial_vec.length
    # Only affect inner face facing aim direction within radius 3.8 mm
    if axial > -1.5 and rad < 3.8:
        blend = 1.0 - smoothstep(2.1, 3.8, rad)
        # Flatten gently toward plane axial = -0.15 mm
        target_axial = -0.15
        new_axial = lerp(axial, target_axial, 0.85 * blend)
        return noz_org + radial_vec + new_axial * aim
    return pt_mm


def build_earbud_body(
    name: str,
    side_sign: float,  # +1.0 Right, -1.0 Left
    col: bpy.types.Collection,
    mat_body: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    """Build single-island all-quad continuous monobloc earbud body with Subsurf(1)."""
    z_levels = [
        11.20, 11.75, 12.60, 14.00, 16.50, 19.50, 22.50, 25.00, 26.80,
        28.00, 29.00, 30.00, 31.10, 32.30, 33.60, 34.90, 36.20, 37.50,
        38.80, 40.00, 41.00, 41.65, 42.05,
    ]
    uv_loop = s1.boundary_uv_loop(EB_NX, EB_NY)

    bm = bmesh.new()
    bm_rings: list[list[bmesh.types.BMVert]] = []
    for z_mm in z_levels:
        spec = earbud_section_spec(z_mm)
        ring_verts = []
        for u, v in uv_loop:
            x_mm, y_mm = uv_to_asymmetric_superellipse(
                u, v,
                spec["x_in"], spec["x_out"],
                spec["y_front"], spec["y_back"],
                spec["p"], spec["flat"],
            )
            pt = apply_nozzle_boss_recess(Vector((x_mm, y_mm, z_mm)))
            ring_verts.append(bm.verts.new((
                s1.mm_to_bu(side_sign * pt.x, scale_length),
                s1.mm_to_bu(pt.y, scale_length),
                s1.mm_to_bu(pt.z, scale_length),
            )))
        bm_rings.append(ring_verts)

    n = len(bm_rings[0])
    for r_i in range(len(bm_rings) - 1):
        r0 = bm_rings[r_i]
        r1 = bm_rings[r_i + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    # Quad caps: bottom rounded stem tip (dome -0.22 mm -> 10.98..11.00) and top head dome (+0.48 mm -> 42.53)
    def add_cap(boundary_verts, z_base_mm: float, dome_mm: float, flip: bool):
        spec = earbud_section_spec(z_base_mm)
        grid = {}
        idx = 0
        for i in range(EB_NX):
            grid[(i, 0)] = boundary_verts[idx]; idx += 1
        for j in range(EB_NY):
            grid[(EB_NX, j)] = boundary_verts[idx]; idx += 1
        for i in range(EB_NX, 0, -1):
            grid[(i, EB_NY)] = boundary_verts[idx]; idx += 1
        for j in range(EB_NY, 0, -1):
            grid[(0, j)] = boundary_verts[idx]; idx += 1
        for i in range(1, EB_NX):
            u = -1.0 + 2.0 * i / EB_NX
            for j in range(1, EB_NY):
                v = -1.0 + 2.0 * j / EB_NY
                r_inf = max(abs(u), abs(v))
                x_mm, y_mm = uv_to_asymmetric_superellipse(
                    u, v,
                    spec["x_in"], spec["x_out"],
                    spec["y_front"], spec["y_back"],
                    spec["p"], spec["flat"],
                )
                z_cap = z_base_mm + dome_mm * (1.0 - r_inf * r_inf)
                grid[(i, j)] = bm.verts.new((
                    s1.mm_to_bu(side_sign * x_mm, scale_length),
                    s1.mm_to_bu(y_mm, scale_length),
                    s1.mm_to_bu(z_cap, scale_length),
                ))
        for i in range(EB_NX):
            for j in range(EB_NY):
                v00, v10, v11, v01 = grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]
                if flip:
                    bm.faces.new((v00, v01, v11, v10))
                else:
                    bm.faces.new((v00, v10, v11, v01))

    add_cap(bm_rings[0], z_levels[0], -0.20, flip=True)
    add_cap(bm_rings[-1], z_levels[-1], 0.45, flip=False)

    obj = s1.finalize_mesh_obj(name, bm, col, mat_body, smooth=True)
    sub = obj.modifiers.new(name="Subsurf_Smooth", type="SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    return obj


def make_nozzle_transform(side_sign: float, scale_length: float) -> Matrix:
    origin = Vector((
        s1.mm_to_bu(side_sign * NOZZLE_ORIGIN_MM[0], scale_length),
        s1.mm_to_bu(NOZZLE_ORIGIN_MM[1], scale_length),
        s1.mm_to_bu(NOZZLE_ORIGIN_MM[2], scale_length),
    ))
    aim = nozzle_aim_dir(side_sign)
    rot = aim.to_track_quat("Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation(origin) @ rot


def build_earbud_nozzle(
    name: str,
    side_sign: float,
    parent_body: bpy.types.Object,
    col: bpy.types.Collection,
    mat_nozzle: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    """Distinct acoustic nozzle (oval 5.0 x 4.4 mm, length 5.2 mm, internal bore)."""
    # Local coords along +Z (0 = head boss interface, -1.2 = embedded root, +4.0 = front tip)
    # Profile: (t_mm, rx_mm, ry_mm)
    # Closed cross-section ring from inner bore back -> front lip -> outer retention rib -> embedded base
    profile = [
        (1.00, 0.001, 0.001),   # Closed inner acoustic bore floor (manifold)
        (1.00, 1.55, 1.35),
        (3.85, 1.60, 1.40),
        (4.00, 1.85, 1.62),     # Chamfered front rim
        (4.00, 2.25, 1.98),
        (3.85, 2.50, 2.20),
        (3.40, 2.68, 2.38),     # Tip retention lip (+0.18 mm)
        (2.85, 2.68, 2.38),
        (2.60, 2.45, 2.15),     # Neck waist
        (1.40, 2.45, 2.15),
        (0.50, 2.55, 2.25),     # Collar flange against head seat
        (-1.20, 2.35, 2.05),    # Embedded mechanical root inside head boss
        (-1.20, 0.001, 0.001),
    ]
    segs = 32
    bm = bmesh.new()
    bm_rings = []
    for t_mm, rx_mm, ry_mm in profile:
        if rx_mm < 0.01:
            v = bm.verts.new((0.0, 0.0, s1.mm_to_bu(t_mm, scale_length)))
            bm_rings.append([v])
        else:
            ring = []
            for i in range(segs):
                a = (2.0 * math.pi * i) / segs
                ring.append(bm.verts.new((
                    s1.mm_to_bu(rx_mm * math.cos(a), scale_length),
                    s1.mm_to_bu(ry_mm * math.sin(a), scale_length),
                    s1.mm_to_bu(t_mm, scale_length),
                )))
            bm_rings.append(ring)

    # Connect rings cleanly (pole triangles only at hidden inner bore floor & hidden root cap)
    for r_i in range(len(bm_rings) - 1):
        r0, r1 = bm_rings[r_i], bm_rings[r_i + 1]
        if len(r0) == 1:
            c = r0[0]
            for i in range(segs):
                j = (i + 1) % segs
                bm.faces.new((c, r1[j], r1[i]))
        elif len(r1) == 1:
            c = r1[0]
            for i in range(segs):
                j = (i + 1) % segs
                bm.faces.new((r0[i], r0[j], c))
        else:
            for i in range(segs):
                j = (i + 1) % segs
                bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    obj = s1.finalize_mesh_obj(name, bm, col, mat_nozzle, smooth=True)
    obj.parent = parent_body
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = make_nozzle_transform(side_sign, scale_length)
    return obj


def build_earbud_tip(
    name: str,
    parent_nozzle: bpy.types.Object,
    col: bpy.types.Collection,
    mat_tip: bpy.types.Material,
    scale_length: float,
) -> bpy.types.Object:
    """Distinct silicone ear tip (double-wall mushroom dome 9.8 x 9.2 mm, clear of earbud body)."""
    # Local coords matching Nozzle (+Z along aim_dir)
    # Inner mounting sleeve (t = 1.85 -> 4.30 mm, rx=2.30, ry=2.00) -> front opening -> outer umbrella skirt (t = 7.25 -> 2.15 mm)
    profile = [
        (1.90, 2.30, 2.00),   # Inner sleeve rear rim
        (4.15, 2.30, 2.00),   # Inner sleeve front
        (5.20, 1.80, 1.60),   # Sound bore aperture
        (6.30, 1.75, 1.55),   # Front inner lip
        (7.05, 2.25, 2.00),   # Front crown inner curve
        (7.25, 3.00, 2.75),   # Front crown apex
        (6.85, 3.90, 3.60),   # Dome shoulder
        (5.80, 4.65, 4.35),   # Dome curve
        (4.40, 4.90, 4.60),   # Max diameter 9.8 x 9.2 mm
        (3.15, 4.82, 4.52),   # Skirt flank
        (2.25, 4.50, 4.20),   # Skirt rear taper
        (2.10, 4.10, 3.82),   # Rolled rear skirt edge (thick 0.85 mm)
        (2.35, 3.75, 3.48),   # Inner skirt wall going forward
        (3.75, 3.80, 3.52),   # Inner cavity under umbrella
        (4.20, 3.15, 2.85),   # Underside junction to mounting sleeve
        (2.20, 2.95, 2.65),   # Outer wall of inner sleeve
        (1.85, 2.65, 2.35),   # Rear collar bevel
    ]
    segs = 32
    bm = bmesh.new()
    bm_rings = []
    for t_mm, rx_mm, ry_mm in profile:
        ring = []
        for i in range(segs):
            a = (2.0 * math.pi * i) / segs
            ring.append(bm.verts.new((
                s1.mm_to_bu(rx_mm * math.cos(a), scale_length),
                s1.mm_to_bu(ry_mm * math.sin(a), scale_length),
                s1.mm_to_bu(t_mm, scale_length),
            )))
        bm_rings.append(ring)

    n_rings = len(bm_rings)
    for r_i in range(n_rings):
        r0 = bm_rings[r_i]
        r1 = bm_rings[(r_i + 1) % n_rings]  # Closed toroidal cross-section!
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    obj = s1.finalize_mesh_obj(name, bm, col, mat_tip, smooth=True)
    obj.parent = parent_nozzle
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.scale = (1.0, 1.0, 1.0)
    return obj


# ---------------------------------------------------------------------------
# Topology & Geometry Checks
# ---------------------------------------------------------------------------
def inspect_topology(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph, scale_length: float) -> dict:
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(eo.matrix_world)

    n_verts = len(bm.verts)
    n_faces = len(bm.faces)
    n_quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    n_tris = sum(1 for f in bm.faces if len(f.verts) == 3)
    n_ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    non_manif = sum(1 for e in bm.edges if not e.is_manifold)
    degen_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-10)

    visited = set()
    islands = 0
    for v in bm.verts:
        if v.index in visited:
            continue
        islands += 1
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

    xs = [s1.bu_to_mm(v.co.x, scale_length) for v in bm.verts]
    ys = [s1.bu_to_mm(v.co.y, scale_length) for v in bm.verts]
    zs = [s1.bu_to_mm(v.co.z, scale_length) for v in bm.verts]
    bbox = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "dims": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }
    bm.free()
    eo.to_mesh_clear()
    return {
        "verts": n_verts,
        "faces": n_faces,
        "quads": n_quads,
        "tris": n_tris,
        "ngons": n_ngons,
        "non_manifold_edges": non_manif,
        "degenerate_faces": degen_faces,
        "connected_islands": islands,
        "bbox_mm": bbox,
    }


def merge_eval_data(evals: list[dict], scale_length: float) -> dict:
    """Combine multiple evaluated component dicts into a composite assembly audit dict."""
    import bmesh as _bm
    from mathutils.bvhtree import BVHTree as _BVH

    verts = []
    tris = []
    tri_meta = []
    seeds = []
    non_manif = 0
    bm_all = _bm.new()
    for d in evals:
        verts.extend(d["verts"])
        tris.extend(d["tris"])
        tri_meta.extend(d["tri_meta"])
        seeds.extend(d["seeds"])
        non_manif += d["non_manifold"]
        for tri in d["tris"]:
            vs = [bm_all.verts.new(p) for p in tri]
            bm_all.faces.new(vs)
    bvh = _BVH.FromBMesh(bm_all)
    bm_all.free()

    xs = [s1.bu_to_mm(v.x, scale_length) for v in verts]
    ys = [s1.bu_to_mm(v.y, scale_length) for v in verts]
    zs = [s1.bu_to_mm(v.z, scale_length) for v in verts]
    return {
        "verts": verts,
        "tris": tris,
        "tri_meta": tri_meta,
        "bvh": bvh,
        "seeds": seeds,
        "non_manifold": non_manif,
        "n_tris": len(tris),
        "bbox_mm": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
            "dims": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
        },
    }


def make_wireframe_material(name: str) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.5
    wire = nt.nodes.new("ShaderNodeWireframe")
    wire.use_pixel_size = True
    wire.inputs["Size"].default_value = 1.2
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.55, 0.55, 0.56, 1.0)
    mix.inputs["B"].default_value = (0.04, 0.04, 0.045, 1.0)
    nt.links.new(wire.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def cut_front_half_y(objs: list[bpy.types.Object], col: bpy.types.Collection, scale_length: float) -> None:
    """In-memory Y < -1.5 mm section cut on case only to expose earbuds inside closed case."""
    for o in objs:
        cbm = bmesh.new()
        bmesh.ops.create_cube(cbm, size=1.0)
        bmesh.ops.scale(cbm, vec=(mm_to_bu_s(90.0, scale_length), mm_to_bu_s(40.0, scale_length), mm_to_bu_s(100.0, scale_length)), verts=cbm.verts)
        bmesh.ops.translate(cbm, vec=Vector((0.0, mm_to_bu_s(-21.5, scale_length), mm_to_bu_s(25.0, scale_length))), verts=cbm.verts)
        bmesh.ops.transform(cbm, matrix=o.matrix_world.inverted(), verts=cbm.verts)
        s1.apply_boolean_cut(o, cbm, col, f"_ycut_{o.name}", parent=o.parent)


def mm_to_bu_s(v: float, scale_length: float) -> float:
    return s1.mm_to_bu(v, scale_length)


# ---------------------------------------------------------------------------
# Main Step 2 Pipeline
# ---------------------------------------------------------------------------
def main() -> None:
    t0 = time.perf_counter()

    base_dir = Path(__file__).resolve().parent.parent
    blend_path = base_dir / "Blender" / "NOVA_ONE_Greybox_v004_step2.blend"
    renders_dir = base_dir / "Renders"
    reports_dir = base_dir / "Reports"

    scene = bpy.context.scene
    scale_length = s1.assert_units(scene)

    root_col = scene.collection
    col_earbuds = s1.get_or_create_collection("PRODUCT_EARBUDS", root_col)
    col_case = bpy.data.collections["PRODUCT_CASE"]
    col_studio = bpy.data.collections["STUDIO"]
    cam = bpy.data.objects["Camera_Main_3Q"]

    # Neutral grey clay materials for Step 2 (no Silver/Graphite LookDev)
    mat_eb_body = s1.make_neutral_mat("Grey_Earbud_Body", 0.56, 0.36)
    mat_eb_nozzle = s1.make_neutral_mat("Grey_Earbud_Nozzle", 0.24, 0.45)
    mat_eb_tip = s1.make_neutral_mat("Grey_Earbud_Tip", 0.12, 0.66)

    # Build Right (+1) and Left (-1) earbuds
    eb_right = build_earbud_body("NOVA_Earbud_Right", 1.0, col_earbuds, mat_eb_body, scale_length)
    noz_right = build_earbud_nozzle("NOVA_Earbud_Right_Nozzle", 1.0, eb_right, col_earbuds, mat_eb_nozzle, scale_length)
    tip_right = build_earbud_tip("NOVA_Earbud_Right_Tip", noz_right, col_earbuds, mat_eb_tip, scale_length)

    eb_left = build_earbud_body("NOVA_Earbud_Left", -1.0, col_earbuds, mat_eb_body, scale_length)
    noz_left = build_earbud_nozzle("NOVA_Earbud_Left_Nozzle", -1.0, eb_left, col_earbuds, mat_eb_nozzle, scale_length)
    tip_left = build_earbud_tip("NOVA_Earbud_Left_Tip", noz_left, col_earbuds, mat_eb_tip, scale_length)

    all_eb_objs = [eb_left, noz_left, tip_left, eb_right, noz_right, tip_right]
    case_objs = [
        bpy.data.objects["NOVA_Case_Base"],
        bpy.data.objects["NOVA_Case_Lid"],
        bpy.data.objects["NOVA_Case_Lid_Liner"],
        bpy.data.objects["NOVA_Case_Hinge_Base"],
        bpy.data.objects["NOVA_Case_Hinge_Lid"],
    ]
    pivot = bpy.data.objects["NOVA_Lid_Pivot"]

    # Save Step 2 .blend in open state (-95 deg) before any in-memory diagnostic cuts
    pivot.rotation_euler = (math.radians(s1.OPEN_ANGLE_DEG), 0.0, 0.0)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # -----------------------------------------------------------------------
    # Geometry, Topology, Clearance, Trajectory & Extraction Audit
    # -----------------------------------------------------------------------
    dg = bpy.context.evaluated_depsgraph_get()
    topo_report = {o.name: inspect_topology(o, dg, scale_length) for o in all_eb_objs}

    # Exact symmetry check Left vs Right
    sym_err_mm = {}
    for lname, rname in (
        ("NOVA_Earbud_Left", "NOVA_Earbud_Right"),
        ("NOVA_Earbud_Left_Nozzle", "NOVA_Earbud_Right_Nozzle"),
        ("NOVA_Earbud_Left_Tip", "NOVA_Earbud_Right_Tip"),
    ):
        bl, br = topo_report[lname]["bbox_mm"], topo_report[rname]["bbox_mm"]
        sym_err_mm[f"{lname}<->{rname}"] = {
            "err_x_min_max_mm": round(max(abs(bl["x"][0] + br["x"][1]), abs(bl["x"][1] + br["x"][0])), 4),
            "err_y_mm": round(max(abs(bl["y"][0] - br["y"][0]), abs(bl["y"][1] - br["y"][1])), 4),
            "err_z_mm": round(max(abs(bl["z"][0] - br["z"][0]), abs(bl["z"][1] - br["z"][1])), 4),
        }

    eval_eb = {o.name: s1.eval_mesh_world(o, dg, scale_length) for o in all_eb_objs}
    asm_left = merge_eval_data([eval_eb["NOVA_Earbud_Left"], eval_eb["NOVA_Earbud_Left_Nozzle"], eval_eb["NOVA_Earbud_Left_Tip"]], scale_length)
    asm_right = merge_eval_data([eval_eb["NOVA_Earbud_Right"], eval_eb["NOVA_Earbud_Right_Nozzle"], eval_eb["NOVA_Earbud_Right_Tip"]], scale_length)

    # Intra-earbud & inter-earbud relationships
    intra_inter_pairs = {
        "Right_Body <-> Right_Nozzle (intentional mount)": s1.measure_pair(eval_eb["NOVA_Earbud_Right"], eval_eb["NOVA_Earbud_Right_Nozzle"], scale_length),
        "Right_Nozzle <-> Right_Tip (intentional mount)": s1.measure_pair(eval_eb["NOVA_Earbud_Right_Nozzle"], eval_eb["NOVA_Earbud_Right_Tip"], scale_length),
        "Right_Body <-> Right_Tip (must be SEPARATED)": s1.measure_pair(eval_eb["NOVA_Earbud_Right"], eval_eb["NOVA_Earbud_Right_Tip"], scale_length),
        "Left_Body <-> Left_Nozzle (intentional mount)": s1.measure_pair(eval_eb["NOVA_Earbud_Left"], eval_eb["NOVA_Earbud_Left_Nozzle"], scale_length),
        "Left_Nozzle <-> Left_Tip (intentional mount)": s1.measure_pair(eval_eb["NOVA_Earbud_Left_Nozzle"], eval_eb["NOVA_Earbud_Left_Tip"], scale_length),
        "Left_Body <-> Left_Tip (must be SEPARATED)": s1.measure_pair(eval_eb["NOVA_Earbud_Left"], eval_eb["NOVA_Earbud_Left_Tip"], scale_length),
        "Assembly_Left <-> Assembly_Right": s1.measure_pair(asm_left, asm_right, scale_length),
    }

    # Fixed case clearances (Base & Hinge_Base)
    eval_base = s1.eval_mesh_world(bpy.data.objects["NOVA_Case_Base"], dg, scale_length)
    eval_hinge_base = s1.eval_mesh_world(bpy.data.objects["NOVA_Case_Hinge_Base"], dg, scale_length)
    fixed_case_clearances = {
        "Assembly_Left <-> NOVA_Case_Base": s1.measure_pair(asm_left, eval_base, scale_length),
        "Assembly_Right <-> NOVA_Case_Base": s1.measure_pair(asm_right, eval_base, scale_length),
        "Assembly_Left <-> NOVA_Case_Hinge_Base": s1.measure_pair(asm_left, eval_hinge_base, scale_length),
        "Assembly_Right <-> NOVA_Case_Hinge_Base": s1.measure_pair(asm_right, eval_hinge_base, scale_length),
    }

    # Adaptive trajectory sweep 0 -> -95 deg: moving Lid, Liner, Hinge_Lid vs static Earbud assemblies
    asm_both = merge_eval_data([asm_left, asm_right], scale_length)
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    dg0 = bpy.context.evaluated_depsgraph_get()
    p_world = pivot.matrix_world.translation.copy()
    u_world = (pivot.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()

    mobile_objs = [
        bpy.data.objects["NOVA_Case_Lid"],
        bpy.data.objects["NOVA_Case_Lid_Liner"],
        bpy.data.objects["NOVA_Case_Hinge_Lid"],
    ]
    r_axis_map = {}
    for mo in mobile_objs:
        md0 = s1.eval_mesh_world(mo, dg0, scale_length)
        ra, _ = s1.compute_radii_mm(md0["verts"], p_world, u_world, scale_length)
        r_axis_map[mo.name] = ra

    base_angles = [float(-5 * k) for k in range(int(abs(s1.OPEN_ANGLE_DEG) // 5) + 1)]
    if base_angles[-1] != s1.OPEN_ANGLE_DEG:
        base_angles.append(s1.OPEN_ANGLE_DEG)

    lid_vs_earbuds = {}
    m_cache = {}
    for mo in mobile_objs:
        r_axis = r_axis_map[mo.name]
        pcache = {}

        def get_m(ang: float) -> dict:
            a = round(ang, 4)
            if a not in pcache:
                key = (mo.name, a)
                if key not in m_cache:
                    pivot.rotation_euler = (math.radians(a), 0.0, 0.0)
                    bpy.context.view_layer.update()
                    m_cache[key] = s1.eval_mesh_world(mo, bpy.context.evaluated_depsgraph_get(), scale_length)
                pcache[a] = s1.measure_pair(m_cache[key], asm_both, scale_length)
            return pcache[a]

        for a in base_angles:
            get_m(a)
        for step_target in (1.0, 0.25, 0.10):
            sa = sorted(pcache.keys(), reverse=True)
            for idx in range(len(sa) - 1):
                a0, a1 = sa[idx], sa[idx + 1]
                da = abs(a0 - a1)
                if da <= step_target + 1e-5:
                    continue
                m0, m1 = pcache[a0], pcache[a1]
                d0, d1 = m0["dist_mm"], m1["dist_mm"]
                delta_arc = 2.0 * r_axis * math.sin(math.radians(da) * 0.5)
                cert = (m0["status"] == "SEPARATED" and m1["status"] == "SEPARATED" and (d0 + d1) > delta_arc)
                both_col = (m0["status"] != "SEPARATED" and m1["status"] != "SEPARATED")
                if (not both_col) and ((not cert) or (min(d0, d1) < 1.0 and abs(d0 - d1) > 0.5)):
                    n_sub = max(2, int(round(da / step_target)))
                    for k in range(1, n_sub):
                        get_m(a0 + (a1 - a0) * (k / n_sub))

        sa = sorted(pcache.keys(), reverse=True)
        cols = [{"angle": a, **pcache[a]} for a in sa if pcache[a]["status"] != "SEPARATED"]
        min_a = min(sa, key=lambda a: pcache[a]["dist_mm"])
        uncert = []
        for idx in range(len(sa) - 1):
            a0, a1 = sa[idx], sa[idx + 1]
            da = abs(a0 - a1)
            d0, d1 = pcache[a0]["dist_mm"], pcache[a1]["dist_mm"]
            delta_arc = 2.0 * r_axis * math.sin(math.radians(da) * 0.5)
            if not (pcache[a0]["status"] == "SEPARATED" and pcache[a1]["status"] == "SEPARATED" and (d0 + d1) > delta_arc):
                uncert.append({"a0": a0, "a1": a1, "d0_mm": d0, "d1_mm": d1, "delta_arc_mm": round(delta_arc, 4)})
        lid_vs_earbuds[f"{mo.name} <-> Both_Earbuds"] = {
            "r_axis_mm": r_axis,
            "angles_tested": len(sa),
            "key_angles": {str(a): pcache[a] for a in (0.0, -45.0, s1.OPEN_ANGLE_DEG)},
            "min_dist_mm": pcache[min_a]["dist_mm"],
            "min_dist_angle_deg": min_a,
            "collision_count": len(cols),
            "uncertified_count": len(uncert),
        }

    # Vertical extraction test (+Z lift dz = 0 -> +40 mm at -95 deg open)
    pivot.rotation_euler = (math.radians(s1.OPEN_ANGLE_DEG), 0.0, 0.0)
    bpy.context.view_layer.update()
    dg_open = bpy.context.evaluated_depsgraph_get()
    eval_case_open = merge_eval_data([s1.eval_mesh_world(o, dg_open, scale_length) for o in case_objs], scale_length)

    extraction_steps = []
    min_extract_dist = float("inf")
    extract_collisions = 0
    for dz_mm in range(0, 42, 2):
        dz_bu = s1.mm_to_bu(float(dz_mm), scale_length)
        eb_left.location.z = dz_bu
        eb_right.location.z = dz_bu
        bpy.context.view_layer.update()
        dg_lift = bpy.context.evaluated_depsgraph_get()
        l_lift = merge_eval_data([s1.eval_mesh_world(o, dg_lift, scale_length) for o in (eb_left, noz_left, tip_left)], scale_length)
        r_lift = merge_eval_data([s1.eval_mesh_world(o, dg_lift, scale_length) for o in (eb_right, noz_right, tip_right)], scale_length)
        both_lift = merge_eval_data([l_lift, r_lift], scale_length)
        m_ext = s1.measure_pair(both_lift, eval_case_open, scale_length)
        if m_ext["status"] != "SEPARATED":
            extract_collisions += 1
        if m_ext["dist_mm"] < min_extract_dist:
            min_extract_dist = m_ext["dist_mm"]
        extraction_steps.append({"dz_mm": dz_mm, "status": m_ext["status"], "dist_mm": m_ext["dist_mm"]})

    # Restore earbuds z = 0
    eb_left.location.z = 0.0
    eb_right.location.z = 0.0
    bpy.context.view_layer.update()

    # -----------------------------------------------------------------------
    # Render 9 Diagnostic Views
    # -----------------------------------------------------------------------
    device_used = s1.configure_render(scene)

    # 1-6 & 9: Isolated earbuds (hide case temporarily)
    for co in case_objs:
        co.hide_render = True
    # Adjust floor Z up to z=10.95 mm temporarily so isolated earbuds rest cleanly on studio floor
    floor_obj = bpy.data.objects["Studio_Cyclorama"]
    floor_obj.location.z = s1.mm_to_bu(10.98, scale_length)
    bpy.context.view_layer.update()

    # Move Studio lights slightly closer to earbud midpoint (z ~ 27 mm)
    s1.render_view(scene, cam, (88.0, -145.0, 62.0), (0.0, -1.0, 27.5), 85.0, RES_MAIN, renders_dir / "01_earbuds_three_quarter.png", scale_length)
    s1.render_view(scene, cam, (165.0, -1.0, 28.0), (0.0, -1.0, 27.5), 85.0, RES_DIAG, renders_dir / "02_earbuds_profile.png", scale_length)
    s1.render_view(scene, cam, (0.0, -145.0, 28.5), (0.0, -1.0, 27.5), 85.0, RES_DIAG, renders_dir / "03_earbuds_front.png", scale_length)
    s1.render_view(scene, cam, (0.0, 145.0, 29.0), (0.0, -1.0, 27.5), 85.0, RES_DIAG, renders_dir / "04_earbuds_rear.png", scale_length)
    s1.render_view(scene, cam, (68.0, -52.0, 34.0), (15.5, -0.5, 29.5), 85.0, RES_DIAG, renders_dir / "05_closeup_head_stem_transition.png", scale_length)
    s1.render_view(scene, cam, (32.0, -68.0, 44.0), (10.5, -1.5, 36.5), 85.0, RES_DIAG, renders_dir / "06_closeup_nozzle_tip.png", scale_length)

    # 9: Wireframe topology closeup on Right earbud
    mat_wire = make_wireframe_material("Wire_Grey_Topology")
    eb_right.data.materials[0] = mat_wire
    s1.render_view(scene, cam, (56.0, -64.0, 38.0), (14.5, -1.0, 29.5), 85.0, RES_DIAG, renders_dir / "09_wireframe_topology_earbud.png", scale_length)
    eb_right.data.materials[0] = mat_eb_body

    # 7: Earbuds installed in open case (-95 deg)
    floor_obj.location.z = 0.0
    for co in case_objs:
        co.hide_render = False
    pivot.rotation_euler = (math.radians(s1.OPEN_ANGLE_DEG), 0.0, 0.0)
    bpy.context.view_layer.update()
    s1.render_view(scene, cam, (168.0, -295.0, 178.0), (0.0, 4.0, 30.0), 85.0, RES_MAIN, renders_dir / "07_earbuds_in_case_open.png", scale_length)

    # 8: In-memory closed-case clearance section (cut front wall of case at Y < -1.5 mm, keep earbuds intact)
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    cut_front_half_y([bpy.data.objects["NOVA_Case_Base"], bpy.data.objects["NOVA_Case_Lid"], bpy.data.objects["NOVA_Case_Lid_Liner"]], col_case, scale_length)
    bpy.context.view_layer.update()
    s1.render_view(scene, cam, (0.0, -210.0, 36.0), (0.0, 0.0, 28.0), 85.0, RES_DIAG, renders_dir / "08_clearance_section_closed.png", scale_length)

    t_total = time.perf_counter() - t0
    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)

    audit_out = {
        "units": {
            "system": scene.unit_settings.system,
            "scale_length": scale_length,
            "length_unit": scene.unit_settings.length_unit,
        },
        "device": device_used,
        "topology": topo_report,
        "assemblies_bbox_mm": {
            "Assembly_Left": asm_left["bbox_mm"],
            "Assembly_Right": asm_right["bbox_mm"],
        },
        "symmetry_error_mm": sym_err_mm,
        "intra_inter_pairs": intra_inter_pairs,
        "fixed_case_clearances": fixed_case_clearances,
        "lid_trajectory_vs_earbuds": lid_vs_earbuds,
        "vertical_extraction_test": {
            "collisions": extract_collisions,
            "min_dist_mm": round(min_extract_dist, 4),
            "steps": extraction_steps,
        },
        "runtime_s": round(t_total, 3),
        "peak_rss_mb": round(peak_rss_mb, 2),
    }

    report_path = reports_dir / "step2_earbuds_audit.json"
    report_path.write_text(json.dumps(audit_out, indent=2), encoding="utf-8")

    print("=== NOVA ONE v004 STEP 2 COMPLETE ===")
    print(f"BLEND_PATH: {blend_path}")
    print(f"AUDIT_JSON: {report_path}")
    print(f"DEVICE: {device_used}")
    print("ASSEMBLY_LEFT_BBOX:", asm_left["bbox_mm"])
    print("ASSEMBLY_RIGHT_BBOX:", asm_right["bbox_mm"])
    for k, v in topo_report.items():
        print(f"TOPO [{k}]: verts={v['verts']} faces={v['faces']} quads={v['quads']} ngons={v['ngons']} non_manif={v['non_manifold_edges']} degen={v['degenerate_faces']} islands={v['connected_islands']}")
    for k, v in intra_inter_pairs.items():
        print(f"PAIR [{k}]: status={v['status']} dist={v['dist_mm']}mm overlap={v['overlap_pairs']}")
    for k, v in fixed_case_clearances.items():
        print(f"CASE_CLR [{k}]: status={v['status']} dist={v['dist_mm']}mm")
    for k, v in lid_vs_earbuds.items():
        print(f"TRAJ [{k}]: min={v['min_dist_mm']}mm@{v['min_dist_angle_deg']}deg cols={v['collision_count']} uncert={v['uncertified_count']}")
    print(f"EXTRACTION_0_40MM: cols={extract_collisions} min_dist={min_extract_dist:.4f}mm")
    print(f"RUNTIME_S: {t_total:.3f} | PEAK_RSS_MB: {peak_rss_mb:.2f}")


if __name__ == "__main__":
    main()
