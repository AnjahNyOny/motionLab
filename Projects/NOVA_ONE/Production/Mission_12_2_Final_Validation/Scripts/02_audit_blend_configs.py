#!/usr/bin/env python3
"""
Mission 12.2 — Audit en lecture seule des configurations nativement stockées
dans les 3 scènes .blend de référence (SHOT_02, SHOT_04B, SHOT_05).

Usage (hors sandbox pour Blender 5.1.0, lecture seule stricte) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Scripts/02_audit_blend_configs.py"
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import bpy

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
SCENES_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scenes"
OUT_JSON = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Metrics/render_config_audit.json"


def audit_scene(shot: str) -> dict:
    blend_path = SCENES_DIR / f"NOVA_ONE_{shot}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    sc = bpy.context.scene
    cam = sc.camera

    world_info = {"name": sc.world.name if sc.world else None}
    if sc.world and sc.world.use_nodes:
        bg = sc.world.node_tree.nodes.get("Background")
        if bg:
            world_info["color_lin"] = [round(float(c), 4) for c in bg.inputs["Color"].default_value]
            world_info["strength"] = round(float(bg.inputs["Strength"].default_value), 4)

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
                "hide_render": bool(o.hide_render),
            })

    earbuds = []
    specials = {}
    for o in sorted(bpy.data.objects, key=lambda x: x.name):
        if o.name.startswith("NOVA_Earbud_"):
            earbuds.append({
                "name": o.name,
                "visible_render": not o.hide_render,
                "materials": [m.name for m in o.data.materials] if o.data and hasattr(o.data, "materials") else [],
            })
        elif o.name in ("Shadow_Floor", "NegFill_Right"):
            specials[o.name] = {
                "visible_render": not o.hide_render,
                "visible_camera": bool(getattr(o, "visible_camera", True)),
                "is_shadow_catcher": bool(getattr(o, "is_shadow_catcher", False)),
                "materials": [m.name for m in o.data.materials] if o.data and hasattr(o.data, "materials") else [],
            }

    cam_info = None
    if cam:
        cam_info = {
            "name": cam.name,
            "type": cam.data.type,
            "lens_mm": round(float(cam.data.lens), 2),
            "shift_x": round(float(cam.data.shift_x), 4),
            "dof_use": bool(cam.data.dof.use_dof),
            "dof_aperture_fstop": round(float(cam.data.dof.aperture_fstop), 2),
            "dof_focus_distance": round(float(cam.data.dof.focus_distance), 4),
            "has_obj_anim": bool(cam.animation_data and cam.animation_data.action),
            "has_data_anim": bool(cam.data.animation_data and cam.data.animation_data.action),
        }

    return {
        "blend_file": str(blend_path),
        "file_size_bytes": blend_path.stat().st_size,
        "stored_render": {
            "engine": sc.render.engine,
            "resolution_x": int(sc.render.resolution_x),
            "resolution_y": int(sc.render.resolution_y),
            "resolution_percentage": int(sc.render.resolution_percentage),
            "fps": int(sc.render.fps),
            "frame_start": int(sc.frame_start),
            "frame_end": int(sc.frame_end),
            "film_transparent": bool(sc.render.film_transparent),
            "file_format": sc.render.image_settings.file_format,
            "color_mode": sc.render.image_settings.color_mode,
            "color_depth": sc.render.image_settings.color_depth,
        },
        "stored_cycles": {
            "device": sc.cycles.device,
            "samples": int(sc.cycles.samples),
            "use_adaptive_sampling": bool(sc.cycles.use_adaptive_sampling),
            "adaptive_threshold": round(float(sc.cycles.adaptive_threshold), 4),
            "use_denoising": bool(sc.cycles.use_denoising),
            "denoiser": getattr(sc.cycles, "denoiser", None),
            "max_bounces": int(sc.cycles.max_bounces),
            "diffuse_bounces": int(sc.cycles.diffuse_bounces),
            "glossy_bounces": int(sc.cycles.glossy_bounces),
        },
        "stored_eevee": {
            "taa_render_samples": getattr(sc.eevee, "taa_render_samples", None),
            "use_raytracing": getattr(sc.eevee, "use_raytracing", None),
            "use_shadows": getattr(sc.eevee, "use_shadows", None),
        },
        "color_management": {
            "display_device": sc.display_settings.display_device,
            "view_transform": sc.view_settings.view_transform,
            "look": sc.view_settings.look,
            "exposure": round(float(sc.view_settings.exposure), 4),
            "gamma": round(float(sc.view_settings.gamma), 4),
        },
        "camera": cam_info,
        "world": world_info,
        "lights": lights,
        "special_objects": specials,
        "earbuds": earbuds,
    }


def main():
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    res = {
        "mission": "12.2",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "blender_version": bpy.app.version_string,
        "scenes": {sh: audit_scene(sh) for sh in ("SHOT_02", "SHOT_04B", "SHOT_05")},
    }
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"Saved config audit: {OUT_JSON}")


if __name__ == "__main__":
    main()
