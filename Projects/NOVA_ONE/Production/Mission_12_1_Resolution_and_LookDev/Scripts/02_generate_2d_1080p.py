#!/usr/bin/env python3
"""
Mission 12.1 — Génération des éléments 2D vectoriels 1920x1080 RGBA (SVG + rsvg-convert).

Reprend strictement les paramètres calibrés de Mission 12 (`ring_cx=0.279`, `ring_cy=0.352`,
`ring_r=0.255`, sans sous-titre sous `NOVA ONE.`) et normalise tous les PNG en `RGBA`.
"""

from __future__ import annotations

import json
import resource
import subprocess
import time
from pathlib import Path

from PIL import Image

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
M12_1_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev"
SVG_DIR = M12_1_DIR / "SVG_2D_1080p"
METRICS_JSON = M12_1_DIR / "Metrics/svg_2d_1080p_metrics.json"

COL_DARK = "#16181C"
COL_ACCENT = "#C98A54"
COL_STONE = "#C4BCB0"
COL_INK = "#1A1C20"

RING_CX = 0.279
RING_CY = 0.352
RING_R = 0.255


def rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def svg_shot04b(w: int, h: int, fi: int) -> str:
    u = ease_out_cubic(fi / 15.0)
    sw = max(1.2, 1.6 * (h / 720.0))
    cx, cy = w * 0.48, h * 0.48
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for idx, (r_mult, col, base_op) in enumerate([
        (0.18, COL_ACCENT, 0.85),
        (0.27, COL_STONE, 0.65),
        (0.36, COL_STONE, 0.40),
    ]):
        r = h * r_mult * (0.72 + 0.28 * u)
        op = base_op * (0.35 + 0.65 * u)
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{col}" '
            f'stroke-width="{sw * (1.2 if idx == 0 else 0.85):.2f}" stroke-opacity="{op:.3f}"/>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot05_overlay(w: int, h: int, fi: int) -> str:
    sw = max(1.3, 1.8 * (h / 720.0))
    u = ease_out_cubic(fi / 12.0)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    cx, cy, r = w * RING_CX, h * RING_CY, h * RING_R
    parts.append(
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{COL_ACCENT}" '
        f'stroke-width="{sw:.2f}" stroke-opacity="{0.82 * u:.3f}"/>'
    )
    parts.append(
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r * 1.24:.2f}" fill="none" stroke="{COL_STONE}" '
        f'stroke-width="{sw * 0.75:.2f}" stroke-opacity="{0.45 * u:.3f}"/>'
    )
    tx = w * 0.50 + (1.0 - u) * (w * 0.018)
    ty = h * 0.53
    fs = h * 0.105
    parts.append(
        f'<text x="{tx:.2f}" y="{ty:.2f}" font-family="Helvetica Neue, Helvetica, sans-serif" '
        f'font-size="{fs:.2f}" font-weight="700" fill="{COL_INK}" fill-opacity="{u:.3f}">NOVA ONE</text>'
    )
    dot_x = tx + fs * 5.36
    dot_y = ty - fs * 0.09
    dot_r = fs * 0.108
    parts.append(
        f'<circle cx="{dot_x:.2f}" cy="{dot_y:.2f}" r="{dot_r:.2f}" fill="{COL_ACCENT}" fill-opacity="{u:.3f}"/>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot05_mask(w: int, h: int, fi: int) -> str:
    sw = max(1.3, 1.8 * (h / 720.0))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if fi < 8:
        mp = ease_out_cubic(fi / 7.0)
        wx = w * mp
        if wx < w:
            parts.append(f'<rect x="{wx:.2f}" y="0" width="{w - wx:.2f}" height="{h}" fill="{COL_DARK}"/>')
            parts.append(f'<rect x="{wx:.2f}" y="0" width="{max(2.0, sw * 1.8):.2f}" height="{h}" fill="{COL_ACCENT}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def ensure_rgba_1080p(png_path: Path):
    with Image.open(png_path) as im:
        if im.size != (1920, 1080):
            raise RuntimeError(f"Dimension inattendue pour {png_path.name}: {im.size}")
        if im.mode != "RGBA":
            im.convert("RGBA").save(png_path)


def main():
    out_04b = SVG_DIR / "SHOT_04B"
    out_05 = SVG_DIR / "SHOT_05"
    out_04b.mkdir(parents=True, exist_ok=True)
    out_05.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    bytes_04b = []
    for fi in range(18):
        s_p = out_04b / f"SHOT_04B_2d_f{fi:03d}.svg"
        p_p = out_04b / f"SHOT_04B_2d_f{fi:03d}.png"
        s_p.write_text(svg_shot04b(1920, 1080, fi), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-o", str(p_p), str(s_p)], check=True)
        ensure_rgba_1080p(p_p)
        bytes_04b.append(p_p.stat().st_size)
    dt_04b = round(time.perf_counter() - t0, 3)

    t1 = time.perf_counter()
    bytes_05_2d = []
    bytes_05_mk = []
    for fi in range(6, 18):
        s_p = out_05 / f"SHOT_05_2d_f{fi:03d}.svg"
        p_p = out_05 / f"SHOT_05_2d_f{fi:03d}.png"
        s_p.write_text(svg_shot05_overlay(1920, 1080, fi), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-o", str(p_p), str(s_p)], check=True)
        ensure_rgba_1080p(p_p)
        bytes_05_2d.append(p_p.stat().st_size)

        ms_p = out_05 / f"SHOT_05_mask_f{fi:03d}.svg"
        mp_p = out_05 / f"SHOT_05_mask_f{fi:03d}.png"
        ms_p.write_text(svg_shot05_mask(1920, 1080, fi), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-o", str(mp_p), str(ms_p)], check=True)
        ensure_rgba_1080p(mp_p)
        bytes_05_mk.append(mp_p.stat().st_size)
    dt_05 = round(time.perf_counter() - t1, 3)

    metrics = {
        "engine": "SVG + rsvg-convert (1920x1080 RGBA)",
        "SHOT_04B_18f_1080p": {
            "nb_frames": 18,
            "total_s": dt_04b,
            "ms_per_frame": round((dt_04b / 18.0) * 1000.0, 2),
            "avg_png_kb": round((sum(bytes_04b) / 18.0) / 1024.0, 2),
        },
        "SHOT_05_12f_1080p": {
            "nb_frames": 12,
            "range": [6, 17],
            "total_s": dt_05,
            "ms_per_pair": round((dt_05 / 12.0) * 1000.0, 2),
            "avg_overlay_kb": round((sum(bytes_05_2d) / 12.0) / 1024.0, 2),
            "avg_mask_kb": round((sum(bytes_05_mk) / 12.0) / 1024.0, 2),
        },
        "peak_rss_mb": rss_mb(),
    }
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
