#!/usr/bin/env python3
"""
Mission 13A-R4 — Génération des calques 2D alpha (SVG + rsvg-convert) et masques/lames de transitions
sur les 312 frames globales (f000..f311) à partir de Config/master_render_preset_r4.json.

Intègre :
  - D1 : masques & lames Direct Split-Wipe (f247..f256)
  - D2 : amorce anneau cuivre SHOT_02 (f116..f119 -> 0.165H) + ouverture diaphragme SHOT_03_aperture (f120..f123)
  - D3 : fond d'ouverture diaphragme calibré sur #0B0C0F
  - D6 : palette D1_sober (#C98A54 + #B5ABA0 / #7A726A), déphasage +5 frames, enveloppe en cloche
  - Éditorial : conservation "Sound, sculpted." et "NOVA ONE." (sans sous-titre)
"""

from __future__ import annotations

import argparse
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib_r4 as rpl  # noqa: E402

R4_DIR = rpl.R4_DIR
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
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg_content, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-o", str(png_path), str(svg_path)], check=True)
    ensure_rgba(png_path)
    return png_path.stat().st_size


def staggered_wave_svg(
    w: int,
    h: int,
    cx_n: float,
    cy_n: float,
    gf: int,
    g_start: int,
    dur_f: int,
    radii_h: list[float],
    colors: list[str],
    stagger_f: int = 5,
    extra_svg: str = "",
) -> str:
    sw_base = max(1.3, 2.2 * (h / 1080.0))
    cx, cy = w * cx_n, h * cy_n
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for idx, (r_max_h, col) in enumerate(zip(radii_h, colors)):
        t_local = (gf - g_start - idx * stagger_f) / float(max(1, dur_f))
        if t_local <= 0.0:
            continue
        u = ease_out_cubic(t_local)
        op_in = ease_out_cubic(min(1.0, t_local * 2.4))
        op_tail = 1.0 - 0.18 * max(0.0, min(1.0, (t_local - 0.65) / 0.35))
        base_op = 0.90 if idx == 0 else (0.72 if idx == 1 else 0.52)
        op = base_op * op_in * op_tail
        r = h * r_max_h * (0.58 + 0.42 * u)
        sw = sw_base * (1.15 if idx == 0 else 0.82)
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{col}" '
            f'stroke-width="{sw:.2f}" stroke-opacity="{op:.3f}"/>'
        )
    if extra_svg:
        parts.append(extra_svg)
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot01(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    return staggered_wave_svg(
        w, h, 0.504, 0.302, gf, 4, 38,
        [0.265, 0.365],
        [comp_cfg["accent_hex"], comp_cfg["stone_ring_dark_hex"]],
        stagger_f=int(comp_cfg["waves_stagger_frames"]),
    )


def svg_shot02(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    a2 = comp_cfg["transition_a2"]
    sw = max(1.3, 2.2 * (h / 1080.0)) * 1.15
    cx_n, cy_n = a2["center_norm"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if int(a2["cue_start"]) <= gf <= int(a2["cue_end"]):
        p = (gf - (int(a2["cue_start"]) - 1)) / float(int(a2["cue_end"]) - int(a2["cue_start"]) + 1)
        r = h * (float(a2["cue_start_r_norm_h"]) + (float(a2["match_r_norm_h"]) - float(a2["cue_start_r_norm_h"])) * p)
        op = 0.35 + 0.55 * p
        parts.append(
            f'<circle cx="{w * cx_n:.2f}" cy="{h * cy_n:.2f}" r="{r:.2f}" fill="none" '
            f'stroke="{comp_cfg["accent_hex"]}" stroke-width="{sw:.2f}" stroke-opacity="{op:.3f}"/>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def svg_shot03(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    a2 = comp_cfg["transition_a2"]
    cx_n, cy_n = a2["center_norm"]
    extra = ""
    if gf >= 134:
        u_t = ease_out_cubic((gf - 134) / 20.0)
        fs = h * 0.044
        ty = h * 0.835 + (1.0 - u_t) * (h * 0.025)
        extra = (
            f'<text x="{w * 0.50:.2f}" y="{ty:.2f}" text-anchor="middle" '
            f'font-family="Helvetica Neue, Helvetica, sans-serif" font-size="{fs:.2f}" '
            f'font-weight="400" fill="{comp_cfg["ink_hex"]}" fill-opacity="{u_t:.3f}">Sound, sculpted.</text>'
        )
    return staggered_wave_svg(
        w, h, cx_n, cy_n, gf, 120, 40,
        [float(a2["match_r_norm_h"]), 0.255, 0.345],
        [comp_cfg["accent_hex"], comp_cfg["stone_ring_light_hex"], comp_cfg["stone_ring_light_hex"]],
        stagger_f=int(comp_cfg["waves_stagger_frames"]),
        extra_svg=extra,
    )


def svg_shot04b(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    return staggered_wave_svg(
        w, h, 0.48, 0.48, gf, 192, 36,
        [0.18, 0.27, 0.36],
        [comp_cfg["accent_hex"], comp_cfg["stone_ring_light_hex"], comp_cfg["stone_ring_light_hex"]],
        stagger_f=int(comp_cfg["waves_stagger_frames"]),
    )


def svg_shot05(w: int, h: int, gf: int, comp_cfg: dict) -> str:
    u_t = ease_out_cubic((gf - 252) / 18.0)
    tx = w * 0.50 + (1.0 - u_t) * (w * 0.018)
    ty = h * 0.53
    fs = h * 0.105
    op_t = max(0.25, u_t)
    extra = (
        f'<text x="{tx:.2f}" y="{ty:.2f}" font-family="Helvetica Neue, Helvetica, sans-serif" '
        f'font-size="{fs:.2f}" font-weight="700" fill="{comp_cfg["ink_hex"]}" fill-opacity="{op_t:.3f}">NOVA ONE</text>'
        f'<circle cx="{tx + fs * 5.36:.2f}" cy="{ty - fs * 0.09:.2f}" r="{fs * 0.108:.2f}" '
        f'fill="{comp_cfg["accent_hex"]}" fill-opacity="{op_t:.3f}"/>'
    )
    return staggered_wave_svg(
        w, h, 0.279, 0.352, gf, 252, 22,
        [0.255, 0.316],
        [comp_cfg["accent_hex"], comp_cfg["stone_ring_light_hex"]],
        stagger_f=int(comp_cfg["waves_stagger_frames"]),
        extra_svg=extra,
    )


def build_aperture_overlay_png(w: int, h: int, gf: int, comp_cfg: dict, out_png: Path) -> int:
    """D2 : Diaphragme #0B0C0F à ouverture radiale douce (f120..f123), 100% transparent f124..f191."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    a2 = comp_cfg["transition_a2"]
    rev_s, rev_e = int(a2["reveal_start"]), int(a2["reveal_end"])
    if gf > rev_e:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        im.save(out_png)
        return out_png.stat().st_size

    cx_n, cy_n = a2["center_norm"]
    u_ap = ease_out_cubic((gf - (rev_s - 1)) / float(rev_e - rev_s + 1))
    r0 = float(a2["match_r_norm_h"])
    r1 = float(a2["reveal_end_r_norm_h"])
    r_ap = h * (r0 + (r1 - r0) * u_ap)
    soft_w = float(a2["soft_w_540p_px"] if h == 540 else a2["soft_w_1080p_px"])

    yy, xx = np.mgrid[0:h, 0:w]
    dist_px = np.sqrt((xx - w * cx_n) ** 2 + (yy - h * cy_n) ** 2)
    # Alpha = 255 à l'extérieur (cache #EAE4DC par #0B0C0F), 0 à l'intérieur (révèle SHOT_03)
    alpha_f = np.clip((dist_px - r_ap) / soft_w, 0.0, 1.0) * 255.0
    rgb = rpl.hex_to_rgb_tuple(comp_cfg["dark_bg_comp_hex"])
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[..., 0] = rgb[0]
    arr[..., 1] = rgb[1]
    arr[..., 2] = rgb[2]
    arr[..., 3] = np.round(alpha_f).astype(np.uint8)
    Image.fromarray(arr, mode="RGBA").save(out_png)
    return out_png.stat().st_size


def build_a1_split_wipe_assets(w: int, h: int, comp_cfg: dict, out_dir: Path) -> tuple[int, int]:
    """D1 : Masque binaire L + lame RGBA #16181C/#C98A54 sur f247..f256."""
    out_dir.mkdir(parents=True, exist_ok=True)
    a1 = comp_cfg["transition_a1"]
    ws, we = int(a1["wipe_start"]), int(a1["wipe_end"])
    blade_w = int(a1["blade_width_540p_px"] if h == 540 else a1["blade_width_1080p_px"])
    acc_w = int(a1["accent_width_540p_px"] if h == 540 else a1["accent_width_1080p_px"])
    dark_col = rpl.hex_to_rgb_tuple(comp_cfg["blade_dark_hex"])
    acc_col = rpl.hex_to_rgb_tuple(comp_cfg["accent_hex"])

    total_bytes = 0
    count = 0
    for gf in range(ws, we + 1):
        u = ease_in_out_cubic((gf - (ws - 1)) / float(we - ws + 2))
        bx = int(round(w * u))

        # Masque : x < bx -> 255 (SHOT_05), x >= bx -> 0 (SHOT_04B)
        m_arr = np.zeros((h, w), dtype=np.uint8)
        if bx > 0:
            m_arr[:, :min(w, bx)] = 255
        mp = out_dir / f"A1_mask_f{gf:03d}.png"
        Image.fromarray(m_arr, mode="L").save(mp)
        total_bytes += mp.stat().st_size
        count += 1

        # Lame RGBA
        blade_im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dr = ImageDraw.Draw(blade_im)
        x0 = max(0, bx - blade_w // 2)
        x1 = min(w - 1, bx + blade_w // 2)
        dr.rectangle((x0, 0, x1, h - 1), fill=(*dark_col, 255))
        dr.rectangle((max(0, x1 - acc_w + 1), 0, x1, h - 1), fill=(*acc_col, 255))
        bp = out_dir / f"A1_blade_f{gf:03d}.png"
        blade_im.save(bp)
        total_bytes += bp.stat().st_size
        count += 1

    return count, total_bytes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="540p", choices=["540p", "1080p"])
    args = ap.parse_args()

    preset = rpl.load_preset()
    comp_cfg = preset["global"]["compositing"]
    w, h = RES_MAP[args.res]
    out_root = R4_DIR / "SVG_2D" / args.res
    metrics_dir = R4_DIR / "Metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    summary = {"mission": "13A-R4", "resolution": [w, h], "res_key": args.res, "shots": {}}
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
                svg_txt = svg_shot01(w, h, gf, comp_cfg)
            elif shot_id == "SHOT_02":
                svg_txt = svg_shot02(w, h, gf, comp_cfg)
            elif shot_id == "SHOT_03":
                svg_txt = svg_shot03(w, h, gf, comp_cfg)
            elif shot_id == "SHOT_04B":
                svg_txt = svg_shot04b(w, h, gf, comp_cfg)
            else:
                svg_txt = svg_shot05(w, h, gf, comp_cfg)
            total_bytes += render_svg_png(sp, pp, svg_txt)
            files_count += 1

            if sh.get("has_aperture_overlay"):
                ap_dir = out_root / "SHOT_03_aperture"
                ap_png = ap_dir / f"SHOT_03_ap_f{gf:03d}.png"
                total_bytes += build_aperture_overlay_png(w, h, gf, comp_cfg, ap_png)
                files_count += 1

        summary["shots"][shot_id] = {
            "global_range": [gs, ge],
            "frame_count": ge - gs + 1,
            "png_files_generated": files_count,
            "elapsed_s": round(time.perf_counter() - t0, 3),
            "total_kb": round(total_bytes / 1024.0, 2),
        }

    a1_cnt, a1_bytes = build_a1_split_wipe_assets(w, h, comp_cfg, out_root / "Transition_A1")
    summary["transition_a1"] = {
        "files_generated": a1_cnt,
        "total_kb": round(a1_bytes / 1024.0, 2),
    }
    summary["total_elapsed_s"] = round(time.perf_counter() - t_total, 3)
    summary["peak_rss_mb"] = rss_mb()

    out_m = metrics_dir / f"svg_2d_{args.res}_r4_metrics.json"
    out_m.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
