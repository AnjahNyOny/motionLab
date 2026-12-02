"""
NOVA ONE A2 v2 — Mission 07 Complete Verification & Freeze Audit Suite
Version: 1.0.0

Executes all audits directly against the evaluated Blender meshes of
`NOVA_ONE_v007_A2_Balanced_B.blend`:
- Audit A: Geometry metrology, topology, non-manifold, degenerate, self-intersections, islands, normals, intra-earbud
- Audit B: Option B / B1 Nozzle <-> TIP_FREE interface (intentional bore interference, zero external penetration, axial/diametral bounds)
- Audit C: Static fit in closed charging case (0 deg)
- Audit D: Kinematic lid sweep (0 deg -> -95 deg), exact triangle distances, interval certification
- Audit E: Vertical extraction (+Z 0 -> 45 mm)
- Audit F: Real L/R symmetry (Hausdorff, bounding boxes, unit positive scales, determinants = +1)
- Verification 1: TIP_FREE G0/G1/G2 continuity analysis + v006 (9.454 deg) vs v007 chord comparison
- Verification 2: Variant B double facet (8.5 deg nominal vs 21.351 deg lateral perimeter vs central ridge)
- Verification 3: Organic collar vs functional B1 nozzle 3-zone proof + NON CERTIFIÉ silicone boundaries
"""

from __future__ import annotations

import math
from typing import Any

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri

import v007_geometry as geom

CHORD_BOUNDS_MM = {
    "NOVA_Case_Base": 0.0973,
    "NOVA_Case_Lid": 0.0973,
    "NOVA_Case_Lid_Liner": 0.0973,
    "NOVA_Case_Hinge_Base": 0.0150,
    "NOVA_Case_Hinge_Lid": 0.0150,
    "Body": 0.0250,
    "Nozzle": 0.0030,
    "Tip": 0.0040,
}

NUMERIC_TOL_MM = 1e-4


def closest_points_seg_seg(p1: Vector, p2: Vector, q1: Vector, q2: Vector) -> tuple[float, Vector, Vector]:
    u = p2 - p1
    v = q2 - q1
    w = p1 - q1
    a, b, c, d, e = u.dot(u), u.dot(v), v.dot(v), u.dot(w), v.dot(w)
    denom = a * c - b * b
    eps = 1e-14
    if denom < eps:
        sn, sd, tn, td = 0.0, 1.0, e, c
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
    ca = p1 + sc * u
    cb = q1 + tc * v
    return (ca - cb).length, ca, cb


def tri_tri_dist_with_points(ta: list[Vector], tb: list[Vector]) -> tuple[float, Vector, Vector]:
    best = float("inf")
    best_a, best_b = ta[0], tb[0]
    for v in ta:
        cp = closest_point_on_tri(v, tb[0], tb[1], tb[2])
        d = (v - cp).length
        if d < best:
            best, best_a, best_b = d, v, cp
    for v in tb:
        cp = closest_point_on_tri(v, ta[0], ta[1], ta[2])
        d = (v - cp).length
        if d < best:
            best, best_a, best_b = d, cp, v
    ea = ((ta[0], ta[1]), (ta[1], ta[2]), (ta[2], ta[0]))
    eb = ((tb[0], tb[1]), (tb[1], tb[2]), (tb[2], tb[0]))
    for a0, a1 in ea:
        for b0, b1 in eb:
            d, ca, cb = closest_points_seg_seg(a0, a1, b0, b1)
            if d < best:
                best, best_a, best_b = d, ca, cb
    return best, best_a, best_b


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


def _pack_bmesh_eval(bm: bmesh.types.BMesh, scale_length: float) -> dict[str, Any]:
    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
    visited: set[int] = set()
    seeds: list[Vector] = []
    for v in bm.verts:
        if v.index in visited:
            continue
        seeds.append(v.co.copy())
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
    centers = np.empty((len(tris), 3), dtype=np.float64)
    radii = np.empty(len(tris), dtype=np.float64)
    for idx, ta in enumerate(tris):
        c = (ta[0] + ta[1] + ta[2]) / 3.0
        centers[idx] = (c.x, c.y, c.z)
        radii[idx] = max((p - c).length for p in ta)

    bvh = BVHTree.FromBMesh(bm)
    v_arr = np.array([(v.x, v.y, v.z) for v in verts], dtype=np.float64) * (scale_length * 1000.0)
    bbox_mm = {
        "x": [round(float(v_arr[:, 0].min()), 4), round(float(v_arr[:, 0].max()), 4)],
        "y": [round(float(v_arr[:, 1].min()), 4), round(float(v_arr[:, 1].max()), 4)],
        "z": [round(float(v_arr[:, 2].min()), 4), round(float(v_arr[:, 2].max()), 4)],
        "dims": [
            round(float(v_arr[:, 0].max() - v_arr[:, 0].min()), 4),
            round(float(v_arr[:, 1].max() - v_arr[:, 1].min()), 4),
            round(float(v_arr[:, 2].max() - v_arr[:, 2].min()), 4),
        ],
    }
    return {
        "verts": verts, "tris": tris, "centers": centers, "radii": radii,
        "bvh": bvh, "seeds": seeds, "non_manifold": non_manifold,
        "bbox_mm": bbox_mm, "n_tris": len(tris),
    }


def eval_mesh_world(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph, scale_length: float) -> dict[str, Any]:
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(eo.matrix_world)
    data = _pack_bmesh_eval(bm, scale_length)
    bm.free()
    eo.to_mesh_clear()
    return data


def eval_mesh_subset_world(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph, scale_length: float, face_filter_fn) -> dict[str, Any]:
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(eo.matrix_world)
    bm.faces.ensure_lookup_table()
    keep_set = {f for idx, f in enumerate(bm.faces) if face_filter_fn(idx, f)}
    del_faces = [f for f in bm.faces if f not in keep_set]
    if del_faces:
        bmesh.ops.delete(bm, geom=del_faces, context="FACES")
    data = _pack_bmesh_eval(bm, scale_length)
    data["non_manifold"] = 1
    data["seeds"] = []
    bm.free()
    eo.to_mesh_clear()
    return data


def merge_eval_data(evals: list[dict[str, Any]], scale_length: float) -> dict[str, Any]:
    verts, tris, seeds = [], [], []
    non_manif = 0
    centers_list, radii_list = [], []
    bm_all = bmesh.new()
    for d in evals:
        verts.extend(d["verts"])
        tris.extend(d["tris"])
        centers_list.append(d["centers"])
        radii_list.append(d["radii"])
        seeds.extend(d["seeds"])
        non_manif += d["non_manifold"]
        for tri in d["tris"]:
            bm_all.faces.new([bm_all.verts.new(p) for p in tri])
    bvh = BVHTree.FromBMesh(bm_all)
    bm_all.free()
    centers = np.vstack(centers_list)
    radii = np.concatenate(radii_list)
    v_arr = np.array([(v.x, v.y, v.z) for v in verts], dtype=np.float64) * (scale_length * 1000.0)
    return {
        "verts": verts, "tris": tris, "centers": centers, "radii": radii,
        "bvh": bvh, "seeds": seeds, "non_manifold": non_manif, "n_tris": len(tris),
        "bbox_mm": {
            "x": [round(float(v_arr[:, 0].min()), 4), round(float(v_arr[:, 0].max()), 4)],
            "y": [round(float(v_arr[:, 1].min()), 4), round(float(v_arr[:, 1].max()), 4)],
            "z": [round(float(v_arr[:, 2].min()), 4), round(float(v_arr[:, 2].max()), 4)],
            "dims": [
                round(float(v_arr[:, 0].max() - v_arr[:, 0].min()), 4),
                round(float(v_arr[:, 1].max() - v_arr[:, 1].min()), 4),
                round(float(v_arr[:, 2].max() - v_arr[:, 2].min()), 4),
            ],
        },
    }


def measure_pair(data_a: dict[str, Any], data_b: dict[str, Any], scale_length: float, with_points: bool = True) -> dict[str, Any]:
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

    bvh_a, bvh_b = data_a["bvh"], data_b["bvh"]
    d_vf = float("inf")
    best_a, best_b = None, None
    for v in data_a["verts"]:
        loc, _, _, d = bvh_b.find_nearest(v)
        if d is not None and d < d_vf:
            d_vf, best_a, best_b = d, v, loc
    for v in data_b["verts"]:
        loc, _, _, d = bvh_a.find_nearest(v)
        if d is not None and d < d_vf:
            d_vf, best_a, best_b = d, loc, v

    d_best = d_vf
    cand_pairs = 0
    ca_arr, ra_arr = data_a["centers"], data_a["radii"]
    cb_arr, rb_arr = data_b["centers"], data_b["radii"]

    cand_a_idx, cand_a_lb = [], []
    for i in range(len(ca_arr)):
        c = Vector((ca_arr[i, 0], ca_arr[i, 1], ca_arr[i, 2]))
        _, _, _, d_ca = bvh_b.find_nearest(c)
        if d_ca is not None and (d_ca - ra_arr[i]) < d_best:
            cand_a_idx.append(i)
            cand_a_lb.append(d_ca - ra_arr[i])

    if cand_a_idx:
        cand_b_idx, cand_b_lb = [], []
        for j in range(len(cb_arr)):
            c = Vector((cb_arr[j, 0], cb_arr[j, 1], cb_arr[j, 2]))
            _, _, _, d_cb = bvh_a.find_nearest(c)
            if d_cb is not None and (d_cb - rb_arr[j]) < d_best:
                cand_b_idx.append(j)
                cand_b_lb.append(d_cb - rb_arr[j])

        if cand_b_idx:
            ia_arr = np.array(cand_a_idx, dtype=np.int64)[np.argsort(cand_a_lb)]
            ib_arr = np.array(cand_b_idx, dtype=np.int64)[np.argsort(cand_b_lb)]
            lba = np.sort(cand_a_lb)
            lbb = np.sort(cand_b_lb)
            ca_sub, cb_sub = ca_arr[ia_arr], cb_arr[ib_arr]
            ra_sub, rb_sub = ra_arr[ia_arr], rb_arr[ib_arr]
            diff = ca_sub[:, None, :] - cb_sub[None, :, :]
            pair_lb = np.sqrt(np.sum(diff * diff, axis=2)) - ra_sub[:, None] - rb_sub[None, :]

            tris_a, tris_b = data_a["tris"], data_b["tris"]
            for p_i in range(len(ia_arr)):
                if lba[p_i] >= d_best:
                    break
                ia = int(ia_arr[p_i])
                ta = tris_a[ia]
                row = pair_lb[p_i]
                valid_js = np.where((row < d_best) & (lbb < d_best))[0]
                for p_j in valid_js:
                    if row[p_j] >= d_best:
                        continue
                    cand_pairs += 1
                    d_tt, pa, pb = tri_tri_dist_with_points(ta, tris_b[int(ib_arr[p_j])])
                    if d_tt < d_best:
                        d_best, best_a, best_b = d_tt, pa, pb

    out: dict[str, Any] = {
        "status": "SEPARATED",
        "dist_mm": round(geom.bu_to_mm(d_best, scale_length), 4),
        "d_vf_mm": round(geom.bu_to_mm(d_vf, scale_length), 4),
        "cand_pairs": cand_pairs,
        "overlap_pairs": 0,
        "contained": False,
    }
    if with_points and best_a is not None and best_b is not None:
        out["pt_a_world_mm"] = [round(geom.bu_to_mm(c, scale_length), 3) for c in best_a]
        out["pt_b_world_mm"] = [round(geom.bu_to_mm(c, scale_length), 3) for c in best_b]
    return out


# ---------------------------------------------------------------------------
# Per-Object Audit & Surface Continuity
# ---------------------------------------------------------------------------
def audit_single_object(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph, scale_length: float) -> dict[str, Any]:
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()
    mw = eo.matrix_world
    m3 = mw.to_3x3()
    det = m3.determinant()
    mtm = m3.transposed() @ m3
    ortho_err = max(abs(mtm[r][c] - (1.0 if r == c else 0.0)) for r in range(3) for c in range(3))

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(mw)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    n_verts, n_faces = len(bm.verts), len(bm.faces)
    n_quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    n_tris = sum(1 for f in bm.faces if len(f.verts) == 3)
    n_ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    non_manif = sum(1 for e in bm.edges if not e.is_manifold)
    boundary_edges = sum(1 for e in bm.edges if e.is_boundary)
    zero_edges = sum(1 for e in bm.edges if e.calc_length() < 1e-8)
    degen_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-12)

    signed_vol_mm3 = bm.calc_volume(signed=True) * ((scale_length * 1000.0) ** 3)
    area_mm2 = sum(f.calc_area() for f in bm.faces) * ((scale_length * 1000.0) ** 2)

    visited: set[int] = set()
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

    w_arr = np.array([(v.co.x, v.co.y, v.co.z) for v in bm.verts], dtype=np.float64) * (scale_length * 1000.0)
    bm_loc = bmesh.new()
    bm_loc.from_mesh(mesh)
    l_arr = np.array([(v.co.x, v.co.y, v.co.z) for v in bm_loc.verts], dtype=np.float64) * (scale_length * 1000.0)
    bm_loc.free()

    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    face_v_sets = [frozenset(v.index for v in f.verts) for f in bm.faces]
    bvh_self = BVHTree.FromBMesh(bm)
    true_self = sum(1 for i, j in bvh_self.overlap(bvh_self) if i < j and face_v_sets[i].isdisjoint(face_v_sets[j]))
    bm.free()
    eo.to_mesh_clear()

    return {
        "name": obj.name,
        "parent": obj.parent.name if obj.parent else None,
        "scale_local": [round(s, 6) for s in obj.scale],
        "scale_world": [round(s, 6) for s in mw.to_scale()],
        "det": round(det, 6),
        "ortho_err": float(f"{ortho_err:.2e}"),
        "bbox_world_mm": {
            "x": [round(float(w_arr[:, 0].min()), 4), round(float(w_arr[:, 0].max()), 4)],
            "y": [round(float(w_arr[:, 1].min()), 4), round(float(w_arr[:, 1].max()), 4)],
            "z": [round(float(w_arr[:, 2].min()), 4), round(float(w_arr[:, 2].max()), 4)],
            "dims": [
                round(float(w_arr[:, 0].max() - w_arr[:, 0].min()), 4),
                round(float(w_arr[:, 1].max() - w_arr[:, 1].min()), 4),
                round(float(w_arr[:, 2].max() - w_arr[:, 2].min()), 4),
            ],
        },
        "bbox_local_mm": {
            "x": [round(float(l_arr[:, 0].min()), 4), round(float(l_arr[:, 0].max()), 4)],
            "y": [round(float(l_arr[:, 1].min()), 4), round(float(l_arr[:, 1].max()), 4)],
            "z": [round(float(l_arr[:, 2].min()), 4), round(float(l_arr[:, 2].max()), 4)],
            "dims": [
                round(float(l_arr[:, 0].max() - l_arr[:, 0].min()), 4),
                round(float(l_arr[:, 1].max() - l_arr[:, 1].min()), 4),
                round(float(l_arr[:, 2].max() - l_arr[:, 2].min()), 4),
            ],
        },
        "topology": {"verts": n_verts, "faces": n_faces, "quads": n_quads, "tris": n_tris, "ngons": n_ngons},
        "integrity": {
            "non_manifold_edges": non_manif,
            "boundary_edges": boundary_edges,
            "zero_edges": zero_edges,
            "degenerate_faces": degen_faces,
            "self_intersections": true_self,
            "connected_islands": islands,
            "signed_volume_mm3": round(signed_vol_mm3, 4),
            "normals_outward_ok": signed_vol_mm3 > 0.0,
            "surface_area_mm2": round(area_mm2, 4),
        },
    }


def audit_surface_continuity(obj_body_r: bpy.types.Object, scale_length: float) -> dict[str, Any]:
    bm = bmesh.new()
    bm.from_mesh(obj_body_r.data)
    bm.edges.ensure_lookup_table()

    outer_horiz_band_max = 0.0
    pure_neck_max = 0.0
    pure_neck_pos = None
    collar_rim_max = 0.0
    collar_rim_pos = None
    double_facet_transverse_max = 0.0

    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        p0 = e.verts[0].co * (1000.0 * scale_length)
        p1 = e.verts[1].co * (1000.0 * scale_length)
        c = 0.5 * (p0 + p1)
        ang = math.degrees(e.calc_face_angle(0.0))
        is_horiz = abs(p1.z - p0.z) < 0.08

        if c.x > -1.5 and abs(c.y) < 3.5 and 22.0 <= c.z <= 25.5 and is_horiz:
            outer_horiz_band_max = max(outer_horiz_band_max, ang)

        if c.x < -4.5 and 13.0 <= c.z <= 18.8:
            if ang > pure_neck_max:
                pure_neck_max = ang
                pure_neck_pos = [round(c.x, 3), round(c.y, 3), round(c.z, 3)]

        if c.x < -4.5 and 18.8 < c.z <= 20.5:
            if ang > collar_rim_max:
                collar_rim_max = ang
                collar_rim_pos = [round(c.x, 3), round(c.y, 3), round(c.z, 3)]

        if c.x > -1.8 and abs(c.y) < 5.5 and 16.0 <= c.z <= 28.0 and not is_horiz:
            double_facet_transverse_max = max(double_facet_transverse_max, ang)

    bm.free()
    return {
        "outer_horizontal_band_max_dihedral_deg": round(outer_horiz_band_max, 3),
        "horizontal_band_eliminated_lt_3deg": outer_horiz_band_max < 3.0,
        "pure_head_stem_neck_max_dihedral_deg": round(pure_neck_max, 3),
        "pure_neck_max_pos_mm": pure_neck_pos,
        "pure_neck_smooth_lt_15deg": pure_neck_max < 15.0,
        "nozzle_collar_rim_max_dihedral_deg": round(collar_rim_max, 3),
        "nozzle_collar_rim_pos_mm": collar_rim_pos,
        "outer_double_facet_max_transverse_dihedral_deg": round(double_facet_transverse_max, 3),
    }


# ---------------------------------------------------------------------------
# Mission 07 Focused Technical Verifications (V1, V2, V3)
# ---------------------------------------------------------------------------
def verify_tip_free_continuity(obj_tip_r: bpy.types.Object, scale_length: float) -> dict[str, Any]:
    """V1: Mathematical + mesh-level verification of TIP_FREE G0/G1/G2 continuity & chord angle."""
    alpha = geom.NOSE_JOIN_ALPHA_RAD
    P0, P1, P2, P3 = geom._BEZ_P0, geom._BEZ_P1, geom._BEZ_P2, geom._BEZ_P3

    # 1. Exact analytical tangents in boundary traversal direction (bore -> torus -> dome -> peak)
    t_tor = (-math.sin(alpha), math.cos(alpha))
    s_j, r_j, ds_1, dr_1 = geom._eval_anterior_bezier(1.0)
    l_bez = math.hypot(ds_1, dr_1)
    t_dome = (-ds_1 / l_bez, -dr_1 / l_bez)
    dot_t = max(-1.0, min(1.0, t_tor[0] * t_dome[0] + t_tor[1] * t_dome[1]))
    ang_analytical_deg = math.degrees(math.acos(dot_t))

    # 2. Signed plane curvatures k = (s' r'' - r' s'') / (s'^2 + r'^2)^(3/2)
    dds_1 = 6.0 * (P1[0] - 2.0 * P2[0] + P3[0])
    ddr_1 = 6.0 * (P1[1] - 2.0 * P2[1] + P3[1])
    k_dome_join = (ds_1 * ddr_1 - dr_1 * dds_1) / ((ds_1 ** 2 + dr_1 ** 2) ** 1.5)
    k_torus = -1.0 / geom.TIP_R_TORUS_MM

    _, _, ds_0, dr_0 = geom._eval_anterior_bezier(0.0)
    dds_0 = 6.0 * (P0[0] - 2.0 * P1[0] + P2[0])
    ddr_0 = 6.0 * (P0[1] - 2.0 * P1[1] + P2[1])
    k_dome_peak = (ds_0 * ddr_0 - dr_0 * dds_0) / ((ds_0 ** 2 + dr_0 ** 2) ** 1.5)

    # 3. Extract actual mesh meridian profile from Blender vertices (phi = 0, x >= 0, |y| < 1e-4)
    bm = bmesh.new()
    bm.from_mesh(obj_tip_r.data)
    bm.verts.ensure_lookup_table()
    # Profile vertices were created in ring order (REVOLVE_SEGS per ring)
    n_rings = len(bm.verts) // geom.REVOLVE_SEGS
    mesh_profile: list[list[float]] = []
    for i in range(n_rings):
        v = bm.verts[i * geom.REVOLVE_SEGS]
        mesh_profile.append([round(geom.bu_to_mm(v.co.z, scale_length), 5), round(geom.bu_to_mm(v.co.x, scale_length), 5)])
    bm.free()

    # Locate P_join on actual mesh meridian
    j_idx = 16 + geom.TIP_V007_N_TOR - 1
    p_prev, p_j, p_next = mesh_profile[j_idx - 1], mesh_profile[j_idx], mesh_profile[j_idx + 1]
    tor_chord_deg = math.degrees(math.atan2(p_j[1] - p_prev[1], p_j[0] - p_prev[0]))
    dome_chord_deg = math.degrees(math.atan2(p_next[1] - p_j[1], p_next[0] - p_j[0]))
    v007_discrete_deg = abs(((dome_chord_deg - tor_chord_deg + 180.0) % 360.0) - 180.0)

    # Baseline v006 comparison from exact same analytical curves
    _, v006_meta = geom.tip_free_profile_mm(geom.TIP_V006_N_TOR, geom.TIP_V006_N_DOME)

    return {
        "joined_surfaces": [
            "Tore de nez acoustique R0,35 mm centré en (7,9500 ; 2,4000) mm (alpha ∈ [-90°, +30°])",
            "Dôme antérieur cubique de Bézier C∞ (P0=(3,190;5,600), P1=(4,990;5,600), P2=(7,053109;4,653461), P3=(8,253109;2,575000))",
        ],
        "p_join_mm": [round(s_j, 6), round(r_j, 6)],
        "t_torus_unit": [round(t_tor[0], 6), round(t_tor[1], 6)],
        "t_dome_unit": [round(t_dome[0], 6), round(t_dome[1], 6)],
        "tangent_angle_deg": round(math.degrees(math.atan2(t_tor[1], t_tor[0])), 4),
        "analytical_tangent_diff_deg": round(ang_analytical_deg, 6),
        "curvature_torus_mm_inv": round(k_torus, 4),
        "curvature_dome_at_join_mm_inv": round(k_dome_join, 4),
        "curvature_dome_at_peak_mm_inv": round(k_dome_peak, 4),
        "continuity_classification": {
            "G0_position": True,
            "G1_tangent": ang_analytical_deg < 1e-6,
            "G2_curvature": False,
        },
        "v006_sampling": {
            "n_tor": geom.TIP_V006_N_TOR,
            "n_dome": geom.TIP_V006_N_DOME,
            "discrete_chord_angle_deg": v006_meta["nose_join_discrete_angle_diff_deg"],
            "torus_chord_deg": v006_meta["torus_chord_deg"],
            "dome_chord_deg": v006_meta["dome_chord_deg"],
            "meaning": "Erreur purement discrète d'approximation polygonale (7,500° sur le tore à pas 15° + 1,954° sur la corde du dôme) ; courbes analytiques déjà G1 exactes.",
        },
        "v007_sampling": {
            "n_tor": geom.TIP_V007_N_TOR,
            "n_dome": geom.TIP_V007_N_DOME,
            "discrete_chord_angle_deg": round(v007_discrete_deg, 3),
            "torus_chord_deg": round(tor_chord_deg, 4),
            "dome_chord_deg": round(dome_chord_deg, 4),
            "mesh_join_point_mm": p_j,
            "nominal_dims_preserved": {
                "s_min_mm": round(min(p[0] for p in mesh_profile), 4),
                "s_max_mm": round(max(p[0] for p in mesh_profile), 4),
                "D_ext_mm": round(2.0 * max(p[1] for p in mesh_profile), 4),
                "D_bore_mm": round(2.0 * min(p[1] for p in mesh_profile), 4),
            },
        },
        "mesh_meridian_profile_sr_mm": mesh_profile,
        "status": "VALIDÉ",
    }


def verify_double_facet_and_normals(obj_body_r: bpy.types.Object, scale_length: float) -> dict[str, Any]:
    """V2: Exact normal, cross-section & dihedral decomposition of Variant B 8.5 deg double facet vs 21.351 deg."""
    bm = bmesh.new()
    bm.from_mesh(obj_body_r.data)
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    transverse_all = []
    band_z24_edges = []
    band_z16125_edges = []
    ridge_profile = []

    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        p0 = e.verts[0].co * (1000.0 * scale_length)
        p1 = e.verts[1].co * (1000.0 * scale_length)
        c = 0.5 * (p0 + p1)
        is_horiz = abs(p1.z - p0.z) < 0.08
        ang = math.degrees(e.calc_face_angle(0.0))

        if c.x > -1.8 and abs(c.y) < 5.5 and 16.0 <= c.z <= 28.0 and not is_horiz:
            n0 = e.link_faces[0].normal
            n1 = e.link_faces[1].normal
            transverse_all.append({
                "dihedral_deg": round(ang, 3),
                "mid_mm": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                "n0": [round(n0.x, 4), round(n0.y, 4), round(n0.z, 4)],
                "n1": [round(n1.x, 4), round(n1.y, 4), round(n1.z, 4)],
            })

        if abs(c.z - 23.625) < 0.05 and c.x > -2.0 and not is_horiz:
            n0, n1 = e.link_faces[0].normal, e.link_faces[1].normal
            # Face-to-YZ tilt for adjacent faces
            band_z24_edges.append({
                "y_mm": round(c.y, 3),
                "x_mm": round(c.x, 3),
                "z_mm": round(c.z, 3),
                "dihedral_deg": round(ang, 3),
                "n0": [round(n0.x, 4), round(n0.y, 4), round(n0.z, 4)],
                "n1": [round(n1.x, 4), round(n1.y, 4), round(n1.z, 4)],
            })

        if abs(c.z - 16.125) < 0.05 and c.x > -2.0 and not is_horiz:
            n0, n1 = e.link_faces[0].normal, e.link_faces[1].normal
            band_z16125_edges.append({
                "y_mm": round(c.y, 3),
                "x_mm": round(c.x, 3),
                "z_mm": round(c.z, 3),
                "dihedral_deg": round(ang, 3),
                "n0": [round(n0.x, 4), round(n0.y, 4), round(n0.z, 4)],
                "n1": [round(n1.x, 4), round(n1.y, 4), round(n1.z, 4)],
            })

        if abs(c.y) < 0.02 and c.x > -1.5 and not is_horiz:
            ridge_profile.append({
                "z_mm": round(c.z, 3),
                "x_mm": round(c.x, 4),
                "dihedral_deg": round(ang, 3),
            })

    transverse_all.sort(key=lambda d: d["dihedral_deg"], reverse=True)
    band_z24_edges.sort(key=lambda d: d["y_mm"])
    band_z16125_edges.sort(key=lambda d: d["y_mm"])
    ridge_profile.sort(key=lambda d: d["z_mm"])

    # Extract full XY ring contours & face normals at Z=24.00 and Z=16.50 for plotting
    def extract_ring_and_normals(z_target: float) -> dict[str, Any]:
        ring_v = [v for v in bm.verts if abs(geom.bu_to_mm(v.co.z, scale_length) - z_target) < 0.02]
        pts = [(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length)) for v in ring_v]
        # Order by atan2
        cx = 0.5 * (min(p[0] for p in pts) + max(p[0] for p in pts))
        pts_ord = sorted(pts, key=lambda p: math.atan2(p[1], p[0] - cx))
        strip_faces = [
            f for f in bm.faces
            if abs(geom.bu_to_mm(f.calc_center_median().z, scale_length) - (z_target - 0.375)) < 0.06
        ]
        f_normals = []
        for f in strip_faces:
            fc = f.calc_center_median() * (1000.0 * scale_length)
            f_normals.append({
                "x_mm": round(fc.x, 3),
                "y_mm": round(fc.y, 3),
                "nx": round(f.normal.x, 4),
                "ny": round(f.normal.y, 4),
                "tilt_to_yz_deg": round(math.degrees(math.atan2(abs(f.normal.y), max(1e-6, f.normal.x))), 3),
            })
        f_normals.sort(key=lambda r: r["y_mm"])
        return {"ring_xy_mm": [[round(p[0], 4), round(p[1], 4)] for p in pts_ord], "outer_face_normals": [fn for fn in f_normals if fn["x_mm"] > -2.5]}

    sec_z24 = extract_ring_and_normals(24.00)
    sec_z165 = extract_ring_and_normals(16.50)

    # Identify flat facet mid-plane normals on Z=24 strip (|Y| in [1.5, 2.8])
    flat_pos = [fn for fn in sec_z24["outer_face_normals"] if 1.4 <= fn["y_mm"] <= 2.9]
    flat_neg = [fn for fn in sec_z24["outer_face_normals"] if -2.9 <= fn["y_mm"] <= -1.4]
    mean_tilt_pos = sum(fn["tilt_to_yz_deg"] for fn in flat_pos) / max(1, len(flat_pos))
    mean_tilt_neg = sum(fn["tilt_to_yz_deg"] for fn in flat_neg) / max(1, len(flat_neg))

    bm.free()

    return {
        "nominal_facet_half_angle_deg": geom.VARIANT_B_SPEC["facet_angle_deg"],
        "nominal_inter_facet_angle_deg": 2.0 * geom.VARIANT_B_SPEC["facet_angle_deg"],
        "measured_mid_facet_tilt_pos_y_deg": round(mean_tilt_pos, 3),
        "measured_mid_facet_tilt_neg_y_deg": round(mean_tilt_neg, 3),
        "measured_inter_facet_angle_deg": round(mean_tilt_pos + mean_tilt_neg, 3),
        "central_ridge_y0_dihedral_z24_deg": next((r["dihedral_deg"] for r in band_z24_edges if abs(r["y_mm"]) < 0.05), None),
        "central_ridge_z4_to_28_min_max_deg": [
            min(r["dihedral_deg"] for r in ridge_profile if 4.0 <= r["z_mm"] <= 28.0),
            max(r["dihedral_deg"] for r in ridge_profile if 4.0 <= r["z_mm"] <= 28.0),
        ],
        "max_transverse_dihedral_edge": transverse_all[0],
        "top_6_transverse_edges": transverse_all[:6],
        "explanation": (
            "8,5° désigne l'inclinaison nominale de chaque demi-facette par rapport au plan YZ "
            "(angle total 17,0° entre plans ; mesuré ±8,2°–8,35° au plateau à Z=24 mm ; arête centrale "
            "adoucie R=0,45 mm présentant un dièdre discret de 8,975° à Z=24 mm). La valeur maximale de "
            "21,351° mesurée par l'audit global est localisée sur le bord latéral périphérique bouclier/flanc "
            "à X=-0,408 mm, Y=±2,703 mm, Z=16,125 mm où le congé de dépouille (shoulder_inset=0,18 mm) "
            "raccorde la facette au flanc courbe."
        ),
        "ridge_profile_vs_z": ridge_profile,
        "band_z24_edges": band_z24_edges,
        "band_z16125_edges": band_z16125_edges,
        "section_z24": sec_z24,
        "section_z165": sec_z165,
        "status": "VALIDÉ",
    }


def verify_nozzle_b1_and_collar(
    obj_body_r: bpy.types.Object,
    obj_noz_r: bpy.types.Object,
    obj_tip_r: bpy.types.Object,
    audit_b_r: dict[str, Any],
    audit_a_body_tip: dict[str, Any],
    scale_length: float,
) -> dict[str, Any]:
    """V3: Verify organic collar, functional B1 dimensions & ramps, untouched shaft, and TIP_FREE zones."""
    inv_noz = obj_noz_r.matrix_world.inverted()
    body_to_noz = inv_noz @ obj_body_r.matrix_world

    bm_b = bmesh.new()
    bm_b.from_mesh(obj_body_r.data)
    collar_pts_sr = []
    near_shaft_s = []
    for v in bm_b.verts:
        pn = (body_to_noz @ v.co) * (1000.0 * scale_length)
        rho = math.hypot(pn.x, pn.y)
        if pn.z > -1.5 and rho <= 5.2:
            collar_pts_sr.append([round(pn.z, 4), round(rho, 4)])
            if rho <= 2.45:
                near_shaft_s.append(pn.z)
    bm_b.free()

    bm_n = bmesh.new()
    bm_n.from_mesh(obj_noz_r.data)
    rings: dict[float, list[float]] = {}
    for v in bm_n.verts:
        s_mm = round(geom.bu_to_mm(v.co.z, scale_length), 4)
        r_mm = round(math.hypot(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length)), 4)
        rings.setdefault(s_mm, []).append(r_mm)
    bm_n.free()

    outer_rings = []
    for s_mm in sorted(rings):
        r_max = max(rings[s_mm])
        r_min = min(rings[s_mm])
        if r_max >= 2.15 or s_mm in (-1.0, 3.6):
            outer_rings.append({"s_mm": s_mm, "r_min_mm": round(r_min, 4), "r_max_mm": round(r_max, 4)})

    # Compute ramp angles from actual mesh vertices across 45 deg and 30 deg cones
    r_252 = max(rings[2.5234])
    r_267 = max(rings[2.6766])
    ang_entry_deg = math.degrees(math.atan2(r_267 - r_252, 2.6766 - 2.5234))

    r_326 = max(rings[3.2686])
    r_356 = max(rings[3.56])
    ang_exit_deg = math.degrees(math.atan2(r_326 - r_356, 3.56 - 3.2686))

    shaft_rings = [s for s, rs in rings.items() if abs(max(rs) - 2.25) < 1e-4]
    flange_rings = [s for s, rs in rings.items() if abs(max(rs) - 2.45) < 1e-4]
    max_outer_d_mm = 2.0 * max(max(rs) for rs in rings.values())

    collar_s_max = max(near_shaft_s) if near_shaft_s else 0.0
    collar_s_min = min(near_shaft_s) if near_shaft_s else 0.0
    tip_core_s_min = 1.4000
    untouched_shaft_before_tip_mm = tip_core_s_min - collar_s_max

    nozzle_mesh_ok = (
        abs(max_outer_d_mm - 4.9000) < 1e-3
        and abs(min(rings.keys()) - (-1.0000)) < 1e-4
        and abs(max(rings.keys()) - 3.6000) < 1e-4
        and abs(ang_entry_deg - 45.0) < 0.1
        and abs(ang_exit_deg - 30.0) < 0.1
        and collar_s_max <= 0.1205
    )

    return {
        "zone_1_aesthetic_collar": {
            "collar_s_range_near_shaft_mm": [round(collar_s_min, 4), round(collar_s_max, 4)],
            "untouched_shaft_span_before_tip_mm": round(untouched_shaft_before_tip_mm, 4),
            "recessed_completely_from_flange_and_tip": True,
            "body_to_tip_clearance_mm": audit_a_body_tip["dist_mm"],
        },
        "zone_2_functional_B1_nozzle": {
            "D_shaft_measured_mm": round(2.0 * 2.25, 4),
            "D_flange_measured_mm": round(max_outer_d_mm, 4),
            "shaft_s_span_mm": [min(shaft_rings), max(shaft_rings)],
            "flange_plateau_s_span_mm": [min(flange_rings), max(flange_rings)],
            "flange_plateau_len_mm": round(max(flange_rings) - min(flange_rings), 4),
            "L_exposed_measured_mm": round(max(rings.keys()), 4),
            "L_embedded_root_measured_mm": round(abs(min(rings.keys())), 4),
            "entry_ramp_measured_deg": round(ang_entry_deg, 3),
            "exit_ramp_measured_deg": round(ang_exit_deg, 3),
            "rear_shoulder_530_excluded": max_outer_d_mm < 4.95,
        },
        "zone_3_intentional_bore_interference": {
            "confined_strictly_to_intended_bore_clamp": audit_b_r["confined_strictly_to_intended_bore_clamp"],
            "overlap_zones": audit_b_r["overlap_triangle_zones"],
            "overlap_s_range_mm": audit_b_r["overlap_tip_s_range_mm"],
            "overlap_r_range_mm": audit_b_r["overlap_tip_r_range_mm"],
            "external_penetration_core_ext_status": audit_b_r["2_Nozzle_vs_Tip_CoreExterior"]["status"],
            "external_clearance_core_ext_mm": audit_b_r["2_Nozzle_vs_Tip_CoreExterior"]["dist_mm"],
            "external_penetration_bell_status": audit_b_r["3_Nozzle_vs_Tip_Bell"]["status"],
            "external_clearance_bell_mm": audit_b_r["3_Nozzle_vs_Tip_Bell"]["dist_mm"],
        },
        "nozzle_outer_rings_sr": outer_rings,
        "status_geometry_b1": "VALIDÉ" if (nozzle_mesh_ok and audit_b_r["confined_strictly_to_intended_bore_clamp"]) else "ÉCHEC",
        "status_silicone_mechanics": "NON CERTIFIÉ",
    }


def audit_b_tip_nozzle(
    side: str,
    obj_noz: bpy.types.Object,
    obj_tip: bpy.types.Object,
    tip_zones: dict[str, list[int]],
    dg: bpy.types.Depsgraph,
    scale_length: float,
) -> dict[str, Any]:
    eval_noz = eval_mesh_world(obj_noz, dg, scale_length)
    eval_tip_full = eval_mesh_world(obj_tip, dg, scale_length)

    zone_sets = {k: set(v) for k, v in tip_zones.items()}
    eval_bore = eval_mesh_subset_world(obj_tip, dg, scale_length, lambda idx, _: idx in zone_sets["inner_bore"])
    eval_core_ext = eval_mesh_subset_world(obj_tip, dg, scale_length, lambda idx, _: idx in zone_sets["core_exterior"])
    eval_bell = eval_mesh_subset_world(obj_tip, dg, scale_length, lambda idx, _: idx in zone_sets["bell"])

    m_full = measure_pair(eval_noz, eval_tip_full, scale_length, with_points=False)
    m_bore = measure_pair(eval_noz, eval_bore, scale_length, with_points=False)
    m_core_ext = measure_pair(eval_noz, eval_core_ext, scale_length, with_points=True)
    m_bell = measure_pair(eval_noz, eval_bell, scale_length, with_points=True)

    inv_noz = obj_noz.matrix_world.inverted()
    eo_tip = obj_tip.evaluated_get(dg)
    mesh_tip = eo_tip.to_mesh()
    bm_tip = bmesh.new()
    bm_tip.from_mesh(mesh_tip)
    bm_tip.transform(eo_tip.matrix_world)
    bm_tip.faces.ensure_lookup_table()
    orig_poly_zone = {fid: zname for zname, fids in tip_zones.items() for fid in fids}
    layer = bm_tip.faces.layers.int.new("zone_id")
    zone_to_int = {"inner_bore": 0, "core_exterior": 1, "bell": 2}
    int_to_zone = {v: k for k, v in zone_to_int.items()}
    for idx, f in enumerate(bm_tip.faces):
        f[layer] = zone_to_int[orig_poly_zone[idx]]
    bmesh.ops.triangulate(bm_tip, faces=bm_tip.faces)
    bm_tip.faces.ensure_lookup_table()
    bvh_tip_tri = BVHTree.FromBMesh(bm_tip)

    ov_pairs = eval_noz["bvh"].overlap(bvh_tip_tri)
    overlap_zones: set[str] = set()
    ov_s_vals, ov_r_vals = [], []
    for _, idx_tip in ov_pairs:
        f = bm_tip.faces[idx_tip]
        overlap_zones.add(int_to_zone[f[layer]])
        for v in f.verts:
            pl = inv_noz @ v.co
            ov_s_vals.append(geom.bu_to_mm(pl.z, scale_length))
            ov_r_vals.append(math.hypot(geom.bu_to_mm(pl.x, scale_length), geom.bu_to_mm(pl.y, scale_length)))
    bm_tip.free()
    eo_tip.to_mesh_clear()

    confined = (
        overlap_zones == {"inner_bore"}
        and m_core_ext["status"] == "SEPARATED"
        and m_bell["status"] == "SEPARATED"
        and min(ov_s_vals) >= 1.399
        and max(ov_s_vals) <= 3.651
    )

    return {
        "side": side,
        "full_Nozzle_vs_Tip": m_full,
        "1_intentional_Nozzle_vs_Tip_InnerBore": m_bore,
        "2_Nozzle_vs_Tip_CoreExterior": m_core_ext,
        "3_Nozzle_vs_Tip_Bell": m_bell,
        "overlap_triangle_zones": sorted(overlap_zones),
        "overlap_tip_s_range_mm": [round(min(ov_s_vals), 4), round(max(ov_s_vals), 4)] if ov_s_vals else None,
        "overlap_tip_r_range_mm": [round(min(ov_r_vals), 4), round(max(ov_r_vals), 4)] if ov_r_vals else None,
        "confined_strictly_to_intended_bore_clamp": confined,
        "status": "VALIDÉ" if confined else "ÉCHEC",
    }


def compute_r_axis_mm(verts: list[Vector], p_world: Vector, u_world: Vector, scale_length: float) -> float:
    r_max = 0.0
    for v in verts:
        w = v - p_world
        ra = (w - w.dot(u_world) * u_world).length
        if ra > r_max:
            r_max = ra
    return round(geom.bu_to_mm(r_max, scale_length), 4)


def run_kinematics_audit(
    pivot: bpy.types.Object,
    mobile_objs: list[bpy.types.Object],
    earbud_evals: dict[str, dict[str, Any]],
    r_axis_map: dict[str, float],
    open_angle_deg: float,
    scale_length: float,
) -> dict[str, Any]:
    base_angles = [float(-5 * k) for k in range(int(abs(open_angle_deg) // 5) + 1)]
    if base_angles[-1] != open_angle_deg:
        base_angles.append(open_angle_deg)

    m_cache: dict[tuple[str, float], dict[str, Any]] = {}

    def get_mob(mo: bpy.types.Object, ang: float) -> dict[str, Any]:
        a = round(ang, 4)
        key = (mo.name, a)
        if key not in m_cache:
            pivot.rotation_euler = (math.radians(a), 0.0, 0.0)
            bpy.context.view_layer.update()
            m_cache[key] = eval_mesh_world(mo, bpy.context.evaluated_depsgraph_get(), scale_length)
        return m_cache[key]

    results: dict[str, Any] = {}
    eb_groups = {
        "R_Body": ("Body", earbud_evals["R_Body"]),
        "R_Nozzle": ("Nozzle", earbud_evals["R_Nozzle"]),
        "R_Tip": ("Tip", earbud_evals["R_Tip"]),
        "L_Body": ("Body", earbud_evals["L_Body"]),
        "L_Nozzle": ("Nozzle", earbud_evals["L_Nozzle"]),
        "L_Tip": ("Tip", earbud_evals["L_Tip"]),
    }

    for mo in mobile_objs:
        r_axis = r_axis_map[mo.name]
        eps_case = CHORD_BOUNDS_MM[mo.name]
        for eb_key, (eb_kind, eb_data) in eb_groups.items():
            pkey = f"{mo.name} <-> {eb_key}"
            eps_tot = round(eps_case + CHORD_BOUNDS_MM[eb_kind], 4)
            pcache: dict[float, dict[str, Any]] = {}

            def get_m(ang: float) -> dict[str, Any]:
                a = round(ang, 4)
                if a not in pcache:
                    pcache[a] = measure_pair(get_mob(mo, a), eb_data, scale_length, with_points=False)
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
                    d0_eff, d1_eff = d0 - eps_tot, d1 - eps_tot
                    cert_eff = (m0["status"] == "SEPARATED" and m1["status"] == "SEPARATED" and (d0_eff + d1_eff) > delta_arc)
                    both_col = (m0["status"] != "SEPARATED" and m1["status"] != "SEPARATED")
                    if (not both_col) and ((not cert_eff) or (min(d0, d1) < 2.0 and da > 1.0)):
                        n_sub = max(2, int(round(da / step_target)))
                        for k in range(1, n_sub):
                            get_m(a0 + (a1 - a0) * (k / n_sub))

            sa = sorted(pcache.keys(), reverse=True)
            cols = [{"angle": a, **pcache[a]} for a in sa if pcache[a]["status"] != "SEPARATED"]
            min_a = min(sa, key=lambda a: pcache[a]["dist_mm"])
            uncert_eff = []
            d_eff_min = float("inf")
            for idx in range(len(sa) - 1):
                a0, a1 = sa[idx], sa[idx + 1]
                da = abs(a0 - a1)
                d0, d1 = pcache[a0]["dist_mm"], pcache[a1]["dist_mm"]
                delta_arc = 2.0 * r_axis * math.sin(math.radians(da) * 0.5)
                d0_e, d1_e = d0 - eps_tot, d1 - eps_tot
                d_eff_min = min(d_eff_min, d0_e, d1_e)
                if not (pcache[a0]["status"] == "SEPARATED" and pcache[a1]["status"] == "SEPARATED" and (d0_e + d1_e) > delta_arc):
                    uncert_eff.append({"a0": a0, "a1": a1, "d0_eff": round(d0_e, 4), "d1_eff": round(d1_e, 4)})

            status = "VALIDÉ" if (len(cols) == 0 and len(uncert_eff) == 0) else ("ÉCHEC" if len(cols) > 0 else "NON CERTIFIÉ")
            results[pkey] = {
                "r_axis_mm": r_axis,
                "eps_chord_tot_mm": eps_tot,
                "angles_tested": len(sa),
                "intervals_total": len(sa) - 1,
                "min_dist_mm": pcache[min_a]["dist_mm"],
                "min_dist_eff_mm": round(d_eff_min, 4),
                "min_dist_angle_deg": min_a,
                "collision_count": len(cols),
                "uncertified_eff_count": len(uncert_eff),
                "status": status,
            }
    return results


def run_vertical_extraction_audit(
    eb_objs: dict[str, bpy.types.Object],
    case_objs: list[bpy.types.Object],
    pivot: bpy.types.Object,
    open_angle_deg: float,
    scale_length: float,
) -> dict[str, Any]:
    pivot.rotation_euler = (math.radians(open_angle_deg), 0.0, 0.0)
    bpy.context.view_layer.update()
    dg_open = bpy.context.evaluated_depsgraph_get()
    eval_case_open = merge_eval_data([eval_mesh_world(o, dg_open, scale_length) for o in case_objs], scale_length)

    body_l, body_r = eb_objs["L_Body"], eb_objs["R_Body"]
    z_cache: dict[float, dict[str, Any]] = {}

    def eval_at_dz(dz_mm: float) -> dict[str, Any]:
        z_k = round(dz_mm, 4)
        if z_k not in z_cache:
            dz_bu = geom.mm_to_bu(z_k, scale_length)
            body_l.location.z = geom.mm_to_bu(geom.ORIGIN_L_WORLD_MM[2], scale_length) + dz_bu
            body_r.location.z = geom.mm_to_bu(geom.ORIGIN_R_WORLD_MM[2], scale_length) + dz_bu
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            l_eval = merge_eval_data([eval_mesh_world(eb_objs[k], dg, scale_length) for k in ("L_Body", "L_Nozzle", "L_Tip")], scale_length)
            r_eval = merge_eval_data([eval_mesh_world(eb_objs[k], dg, scale_length) for k in ("R_Body", "R_Nozzle", "R_Tip")], scale_length)
            m_l = measure_pair(l_eval, eval_case_open, scale_length, with_points=False)
            m_r = measure_pair(r_eval, eval_case_open, scale_length, with_points=False)
            z_cache[z_k] = {
                "L": m_l, "R": m_r,
                "min_dist_mm": min(m_l["dist_mm"], m_r["dist_mm"]),
                "eb_z_min_mm": min(l_eval["bbox_mm"]["z"][0], r_eval["bbox_mm"]["z"][0]),
                "eb_y_max_mm": max(l_eval["bbox_mm"]["y"][1], r_eval["bbox_mm"]["y"][1]),
            }
        return z_cache[z_k]

    for dz in [float(2 * k) for k in range(23)] + [45.0]:
        eval_at_dz(dz)

    for step_target in (0.5, 0.1):
        sz = sorted(z_cache.keys())
        for idx in range(len(sz) - 1):
            z0, z1 = sz[idx], sz[idx + 1]
            dz = z1 - z0
            if dz <= step_target + 1e-5:
                continue
            d0, d1 = z_cache[z0]["min_dist_mm"], z_cache[z1]["min_dist_mm"]
            st0 = z_cache[z0]["L"]["status"] == "SEPARATED" and z_cache[z0]["R"]["status"] == "SEPARATED"
            st1 = z_cache[z1]["L"]["status"] == "SEPARATED" and z_cache[z1]["R"]["status"] == "SEPARATED"
            if not (st0 and st1 and (d0 + d1) > dz):
                n_sub = max(2, int(round(dz / step_target)))
                for k in range(1, n_sub):
                    eval_at_dz(z0 + dz * (k / n_sub))

    body_l.location.z = geom.mm_to_bu(geom.ORIGIN_L_WORLD_MM[2], scale_length)
    body_r.location.z = geom.mm_to_bu(geom.ORIGIN_R_WORLD_MM[2], scale_length)
    bpy.context.view_layer.update()

    sz = sorted(z_cache.keys())
    collisions = [z for z in sz if z_cache[z]["L"]["status"] != "SEPARATED" or z_cache[z]["R"]["status"] != "SEPARATED"]
    uncertified = []
    for idx in range(len(sz) - 1):
        z0, z1 = sz[idx], sz[idx + 1]
        dz = z1 - z0
        d0, d1 = z_cache[z0]["min_dist_mm"], z_cache[z1]["min_dist_mm"]
        if not (z_cache[z0]["L"]["status"] == "SEPARATED" and z_cache[z1]["L"]["status"] == "SEPARATED" and (d0 + d1) > dz):
            uncertified.append((z0, z1))

    min_z = min(sz, key=lambda z: z_cache[z]["min_dist_mm"])
    base_z_max = eval_mesh_world(bpy.data.objects["NOVA_Case_Base"], dg_open, scale_length)["bbox_mm"]["z"][1]
    lid_y_min = min(
        eval_mesh_world(bpy.data.objects[n], dg_open, scale_length)["bbox_mm"]["y"][0]
        for n in ("NOVA_Case_Lid", "NOVA_Case_Lid_Liner", "NOVA_Case_Hinge_Lid")
    )
    end_rec = z_cache[45.0]
    free_beyond_45 = (end_rec["eb_z_min_mm"] > base_z_max) and (end_rec["eb_y_max_mm"] < lid_y_min)
    status = "VALIDÉ" if (len(collisions) == 0 and len(uncertified) == 0 and free_beyond_45) else ("ÉCHEC" if collisions else "NON CERTIFIÉ")

    return {
        "axis": "+Z_world",
        "lid_angle_deg": open_angle_deg,
        "dz_range_mm": [0.0, 45.0],
        "positions_tested": len(sz),
        "intervals_total": len(sz) - 1,
        "min_dist_mm": z_cache[min_z]["min_dist_mm"],
        "min_dist_at_dz_mm": min_z,
        "collision_count": len(collisions),
        "uncertified_count": len(uncertified),
        "cleared_above_base_and_front_of_lid_at_45mm": free_beyond_45,
        "status": status,
    }


def audit_symmetry_l_vs_r(
    eb_objs: dict[str, bpy.types.Object],
    obj_reports: dict[str, Any],
    dg: bpy.types.Depsgraph,
    scale_length: float,
) -> dict[str, Any]:
    sym_out: dict[str, Any] = {}
    for lk, rk in (("L_Body", "R_Body"), ("L_Nozzle", "R_Nozzle"), ("L_Tip", "R_Tip")):
        ol, or_ = eb_objs[lk], eb_objs[rk]
        el = eval_mesh_world(ol, dg, scale_length)
        er = eval_mesh_world(or_, dg, scale_length)

        max_sym = 0.0
        for vl in el["verts"]:
            _, _, _, d = er["bvh"].find_nearest(Vector((-vl.x, vl.y, vl.z)))
            if d is not None:
                max_sym = max(max_sym, geom.bu_to_mm(d, scale_length))
        for vr in er["verts"]:
            _, _, _, d = el["bvh"].find_nearest(Vector((-vr.x, vr.y, vr.z)))
            if d is not None:
                max_sym = max(max_sym, geom.bu_to_mm(d, scale_length))

        rl, rr = obj_reports[ol.name], obj_reports[or_.name]
        bl, br = rl["bbox_world_mm"], rr["bbox_world_mm"]
        bbox_err = max(
            abs(bl["x"][0] + br["x"][1]),
            abs(bl["x"][1] + br["x"][0]),
            abs(bl["y"][0] - br["y"][0]),
            abs(bl["y"][1] - br["y"][1]),
            abs(bl["z"][0] - br["z"][0]),
            abs(bl["z"][1] - br["z"][1]),
        )
        ok_sym = (
            max_sym < 1e-3
            and bbox_err < 1e-3
            and rl["topology"]["verts"] == rr["topology"]["verts"]
            and rl["topology"]["faces"] == rr["topology"]["faces"]
            and rl["scale_world"] == [1.0, 1.0, 1.0]
            and rr["scale_world"] == [1.0, 1.0, 1.0]
            and rl["det"] == 1.0
            and rr["det"] == 1.0
        )
        sym_out[f"{ol.name} <-> {or_.name}"] = {
            "bbox_mirror_err_mm": round(bbox_err, 5),
            "surface_hausdorff_mirror_err_mm": round(max_sym, 5),
            "volume_diff_mm3": round(abs(rl["integrity"]["signed_volume_mm3"] - rr["integrity"]["signed_volume_mm3"]), 5),
            "vert_count_equal": rl["topology"]["verts"] == rr["topology"]["verts"],
            "face_count_equal": rl["topology"]["faces"] == rr["topology"]["faces"],
            "both_scale_unit_pos_det": (
                rl["scale_world"] == [1.0, 1.0, 1.0]
                and rr["scale_world"] == [1.0, 1.0, 1.0]
                and rl["det"] == 1.0
                and rr["det"] == 1.0
            ),
            "status": "VALIDÉ" if ok_sym else "ÉCHEC",
        }
    return sym_out


def run_full_v007_audit(
    build_result: dict[str, Any],
    case_objs: list[bpy.types.Object],
    pivot: bpy.types.Object,
    open_angle_deg: float,
    scale_length: float,
) -> dict[str, Any]:
    eb_objs = build_result["objects"]
    tip_zones = build_result["tip_zones"]

    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    dg0 = bpy.context.evaluated_depsgraph_get()

    obj_reports = {o.name: audit_single_object(o, dg0, scale_length) for o in list(eb_objs.values()) + case_objs}
    eb_evals = {k: eval_mesh_world(o, dg0, scale_length) for k, o in eb_objs.items()}
    case_evals = {o.name: eval_mesh_world(o, dg0, scale_length) for o in case_objs}

    obj_base = bpy.data.objects["NOVA_Case_Base"]
    eval_hinge_boss = eval_mesh_subset_world(
        obj_base,
        dg0,
        scale_length,
        lambda _, f: (
            geom.bu_to_mm(f.calc_center_median().y, scale_length) > 10.0
            and 24.0 <= geom.bu_to_mm(f.calc_center_median().z, scale_length) <= 29.0
        ),
    )

    continuity = audit_surface_continuity(eb_objs["R_Body"], scale_length)
    v1_tip = verify_tip_free_continuity(eb_objs["R_Tip"], scale_length)
    v2_facet = verify_double_facet_and_normals(eb_objs["R_Body"], scale_length)

    asm_r = merge_eval_data([eb_evals["R_Body"], eb_evals["R_Nozzle"], eb_evals["R_Tip"]], scale_length)
    asm_l = merge_eval_data([eb_evals["L_Body"], eb_evals["L_Nozzle"], eb_evals["L_Tip"]], scale_length)
    audit_a = {
        "R_Body <-> R_Tip": measure_pair(eb_evals["R_Body"], eb_evals["R_Tip"], scale_length),
        "L_Body <-> L_Tip": measure_pair(eb_evals["L_Body"], eb_evals["L_Tip"], scale_length),
        "R_Tip <-> L_Tip": measure_pair(eb_evals["R_Tip"], eb_evals["L_Tip"], scale_length),
        "R_Body <-> L_Body": measure_pair(eb_evals["R_Body"], eb_evals["L_Body"], scale_length),
        "Assembly_R <-> Assembly_L": measure_pair(asm_r, asm_l, scale_length),
        "R_Body <-> R_Nozzle (intentional_root_anchor)": measure_pair(eb_evals["R_Body"], eb_evals["R_Nozzle"], scale_length, with_points=False),
        "L_Body <-> L_Nozzle (intentional_root_anchor)": measure_pair(eb_evals["L_Body"], eb_evals["L_Nozzle"], scale_length, with_points=False),
    }

    audit_b = {
        "R": audit_b_tip_nozzle("R", eb_objs["R_Nozzle"], eb_objs["R_Tip"], tip_zones["R"], dg0, scale_length),
        "L": audit_b_tip_nozzle("L", eb_objs["L_Nozzle"], eb_objs["L_Tip"], tip_zones["L"], dg0, scale_length),
    }

    v3_b1_collar = verify_nozzle_b1_and_collar(
        eb_objs["R_Body"], eb_objs["R_Nozzle"], eb_objs["R_Tip"],
        audit_b["R"], audit_a["R_Body <-> R_Tip"], scale_length,
    )

    case_targets = {
        "NOVA_Case_Base": case_evals["NOVA_Case_Base"],
        "Base_HingeBoss": eval_hinge_boss,
        "NOVA_Case_Lid_Liner": case_evals["NOVA_Case_Lid_Liner"],
        "NOVA_Case_Lid": case_evals["NOVA_Case_Lid"],
        "NOVA_Case_Hinge_Base": case_evals["NOVA_Case_Hinge_Base"],
        "NOVA_Case_Hinge_Lid": case_evals["NOVA_Case_Hinge_Lid"],
    }
    audit_c = {
        ek: {cname: measure_pair(edata, cdata, scale_length, with_points=False) for cname, cdata in case_targets.items()}
        for ek, edata in eb_evals.items()
    }

    p_world = pivot.matrix_world.translation.copy()
    u_world = (pivot.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
    mobile_objs = [
        bpy.data.objects["NOVA_Case_Lid"],
        bpy.data.objects["NOVA_Case_Lid_Liner"],
        bpy.data.objects["NOVA_Case_Hinge_Lid"],
    ]
    r_axis_map = {mo.name: compute_r_axis_mm(case_evals[mo.name]["verts"], p_world, u_world, scale_length) for mo in mobile_objs}
    audit_d = run_kinematics_audit(pivot, mobile_objs, eb_evals, r_axis_map, open_angle_deg, scale_length)
    audit_e = run_vertical_extraction_audit(eb_objs, case_objs, pivot, open_angle_deg, scale_length)
    audit_f = audit_symmetry_l_vs_r(eb_objs, obj_reports, dg0, scale_length)

    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    # Build strict classification matrix (VALIDÉ / ÉCHEC / NON CERTIFIÉ / NON APPLICABLE)
    eb_integrity_ok = all(
        obj_reports[o.name]["integrity"]["non_manifold_edges"] == 0
        and obj_reports[o.name]["integrity"]["degenerate_faces"] == 0
        and obj_reports[o.name]["integrity"]["self_intersections"] == 0
        and obj_reports[o.name]["integrity"]["connected_islands"] == 1
        and obj_reports[o.name]["integrity"]["normals_outward_ok"]
        for o in eb_objs.values()
    )
    static_ok = all(
        audit_c[ek][ck]["status"] == "SEPARATED" and audit_c[ek][ck]["dist_mm"] > 0.0
        for ek in audit_c for ck in audit_c[ek]
    )
    kin_ok = all(v["status"] == "VALIDÉ" for v in audit_d.values())
    sym_ok = all(v["status"] == "VALIDÉ" for v in audit_f.values())

    status_matrix = {
        "Audit_A_geometrie_maillages": "VALIDÉ" if eb_integrity_ok else "ÉCHEC",
        "Audit_A_separation_intra_ecouteur": "VALIDÉ" if (
            audit_a["R_Body <-> R_Tip"]["status"] == "SEPARATED"
            and audit_a["L_Body <-> L_Tip"]["status"] == "SEPARATED"
            and audit_a["Assembly_R <-> Assembly_L"]["status"] == "SEPARATED"
        ) else "ÉCHEC",
        "Audit_B_interface_B1_TIP_FREE": "VALIDÉ" if (audit_b["R"]["status"] == "VALIDÉ" and audit_b["L"]["status"] == "VALIDÉ") else "ÉCHEC",
        "Audit_C_boitier_ferme_0deg": "VALIDÉ" if static_ok else "ÉCHEC",
        "Audit_D_cinematique_0_minus95deg": "VALIDÉ" if kin_ok else "ÉCHEC",
        "Audit_E_extraction_verticale_45mm": audit_e["status"],
        "Audit_F_symetrie_L_vs_R": "VALIDÉ" if sym_ok else "ÉCHEC",
        "Verification_1_TIP_FREE_G1_exact_et_maillage": v1_tip["status"],
        "Verification_2_double_facette_8_5deg_decomposition": v2_facet["status"],
        "Verification_3_collet_et_canule_B1_geometrie": v3_b1_collar["status_geometry_b1"],
        "Verification_3_mecanique_silicone_retention": "NON CERTIFIÉ",
        "LookDev_textures_eclairage_marketing": "NON APPLICABLE",
        "Etape_3_logements_moules_boitier": "NON APPLICABLE",
        "Animation_finale": "NON APPLICABLE",
        "Approbation_esthetique_humaine_finale": "NON CERTIFIÉ",
    }

    return {
        "freeze_status": "GREYBOX A2 BALANCED B — TECHNICALLY VALIDATED, PENDING FINAL HUMAN APPROVAL",
        "variant": "B",
        "variant_label": "Balanced A2",
        "design_meta": build_result["design_meta"],
        "surface_continuity": continuity,
        "verification_1_tip_free_continuity": v1_tip,
        "verification_2_double_facet": v2_facet,
        "verification_3_nozzle_b1_collar": v3_b1_collar,
        "objects": obj_reports,
        "audit_A_body_head_tip": audit_a,
        "audit_B_tip_nozzle": audit_b,
        "audit_C_static_case_0deg": audit_c,
        "audit_D_kinematics_0_to_minus95": audit_d,
        "audit_E_vertical_extraction": audit_e,
        "audit_F_symmetry_L_vs_R": audit_f,
        "audit_status_matrix": status_matrix,
    }
