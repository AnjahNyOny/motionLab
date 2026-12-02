#!/usr/bin/env python3
"""
Mission 13A — Audit complet des 5 scènes de production contre master_render_preset.json.

Vérifie en lecture seule :
  1. Conformité native stockée dans chaque .blend (master_cycles_1080p) : 0 écart toléré.
  2. Bascule runtime vers preview_eevee_540p et legacy_cycles_720p : 0 écart toléré.
  3. Cohérence inter-plans : matériaux LookDev v2 (paramètres exacts), colorimétrie AgX,
     cadence 24 fps, cartographie globale f000..f311 (312 frames continues), lumières & caméras.
  4. Non-collision L/R sur SHOT_03 à f120 (local 0) et f156 (local 36).

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/02_audit_scenes_and_presets.py"
"""

from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib as rpl  # noqa: E402

OUT_JSON = rpl.M13A_DIR / "Metrics/five_shots_audit.json"


def inspect_material_signature(mat_name: str) -> dict:
    mat = bpy.data.materials.get(mat_name)
    if mat is None or not mat.use_nodes:
        return {"exists": False}
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    sig = {
        "exists": True,
        "base_color": [round(float(c), 4) for c in bsdf.inputs["Base Color"].default_value],
        "metallic": round(float(bsdf.inputs["Metallic"].default_value), 4),
    }
    if "Anisotropic" in bsdf.inputs:
        sig["anisotropic"] = round(float(bsdf.inputs["Anisotropic"].default_value), 4)
    if not bsdf.inputs["Roughness"].is_linked:
        sig["roughness"] = round(float(bsdf.inputs["Roughness"].default_value), 4)
    noise = next((n for n in nodes if n.type == "TEX_NOISE"), None)
    if noise is not None:
        sig["noise_scale"] = round(float(noise.inputs["Scale"].default_value), 2)
        sig["noise_detail"] = round(float(noise.inputs["Detail"].default_value), 2)
        sig["noise_roughness"] = round(float(noise.inputs["Roughness"].default_value), 4)
    map_r = next((n for n in nodes if n.type == "MAP_RANGE"), None)
    if map_r is not None:
        sig["roughness_range"] = [
            round(float(map_r.inputs["To Min"].default_value), 4),
            round(float(map_r.inputs["To Max"].default_value), 4),
        ]
    bump = next((n for n in nodes if n.type == "BUMP"), None)
    if bump is not None:
        sig["bump_strength"] = round(float(bump.inputs["Strength"].default_value), 4)
        sig["bump_distance"] = round(float(bump.inputs["Distance"].default_value), 6)
    return sig


def world_bbox_mm(obj_names: list[str], scale_len: float) -> dict:
    pts = []
    for name in obj_names:
        o = bpy.data.objects[name]
        for b in o.bound_box:
            v = o.matrix_world @ Vector(b)
            pts.append(v * scale_len * 1000.0)
    return {
        "min_mm": [round(min(p[i] for p in pts), 3) for i in range(3)],
        "max_mm": [round(max(p[i] for p in pts), 3) for i in range(3)],
    }


def audit_shot(preset: dict, shot_id: str) -> dict:
    sh = preset["shots"][shot_id]
    blend_path = rpl.M13A_DIR / sh["blend_file"]
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene
    scale_len = scene.unit_settings.scale_length

    # 1. Audit natif (sans appliquer quoi que ce soit au runtime)
    native_check = rpl.verify_scene_against_preset(
        scene, shot_id, "master_cycles_1080p", preset=preset, check_frame_range=True, strict=False
    )

    # 2. Test bascule runtime preview_eevee_540p & legacy_cycles_720p (sans sauvegarder)
    rpl.apply_preset_to_scene(scene, shot_id, "preview_eevee_540p", preset=preset, configure_metal_prefs=False)
    eevee_check = rpl.verify_scene_against_preset(
        scene, shot_id, "preview_eevee_540p", preset=preset, check_frame_range=True, strict=False
    )
    rpl.apply_preset_to_scene(scene, shot_id, "legacy_cycles_720p", preset=preset, configure_metal_prefs=False)
    legacy_check = rpl.verify_scene_against_preset(
        scene, shot_id, "legacy_cycles_720p", preset=preset, check_frame_range=True, strict=False
    )

    # Revenir au profil maître en mémoire pour inspection objets/lumières
    rpl.apply_preset_to_scene(scene, shot_id, "master_cycles_1080p", preset=preset, configure_metal_prefs=False)

    lights = []
    for o in sorted(bpy.data.objects, key=lambda x: x.name):
        if o.type == "LIGHT":
            ld = o.data
            lights.append({
                "name": o.name,
                "type": ld.type,
                "energy_w": round(float(ld.energy), 4),
                "color": [round(float(c), 4) for c in ld.color],
                "spread_deg": round(math.degrees(ld.spread), 2) if hasattr(ld, "spread") else None,
                "has_energy_anim": bool(ld.animation_data and ld.animation_data.action),
                "has_obj_anim": bool(o.animation_data and o.animation_data.action),
            })

    materials = {
        "DA_Warm_Satin_Titanium_v2": inspect_material_signature("DA_Warm_Satin_Titanium_v2"),
        "DA_Smoked_Silicone_v2": inspect_material_signature("DA_Smoked_Silicone_v2"),
    }

    extra = {}
    if shot_id == "SHOT_03":
        clearance = {}
        for local_f, label in ((0, "f120_start"), (36, "f156_hold"), (71, "f191_end")):
            scene.frame_set(local_f)
            bpy.context.view_layer.update()
            bl = world_bbox_mm(["NOVA_Earbud_L_Body", "NOVA_Earbud_L_Nozzle", "NOVA_Earbud_L_Tip"], scale_len)
            br = world_bbox_mm(["NOVA_Earbud_R_Body", "NOVA_Earbud_R_Nozzle", "NOVA_Earbud_R_Tip"], scale_len)
            gap_x_mm = round(br["min_mm"][0] - bl["max_mm"][0], 3)
            clearance[label] = {
                "left_bbox": bl,
                "right_bbox": br,
                "inner_tip_gap_x_mm": gap_x_mm,
                "collision_free": gap_x_mm > 1.0,
            }
        extra["stereo_clearance"] = clearance

    return {
        "blend_file": str(blend_path),
        "file_size_bytes": blend_path.stat().st_size,
        "global_range": [sh["global_start"], sh["global_end"]],
        "local_range": [sh["local_start"], sh["local_end"]],
        "frame_count": sh["frame_count"],
        "native_master_cycles_1080p_check": native_check,
        "runtime_preview_eevee_540p_check": eevee_check,
        "runtime_legacy_cycles_720p_check": legacy_check,
        "materials": materials,
        "lights": lights,
        "extra": extra,
    }


def main():
    preset = rpl.load_preset()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    shots_audit = {}
    covered_frames = []
    for shot_id in preset["shots_order"]:
        res = audit_shot(preset, shot_id)
        shots_audit[shot_id] = res
        gs, ge = res["global_range"]
        covered_frames.extend(range(gs, ge + 1))

    # Contrôle continuité 312 frames + uniformité matériaux entre les 5 plans
    expected_frames = list(range(int(preset["global"]["total_frames"])))
    timeline_ok = covered_frames == expected_frames

    ti_sigs = [shots_audit[s]["materials"]["DA_Warm_Satin_Titanium_v2"] for s in preset["shots_order"]]
    sil_sigs = [shots_audit[s]["materials"]["DA_Smoked_Silicone_v2"] for s in preset["shots_order"]]
    materials_identical = all(x == ti_sigs[0] for x in ti_sigs) and all(x == sil_sigs[0] for x in sil_sigs)

    all_presets_passed = all(
        shots_audit[s]["native_master_cycles_1080p_check"]["passed"]
        and shots_audit[s]["runtime_preview_eevee_540p_check"]["passed"]
        and shots_audit[s]["runtime_legacy_cycles_720p_check"]["passed"]
        for s in preset["shots_order"]
    )
    shot03_collision_free = all(
        v["collision_free"] for v in shots_audit["SHOT_03"]["extra"]["stereo_clearance"].values()
    )

    report = {
        "mission": "13A",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "blender_version": bpy.app.version_string,
        "preset_schema_version": preset["schema_version"],
        "summary": {
            "all_5_scenes_exist": True,
            "all_presets_passed": all_presets_passed,
            "timeline_312f_continuous": timeline_ok,
            "total_frames_covered": len(covered_frames),
            "materials_identical_across_5_shots": materials_identical,
            "shot03_collision_free": shot03_collision_free,
        },
        "shots": shots_audit,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))
    if not all(report["summary"].values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
