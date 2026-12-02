#!/usr/bin/env python3
"""
Mission 13A — Génération de l'ensemble des calques 2D alpha (SVG + rsvg-convert)
sur les 312 frames globales (f000..f311) à partir de master_render_preset.json.

Garantit :
  - Indexation globale stricte (SHOT_01_2d_f000..f059, SHOT_02_2d_f060..f119,
    SHOT_03_2d_f120..f191, SHOT_04B_2d_f192..f251 + mask, SHOT_05_2d_f252..f311 + mask).
  - Conversion RGBA systématique via ensure_rgba() après rsvg-convert (prévient toute
    reconfiguration RGB/RGBA dans FFmpeg concat).

Usage (sandbox standard) :
  python3 "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/04_generate_2d_layers.py" --res 540p
"""

from __future__ import annotations

import argparse
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib as rpl  # noqa: E402

M13A_DIR = rpl.M13A_DIR
RES_MAP = {
    "540p": (960, 540),
    "1080p": (1920, 1080),
}


def rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def ensure_rgba(png_path: Path) -> None:
    with Image.open(png_path) as im:
        if im.mode != "RGBA":
            im.convert("RGBA").save(png_path)


def render_svg_png(svg_path: Path, png_path: Path, svg_content: str) -> int:
    svg_path.write_text(svg_content, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-o", str(png_path), str(svg_path)], check=True)
    ensure_rgba(png_path)
    return png_path.stat().st_size


def svg_shot01(w: int, h: int, gf: int, comp_cfg: dict, cx_norm: float, cy_norm: float) -> str:
    """Deux fins anneaux concentriques centrés sur la tête acoustique (f004..f042, calme f042..f059)."""
    sw = max(1.1, 1.5 * (h / 720.0))
    cx, cy = w * cx_norm, h * cy_norm
    u = ease_out_cubic((gf - 4) / 38.0)
    op_fade = ease_out_cubic((gf - 2) / 14.0) if gf >= 2 else 0.0
    r_inner = h * (0.175 + 0.090 * u)
    r_outer = h * (0.220 + 0.145 * u)
    col_acc = comp_cfg["accent_hex"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if op_fade > 0.005:
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="none" stroke="#8C8379" '
            f'stroke-width="{sw * 0.80:.2f}" stroke-opacity="{0.52 * op_fade:.3f}"/>'
        )
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_inner:.2f}" fill="none" stroke="{col_acc}" '
            f'stroke-width="{sw * 1.15:.2f}" stroke-opacity="{0.88 * op_fade:.3f}"/>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot02(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    """Transparent f060..f115 ; amorce cercle cuivre Match Cut #1 sur f116..f119."""
    sw = max(1.2, 1.7 * (h / 720.0))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if gf >= 116:
        p = (gf - 115) / 4.0
        cx, cy = w * 0.50, h * 0.44
        r = h * (0.34 - 0.16 * p)
        op = 0.35 + 0.55 * p
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{comp_cfg["accent_hex"]}" '
            f'stroke-width="{sw * 1.2:.2f}" stroke-opacity="{op:.3f}"/>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot03(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    """3 fines ondes 2D (f120..f160) + 'Sound, sculpted.' (f134..f154), calme f156..f191."""
    sw = max(1.2, 1.7 * (h / 720.0))
    cx, cy = w * 0.50, h * 0.44
    u_w = ease_out_cubic((gf - 120) / 40.0)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for idx, (mult, col, base_op) in enumerate([
        (0.165, comp_cfg["accent_hex"], 0.88),
        (0.255, comp_cfg["stone_ring_hex"], 0.72),
        (0.345, comp_cfg["stone_ring_hex"], 0.48),
    ]):
        rad = h * mult * (0.62 + 0.38 * u_w)
        op = base_op * (0.40 + 0.60 * u_w)
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rad:.2f}" fill="none" stroke="{col}" '
            f'stroke-width="{sw * (1.20 if idx == 0 else 0.85):.2f}" stroke-opacity="{op:.3f}"/>'
        )

    if gf >= 134:
        u_t = ease_out_cubic((gf - 134) / 20.0)
        fs = h * 0.044
        ty = h * 0.835 + (1.0 - u_t) * (h * 0.025)
        parts.append(
            f'<text x="{w * 0.50:.2f}" y="{ty:.2f}" text-anchor="middle" '
            f'font-family="Helvetica Neue, Helvetica, sans-serif" font-size="{fs:.2f}" '
            f'font-weight="400" fill="{comp_cfg["ink_hex"]}" fill-opacity="{u_t:.3f}">Sound, sculpted.</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot04b_waves(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    """Fines ondes circulaires accompagnant le rack focus f192..f228, stables f228..f251."""
    sw = max(1.1, 1.5 * (h / 720.0))
    u = ease_out_cubic((gf - 192) / 36.0)
    cx, cy = w * 0.48, h * 0.48
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for idx, (r_mult, col, base_op) in enumerate([
        (0.18, comp_cfg["accent_hex"], 0.82),
        (0.27, comp_cfg["stone_ring_hex"], 0.62),
        (0.36, comp_cfg["stone_ring_hex"], 0.38),
    ]):
        r = h * r_mult * (0.72 + 0.28 * u)
        op = base_op * (0.35 + 0.65 * u)
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{col}" '
            f'stroke-width="{sw * (1.2 if idx == 0 else 0.85):.2f}" stroke-opacity="{op:.3f}"/>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot04b_mask(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    """Fermeture rideau Hard Masking #2 gauche -> droite sur f244..f251 (transparent f192..f243)."""
    sw = max(1.3, 1.8 * (h / 720.0))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if gf >= 244:
        mp = ease_in_out_cubic((gf - 244) / 7.0)
        wx = w * mp
        if wx > 0.0:
            parts.append(f'<rect x="0" y="0" width="{wx:.2f}" height="{h}" fill="{comp_cfg["dark_bg_hex"]}"/>')
            edge_w = max(2.0, sw * 1.8)
            edge_x = max(0.0, min(w - edge_w, wx - edge_w * 0.5))
            parts.append(f'<rect x="{edge_x:.2f}" y="0" width="{edge_w:.2f}" height="{h}" fill="{comp_cfg["accent_hex"]}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot05_overlay(w: int, h: int, gf: int, comp_cfg: dict, ring_cx: float, ring_cy: float, ring_r: float) -> str:
    """Onde cuivre + écho + logotype NOVA ONE. (sans sous-titre), animé f252..f270, fixe f270..f311."""
    sw = max(1.2, 1.7 * (h / 720.0))
    u = ease_out_cubic((gf - 252) / 18.0)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    cx, cy, r = w * ring_cx, h * ring_cy, h * ring_r
    parts.append(
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{comp_cfg["accent_hex"]}" '
        f'stroke-width="{sw:.2f}" stroke-opacity="{0.82 * u:.3f}"/>'
    )
    parts.append(
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r * 1.24:.2f}" fill="none" stroke="{comp_cfg["stone_ring_hex"]}" '
        f'stroke-width="{sw * 0.75:.2f}" stroke-opacity="{0.45 * u:.3f}"/>'
    )
    tx = w * 0.50 + (1.0 - u) * (w * 0.018)
    ty = h * 0.53
    fs = h * 0.105
    parts.append(
        f'<text x="{tx:.2f}" y="{ty:.2f}" font-family="Helvetica Neue, Helvetica, sans-serif" '
        f'font-size="{fs:.2f}" font-weight="700" fill="{comp_cfg["ink_hex"]}" fill-opacity="{u:.3f}">NOVA ONE</text>'
    )
    dot_x = tx + fs * 5.36
    dot_y = ty - fs * 0.09
    dot_r = fs * 0.108
    parts.append(
        f'<circle cx="{dot_x:.2f}" cy="{dot_y:.2f}" r="{dot_r:.2f}" fill="{comp_cfg["accent_hex"]}" fill-opacity="{u:.3f}"/>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot05_mask(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    """Ouverture rideau Hard Masking #2 gauche -> droite sur f252..f259 (transparent f260..f311)."""
    sw = max(1.3, 1.8 * (h / 720.0))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if gf < 260:
        mp = ease_out_cubic((gf - 252) / 7.5)
        wx = w * mp
        if wx < w:
            parts.append(f'<rect x="{wx:.2f}" y="0" width="{w - wx:.2f}" height="{h}" fill="{comp_cfg["dark_bg_hex"]}"/>')
            parts.append(f'<rect x="{wx:.2f}" y="0" width="{max(2.0, sw * 1.8):.2f}" height="{h}" fill="{comp_cfg["accent_hex"]}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="540p", choices=["540p", "1080p"])
    ap.add_argument("--shot01-cx", type=float, default=0.504)
    ap.add_argument("--shot01-cy", type=float, default=0.302)
    ap.add_argument("--shot05-cx", type=float, default=0.279)
    ap.add_argument("--shot05-cy", type=float, default=0.352)
    ap.add_argument("--shot05-r", type=float, default=0.255)
    args = ap.parse_args()

    preset = rpl.load_preset()
    comp_cfg = preset["global"]["compositing"]
    w, h = RES_MAP[args.res]
    out_root = M13A_DIR / "SVG_2D" / args.res
    metrics_dir = M13A_DIR / "Metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    summary = {"resolution": [w, h], "res_key": args.res, "shots": {}}
    t_total = time.perf_counter()

    for shot_id in preset["shots_order"]:
        sh = preset["shots"][shot_id]
        gs, ge = int(sh["global_start"]), int(sh["global_end"])
        sdir = out_root / shot_id
        sdir.mkdir(parents=True, exist_ok=True)
        t0 = time.perf_counter()
        total_bytes = 0
        files_count = 0

        for gf in range(gs, ge + 1):
            sp = sdir / f"{shot_id}_2d_f{gf:03d}.svg"
            pp = sdir / f"{shot_id}_2d_f{gf:03d}.png"
            if shot_id == "SHOT_01":
                svg_txt = svg_shot01(w, h, gf, comp_cfg, args.shot01_cx, args.shot01_cy)
            elif shot_id == "SHOT_02":
                svg_txt = svg_shot02(w, h, gf, comp_cfg)
            elif shot_id == "SHOT_03":
                svg_txt = svg_shot03(w, h, gf, comp_cfg)
            elif shot_id == "SHOT_04B":
                svg_txt = svg_shot04b_waves(w, h, gf, comp_cfg)
            else:
                svg_txt = svg_shot05_overlay(w, h, gf, comp_cfg, args.shot05_cx, args.shot05_cy, args.shot05_r)
            total_bytes += render_svg_png(sp, pp, svg_txt)
            files_count += 1

            if sh["has_2d_mask"]:
                msp = sdir / f"{shot_id}_mask_f{gf:03d}.svg"
                mpp = sdir / f"{shot_id}_mask_f{gf:03d}.png"
                m_txt = svg_shot04b_mask(w, h, gf, comp_cfg) if shot_id == "SHOT_04B" else svg_shot05_mask(w, h, gf, comp_cfg)
                total_bytes += render_svg_png(msp, mpp, m_txt)
                files_count += 1

        summary["shots"][shot_id] = {
            "global_range": [gs, ge],
            "frame_count": ge - gs + 1,
            "png_files_generated": files_count,
            "elapsed_s": round(time.perf_counter() - t0, 3),
            "total_kb": round(total_bytes / 1024.0, 2),
        }

    summary["total_elapsed_s"] = round(time.perf_counter() - t_total, 3)
    summary["peak_rss_mb"] = rss_mb()
    out_m = metrics_dir / f"svg_2d_{args.res}_metrics.json"
    out_m.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
