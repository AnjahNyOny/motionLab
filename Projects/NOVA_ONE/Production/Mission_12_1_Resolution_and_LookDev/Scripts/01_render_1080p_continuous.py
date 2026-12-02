#!/usr/bin/env python3
"""
Mission 12.1 — Test continu 1080p sous Blender 5.1.0 Cycles Metal (48 samples + OIDN).

Usage (hors sandbox uniquement pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Scripts/01_render_1080p_continuous.py" \
    -- --shot SHOT_05 --start 6 --end 17 --samples 48
"""

from __future__ import annotations

import argparse
import ctypes
import json
import platform
import re
import resource
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import bpy

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
SCENES_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scenes"
M12_1_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev"
RENDERS_DIR = M12_1_DIR / "Renders/Cycles_1080p"
METRICS_DIR = M12_1_DIR / "Metrics"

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


def query_memory_free_pct() -> int | None:
    try:
        out = subprocess.check_output(["memory_pressure", "-Q"], text=True, stderr=subprocess.STDOUT)
        m = re.search(r"memory free percentage:\s*(\d+)%", out)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def query_swap_used_mb() -> float | None:
    try:
        out = subprocess.check_output(["sysctl", "vm.swapusage"], text=True, stderr=subprocess.STDOUT)
        m = re.search(r"used\s*=\s*([0-9.]+)M", out)
        return float(m.group(1)) if m else None
    except Exception:
        return None


def snap_telemetry() -> dict:
    st_raw, st_lbl = query_thermal_state()
    return {
        "thermal_state_raw": st_raw,
        "thermal_state_label": st_lbl,
        "memory_free_pct": query_memory_free_pct(),
        "swap_used_mb": query_swap_used_mb(),
        "peak_rss_mb": rss_mb(),
    }


def configure_cycles_1080p(scene: bpy.types.Scene, samples: int, transparent: bool) -> dict:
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

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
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

    return {
        "engine_id": "CYCLES",
        "device": dev,
        "res": [1920, 1080],
        "samples": samples,
        "adaptive_sampling": True,
        "adaptive_threshold": 0.02,
        "denoiser": getattr(scene.cycles, "denoiser", "NONE") if scene.cycles.use_denoising else "OFF",
        "max_bounces": 4,
        "transparent": transparent,
        "view_transform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
    }


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True, choices=["SHOT_05", "SHOT_02"])
    ap.add_argument("--start", required=True, type=int)
    ap.add_argument("--end", required=True, type=int)
    ap.add_argument("--samples", type=int, default=48)
    args = ap.parse_args(argv)

    blend_path = SCENES_DIR / f"NOVA_ONE_{args.shot}.blend"
    if not blend_path.exists():
        raise FileNotFoundError(f"Scene introuvable : {blend_path}")

    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene

    transparent = (args.shot == "SHOT_05")
    floor = bpy.data.objects.get("Shadow_Floor")
    if args.shot == "SHOT_05" and floor and hasattr(floor, "is_shadow_catcher"):
        floor.is_shadow_catcher = True

    cfg = configure_cycles_1080p(scene, samples=args.samples, transparent=transparent)

    out_dir = RENDERS_DIR / args.shot
    out_dir.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    pre_tel = snap_telemetry()
    frames_log = []
    errors = []
    total_bytes = 0

    t_batch0 = time.perf_counter()
    for fi in range(args.start, args.end + 1):
        fp = out_dir / f"{args.shot}_f{fi:03d}.png"
        try:
            scene.frame_set(fi)
            scene.render.filepath = str(fp)
            t0 = time.perf_counter()
            bpy.ops.render.render(write_still=True)
            dt = round(time.perf_counter() - t0, 3)
            sz_b = fp.stat().st_size if fp.exists() else 0
            if sz_b == 0:
                errors.append(f"f{fi:03d}: output missing or zero bytes")
            total_bytes += sz_b
            tel = snap_telemetry()
            frames_log.append({
                "frame_index": fi,
                "file": fp.name,
                "render_s": dt,
                "size_kb": round(sz_b / 1024.0, 2),
                **tel,
            })
        except Exception as exc:
            errors.append(f"f{fi:03d}: {exc}")

    batch_wall_s = round(time.perf_counter() - t_batch0, 3)
    post_tel = snap_telemetry()

    render_times = [f["render_s"] for f in frames_log]
    nb = len(render_times)
    sub_times = render_times[1:] if nb > 1 else render_times
    summary = {
        "mission": "12.1",
        "shot": args.shot,
        "range": [args.start, args.end],
        "nb_frames": nb,
        "blender_version": bpy.app.version_string,
        "platform": platform.platform(),
        "timestamp_utc_end": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": cfg,
        "pre_telemetry": pre_tel,
        "post_telemetry": post_tel,
        "batch_wall_s": batch_wall_s,
        "total_render_s": round(sum(render_times), 3),
        "first_frame_s": render_times[0] if nb else None,
        "avg_frame_s": round(sum(render_times) / nb, 3) if nb else None,
        "subsequent_avg_s": round(sum(sub_times) / len(sub_times), 3) if sub_times else None,
        "min_frame_s": min(render_times) if nb else None,
        "max_frame_s": max(render_times) if nb else None,
        "median_frame_s": round(statistics.median(render_times), 3) if nb else None,
        "total_output_mb": round(total_bytes / (1024.0 * 1024.0), 2),
        "avg_file_kb": round((total_bytes / nb) / 1024.0, 2) if nb else None,
        "overall_peak_rss_mb": post_tel["peak_rss_mb"],
        "errors": errors,
        "frames": frames_log,
    }

    mpath = METRICS_DIR / f"test_1080p_{args.shot}_{nb}f.json"
    mpath.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Saved metrics: {mpath} (errors={len(errors)})")


if __name__ == "__main__":
    main()
