"""
NOVA ONE A2 v2 — Mission 06 Accelerated Exact Geometric & Kinematic Audit Suite
Version: 1.0.0

Executes full per-object, surface-continuity, metrology, and Audits A through F
independently on each variant (A, B, C) using exact triangle-to-triangle distance
with vectorized NumPy bounding-sphere candidate pruning.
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

import v006_sculptural_geometry as geom

CHORD_BOUNDS_MM = {
    "NOVA_Case_Base": 0.0973,
    "NOVA_Case_Lid": 0.0973,
    "NOVA_Case_Lid_Liner": 0.0973,
    "NOVA_Case_Hinge_Base": 0.0150,
    "NOVA_Case_Hinge_Lid": 0.0150,
    "Body": 0.0250,
    "Nozzle": 0.0030,
    "Tip": 0.0068,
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
        "verts": verts,
        "tris": tris,
        "centers": centers,
        "radii": radii,
        "bvh": bvh,
        "seeds": seeds,
        "non_manifold": non_manifold,
        "bbox_mm": bbox_mm,
        "n_tris": len(tris),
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
    verts: list[Vector] = []
    tris: list[list[Vector]] = []
    seeds: list[Vector] = []
    non_manif = 0
    centers_list = []
    radii_list = []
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
        "verts": verts,
        "tris": tris,
        "centers": centers,
        "radii": radii,
        "bvh": bvh,
        "seeds": seeds,
        "non_manifold": non_manif,
        "n_tris": len(tris),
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
    best_a = None
    best_b = None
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

    # Exact two-sided bounding-sphere pruning + vectorized distance matrix for remaining candidates
    ca_arr, ra_arr = data_a["centers"], data_a["radii"]
    cb_arr, rb_arr = data_b["centers"], data_b["radii"]

    cand_a_idx = []
    cand_a_lb = []
    for i in range(len(ca_arr)):
        c = Vector((ca_arr[i, 0], ca_arr[i, 1], ca_arr[i, 2]))
        _, _, _, d_ca = bvh_b.find_nearest(c)
        if d_ca is not None and (d_ca - ra_arr[i]) < d_best:
            cand_a_idx.append(i)
            cand_a_lb.append(d_ca - ra_arr[i])

    if cand_a_idx:
        cand_b_idx = []
        cand_b_lb = []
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

            # Vectorized pairwise sphere lower bound
            ca_sub = ca_arr[ia_arr]
            cb_sub = cb_arr[ib_arr]
            ra_sub = ra_arr[ia_arr]
            rb_sub = rb_arr[ib_arr]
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
# Per-Object Audit & Sculptural Surface Continuity Checks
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
    """Verify elimination of v005 horizontal band (Z=24mm) and reduction of head-stem neck kink."""
    bm = bmesh.new()
    bm.from_mesh(obj_body_r.data)
    bm.edges.ensure_lookup_table()

    outer_horiz_band_max = 0.0
    inner_neck_max = 0.0
    double_facet_transverse_max = 0.0

    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        p0 = e.verts[0].co * (1000.0 * scale_length)
        p1 = e.verts[1].co * (1000.0 * scale_length)
        c = 0.5 * (p0 + p1)
        ang = math.degrees(e.calc_face_angle(0.0))
        dvec = p1 - p0
        is_horiz_edge = abs(dvec.z) < 0.08

        # 1. Outer (+X > -1.5, |Y| < 3.5, Z in [22.0, 25.5]) horizontal-edge dihedral (where v005 had 9.62 deg band)
        if c.x > -1.5 and abs(c.y) < 3.5 and 22.0 <= c.z <= 25.5 and is_horiz_edge:
            outer_horiz_band_max = max(outer_horiz_band_max, ang)

        # 2. Inner head-stem neck (X < -4.5, Z in [13, 20.5]) dihedral (where v005 had 40.88 deg kink)
        if c.x < -4.5 and 13.0 <= c.z <= 20.5:
            inner_neck_max = max(inner_neck_max, ang)

        # 3. Outer double-facet transverse ridge/bevel legibility (X > -1.8, |Y| < 5.5, Z in [16, 28], non-horiz)
        if c.x > -1.8 and abs(c.y) < 5.5 and 16.0 <= c.z <= 28.0 and not is_horiz_edge:
            double_facet_transverse_max = max(double_facet_transverse_max, ang)

    bm.free()
    return {
        "outer_horizontal_band_max_dihedral_deg": round(outer_horiz_band_max, 3),
        "horizontal_band_eliminated_lt_3deg": outer_horiz_band_max < 3.0,
        "inner_head_stem_neck_max_dihedral_deg": round(inner_neck_max, 3),
        "neck_kink_reduced_vs_v005_40_88deg": inner_neck_max < 15.0,
        "outer_double_facet_max_transverse_dihedral_deg": round(double_facet_transverse_max, 3),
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
    ov_s_vals: list[float] = []
    ov_r_vals: list[float] = []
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
                "status": "VALIDÉ TECHNIQUEMENT" if (len(cols) == 0 and len(uncert_eff) == 0) else "NON CERTIFIÉ",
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
                "L": m_l,
                "R": m_r,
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
        "status": "VALIDÉ TECHNIQUEMENT" if (len(collisions) == 0 and len(uncertified) == 0 and free_beyond_45) else "NON CERTIFIÉ",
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
        }
    return sym_out


def run_full_v006_audit(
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

    pivot.rotation_euler = (math.radians(open_angle_deg), 0.0, 0.0)
    bpy.context.view_layer.update()

    return {
        "variant": build_result["variant"],
        "variant_label": build_result["variant_label"],
        "design_meta": build_result["design_meta"],
        "surface_continuity": continuity,
        "objects": obj_reports,
        "audit_A_body_head_tip": audit_a,
        "audit_B_tip_nozzle": audit_b,
        "audit_C_static_case_0deg": audit_c,
        "audit_D_kinematics_0_to_minus95": audit_d,
        "audit_E_vertical_extraction": audit_e,
        "audit_F_symmetry_L_vs_R": audit_f,
    }
