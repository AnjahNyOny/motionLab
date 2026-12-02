#!/usr/bin/env python3
"""
Mission 13A-R4 — Correction de conformité technique D5 strictement limitée à SHOT_04B.

Objectif :
  - Ne modifier AUCUNE scène existante (ni *_prod.blend, ni *_r4.blend originaux).
  - Créer Config/master_render_preset_r4_compliant.json et Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend.
  - Rétablir uniquement sur SHOT_04B :
      * World Strength = 0.88
      * L_Key = 0.30 W
      * L_Rim = 0.18 W
      * NegFill_Right (position, rotation, taille) identique à M13A/R2
  - Conserver DoF f/9.0 (D4) et tous les autres réglages R4.
  - Exécuter un audit comparatif 4-voies (M13A_prod, R2_proto, R4_original, R4_compliant)
    et vérifier l'intégrité SHA-256 de tous les fichiers existants.

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/08_fix_shot04b_d5_compliance.py"
"""

from __future__ import annotations

import copy
import hashlib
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
M13A_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation"
M13AR2_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes"


def sha256_file(path: Path) -> dict:
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "size_bytes": path.stat().st_size}


def extract_material_signature(mat: bpy.types.Material) -> dict:
    sig = {"name": mat.name, "nodes": {}}
    if mat.node_tree:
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


def snapshot_shot04b_scene() -> dict:
    sc = bpy.context.scene
    bg = sc.world.node_tree.nodes.get("Background")
    world_col = [round(float(c), 6) for c in bg.inputs["Color"].default_value]
    world_str = round(float(bg.inputs["Strength"].default_value), 6)

    lights = {}
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        if obj.type == "LIGHT":
            lights[obj.name] = {
                "type": obj.data.type,
                "energy": round(float(obj.data.energy), 6),
                "size_m": round(float(obj.data.size), 6),
                "size_y_m": round(float(obj.data.size_y), 6),
                "spread_rad": round(float(obj.data.spread), 6) if hasattr(obj.data, "spread") else None,
                "color": [round(float(c), 6) for c in obj.data.color],
                "location_m": [round(float(c), 6) for c in obj.location],
                "rotation_euler": [round(float(c), 6) for c in obj.rotation_euler],
            }

    nf = bpy.data.objects.get("NegFill_Right")
    neg_fill = None
    if nf is not None:
        neg_fill = {
            "location_m": [round(float(c), 6) for c in nf.location],
            "rotation_euler": [round(float(c), 6) for c in nf.rotation_euler],
            "scale": [round(float(c), 6) for c in nf.scale],
            "visible_camera": bool(nf.visible_camera),
        }

    cam = sc.camera
    cam_frames = {}
    for fi in (0, 6, 36, 59):
        sc.frame_set(fi)
        cam_frames[f"f{fi:02d}"] = {
            "location_m": [round(float(c), 6) for c in cam.location],
            "rotation_euler": [round(float(c), 6) for c in cam.rotation_euler],
            "focus_distance_m": round(float(cam.data.dof.focus_distance), 6),
        }

    mats = {
        mname: extract_material_signature(bpy.data.materials[mname])
        for mname in ("DA_Warm_Satin_Titanium_v2", "DA_Smoked_Silicone_v2", "DA_Negative_Fill_v2")
        if mname in bpy.data.materials
    }

    return {
        "objects": sorted(o.name for o in bpy.data.objects),
        "world": {"color_linear": world_col, "strength": world_str},
        "lights": lights,
        "NegFill_Right": neg_fill,
        "camera": {
            "name": cam.name,
            "type": cam.data.type,
            "lens_mm": round(float(cam.data.lens), 6),
            "dof_use": bool(cam.data.dof.use_dof),
            "dof_aperture_fstop": round(float(cam.data.dof.aperture_fstop), 6),
            "keyframes_evaluated": cam_frames,
        },
        "render_settings": {
            "engine": sc.render.engine,
            "resolution": [int(sc.render.resolution_x), int(sc.render.resolution_y)],
            "fps": int(sc.render.fps),
            "frame_range": [int(sc.frame_start), int(sc.frame_end)],
            "film_transparent": bool(sc.render.film_transparent),
            "color_mode": sc.render.image_settings.color_mode,
            "view_transform": sc.view_settings.view_transform,
            "look": sc.view_settings.look,
            "cycles_samples": int(sc.cycles.samples),
        },
        "materials": mats,
    }


def flatten_dict(d: dict, prefix: str = "") -> dict[str, object]:
    flat: dict[str, object] = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, dict):
            flat.update(flatten_dict(v, key))
        else:
            flat[key] = v
    return flat


def main() -> None:
    protected_rel = [
        "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scenes/NOVA_ONE_SHOT_04B_prod.blend",
        "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Config/master_render_preset.json",
        "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes/Scenes/NOVA_ONE_SHOT_04B_proto.blend",
        "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_01_r4.blend",
        "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_02_r4.blend",
        "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_03_r4.blend",
        "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_04B_r4.blend",
        "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_05_r4.blend",
        "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Config/master_render_preset_r4.json",
        "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4",
        "LAB_STATUS.md",
        "AGENTS.md",
        "Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md",
        "Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.3.md",
        "Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md",
    ]
    sha_before = {rel: sha256_file(LAB_ROOT / rel) for rel in protected_rel}

    # 1. Inspecter M13A_prod (référence) & R2_proto & R4_original en lecture seule
    p_m13a = M13A_DIR / "Scenes/NOVA_ONE_SHOT_04B_prod.blend"
    p_r2 = M13AR2_DIR / "Scenes/NOVA_ONE_SHOT_04B_proto.blend"
    p_r4_orig = R4_DIR / "Scenes/NOVA_ONE_SHOT_04B_r4.blend"

    bpy.ops.wm.open_mainfile(filepath=str(p_m13a))
    snap_m13a = snapshot_shot04b_scene()
    ref_nf_obj = bpy.data.objects["NegFill_Right"]
    ref_nf_loc = tuple(ref_nf_obj.location)
    ref_nf_rot = tuple(ref_nf_obj.rotation_euler)
    ref_nf_scl = tuple(ref_nf_obj.scale)
    ref_nf_vis_cam = bool(ref_nf_obj.visible_camera)

    bpy.ops.wm.open_mainfile(filepath=str(p_r2))
    snap_r2 = snapshot_shot04b_scene()

    bpy.ops.wm.open_mainfile(filepath=str(p_r4_orig))
    snap_r4_orig = snapshot_shot04b_scene()

    # 2. Créer le preset isolé Config/master_render_preset_r4_compliant.json
    base_preset = rpl.load_preset()
    comp_preset = copy.deepcopy(base_preset)
    comp_preset["schema_version"] = "2.0.1-r4-compliant"
    comp_preset["r4_arbitrations"]["D5_light_shots_world_strength"] = (
        "0.62 (SHOT_03 & SHOT_05 uniquement ; SHOT_04B rétabli à 0.88 conforme M13A/R2)"
    )
    comp_preset["shots"]["SHOT_04B"]["blend_file"] = "Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend"
    comp_preset["shots"]["SHOT_04B"]["world_strength"] = 0.88

    comp_preset_path = R4_DIR / "Config/master_render_preset_r4_compliant.json"
    comp_preset_path.write_text(json.dumps(comp_preset, indent=2), encoding="utf-8")

    # 3. Créer la scène isolée Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend depuis R4_original
    bpy.ops.wm.open_mainfile(filepath=str(p_r4_orig))
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.88
    bpy.data.objects["L_Key"].data.energy = 0.30
    bpy.data.objects["L_Rim"].data.energy = 0.18
    nf = bpy.data.objects["NegFill_Right"]
    nf.location = ref_nf_loc
    nf.rotation_euler = ref_nf_rot
    nf.scale = ref_nf_scl
    nf.visible_camera = ref_nf_vis_cam

    verify_cycles = rpl.verify_scene_against_preset(sc, "SHOT_04B", "master_cycles_1080p", preset=comp_preset, strict=True)

    p_r4_comp = R4_DIR / "Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(p_r4_comp))

    # Recharger depuis disque pour snapshot & vérification runtime EEVEE
    bpy.ops.wm.open_mainfile(filepath=str(p_r4_comp))
    sc_reloaded = bpy.context.scene
    snap_r4_comp = snapshot_shot04b_scene()
    verify_cycles_reloaded = rpl.verify_scene_against_preset(
        sc_reloaded, "SHOT_04B", "master_cycles_1080p", preset=comp_preset, strict=True
    )
    rpl.apply_preset_to_scene(sc_reloaded, "SHOT_04B", "preview_eevee_540p", preset=comp_preset)
    verify_eevee_rt = rpl.verify_scene_against_preset(
        sc_reloaded, "SHOT_04B", "preview_eevee_540p", preset=comp_preset, strict=True
    )

    # 4. Calculer le diff exact entre R4_original et R4_compliant
    f_orig = flatten_dict(snap_r4_orig)
    f_comp = flatten_dict(snap_r4_comp)
    diffs = {}
    for k in sorted(set(f_orig) | set(f_comp)):
        if f_orig.get(k) != f_comp.get(k):
            diffs[k] = {"before_r4_orig": f_orig.get(k), "after_r4_compliant": f_comp.get(k)}

    allowed_diff_keys = {
        "world.strength",
        "lights.L_Key.energy",
        "lights.L_Rim.energy",
        "NegFill_Right.location_m",
        "NegFill_Right.rotation_euler",
        "NegFill_Right.scale",
    }
    only_allowed_diffs = set(diffs.keys()) == allowed_diff_keys

    # 5. Vérifier l'intégrité SHA-256 de tous les fichiers existants
    sha_after = {rel: sha256_file(LAB_ROOT / rel) for rel in protected_rel}
    integrity = {
        rel: {
            "intact": sha_before[rel] == sha_after[rel],
            "sha256": sha_after[rel]["sha256"],
            "size_bytes": sha_after[rel]["size_bytes"],
        }
        for rel in protected_rel
    }
    all_protected_intact = all(v["intact"] for v in integrity.values())

    criteria = {
        "world_strength_0_88": snap_r4_comp["world"]["strength"] == 0.88,
        "L_Key_0_30": snap_r4_comp["lights"]["L_Key"]["energy"] == 0.30,
        "L_Rim_0_18": snap_r4_comp["lights"]["L_Rim"]["energy"] == 0.18,
        "NegFill_Right_identical_to_M13A": snap_r4_comp["NegFill_Right"] == snap_m13a["NegFill_Right"],
        "NegFill_Right_identical_to_R2": snap_r4_comp["NegFill_Right"] == snap_r2["NegFill_Right"],
        "DoF_f_9_0_preserved": (
            snap_r4_comp["camera"]["dof_use"] is True
            and snap_r4_comp["camera"]["dof_aperture_fstop"] == 9.0
            and snap_r4_comp["camera"]["keyframes_evaluated"] == snap_r4_orig["camera"]["keyframes_evaluated"]
        ),
        "materials_identical_to_M13A": snap_r4_comp["materials"] == snap_m13a["materials"],
        "only_authorized_parameters_changed": only_allowed_diffs,
        "preset_verification_passed": verify_cycles["passed"] and verify_cycles_reloaded["passed"] and verify_eevee_rt["passed"],
        "all_protected_files_intact": all_protected_intact,
    }
    all_passed = all(criteria.values())

    report = {
        "mission": "13A-R4-D5-Compliance-Fix",
        "all_acceptance_criteria_passed": all_passed,
        "criteria": criteria,
        "created_files": {
            "preset_compliant": str(comp_preset_path),
            "scene_compliant": str(p_r4_comp),
        },
        "diff_r4_original_vs_r4_compliant": diffs,
        "comparison": {
            "M13A_prod": snap_m13a,
            "R2_proto": snap_r2,
            "R4_original": snap_r4_orig,
            "R4_compliant": snap_r4_comp,
        },
        "protected_integrity": integrity,
    }

    out_json = R4_DIR / "Metrics/shot04b_d5_compliance_audit.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "all_acceptance_criteria_passed": all_passed,
        "criteria": criteria,
        "diff_keys": sorted(diffs.keys()),
        "protected_checked": len(integrity),
    }, indent=2))
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
