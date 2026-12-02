"""
MISSION 06 — Step 1: Read-Only Technical Diagnostic of NOVA ONE Greybox_v005_A2
Version: 1.0.0

Reads Projects/NOVA_ONE/Greybox_v005_A2/Scripts/a2_v2_geometry.py and
Projects/NOVA_ONE/Greybox_v005_A2/Reports/mission05_geometry_audit.json in strict
read-only mode to measure and prove the root causes of the v005 defects.
"""

from __future__ import annotations

import json
import math
import sys
import types
from pathlib import Path


def main() -> None:
    workspace_root = Path(__file__).resolve().parents[4]
    v005_scripts = workspace_root / "Projects" / "NOVA_ONE" / "Greybox_v005_A2" / "Scripts"
    v005_audit_json = workspace_root / "Projects" / "NOVA_ONE" / "Greybox_v005_A2" / "Reports" / "mission05_geometry_audit.json"

    for mod in ("bmesh", "bpy", "mathutils"):
        if mod not in sys.modules:
            m = types.ModuleType(mod)
            if mod == "mathutils":
                m.Matrix = object
                m.Vector = object
            sys.modules[mod] = m
    if "bmesh.types" not in sys.modules:
        sys.modules["bmesh.types"] = types.ModuleType("bmesh.types")

    sys.path.insert(0, str(v005_scripts))
    import a2_v2_geometry as g  # noqa: E402

    print("=== 1. HORIZONTAL BAND & Z-RING DISTRIBUTION (v005) ===")
    zs = g._body_z_levels()
    print(f"Total Z rings: {len(zs)}")
    tight_rings = [(zs[i], zs[i + 1], round(zs[i + 1] - zs[i], 4)) for i in range(len(zs) - 1) if (zs[i + 1] - zs[i]) < 0.30]
    print(f"Tight rings (dz < 0.30 mm): {tight_rings}")

    for zc in (16.5, 17.0, 17.5, 18.0, 19.0, 23.9, 24.0, 24.1, 25.0):
        eps = 0.05
        pm = g.body_section_params(zc - eps)
        p0 = g.body_section_params(zc)
        pp = g.body_section_params(zc + eps)
        d2_xin = (pp["x_in"] - 2 * p0["x_in"] + pm["x_in"]) / (eps ** 2)
        d2_xout = (pp["x_out"] - 2 * p0["x_out"] + pm["x_out"]) / (eps ** 2)
        d2_ry = (pp["ry"] - 2 * p0["ry"] + pm["ry"]) / (eps ** 2)
        print(f"z={zc:5.2f} | x_out={p0['x_out']:8.5f} | d2_xin={d2_xin:8.3f} | d2_xout={d2_xout:8.3f} | d2_ry={d2_ry:8.3f}")

    print("\n=== 2. TIP_FREE NOSE TANGENCY AT s = 7.95 mm (v005) ===")
    pts, _ = g.tip_free_profile_mm()
    for idx in range(len(pts)):
        s, r, lab = pts[idx]
        if 7.60 <= s <= 8.35 and r >= 2.60:
            sn, rn, _ = pts[(idx + 1) % len(pts)]
            ang = math.degrees(math.atan2(rn - r, sn - s))
            print(f"idx={idx:2d} s={s:7.4f} r={r:7.4f} ({lab}) -> seg_angle={ang:7.2f} deg")

    print("\n=== 3. MEASURED v005 DISTANCES & ENVELOPES ===")
    d = json.loads(v005_audit_json.read_text(encoding="utf-8"))
    for k in ("NOVA_Earbud_R_Body", "NOVA_Earbud_R_Nozzle", "NOVA_Earbud_R_Tip"):
        print(k, "local_dims:", d["objects"][k]["bbox_local_mm"]["dims"], "world_bbox:", d["objects"][k]["bbox_world_mm"])
    print("R_Body <-> R_Tip:", d["audit_A_body_head_tip"]["R_Body <-> R_Tip"]["dist_mm"])
    print("R_Tip <-> L_Tip:", d["audit_A_body_head_tip"]["R_Tip <-> L_Tip"]["dist_mm"])
    print("Min Lid_Liner <-> Body (0..-95 deg):", d["audit_D_kinematics_0_to_minus95"]["NOVA_Case_Lid_Liner <-> R_Body"]["min_dist_mm"])


if __name__ == "__main__":
    main()
