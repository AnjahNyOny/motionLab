#!/usr/bin/env python3
"""
Mission 12 — Étape 2 & 3 : Rendu contrôlé par lots (EEVEE 540p ou Cycles Metal 720p + Hero 1080p).

Usage (Blender headless) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scripts/02_render_shot.py" \
    -- --shot ALL --engine EEVEE --res 540p
"""

from __future__ import annotations

import argparse
import json
import platform
import resource
import sys
import time
from pathlib import Path

import bpy

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
PILOT_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot"
SCENES_DIR = PILOT_DIR / "Scenes"
RENDERS_DIR = PILOT_DIR / "Renders"
METRICS_DIR = PILOT_DIR / "Metrics"

RES_MAP = {
    "540p": (960, 540),
    "720p": (1280, 720),
    "1080p": (1920, 1080),
}
HERO_FRAME = {"SHOT_02": 9, "SHOT_04B": 14, "SHOT_05": 14}


def rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def detect_eevee(scene: bpy.types.Scene) -> str:
    items = list(scene.render.bl_rna.properties["engine"].enum_items.keys())
    for cand in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if cand in items:
            return cand
    raise RuntimeError(f"Moteur EEVEE introuvable : {items}")


def configure_render(scene: bpy.types.Scene, engine: str, res_xy: tuple[int, int], samples: int, transparent: bool) -> dict:
    info = {"requested": engine, "samples": samples, "res": list(res_xy), "transparent": transparent}
    if engine == "CYCLES":
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences
        if "cycles" not in prefs.addons:
            try:
                bpy.ops.preferences.addon_enable(module="cycles")
            except Exception:
                pass
        dev = "CPU"
        if "cycles" in prefs.addons:
            cp = prefs.addons["cycles"].preferences
            cp.compute_device_type = "METAL"
            cp.refresh_devices()
            metal = [d for d in cp.devices if d.type == "METAL"]
            for d in cp.devices:
                d.use = (d.type == "METAL")
            if metal:
                scene.cycles.device = "GPU"
                dev = f"METAL ({', '.join(d.name for d in metal)})"
            else:
                scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.02
        try:
            scene.cycles.use_denoising = True
            if hasattr(scene.cycles, "denoiser"):
                scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        info["engine_id"] = "CYCLES"
        info["device"] = dev
    else:
        ee_id = detect_eevee(scene)
        scene.render.engine = ee_id
        if hasattr(scene, "eevee"):
            if hasattr(scene.eevee, "taa_render_samples"):
                scene.eevee.taa_render_samples = samples
            if hasattr(scene.eevee, "use_raytracing"):
                scene.eevee.use_raytracing = True
            if hasattr(scene.eevee, "use_shadows"):
                scene.eevee.use_shadows = True
        info["engine_id"] = ee_id
        info["device"] = "Metal/GPU (EEVEE)"

    scene.render.resolution_x = res_xy[0]
    scene.render.resolution_y = res_xy[1]
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.render.image_settings.color_depth = "8"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.0
    except Exception:
        pass
    return info


def render_single_shot(shot: str, engine: str, res_key: str, do_hero1080: bool) -> dict:
    blend_path = SCENES_DIR / f"NOVA_ONE_{shot}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene

    # Gestion Shadow Catcher & Transparence selon le plan et le moteur
    floor = bpy.data.objects.get("Shadow_Floor")
    if shot == "SHOT_02":
        transparent = False
    elif shot == "SHOT_04B":
        transparent = True
    else:  # SHOT_05
        if engine == "CYCLES":
            transparent = True
            if floor and hasattr(floor, "is_shadow_catcher"):
                floor.is_shadow_catcher = True
        else:
            # En EEVEE préviz, conserver le sol #EAE4DC visible pour juger l'ombre de contact
            transparent = False
            if floor and hasattr(floor, "is_shadow_catcher"):
                floor.is_shadow_catcher = False

    samples = 32 if engine == "EEVEE" else 36
    res_xy = RES_MAP[res_key]
    cfg = configure_render(scene, engine, res_xy, samples=samples, transparent=transparent)

    sub = "Preview_EEVEE_540p" if engine == "EEVEE" else "Master_Cycles_720p"
    out_dir = RENDERS_DIR / sub / shot
    out_dir.mkdir(parents=True, exist_ok=True)

    frame_times = []
    total_bytes = 0
    for fi in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(fi)
        fp = out_dir / f"{shot}_f{fi:03d}.png"
        scene.render.filepath = str(fp)
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        frame_times.append(round(time.perf_counter() - t0, 3))
        total_bytes += fp.stat().st_size

    avg_all = sum(frame_times) / len(frame_times)
    avg_sub = sum(frame_times[1:]) / max(1, len(frame_times) - 1)
    shot_metrics = {
        "shot": shot,
        "config": cfg,
        "nb_frames": len(frame_times),
        "first_frame_s": frame_times[0],
        "avg_frame_s": round(avg_all, 3),
        "subsequent_avg_s": round(avg_sub, 3),
        "total_s": round(sum(frame_times), 3),
        "total_output_mb": round(total_bytes / (1024.0 * 1024.0), 2),
        "frame_times_s": frame_times,
        "peak_rss_mb": rss_mb(),
    }

    if do_hero1080 and engine == "CYCLES":
        hero_dir = RENDERS_DIR / "Hero_Cycles_1080p"
        hero_dir.mkdir(parents=True, exist_ok=True)
        configure_render(scene, "CYCLES", RES_MAP["1080p"], samples=48, transparent=transparent)
        hf = HERO_FRAME[shot]
        scene.frame_set(hf)
        hp = hero_dir / f"{shot}_hero_1080p.png"
        scene.render.filepath = str(hp)
        th0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        dt_h = round(time.perf_counter() - th0, 3)
        shot_metrics["hero_1080p"] = {
            "frame_index": hf,
            "samples": 48,
            "render_s": dt_h,
            "size_kb": round(hp.stat().st_size / 1024.0, 2),
            "file": str(hp),
            "peak_rss_mb": rss_mb(),
        }
    return shot_metrics


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True, choices=["SHOT_02", "SHOT_04B", "SHOT_05", "ALL"])
    ap.add_argument("--engine", required=True, choices=["EEVEE", "CYCLES"])
    ap.add_argument("--res", required=True, choices=["540p", "720p"])
    ap.add_argument("--hero1080", action="store_true")
    args = ap.parse_args(argv)

    shots = ["SHOT_02", "SHOT_04B", "SHOT_05"] if args.shot == "ALL" else [args.shot]
    out_data = {
        "blender_version": bpy.app.version_string,
        "platform": platform.platform(),
        "shots": {},
    }
    t_all = time.perf_counter()
    for sh in shots:
        out_data["shots"][sh] = render_single_shot(sh, args.engine, args.res, args.hero1080)
    out_data["batch_total_s"] = round(time.perf_counter() - t_all, 2)
    out_data["overall_peak_rss_mb"] = rss_mb()

    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    if args.engine == "EEVEE":
        mpath = METRICS_DIR / "render_eevee_540p.json"
    else:
        mpath = METRICS_DIR / f"render_cycles_{args.shot}.json"
    mpath.write_text(json.dumps(out_data, indent=2), encoding="utf-8")
    print(f"Saved metrics: {mpath}")


if __name__ == "__main__":
    main()
