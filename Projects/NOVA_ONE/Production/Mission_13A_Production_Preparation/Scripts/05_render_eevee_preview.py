#!/usr/bin/env python3
"""
Mission 13A — Rendu contrôlé par plan (EEVEE 540p ou profil défini dans master_render_preset.json).

Enregistre les images avec leur index global éditorial :
  Renders/Preview_EEVEE_540p/<SHOT>/<SHOT>_f<global:03d>.png

Applique explicitement le profil via render_preset_lib.py et exécute la vérification
automatique bloquante avant tout rendu.

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/05_render_eevee_preview.py" \
    -- --shot SHOT_01 --profile preview_eevee_540p
"""

from __future__ import annotations

import argparse
import ctypes
import json
import platform
import re
import resource
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import bpy

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib as rpl  # noqa: E402

M13A_DIR = rpl.M13A_DIR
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


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True, choices=["SHOT_01", "SHOT_02", "SHOT_03", "SHOT_04B", "SHOT_05"])
    ap.add_argument("--profile", default="preview_eevee_540p", choices=["preview_eevee_540p", "master_cycles_1080p", "legacy_cycles_720p"])
    ap.add_argument("--start-global", type=int, default=None)
    ap.add_argument("--end-global", type=int, default=None)
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args(argv)

    preset = rpl.load_preset()
    sh = preset["shots"][args.shot]
    blend_path = M13A_DIR / sh["blend_file"]
    if not blend_path.exists():
        raise FileNotFoundError(f"Scène introuvable : {blend_path}")

    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene

    applied = rpl.apply_preset_to_scene(scene, args.shot, args.profile, preset=preset)
    verify = rpl.verify_scene_against_preset(scene, args.shot, args.profile, preset=preset, strict=True)

    g_start = sh["global_start"] if args.start_global is None else args.start_global
    g_end = sh["global_end"] if args.end_global is None else args.end_global

    sub = "Preview_EEVEE_540p" if args.profile == "preview_eevee_540p" else args.profile
    out_dir = M13A_DIR / "Renders" / sub / args.shot
    out_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir = M13A_DIR / "Metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    pre_tel = snap_telemetry()
    frames_log = []
    errors = []
    t_batch = time.perf_counter()

    for gf in range(g_start, g_end + 1):
        lf = rpl.global_to_local(preset, args.shot, gf)
        fp = out_dir / f"{args.shot}_f{gf:03d}.png"
        if args.skip_existing and fp.exists() and fp.stat().st_size > 0:
            frames_log.append({
                "global_frame": gf,
                "local_frame": lf,
                "file": fp.name,
                "skipped_existing": True,
                "render_s": 0.0,
                "size_kb": round(fp.stat().st_size / 1024.0, 2),
            })
            continue

        scene.frame_set(lf)
        scene.render.filepath = str(fp)
        t0 = time.perf_counter()
        try:
            bpy.ops.render.render(write_still=True)
            dt = round(time.perf_counter() - t0, 3)
            sz_kb = round(fp.stat().st_size / 1024.0, 2)
            tel = snap_telemetry() if (gf == g_start or gf == g_end or (lf % 15 == 0)) else {"peak_rss_mb": rss_mb()}
            frames_log.append({
                "global_frame": gf,
                "local_frame": lf,
                "file": fp.name,
                "skipped_existing": False,
                "render_s": dt,
                "size_kb": sz_kb,
                **tel,
            })
        except Exception as exc:
            errors.append({"global_frame": gf, "local_frame": lf, "error": str(exc)})

    batch_wall = round(time.perf_counter() - t_batch, 3)
    post_tel = snap_telemetry()
    rendered_times = [f["render_s"] for f in frames_log if not f["skipped_existing"]]

    report = {
        "mission": "13A",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "blender_version": bpy.app.version_string,
        "platform": platform.platform(),
        "shot_id": args.shot,
        "profile": args.profile,
        "applied_config": applied,
        "preset_verified": verify["passed"],
        "global_range": [g_start, g_end],
        "local_range": [rpl.global_to_local(preset, args.shot, g_start), rpl.global_to_local(preset, args.shot, g_end)],
        "nb_frames": len(frames_log),
        "batch_wall_s": batch_wall,
        "total_render_s": round(sum(rendered_times), 3),
        "avg_frame_s": round(sum(rendered_times) / max(1, len(rendered_times)), 3),
        "overall_peak_rss_mb": post_tel["peak_rss_mb"],
        "pre_telemetry": pre_tel,
        "post_telemetry": post_tel,
        "errors": errors,
        "frames": frames_log,
    }
    mpath = metrics_dir / f"render_{args.profile}_{args.shot}.json"
    mpath.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved {mpath}: nb_frames={report['nb_frames']}, total_render_s={report['total_render_s']}, errors={len(errors)}")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
