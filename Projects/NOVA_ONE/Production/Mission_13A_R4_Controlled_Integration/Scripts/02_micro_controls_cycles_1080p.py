#!/usr/bin/env python3
"""
Mission 13A-R4 — Deux micro-contrôles Cycles Metal 1080p (1 frame chacun + masques géométriques 1 sample).

  1. SHOT_02 f090 (local 30) : D7 correction locale embout silicone sans toucher DA_Smoked_Silicone_v2.
  2. SHOT_05 f285 (local 33) : D8 Shadow_Floor 1200mm + Shadow Catcher RGBA pour fondu alpha FFmpeg.

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/02_micro_controls_cycles_1080p.py"
"""

from __future__ import annotations

import ctypes
import json
import resource
import sys
import time
from pathlib import Path

import bpy

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib_r4 as rpl  # noqa: E402

R4_DIR = rpl.R4_DIR
OUT_DIR = R4_DIR / "Renders/Micro_Controls_Cycles_1080p"
METRICS_DIR = R4_DIR / "Metrics"
THERMAL_LABELS = {0: "nominal", 1: "fair", 2: "serious", 3: "critical"}


def rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def query_thermal_state() -> tuple[int | None, str]:
    try:
        objc = ctypes.cdll.LoadLibrary("/usr/lib/libobjc.dylib")
        ctypes.cdll.LoadLibrary("/System/Library/Frameworks/Foundation.framework/Foundation")
        objc.objc_getClass.restype = ctypes.c_void_p
        objc.objc_getClass.argtypes = [ctypes.c_char_p]
        objc.sel_registerName.restype = ctypes.c_void_p
        objc.sel_registerName.argtypes = [ctypes.c_char_p]
        msg_ptr = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
        msg_int = ctypes.CFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
        cls = objc.objc_getClass(b"NSProcessInfo")
        pi = msg_ptr(cls, objc.sel_registerName(b"processInfo"))
        st = int(msg_int(pi, objc.sel_registerName(b"thermalState")))
        return st, THERMAL_LABELS.get(st, f"unknown({st})")
    except Exception as exc:
        return None, f"error({exc})"


def render_single(scene: bpy.types.Scene, local_frame: int, out_path: Path, label: str) -> dict:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.frame_set(local_frame)
    scene.render.filepath = str(out_path)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt = round(time.perf_counter() - t0, 3)
    st_raw, st_lbl = query_thermal_state()
    return {
        "label": label,
        "local_frame": local_frame,
        "file": str(out_path),
        "render_s": dt,
        "size_kb": round(out_path.stat().st_size / 1024.0, 2),
        "peak_rss_mb": rss_mb(),
        "thermal_state_raw": st_raw,
        "thermal_state_label": st_lbl,
    }


def render_binary_part_mask(scene: bpy.types.Scene, local_frame: int, visible_names: set[str], out_path: Path) -> None:
    """Rendu rapide 1 sample en RGBA (sans modifier le .blend sauvegardé) pour isoler les pixels exacts d'une pièce."""
    scene.cycles.samples = 1
    scene.cycles.use_denoising = False
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    saved_hide = {}
    for obj in bpy.data.objects:
        saved_hide[obj.name] = obj.hide_render
        if obj.type == "MESH":
            obj.hide_render = obj.name not in visible_names
    scene.frame_set(local_frame)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    for name, hv in saved_hide.items():
        if name in bpy.data.objects:
            bpy.data.objects[name].hide_render = hv


def main():
    preset = rpl.load_preset()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    logs = []

    # 1. Micro-contrôle SHOT_02 f090 (local 30) — D7
    bpy.ops.wm.open_mainfile(filepath=str(R4_DIR / preset["shots"]["SHOT_02"]["blend_file"]))
    sc2 = bpy.context.scene
    rpl.apply_preset_to_scene(sc2, "SHOT_02", "master_cycles_1080p", preset=preset)
    rpl.verify_scene_against_preset(sc2, "SHOT_02", "master_cycles_1080p", preset=preset, strict=True)
    lf90 = rpl.global_to_local(preset, "SHOT_02", 90)
    logs.append(render_single(sc2, lf90, OUT_DIR / "SHOT_02_r4_cycles_1080p_f090.png", "MC1_SHOT02_D7_f090"))
    render_binary_part_mask(sc2, lf90, {"NOVA_Earbud_R_Tip"}, OUT_DIR / "SHOT_02_mask_tip_f090.png")
    render_binary_part_mask(sc2, lf90, {"NOVA_Earbud_R_Body", "NOVA_Earbud_R_Nozzle"}, OUT_DIR / "SHOT_02_mask_body_f090.png")

    # 2. Micro-contrôle SHOT_05 f285 (local 33) — D8
    bpy.ops.wm.open_mainfile(filepath=str(R4_DIR / preset["shots"]["SHOT_05"]["blend_file"]))
    sc5 = bpy.context.scene
    rpl.apply_preset_to_scene(sc5, "SHOT_05", "master_cycles_1080p", preset=preset)
    rpl.verify_scene_against_preset(sc5, "SHOT_05", "master_cycles_1080p", preset=preset, strict=True)
    lf285 = rpl.global_to_local(preset, "SHOT_05", 285)
    logs.append(render_single(sc5, lf285, OUT_DIR / "SHOT_05_r4_cycles_1080p_f285.png", "MC2_SHOT05_D8_f285"))
    render_binary_part_mask(
        sc5, lf285, {"NOVA_Earbud_R_Body", "NOVA_Earbud_R_Nozzle", "NOVA_Earbud_R_Tip"},
        OUT_DIR / "SHOT_05_mask_earbud_f285.png",
    )

    out = {
        "mission": "13A-R4",
        "blender_version": bpy.app.version_string,
        "overall_peak_rss_mb": rss_mb(),
        "renders": logs,
    }
    mpath = METRICS_DIR / "micro_controls_render_metrics.json"
    mpath.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
