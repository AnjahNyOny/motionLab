#!/usr/bin/env python3
"""
Mission 12.1 — Relevé de télémétrie système macOS (thermalState, memory_pressure, swap, disque).
Exécution dans le sandbox standard :
  python3 "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Scripts/00_sys_telemetry.py" --label pre_SHOT_05_12f
"""

from __future__ import annotations

import argparse
import ctypes
import json
import re
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
OUT_JSON = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Metrics/recovery_telemetry.json"

THERMAL_LABELS = {0: "nominal", 1: "fair", 2: "serious", 3: "critical"}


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


def query_memory_pressure_free_pct() -> int | None:
    try:
        out = subprocess.check_output(["memory_pressure", "-Q"], text=True, stderr=subprocess.STDOUT)
        m = re.search(r"memory free percentage:\s*(\d+)%", out)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def query_swap_mb() -> dict[str, float | None]:
    try:
        out = subprocess.check_output(["sysctl", "vm.swapusage"], text=True, stderr=subprocess.STDOUT)
        res: dict[str, float | None] = {}
        for key in ("total", "used", "free"):
            m = re.search(rf"{key}\s*=\s*([0-9.]+)M", out)
            res[f"swap_{key}_mb"] = float(m.group(1)) if m else None
        return res
    except Exception:
        return {"swap_total_mb": None, "swap_used_mb": None, "swap_free_mb": None}


def collect_snapshot(label: str) -> dict:
    st_raw, st_lbl = query_thermal_state()
    swap = query_swap_mb()
    disk = shutil.disk_usage(LAB_ROOT)
    return {
        "label": label,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "monotonic_s": round(time.monotonic(), 3),
        "thermal_state_raw": st_raw,
        "thermal_state_label": st_lbl,
        "memory_free_pct": query_memory_pressure_free_pct(),
        "swap_total_mb": swap["swap_total_mb"],
        "swap_used_mb": swap["swap_used_mb"],
        "swap_free_mb": swap["swap_free_mb"],
        "disk_avail_gb": round(disk.free / (1024.0 ** 3), 2),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    data = {"notes": "pmset -g therm (0xe00002bc) et sysctl machdep.xcpm indisponibles sur ce Mac M1; mesure via NSProcessInfo.thermalState + memory_pressure + vm.swapusage.", "snapshots": []}
    if OUT_JSON.exists():
        try:
            data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        except Exception:
            pass

    snap = collect_snapshot(args.label)
    data.setdefault("snapshots", []).append(snap)
    OUT_JSON.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps(snap, indent=2))


if __name__ == "__main__":
    main()
