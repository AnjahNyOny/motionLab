#!/usr/bin/env python3
"""
Mission 13A-R4 — Audit des 5 scènes *_r4.blend (natif + runtime + identité stricte des matériaux v2 vs M13A).

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/03_audit_r4_scenes.py"
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib_r4 as rpl  # noqa: E402

LAB_ROOT = rpl.LAB_ROOT
R4_DIR = rpl.R4_DIR
M13A_SCENES = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scenes"
METRICS_DIR = R4_DIR / "Metrics"


def extract_material_signature(mat: bpy.types.Material) -> dict:
    sig = {"name": mat.name, "use_nodes": bool(mat.use_nodes), "nodes": {}}
    if mat.use_nodes and mat.node_tree:
        for node in sorted(mat.node_tree.nodes, key=lambda n: n.name):
            inputs = {}
            for inp in node.inputs:
                if inp.is_linked or not hasattr(inp, "default_value"):
                    continue
                val = inp.default_value
                if hasattr(val, "__len__"):
                    inputs[inp.name] = [round(float(x), 6) for x in val]
                else:
                    try:
                        inputs[inp.name] = round(float(val), 6)
                    except Exception:
                        inputs[inp.name] = str(val)
            sig["nodes"][node.name] = {"type": node.type, "inputs": inputs}
    return sig


def main():
    preset = rpl.load_preset()
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    # Signatures de référence depuis M13A SHOT_02_prod.blend (lecture seule)
    bpy.ops.wm.open_mainfile(filepath=str(M13A_SCENES / "NOVA_ONE_SHOT_02_prod.blend"))
    ref_mats = {
        mname: extract_material_signature(bpy.data.materials[mname])
        for mname in ("DA_Warm_Satin_Titanium_v2", "DA_Smoked_Silicone_v2")
    }

    audit = {
        "mission": "13A-R4",
        "all_passed": True,
        "materials_identical_to_m13a": True,
        "total_continuous_frames": 0,
        "shots": {},
    }

    expected_next_global = 0
    for shot_id in preset["shots_order"]:
        sh = preset["shots"][shot_id]
        blend_path = R4_DIR / sh["blend_file"]
        bpy.ops.wm.open_mainfile(filepath=str(blend_path))
        sc = bpy.context.scene

        native_cyc = rpl.verify_scene_against_preset(sc, shot_id, "master_cycles_1080p", preset=preset)
        rpl.apply_preset_to_scene(sc, shot_id, "master_cycles_1080p", preset=preset)
        rt_cyc = rpl.verify_scene_against_preset(sc, shot_id, "master_cycles_1080p", preset=preset)

        rpl.apply_preset_to_scene(sc, shot_id, "preview_eevee_540p", preset=preset)
        rt_ee = rpl.verify_scene_against_preset(sc, shot_id, "preview_eevee_540p", preset=preset)

        # Contrôle identité stricte des matériaux partagés LookDev v2
        mat_match = {}
        for mname, ref_sig in ref_mats.items():
            cur_mat = bpy.data.materials.get(mname)
            ok = cur_mat is not None and extract_material_signature(cur_mat) == ref_sig
            mat_match[mname] = ok
            if not ok:
                audit["materials_identical_to_m13a"] = False

        gs, ge = int(sh["global_start"]), int(sh["global_end"])
        fc = int(sh["frame_count"])
        cont_ok = (gs == expected_next_global) and (ge - gs + 1 == fc)
        expected_next_global = ge + 1
        audit["total_continuous_frames"] += fc

        shot_ok = native_cyc["passed"] and rt_cyc["passed"] and rt_ee["passed"] and all(mat_match.values()) and cont_ok
        audit["all_passed"] = audit["all_passed"] and shot_ok
        audit["shots"][shot_id] = {
            "blend_file": str(blend_path),
            "native_cycles_passed": native_cyc["passed"],
            "runtime_cycles_passed": rt_cyc["passed"],
            "runtime_eevee_passed": rt_ee["passed"],
            "materials_identical": mat_match,
            "continuity_ok": cont_ok,
            "discrepancies": native_cyc["discrepancies"] + rt_cyc["discrepancies"] + rt_ee["discrepancies"],
            "passed": shot_ok,
        }

    audit["continuity_312_ok"] = audit["total_continuous_frames"] == 312
    audit["all_passed"] = audit["all_passed"] and audit["continuity_312_ok"] and audit["materials_identical_to_m13a"]

    out_path = METRICS_DIR / "r4_scenes_audit.json"
    out_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(json.dumps({
        "all_passed": audit["all_passed"],
        "materials_identical_to_m13a": audit["materials_identical_to_m13a"],
        "total_continuous_frames": audit["total_continuous_frames"],
    }, indent=2))
    if not audit["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
