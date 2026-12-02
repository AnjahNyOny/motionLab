"""
NOVA ONE A2 v2 — Mandatory Geometric, Topological & Kinematic Audit Suite
Version: 1.0.0

Implements exact triangle-to-triangle distance (including edge-edge and vertex-face),
BVH overlap, multi-ray containment testing, self-intersection verification, per-object
reflection-surface topology checks, B1 / TIP_FREE mesh metrology, and Audits A through F:
  A: Body <-> Head / Tip & L <-> R Tip separation
  B: Tip <-> Nozzle (strict differentiation of intentional bore clamp vs outer/bell collisions)
  C: Earbuds <-> Case (static 0 deg, including isolated HingeBoss)
  D: Kinematics 0 deg -> -95 deg (continuous Lipschitz + chord-error conservative certification)
  E: Vertical extraction +Z at -95 deg open (continuous Lipschitz certification)
  F: Symmetry L <-> R (exact vertex-to-vertex Hausdorff + bbox + volume/area comparison)
"""

from __future__ import annotations

import math
from typing import Any

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri

import a2_v2_geometry as geom

# Conservative theoretical discretization chord-error upper bounds (mm):
# eps <= R * (1 - cos(dalpha / 2))
CHORD_BOUNDS_MM = {
    "NOVA_Case_Base": 0.0973,
    "NOVA_Case_Lid": 0.0973,
    "NOVA_Case_Lid_Liner": 0.0973,
    "NOVA_Case_Hinge_Base": 0.0150,
    "NOVA_Case_Hinge_Lid": 0.0150,
    "Body": 0.0300,
    "Nozzle": 0.0030,
    "Tip": 0.0068,
}

NUMERIC_TOL_MM = 1e-4


# ---------------------------------------------------------------------------
# Exact Geometric Primitives (Triangle-to-Triangle, Edge-Edge, Containment)
# ---------------------------------------------------------------------------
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


def closest_points_seg_seg(p1: Vector, p2: Vector, q1: Vector, q2: Vector) -> tuple[float, Vector, Vector]:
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
    ca = p1 + sc * u
    cb = q1 + tc * v
    return (ca - cb).length, ca, cb


def tri_tri_dist_with_points(ta: list[Vector], tb: list[Vector]) -> tuple[float, Vector, Vector]:
    best = float("inf")
    best_a = ta[0]
    best_b = tb[0]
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


# ---------------------------------------------------------------------------
# Evaluated World-Space Mesh Extraction & Sub-Mesh Builder
# ---------------------------------------------------------------------------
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
    tri_meta = []
    for ta in tris:
        c = (ta[0] + ta[1] + ta[2]) / 3.0
        r = max((p - c).length for p in ta)
        tri_meta.append((c, r))
    bvh = BVHTree.FromBMesh(bm)

    xs = [geom.bu_to_mm(v.x, scale_length) for v in verts]
    ys = [geom.bu_to_mm(v.y, scale_length) for v in verts]
    zs = [geom.bu_to_mm(v.z, scale_length) for v in verts]
    bbox_mm = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "dims": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }
    return {
        "verts": verts,
        "tris": tris,
        "tri_meta": tri_meta,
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


def eval_mesh_subset_world(
    obj: bpy.types.Object,
    depsgraph: bpy.types.Depsgraph,
    scale_length: float,
    face_filter_fn,
) -> dict[str, Any]:
    """Extract a world-space triangle/BVH subset matching face_filter_fn(face_index, face)."""
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(eo.matrix_world)
    bm.faces.ensure_lookup_table()

    keep_faces = [f for idx, f in enumerate(bm.faces) if face_filter_fn(idx, f)]
    keep_set = set(keep_faces)
    del_faces = [f for f in bm.faces if f not in keep_set]
    if del_faces:
        bmesh.ops.delete(bm, geom=del_faces, context="FACES")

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
    bm.free()
    eo.to_mesh_clear()
    return {
        "verts": verts,
        "tris": tris,
        "tri_meta": tri_meta,
        "bvh": bvh,
        "seeds": [],
        "non_manifold": 1,  # open subset shell; skip closed containment check
        "n_tris": len(tris),
    }


def merge_eval_data(evals: list[dict[str, Any]], scale_length: float) -> dict[str, Any]:
    verts: list[Vector] = []
    tris: list[list[Vector]] = []
    tri_meta = []
    seeds: list[Vector] = []
    non_manif = 0
    bm_all = bmesh.new()
    for d in evals:
        verts.extend(d["verts"])
        tris.extend(d["tris"])
        tri_meta.extend(d["tri_meta"])
        seeds.extend(d["seeds"])
        non_manif += d["non_manifold"]
        for tri in d["tris"]:
            vs = [bm_all.verts.new(p) for p in tri]
            bm_all.faces.new(vs)
    bvh = BVHTree.FromBMesh(bm_all)
    bm_all.free()

    xs = [geom.bu_to_mm(v.x, scale_length) for v in verts]
    ys = [geom.bu_to_mm(v.y, scale_length) for v in verts]
    zs = [geom.bu_to_mm(v.z, scale_length) for v in verts]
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

    d_vf = float("inf")
    best_a = None
    best_b = None
    for v in data_a["verts"]:
        loc, _, _, d = data_b["bvh"].find_nearest(v)
        if d is not None and d < d_vf:
            d_vf = d
            best_a, best_b = v, loc
    for v in data_b["verts"]:
        loc, _, _, d = data_a["bvh"].find_nearest(v)
        if d is not None and d < d_vf:
            d_vf = d
            best_a, best_b = loc, v

    d_best = d_vf
    cand_pairs = 0

    # Exact two-sided triangle-inequality pruning:
    # Any (ta, tb) with dist(ta, tb) < d_best MUST satisfy:
    #   dist(c_a, B) - r_a < d_best  AND  dist(c_b, A) - r_b < d_best
    bvh_a = data_a["bvh"]
    bvh_b = data_b["bvh"]

    cand_a: list[tuple[float, int]] = []
    for i, (ca, ra) in enumerate(data_a["tri_meta"]):
        _, _, _, d_ca = bvh_b.find_nearest(ca)
        if d_ca is not None:
            lb = d_ca - ra
            if lb < d_best:
                cand_a.append((lb, i))

    if cand_a:
        cand_b: list[tuple[float, int]] = []
        for j, (cb, rb) in enumerate(data_b["tri_meta"]):
            _, _, _, d_cb = bvh_a.find_nearest(cb)
            if d_cb is not None:
                lb = d_cb - rb
                if lb < d_best:
                    cand_b.append((lb, j))

        if cand_b:
            cand_a.sort(key=lambda x: x[0])
            cand_b.sort(key=lambda x: x[0])
            tris_a = data_a["tris"]
            tris_b = data_b["tris"]
            meta_a = data_a["tri_meta"]
            meta_b = data_b["tri_meta"]
            for lb_a, ia in cand_a:
                if lb_a >= d_best:
                    break
                ta = tris_a[ia]
                ca, ra = meta_a[ia]
                for lb_b, ib in cand_b:
                    if lb_b >= d_best:
                        break
                    cb, rb = meta_b[ib]
                    if ((ca - cb).length - ra - rb) >= d_best:
                        continue
                    cand_pairs += 1
                    d_tt, pa, pb = tri_tri_dist_with_points(ta, tris_b[ib])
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
# Per-Object Audit (Transforms, Manifold, Normals, Self-Intersection, Topology)
# ---------------------------------------------------------------------------
def audit_single_object(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph, scale_length: float) -> dict[str, Any]:
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()

    # Transform audit
    mw = eo.matrix_world
    m3 = mw.to_3x3()
    det = m3.determinant()
    mtm = m3.transposed() @ m3
    ortho_err = max(abs(mtm[r][c] - (1.0 if r == c else 0.0)) for r in range(3) for c in range(3))
    sc_w = mw.to_scale()
    sc_l = obj.scale

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(mw)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    n_verts = len(bm.verts)
    n_faces = len(bm.faces)
    n_quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    n_tris = sum(1 for f in bm.faces if len(f.verts) == 3)
    n_ngons = sum(1 for f in bm.faces if len(f.verts) > 4)

    non_manif = sum(1 for e in bm.edges if not e.is_manifold)
    boundary_edges = sum(1 for e in bm.edges if e.is_boundary)
    zero_edges = sum(1 for e in bm.edges if e.calc_length() < 1e-8)
    degen_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-12)

    signed_vol_bu3 = bm.calc_volume(signed=True)
    signed_vol_mm3 = signed_vol_bu3 * ((scale_length * 1000.0) ** 3)
    area_mm2 = sum(f.calc_area() for f in bm.faces) * ((scale_length * 1000.0) ** 2)

    # Poles & dihedral continuity on reflection surfaces
    poles_val3 = sum(1 for v in bm.verts if len(v.link_edges) == 3)
    poles_val5plus = sum(1 for v in bm.verts if len(v.link_edges) >= 5)
    dihedral_angles_deg = []
    for e in bm.edges:
        if len(e.link_faces) == 2:
            ang = e.calc_face_angle(0.0)
            dihedral_angles_deg.append(math.degrees(ang))
    dihedral_angles_deg.sort()
    p95_dihedral = dihedral_angles_deg[int(0.95 * (len(dihedral_angles_deg) - 1))] if dihedral_angles_deg else 0.0
    max_dihedral = dihedral_angles_deg[-1] if dihedral_angles_deg else 0.0

    # Connected components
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

    # BBox world & local
    xs = [geom.bu_to_mm(v.co.x, scale_length) for v in bm.verts]
    ys = [geom.bu_to_mm(v.co.y, scale_length) for v in bm.verts]
    zs = [geom.bu_to_mm(v.co.z, scale_length) for v in bm.verts]

    bm_loc = bmesh.new()
    bm_loc.from_mesh(mesh)
    lxs = [geom.bu_to_mm(v.co.x, scale_length) for v in bm_loc.verts]
    lys = [geom.bu_to_mm(v.co.y, scale_length) for v in bm_loc.verts]
    lzs = [geom.bu_to_mm(v.co.z, scale_length) for v in bm_loc.verts]
    bm_loc.free()

    # Exact self-intersection check on triangulated BMesh (excluding adjacent triangles sharing a vertex)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    face_v_sets = [frozenset(v.index for v in f.verts) for f in bm.faces]
    bvh_self = BVHTree.FromBMesh(bm)
    raw_self = bvh_self.overlap(bvh_self)
    true_self_intersections = 0
    for i, j in raw_self:
        if i >= j:
            continue
        if face_v_sets[i].isdisjoint(face_v_sets[j]):
            true_self_intersections += 1

    bm.free()
    eo.to_mesh_clear()

    return {
        "name": obj.name,
        "parent": obj.parent.name if obj.parent else None,
        "location_world_mm": [round(geom.bu_to_mm(c, scale_length), 4) for c in mw.translation],
        "rotation_local_deg": [round(math.degrees(a), 4) for a in obj.rotation_euler],
        "scale_local": [round(s, 6) for s in sc_l],
        "scale_world": [round(s, 6) for s in sc_w],
        "det": round(det, 6),
        "ortho_err": float(f"{ortho_err:.2e}"),
        "bbox_world_mm": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
            "dims": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
        },
        "bbox_local_mm": {
            "x": [round(min(lxs), 4), round(max(lxs), 4)],
            "y": [round(min(lys), 4), round(max(lys), 4)],
            "z": [round(min(lzs), 4), round(max(lzs), 4)],
            "dims": [round(max(lxs) - min(lxs), 4), round(max(lys) - min(lys), 4), round(max(lzs) - min(lzs), 4)],
        },
        "topology": {
            "verts": n_verts,
            "faces": n_faces,
            "quads": n_quads,
            "tris": n_tris,
            "ngons": n_ngons,
            "poles_val3": poles_val3,
            "poles_val5plus": poles_val5plus,
            "dihedral_p95_deg": round(p95_dihedral, 2),
            "dihedral_max_deg": round(max_dihedral, 2),
        },
        "integrity": {
            "non_manifold_edges": non_manif,
            "boundary_edges": boundary_edges,
            "zero_edges": zero_edges,
            "degenerate_faces": degen_faces,
            "self_intersections": true_self_intersections,
            "connected_islands": islands,
            "signed_volume_mm3": round(signed_vol_mm3, 4),
            "normals_outward_ok": signed_vol_mm3 > 0.0,
            "surface_area_mm2": round(area_mm2, 4),
        },
    }


# ---------------------------------------------------------------------------
# Direct B1 & TIP_FREE Mesh Metrology (on Actual Blender Vertices)
# ---------------------------------------------------------------------------
def audit_nozzle_b1_metrology(obj_noz: bpy.types.Object, scale_length: float) -> dict[str, Any]:
    """Verify actual Blender vertices of B1 nozzle against specification dimensions."""
    bm = bmesh.new()
    bm.from_mesh(obj_noz.data)
    verts_sr = [
        (
            geom.bu_to_mm(v.co.z, scale_length),
            math.hypot(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length)),
        )
        for v in bm.verts
    ]
    bm.free()

    # Check shaft [0.0, 2.45] outer vertices (r > 1.8)
    shaft_r = [r for s, r in verts_sr if -0.01 <= s <= 2.45 and r > 1.80]
    # Check rear shoulder exclusion strictly: no r > 2.255 for s < 2.45
    max_r_rear = max(r for s, r in verts_sr if s < 2.45)
    # Check plateau [2.74, 3.22]
    plat_r = [r for s, r in verts_sr if 2.74 <= s <= 3.22 and r > 1.80]
    # Check s_max
    s_max = max(s for s, _ in verts_sr)
    s_min = min(s for s, _ in verts_sr)

    # Measure ramp angles from actual ring radii around s=2.55..2.65 and s=3.30..3.53
    r_by_s: dict[float, float] = {}
    for s, r in verts_sr:
        if r > 1.80:
            sk = round(s, 4)
            r_by_s[sk] = max(r_by_s.get(sk, 0.0), r)
    sorted_rings = sorted(r_by_s.items())

    rear_45_pts = [(s, r) for s, r in sorted_rings if 2.52 <= s <= 2.68]
    front_30_pts = [(s, r) for s, r in sorted_rings if 3.26 <= s <= 3.57]
    ang45 = math.degrees(math.atan2(rear_45_pts[-1][1] - rear_45_pts[0][1], rear_45_pts[-1][0] - rear_45_pts[0][0]))
    ang30 = math.degrees(math.atan2(front_30_pts[0][1] - front_30_pts[-1][1], front_30_pts[-1][0] - front_30_pts[0][0]))

    return {
        "D_shaft_measured_mm": [round(2.0 * min(shaft_r), 4), round(2.0 * max(shaft_r), 4)],
        "max_diameter_s_lt_245_mm": round(2.0 * max_r_rear, 4),
        "rear_shoulder_530_absent": (2.0 * max_r_rear) <= 4.505,
        "D_flange_plateau_measured_mm": [round(2.0 * min(plat_r), 4), round(2.0 * max(plat_r), 4)],
        "rear_ramp_measured_deg": round(ang45, 3),
        "front_ramp_measured_deg": round(ang30, 3),
        "s_exposed_max_mm": round(s_max, 4),
        "s_embedded_min_mm": round(s_min, 4),
    }


def audit_tip_free_metrology(obj_tip: bpy.types.Object, zone_faces: dict[str, list[int]], scale_length: float) -> dict[str, Any]:
    bm = bmesh.new()
    bm.from_mesh(obj_tip.data)
    bm.faces.ensure_lookup_table()
    s_all = [geom.bu_to_mm(v.co.z, scale_length) for v in bm.verts]
    r_all = [math.hypot(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length)) for v in bm.verts]

    bore_r = []
    for fi in zone_faces["inner_bore"]:
        for v in bm.faces[fi].verts:
            s_v = geom.bu_to_mm(v.co.z, scale_length)
            if 1.48 <= s_v <= 7.95:
                bore_r.append(math.hypot(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length)))

    core_r = []
    for fi in zone_faces["core_exterior"]:
        for v in bm.faces[fi].verts:
            s_v = geom.bu_to_mm(v.co.z, scale_length)
            if 1.48 <= s_v <= 3.60:
                core_r.append(math.hypot(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length)))

    nose_r = [
        math.hypot(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length))
        for v in bm.verts
        if abs(geom.bu_to_mm(v.co.z, scale_length) - 7.95) < 0.02 and math.hypot(geom.bu_to_mm(v.co.x, scale_length), geom.bu_to_mm(v.co.y, scale_length)) > 2.5
    ]
    bm.free()

    return {
        "s_range_mm": [round(min(s_all), 4), round(max(s_all), 4)],
        "L_tip_mm": round(max(s_all) - min(s_all), 4),
        "D_tip_ext_max_mm": round(2.0 * max(r_all), 4),
        "D_bore_measured_mm": [round(2.0 * min(bore_r), 4), round(2.0 * max(bore_r), 4)],
        "D_core_ext_148_360_mm": [round(2.0 * min(core_r), 4), round(2.0 * max(core_r), 4)],
        "D_nose_at_795_mm": round(2.0 * max(nose_r), 4) if nose_r else None,
    }


# ---------------------------------------------------------------------------
# Audit B — Differentiated Tip <-> Nozzle Interface Verification
# ---------------------------------------------------------------------------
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

    # Check exact local (s, r) bounds of every Tip triangle that overlaps Nozzle
    inv_noz = obj_noz.matrix_world.inverted()
    eo_tip = obj_tip.evaluated_get(dg)
    mesh_tip = eo_tip.to_mesh()
    bm_tip = bmesh.new()
    bm_tip.from_mesh(mesh_tip)
    bm_tip.transform(eo_tip.matrix_world)
    bm_tip.faces.ensure_lookup_table()
    # Map original polygon index -> zone
    orig_poly_zone: dict[int, str] = {}
    for zname, fids in tip_zones.items():
        for fid in fids:
            orig_poly_zone[fid] = zname
    # Triangulate while tracking parent face zone via face layer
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

    confined_to_bore = (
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
        "confined_strictly_to_intended_bore_clamp": confined_to_bore,
    }


# ---------------------------------------------------------------------------
# Audit D & E — Continuous Kinematics (0 -> -95 deg) & Vertical Extraction (+Z)
# ---------------------------------------------------------------------------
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
    """Adaptive continuous Lipschitz sweep 0 deg -> -95 deg for all mobile case parts vs all 6 earbud components."""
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
                    d0_eff = d0 - eps_tot
                    d1_eff = d1 - eps_tot
                    cert_eff = (m0["status"] == "SEPARATED" and m1["status"] == "SEPARATED" and (d0_eff + d1_eff) > delta_arc)
                    both_col = (m0["status"] != "SEPARATED" and m1["status"] != "SEPARATED")
                    if (not both_col) and ((not cert_eff) or (min(d0, d1) < 2.0 and da > 1.0)):
                        n_sub = max(2, int(round(da / step_target)))
                        for k in range(1, n_sub):
                            get_m(a0 + (a1 - a0) * (k / n_sub))

            sa = sorted(pcache.keys(), reverse=True)
            cols = [{"angle": a, **pcache[a]} for a in sa if pcache[a]["status"] != "SEPARATED"]
            min_a = min(sa, key=lambda a: pcache[a]["dist_mm"])
            uncert_mesh = []
            uncert_eff = []
            d_eff_min = float("inf")
            for idx in range(len(sa) - 1):
                a0, a1 = sa[idx], sa[idx + 1]
                da = abs(a0 - a1)
                d0, d1 = pcache[a0]["dist_mm"], pcache[a1]["dist_mm"]
                delta_arc = 2.0 * r_axis * math.sin(math.radians(da) * 0.5)
                if not (pcache[a0]["status"] == "SEPARATED" and pcache[a1]["status"] == "SEPARATED" and (d0 + d1) > delta_arc):
                    uncert_mesh.append({"a0": a0, "a1": a1, "d0": d0, "d1": d1, "delta_arc": round(delta_arc, 4)})
                d0_e, d1_e = d0 - eps_tot, d1 - eps_tot
                if d0_e < d_eff_min:
                    d_eff_min = d0_e
                if d1_e < d_eff_min:
                    d_eff_min = d1_e
                if not (pcache[a0]["status"] == "SEPARATED" and pcache[a1]["status"] == "SEPARATED" and (d0_e + d1_e) > delta_arc):
                    uncert_eff.append({"a0": a0, "a1": a1, "d0_eff": round(d0_e, 4), "d1_eff": round(d1_e, 4), "delta_arc": round(delta_arc, 4)})

            results[pkey] = {
                "r_axis_mm": r_axis,
                "eps_chord_tot_mm": eps_tot,
                "angles_tested": len(sa),
                "intervals_total": len(sa) - 1,
                "min_dist_mm": pcache[min_a]["dist_mm"],
                "min_dist_eff_mm": round(d_eff_min, 4),
                "min_dist_angle_deg": min_a,
                "key_angles": {str(a): pcache[a] for a in (0.0, -45.0, open_angle_deg)},
                "collision_count": len(cols),
                "collisions": cols[:10],
                "uncertified_mesh_count": len(uncert_mesh),
                "uncertified_eff_count": len(uncert_eff),
                "uncertified_intervals": uncert_eff[:10],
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
    """Continuous vertical (+Z) extraction audit at -95 deg open over dz in [0, 45] mm."""
    pivot.rotation_euler = (math.radians(open_angle_deg), 0.0, 0.0)
    bpy.context.view_layer.update()
    dg_open = bpy.context.evaluated_depsgraph_get()
    eval_case_open = merge_eval_data([eval_mesh_world(o, dg_open, scale_length) for o in case_objs], scale_length)

    body_l = eb_objs["L_Body"]
    body_r = eb_objs["R_Body"]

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

    # Initial 2.0 mm grid from 0 to 45 mm
    base_zs = [float(2 * k) for k in range(23)] + [45.0]
    for dz in base_zs:
        eval_at_dz(dz)

    # Adaptive Lipschitz refinement: d(z0) + d(z1) > |z1 - z0|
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

    # Restore exact nominal Z
    body_l.location.z = geom.mm_to_bu(geom.ORIGIN_L_WORLD_MM[2], scale_length)
    body_r.location.z = geom.mm_to_bu(geom.ORIGIN_R_WORLD_MM[2], scale_length)
    bpy.context.view_layer.update()

    sz = sorted(z_cache.keys())
    collisions = []
    uncertified = []
    for z in sz:
        rec = z_cache[z]
        if rec["L"]["status"] != "SEPARATED" or rec["R"]["status"] != "SEPARATED":
            collisions.append({"dz_mm": z, "L": rec["L"], "R": rec["R"]})

    for idx in range(len(sz) - 1):
        z0, z1 = sz[idx], sz[idx + 1]
        dz = z1 - z0
        d0, d1 = z_cache[z0]["min_dist_mm"], z_cache[z1]["min_dist_mm"]
        st0 = z_cache[z0]["L"]["status"] == "SEPARATED" and z_cache[z0]["R"]["status"] == "SEPARATED"
        st1 = z_cache[z1]["L"]["status"] == "SEPARATED" and z_cache[z1]["R"]["status"] == "SEPARATED"
        if not (st0 and st1 and (d0 + d1) > dz):
            uncertified.append({"z0": z0, "z1": z1, "d0": d0, "d1": d1})

    min_z = min(sz, key=lambda z: z_cache[z]["min_dist_mm"])
    # Check free sky clearance at dz = 45.0 mm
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
        "collisions": collisions[:10],
        "uncertified_count": len(uncertified),
        "uncertified_intervals": uncertified[:10],
        "cleared_above_base_and_front_of_lid_at_45mm": free_beyond_45,
        "end_state_45mm": {
            "earbuds_z_min_mm": end_rec["eb_z_min_mm"],
            "case_base_z_max_mm": base_z_max,
            "earbuds_y_max_mm": end_rec["eb_y_max_mm"],
            "open_lid_parts_y_min_mm": lid_y_min,
        },
        "status": "VALIDÉ TECHNIQUEMENT" if (len(collisions) == 0 and len(uncertified) == 0 and free_beyond_45) else "NON CERTIFIÉ",
    }


# ---------------------------------------------------------------------------
# Audit F — Exact Symmetry L <-> R (World-Space Vertex Hausdorff + Properties)
# ---------------------------------------------------------------------------
def audit_symmetry_l_vs_r(
    eb_objs: dict[str, bpy.types.Object],
    obj_reports: dict[str, Any],
    dg: bpy.types.Depsgraph,
    scale_length: float,
) -> dict[str, Any]:
    pairs = [
        ("L_Body", "R_Body"),
        ("L_Nozzle", "R_Nozzle"),
        ("L_Tip", "R_Tip"),
    ]
    sym_out: dict[str, Any] = {}
    for lk, rk in pairs:
        ol, or_ = eb_objs[lk], eb_objs[rk]
        el = eval_mesh_world(ol, dg, scale_length)
        er = eval_mesh_world(or_, dg, scale_length)

        # Build BVH on X-mirrored R vertices/points or direct nearest-vertex Hausdorff
        # Since vertex counts match, also check exact spatial correspondence via BVH find_nearest on R
        max_sym_err_mm = 0.0
        for vl in el["verts"]:
            mir_pt = Vector((-vl.x, vl.y, vl.z))
            _, _, _, d = er["bvh"].find_nearest(mir_pt)
            if d is not None:
                d_mm = geom.bu_to_mm(d, scale_length)
                if d_mm > max_sym_err_mm:
                    max_sym_err_mm = d_mm
        for vr in er["verts"]:
            mir_pt = Vector((-vr.x, vr.y, vr.z))
            _, _, _, d = el["bvh"].find_nearest(mir_pt)
            if d is not None:
                d_mm = geom.bu_to_mm(d, scale_length)
                if d_mm > max_sym_err_mm:
                    max_sym_err_mm = d_mm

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
        vol_diff = abs(rl["integrity"]["signed_volume_mm3"] - rr["integrity"]["signed_volume_mm3"])
        area_diff = abs(rl["integrity"]["surface_area_mm2"] - rr["integrity"]["surface_area_mm2"])

        sym_out[f"{ol.name} <-> {or_.name}"] = {
            "bbox_mirror_err_mm": round(bbox_err, 5),
            "surface_hausdorff_mirror_err_mm": round(max_sym_err_mm, 5),
            "volume_diff_mm3": round(vol_diff, 5),
            "area_diff_mm2": round(area_diff, 5),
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


# ---------------------------------------------------------------------------
# Full Audit Orchestrator
# ---------------------------------------------------------------------------
def run_full_mission05_audit(
    build_result: dict[str, Any],
    case_objs: list[bpy.types.Object],
    pivot: bpy.types.Object,
    open_angle_deg: float,
    scale_length: float,
) -> dict[str, Any]:
    eb_objs = build_result["objects"]
    tip_zones = build_result["tip_zones"]

    # Evaluate at 0 deg closed
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    dg0 = bpy.context.evaluated_depsgraph_get()

    all_objs = list(eb_objs.values()) + case_objs
    obj_reports = {o.name: audit_single_object(o, dg0, scale_length) for o in all_objs}

    eb_evals = {k: eval_mesh_world(o, dg0, scale_length) for k, o in eb_objs.items()}
    case_evals = {o.name: eval_mesh_world(o, dg0, scale_length) for o in case_objs}

    # Isolate Base Rear HingeBoss sub-mesh (Y > 10.0 mm, Z in [24.0, 29.0] mm)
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

    # Metrology
    metrology = {
        "R_Nozzle_B1": audit_nozzle_b1_metrology(eb_objs["R_Nozzle"], scale_length),
        "L_Nozzle_B1": audit_nozzle_b1_metrology(eb_objs["L_Nozzle"], scale_length),
        "R_Tip_FREE": audit_tip_free_metrology(eb_objs["R_Tip"], tip_zones["R"], scale_length),
        "L_Tip_FREE": audit_tip_free_metrology(eb_objs["L_Tip"], tip_zones["L"], scale_length),
    }

    # Audit A: Body <-> Head / Tip & Tip_L <-> Tip_R
    asm_r = merge_eval_data([eb_evals["R_Body"], eb_evals["R_Nozzle"], eb_evals["R_Tip"]], scale_length)
    asm_l = merge_eval_data([eb_evals["L_Body"], eb_evals["L_Nozzle"], eb_evals["L_Tip"]], scale_length)
    audit_a = {
        "R_Body <-> R_Tip": measure_pair(eb_evals["R_Body"], eb_evals["R_Tip"], scale_length),
        "L_Body <-> L_Tip": measure_pair(eb_evals["L_Body"], eb_evals["L_Tip"], scale_length),
        "R_Tip <-> L_Tip": measure_pair(eb_evals["R_Tip"], eb_evals["L_Tip"], scale_length),
        "R_Body <-> L_Body": measure_pair(eb_evals["R_Body"], eb_evals["L_Body"], scale_length),
        "R_Nozzle <-> L_Nozzle": measure_pair(eb_evals["R_Nozzle"], eb_evals["L_Nozzle"], scale_length),
        "Assembly_R <-> Assembly_L": measure_pair(asm_r, asm_l, scale_length),
        "R_Body <-> R_Nozzle (intentional_root_anchor)": measure_pair(eb_evals["R_Body"], eb_evals["R_Nozzle"], scale_length, with_points=False),
        "L_Body <-> L_Nozzle (intentional_root_anchor)": measure_pair(eb_evals["L_Body"], eb_evals["L_Nozzle"], scale_length, with_points=False),
    }

    # Audit B: Tip <-> Nozzle (differentiated)
    audit_b = {
        "R": audit_b_tip_nozzle("R", eb_objs["R_Nozzle"], eb_objs["R_Tip"], tip_zones["R"], dg0, scale_length),
        "L": audit_b_tip_nozzle("L", eb_objs["L_Nozzle"], eb_objs["L_Tip"], tip_zones["L"], dg0, scale_length),
    }

    # Audit C: Static Earbuds <-> Case (0 deg)
    audit_c: dict[str, Any] = {}
    case_targets = {
        "NOVA_Case_Base": case_evals["NOVA_Case_Base"],
        "Base_HingeBoss": eval_hinge_boss,
        "NOVA_Case_Lid_Liner": case_evals["NOVA_Case_Lid_Liner"],
        "NOVA_Case_Lid": case_evals["NOVA_Case_Lid"],
        "NOVA_Case_Hinge_Base": case_evals["NOVA_Case_Hinge_Base"],
        "NOVA_Case_Hinge_Lid": case_evals["NOVA_Case_Hinge_Lid"],
    }
    for ek, edata in eb_evals.items():
        audit_c[ek] = {
            cname: measure_pair(edata, cdata, scale_length, with_points=True)
            for cname, cdata in case_targets.items()
        }

    # Audit D: Continuous Kinematics 0 -> -95 deg
    p_world = pivot.matrix_world.translation.copy()
    u_world = (pivot.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
    mobile_objs = [
        bpy.data.objects["NOVA_Case_Lid"],
        bpy.data.objects["NOVA_Case_Lid_Liner"],
        bpy.data.objects["NOVA_Case_Hinge_Lid"],
    ]
    r_axis_map = {mo.name: compute_r_axis_mm(case_evals[mo.name]["verts"], p_world, u_world, scale_length) for mo in mobile_objs}
    audit_d = run_kinematics_audit(pivot, mobile_objs, eb_evals, r_axis_map, open_angle_deg, scale_length)

    # Audit E: Vertical Extraction (+Z at -95 deg open)
    audit_e = run_vertical_extraction_audit(eb_objs, case_objs, pivot, open_angle_deg, scale_length)

    # Audit F: Symmetry L <-> R
    audit_f = audit_symmetry_l_vs_r(eb_objs, obj_reports, dg0, scale_length)

    # Restore open angle (-95 deg) cleanly
    pivot.rotation_euler = (math.radians(open_angle_deg), 0.0, 0.0)
    bpy.context.view_layer.update()

    return {
        "tolerances_and_methodology": {
            "numeric_tol_mm": NUMERIC_TOL_MM,
            "distance_method": "Exact BVHTree.overlap + 3-ray majority containment + exact triangle-to-triangle (closest_point_on_tri + exact segment-segment) without distance cutoff",
            "kinematic_certification_criterion": "Continuous Lipschitz bound: (d_eff(a0) + d_eff(a1)) > 2 * R_axis * sin(|a1 - a0| / 2), where d_eff = d_tri - eps_chord_tot",
            "extraction_certification_criterion": "Continuous linear Lipschitz bound: (d_tri(z0) + d_tri(z1)) > |z1 - z0|, plus free Z/Y clearance above base and clear of lid at dz = 45 mm",
            "chord_error_bounds_mm": CHORD_BOUNDS_MM,
        },
        "design_meta": build_result["design_meta"],
        "objects": obj_reports,
        "metrology": metrology,
        "audit_A_body_head_tip": audit_a,
        "audit_B_tip_nozzle": audit_b,
        "audit_C_static_case_0deg": audit_c,
        "audit_D_kinematics_0_to_minus95": audit_d,
        "audit_E_vertical_extraction": audit_e,
        "audit_F_symmetry_L_vs_R": audit_f,
    }
