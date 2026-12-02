#!/usr/bin/env python3
"""
Mission 13A-R2 — Rendus comparatifs ciblés (Cycles 1080p ponctuels & clips EEVEE 540p courts).

Familles :
  --family A    : clips courts EEVEE 540p RGBA (SHOT_02_proto f115..119, SHOT_05_proto f252..260 & f285)
  --family B    : SHOT_04B DoF Cycles 1080p f228 (Ref_M13A_f2.8 + Proto f/2.8, f/6.3, f/9.0)
  --family C1C2 : SHOT_01 (EEVEE f000,006,015,042 + Cycles 1080p f000,042 ref vs proto)
                  & SHOT_02 (Cycles 1080p f090 ref vs proto + EEVEE f060,090,119)
  --family C3   : SHOT_03 (Cycles 1080p f156 world 0.62 & 0.52 + EEVEE f156)
                  & SHOT_05 (Cycles 1080p f285 world 0.62 & 0.72 + EEVEE f285)

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes/Scripts/02_render_prototypes_blender.py" \
    -- --family A
"""

from __future__ import annotations

import argparse
import ctypes
import json
import re
import resource
import subprocess
import sys
import time
from pathlib import Path

import bpy

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
M13A_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation"
M13A_SCRIPTS = M13A_DIR / "Scripts"
if str(M13A_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(M13A_SCRIPTS))

import render_preset_lib as rpl  # noqa: E402

M13AR2_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes"
PROTO_SCENES = M13AR2_DIR / "Scenes"
PROD_SCENES = M13A_DIR / "Scenes"
RENDERS_DIR = M13AR2_DIR / "Renders"
METRICS_DIR = M13AR2_DIR / "Metrics"
PARAMS_PATH = M13AR2_DIR / "Config/prototype_params.json"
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


def apply_proto_profile(scene, shot_id: str, profile_name: str, preset: dict, force_rgba: bool = True, hide_shadow_floor: bool = False) -> None:
    rpl.apply_preset_to_scene(scene, shot_id, profile_name, preset=preset)
    if force_rgba:
        scene.render.film_transparent = True
        scene.render.image_settings.color_mode = "RGBA"
    floor = bpy.data.objects.get("Shadow_Floor")
    if floor is not None and hide_shadow_floor:
        floor.hide_render = True
        if hasattr(floor, "is_shadow_catcher"):
            floor.is_shadow_catcher = False


def render_frame(scene, local_frame: int, out_path: Path, label: str) -> dict:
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


def run_family_A(preset: dict) -> list[dict]:
    logs = []
    # SHOT_02_proto : f115..f119 (local 55..59) en EEVEE 540p RGBA
    bpy.ops.wm.open_mainfile(filepath=str(PROTO_SCENES / "NOVA_ONE_SHOT_02_proto.blend"))
    sc = bpy.context.scene
    apply_proto_profile(sc, "SHOT_02", "preview_eevee_540p", preset, force_rgba=True)
    for gf in range(115, 120):
        lf = rpl.global_to_local(preset, "SHOT_02", gf)
        logs.append(render_frame(sc, lf, RENDERS_DIR / f"EEVEE_540p/SHOT_02_proto/SHOT_02_f{gf:03d}.png", f"A2_SHOT02_f{gf:03d}"))

    # SHOT_05_proto : f252..f260 (local 0..8) et f285 (local 33) en EEVEE 540p RGBA sans Shadow_Floor (zéro horizon)
    bpy.ops.wm.open_mainfile(filepath=str(PROTO_SCENES / "NOVA_ONE_SHOT_05_proto.blend"))
    sc = bpy.context.scene
    apply_proto_profile(sc, "SHOT_05", "preview_eevee_540p", preset, force_rgba=True, hide_shadow_floor=True)
    for gf in list(range(252, 261)) + [285]:
        lf = rpl.global_to_local(preset, "SHOT_05", gf)
        logs.append(render_frame(sc, lf, RENDERS_DIR / f"EEVEE_540p/SHOT_05_proto/SHOT_05_f{gf:03d}.png", f"A1_SHOT05_f{gf:03d}"))
    return logs


def run_family_B(preset: dict, pcfg: dict) -> list[dict]:
    logs = []
    lf = int(pcfg["family_B_shot04b_dof"]["test_local_frame"])  # local 36 <-> global f228
    # 1. Référence M13A non modifiée (f/2.8)
    bpy.ops.wm.open_mainfile(filepath=str(PROD_SCENES / "NOVA_ONE_SHOT_04B_prod.blend"))
    sc = bpy.context.scene
    rpl.apply_preset_to_scene(sc, "SHOT_04B", "master_cycles_1080p", preset=preset)
    logs.append(render_frame(sc, lf, RENDERS_DIR / "Cycles_1080p/Family_B_DoF/SHOT_04B_Ref_M13A_f2.8.png", "B_Ref_M13A_f2.8"))

    # 2. Variantes f/2.8, f/6.3, f/9.0 sur SHOT_04B_proto (strictement même scène, caméra et lumière)
    bpy.ops.wm.open_mainfile(filepath=str(PROTO_SCENES / "NOVA_ONE_SHOT_04B_proto.blend"))
    sc = bpy.context.scene
    rpl.apply_preset_to_scene(sc, "SHOT_04B", "master_cycles_1080p", preset=preset)
    for ap in pcfg["family_B_shot04b_dof"]["apertures_fstop"]:
        sc.camera.data.dof.aperture_fstop = float(ap)
        tag = f"f{ap:.1f}".replace(".0", ".0")
        logs.append(render_frame(sc, lf, RENDERS_DIR / f"Cycles_1080p/Family_B_DoF/SHOT_04B_Proto_{tag}.png", f"B_Proto_{tag}"))
    return logs


def run_family_C1C2(preset: dict) -> list[dict]:
    logs = []
    # --- C1 : SHOT_01 Ref vs Proto (EEVEE 540p + Cycles 1080p f000, f042) ---
    bpy.ops.wm.open_mainfile(filepath=str(PROD_SCENES / "NOVA_ONE_SHOT_01_prod.blend"))
    sc = bpy.context.scene
    rpl.apply_preset_to_scene(sc, "SHOT_01", "master_cycles_1080p", preset=preset)
    for gf in (0, 42):
        logs.append(render_frame(sc, gf, RENDERS_DIR / f"Cycles_1080p/Family_C1_SHOT01/SHOT_01_Ref_f{gf:03d}.png", f"C1_Ref_Cycles_f{gf:03d}"))

    bpy.ops.wm.open_mainfile(filepath=str(PROTO_SCENES / "NOVA_ONE_SHOT_01_proto.blend"))
    sc = bpy.context.scene
    apply_proto_profile(sc, "SHOT_01", "preview_eevee_540p", preset, force_rgba=True)
    for gf in (0, 6, 15, 42):
        logs.append(render_frame(sc, gf, RENDERS_DIR / f"EEVEE_540p/SHOT_01_proto/SHOT_01_f{gf:03d}.png", f"C1_Proto_EEVEE_f{gf:03d}"))
    apply_proto_profile(sc, "SHOT_01", "master_cycles_1080p", preset, force_rgba=True)
    for gf in (0, 42):
        logs.append(render_frame(sc, gf, RENDERS_DIR / f"Cycles_1080p/Family_C1_SHOT01/SHOT_01_Proto_f{gf:03d}.png", f"C1_Proto_Cycles_f{gf:03d}"))

    # --- C2 : SHOT_02 Ref vs Proto (Cycles 1080p f090 + EEVEE 540p f060, f090) ---
    bpy.ops.wm.open_mainfile(filepath=str(PROD_SCENES / "NOVA_ONE_SHOT_02_prod.blend"))
    sc = bpy.context.scene
    rpl.apply_preset_to_scene(sc, "SHOT_02", "master_cycles_1080p", preset=preset)
    lf90 = rpl.global_to_local(preset, "SHOT_02", 90)
    logs.append(render_frame(sc, lf90, RENDERS_DIR / "Cycles_1080p/Family_C2_SHOT02/SHOT_02_Ref_f090.png", "C2_Ref_Cycles_f090"))

    bpy.ops.wm.open_mainfile(filepath=str(PROTO_SCENES / "NOVA_ONE_SHOT_02_proto.blend"))
    sc = bpy.context.scene
    apply_proto_profile(sc, "SHOT_02", "master_cycles_1080p", preset, force_rgba=True)
    logs.append(render_frame(sc, lf90, RENDERS_DIR / "Cycles_1080p/Family_C2_SHOT02/SHOT_02_Proto_f090.png", "C2_Proto_Cycles_f090"))
    apply_proto_profile(sc, "SHOT_02", "preview_eevee_540p", preset, force_rgba=True)
    for gf in (60, 90):
        lf = rpl.global_to_local(preset, "SHOT_02", gf)
        logs.append(render_frame(sc, lf, RENDERS_DIR / f"EEVEE_540p/SHOT_02_proto/SHOT_02_f{gf:03d}.png", f"C2_Proto_EEVEE_f{gf:03d}"))
    return logs


def run_family_C3(preset: dict, pcfg: dict) -> list[dict]:
    logs = []
    c3 = pcfg["family_C_lighting"]["C3_shot03_shot05"]

    # SHOT_03_proto (f156 / local 36) : Cycles 1080p à world 0.62 et 0.52 + EEVEE 540p à 0.62
    bpy.ops.wm.open_mainfile(filepath=str(PROTO_SCENES / "NOVA_ONE_SHOT_03_proto.blend"))
    sc = bpy.context.scene
    lf156 = rpl.global_to_local(preset, "SHOT_03", 156)
    bg = sc.world.node_tree.nodes.get("Background")
    rpl.apply_preset_to_scene(sc, "SHOT_03", "master_cycles_1080p", preset=preset)
    for ws in c3["shot03_world_strengths"]:
        bg.inputs["Strength"].default_value = float(ws)
        logs.append(render_frame(sc, lf156, RENDERS_DIR / f"Cycles_1080p/Family_C3_Lighting/SHOT_03_Proto_w{ws:.2f}_f156.png", f"C3_SHOT03_Cycles_w{ws:.2f}"))
    bg.inputs["Strength"].default_value = float(c3["shot03_world_strengths"][0])
    rpl.apply_preset_to_scene(sc, "SHOT_03", "preview_eevee_540p", preset=preset)
    logs.append(render_frame(sc, lf156, RENDERS_DIR / "EEVEE_540p/SHOT_03_proto/SHOT_03_f156.png", "C3_SHOT03_EEVEE_w0.62"))

    # SHOT_05_proto (f285 / local 33) : Cycles 1080p à world 0.62 et 0.72
    bpy.ops.wm.open_mainfile(filepath=str(PROTO_SCENES / "NOVA_ONE_SHOT_05_proto.blend"))
    sc = bpy.context.scene
    lf285 = rpl.global_to_local(preset, "SHOT_05", 285)
    bg5 = sc.world.node_tree.nodes.get("Background")
    rpl.apply_preset_to_scene(sc, "SHOT_05", "master_cycles_1080p", preset=preset)
    for ws in c3["shot05_world_strengths"]:
        bg5.inputs["Strength"].default_value = float(ws)
        logs.append(render_frame(sc, lf285, RENDERS_DIR / f"Cycles_1080p/Family_C3_Lighting/SHOT_05_Proto_w{ws:.2f}_f285.png", f"C3_SHOT05_Cycles_w{ws:.2f}"))
    return logs


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True, choices=["A", "B", "C1C2", "C3"])
    args = ap.parse_args(argv)

    preset = rpl.load_preset()
    pcfg = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    if args.family == "A":
        logs = run_family_A(preset)
    elif args.family == "B":
        logs = run_family_B(preset, pcfg)
    elif args.family == "C1C2":
        logs = run_family_C1C2(preset)
    else:
        logs = run_family_C3(preset, pcfg)

    out = {
        "family": args.family,
        "blender_version": bpy.app.version_string,
        "total_wall_s": round(time.perf_counter() - t0, 3),
        "overall_peak_rss_mb": rss_mb(),
        "renders": logs,
    }
    mpath = METRICS_DIR / f"render_metrics_{args.family}.json"
    mpath.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Saved {mpath} ({len(logs)} renders in {out['total_wall_s']}s, RSS={out['overall_peak_rss_mb']} Mo)")


if __name__ == "__main__":
    main()
