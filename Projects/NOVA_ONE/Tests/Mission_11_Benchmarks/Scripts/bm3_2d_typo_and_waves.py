#!/usr/bin/env python3
"""
Mission 11 — Benchmark 3 : Motion Design 2D (Typographie cinétique & Ondes vectorielles Alpha)

Compare 2 moteurs déjà installés (zéro installation) :
  - 2D-A : SVG + /opt/homebrew/bin/rsvg-convert
  - 2D-B : Python Pillow 13.0.0 (supersampling 2x LANCZOS)

Sorties :
  - Outputs/BM3_2D_Motion/SVG_rsvg/ (24 frames 540p RGBA + 1 frame 1080p RGBA)
  - Outputs/BM3_2D_Motion/Pillow_SS2x/ (24 frames 540p RGBA + 1 frame 1080p RGBA)
  - Metrics/bm3_2d_metrics.json
"""

from __future__ import annotations

import json
import resource
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
BENCH_DIR = LAB_ROOT / "Projects/NOVA_ONE/Tests/Mission_11_Benchmarks"
OUT_SVG = BENCH_DIR / "Outputs/BM3_2D_Motion/SVG_rsvg"
OUT_PIL = BENCH_DIR / "Outputs/BM3_2D_Motion/Pillow_SS2x"
METRICS_JSON = BENCH_DIR / "Metrics/bm3_2d_metrics.json"

COL_DARK = "#16181C"
COL_ACCENT = "#C98A54"
COL_STONE = "#C4BCB0"
COL_INK = "#1A1C20"

RGB_DARK = (22, 24, 28)
RGB_ACCENT = (201, 138, 84)
RGB_STONE = (196, 188, 176)
RGB_INK = (26, 28, 32)


def rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def load_font(style_kw: list[str], size: int) -> ImageFont.FreeTypeFont:
    p = Path("/System/Library/Fonts/HelveticaNeue.ttc")
    for idx in range(24):
        try:
            f = ImageFont.truetype(str(p), size=size, index=idx)
            fam, sty = f.getname()
            full = f"{fam} {sty}".lower()
            for kw in style_kw:
                if kw.lower() in full:
                    return f
        except Exception:
            break
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size=size)


# ---------------------------------------------------------------------------
# SVG Builder + rsvg-convert
# ---------------------------------------------------------------------------
def build_svg_frame(w: int, h: int, fi: int, mode: str) -> str:
    """Construit un SVG pur RGBA transparent pour les scènes du storyboard."""
    sw = max(1.2, 1.8 * (h / 540.0))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']

    if mode == "shot03_waves_typo":
        u = ease_out_cubic(fi / 11.0)
        cx, cy = w * 0.50, h * 0.44
        for idx, mult in enumerate([0.16, 0.25, 0.34]):
            r = h * mult * (0.65 + 0.35 * u)
            col = COL_ACCENT if idx == 0 else COL_STONE
            stroke_w = sw * (1.25 if idx == 0 else 0.85)
            op = 0.95 if idx == 0 else 0.70
            parts.append(
                f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{col}" stroke-width="{stroke_w:.2f}" stroke-opacity="{op:.2f}"/>'
            )
        txt_op = ease_out_cubic((fi - 2) / 9.0)
        ty = h * 0.84 + (1.0 - txt_op) * (h * 0.025)
        fs = h * 0.048
        parts.append(
            f'<text x="{w*0.50:.2f}" y="{ty:.2f}" text-anchor="middle" font-family="Helvetica Neue, Helvetica, sans-serif" '
            f'font-size="{fs:.2f}" font-weight="400" fill="{COL_INK}" fill-opacity="{txt_op:.3f}">Sound, sculpted.</text>'
        )
    else:
        # shot05_packshot (Hard Masking reveal + NOVA ONE . sans sous-titre + fine onde cuivre)
        local_i = max(0, fi - 12)
        u = ease_out_cubic(local_i / 11.0)
        cx, cy = w * 0.28, h * 0.50
        r = h * 0.34
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{COL_ACCENT}" stroke-width="{sw:.2f}" stroke-opacity="{0.75*u:.2f}"/>'
        )
        tx = w * 0.50 + (1.0 - u) * (w * 0.022)
        ty = h * 0.53
        fs = h * 0.105
        parts.append(
            f'<text x="{tx:.2f}" y="{ty:.2f}" font-family="Helvetica Neue, Helvetica, sans-serif" '
            f'font-size="{fs:.2f}" font-weight="700" fill="{COL_INK}" fill-opacity="{u:.3f}">NOVA ONE</text>'
        )
        # Point cuivre #C98A54 aligné à droite du logotype
        dot_x = tx + fs * 5.35
        dot_y = ty - fs * 0.09
        dot_r = fs * 0.11
        parts.append(
            f'<circle cx="{dot_x:.2f}" cy="{dot_y:.2f}" r="{dot_r:.2f}" fill="{COL_ACCENT}" fill-opacity="{u:.3f}"/>'
        )
        if local_i < 6:
            mp = ease_out_cubic(local_i / 5.0)
            wx = w * mp
            parts.append(f'<rect x="{wx:.2f}" y="0" width="{w - wx:.2f}" height="{h}" fill="{COL_DARK}"/>')
            parts.append(f'<rect x="{wx:.2f}" y="0" width="{max(2.0, sw*1.6):.2f}" height="{h}" fill="{COL_ACCENT}"/>')

    parts.append("</svg>")
    return "\n".join(parts)


def run_svg_benchmark() -> dict:
    OUT_SVG.mkdir(parents=True, exist_ok=True)
    sizes = []
    t0 = time.perf_counter()
    for fi in range(24):
        mode = "shot03_waves_typo" if fi < 12 else "shot05_packshot"
        svg_str = build_svg_frame(960, 540, fi, mode)
        svg_path = OUT_SVG / f"bm3_svg_f{fi:02d}.svg"
        png_path = OUT_SVG / f"bm3_svg_f{fi:02d}.png"
        svg_path.write_text(svg_str, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-o", str(png_path), str(svg_path)], check=True)
        sizes.append(png_path.stat().st_size)
    dt_24f = round(time.perf_counter() - t0, 3)

    # 1080p hero still (SHOT_05 settled)
    svg_1080 = build_svg_frame(1920, 1080, 23, "shot05_packshot")
    s1080_p = OUT_SVG / "bm3_svg_shot05_1080p.svg"
    p1080_p = OUT_SVG / "bm3_svg_shot05_1080p.png"
    s1080_p.write_text(svg_1080, encoding="utf-8")
    t1 = time.perf_counter()
    subprocess.run(["rsvg-convert", "-o", str(p1080_p), str(s1080_p)], check=True)
    dt_1080 = round(time.perf_counter() - t1, 3)

    alpha_stats = inspect_alpha(p1080_p)
    return {
        "engine": "SVG + rsvg-convert",
        "frames_24_540p_s": dt_24f,
        "ms_per_frame_540p": round((dt_24f / 24.0) * 1000.0, 2),
        "proj_312f_540p_s": round((dt_24f / 24.0) * 312.0, 2),
        "single_1080p_s": dt_1080,
        "avg_png_540p_kb": round((sum(sizes) / len(sizes)) / 1024.0, 2),
        "hero_1080p_kb": round(p1080_p.stat().st_size / 1024.0, 2),
        "alpha_stats_1080p": alpha_stats,
        "peak_rss_mb": rss_mb(),
    }


# ---------------------------------------------------------------------------
# Pillow Supersampling 2x LANCZOS
# ---------------------------------------------------------------------------
def build_pillow_frame(w: int, h: int, fi: int, mode: str) -> Image.Image:
    ss = 2
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    sw = max(2, int(round(1.8 * (h / 540.0) * ss)))

    f_sub = load_font(["Regular", "Light"], int(round(h * 0.048 * ss)))
    f_bold = load_font(["Bold"], int(round(h * 0.105 * ss)))

    if mode == "shot03_waves_typo":
        u = ease_out_cubic(fi / 11.0)
        cx, cy = int(W * 0.50), int(H * 0.44)
        for idx, mult in enumerate([0.16, 0.25, 0.34]):
            r = int(round(H * mult * (0.65 + 0.35 * u)))
            col = (*RGB_ACCENT, 242) if idx == 0 else (*RGB_STONE, 178)
            w_s = int(round(sw * (1.25 if idx == 0 else 0.85)))
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=w_s)
        txt_op = ease_out_cubic((fi - 2) / 9.0)
        txt = "Sound, sculpted."
        bbox = draw.textbbox((0, 0), txt, font=f_sub)
        tw = bbox[2] - bbox[0]
        ty = int(round(H * 0.79 + (1.0 - txt_op) * (H * 0.025)))
        draw.text(((W - tw) // 2, ty), txt, font=f_sub, fill=(*RGB_INK, int(round(255 * txt_op))))
    else:
        local_i = max(0, fi - 12)
        u = ease_out_cubic(local_i / 11.0)
        cx, cy = int(W * 0.28), int(H * 0.50)
        r = int(round(H * 0.34))
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*RGB_ACCENT, int(round(190 * u))), width=sw)

        tx = int(round(W * 0.50 + (1.0 - u) * (W * 0.022)))
        ty = int(round(H * 0.43))
        draw.text((tx, ty), "NOVA ONE", font=f_bold, fill=(*RGB_INK, int(round(255 * u))))
        bbox = draw.textbbox((tx, ty), "NOVA ONE", font=f_bold)
        dot_r = max(5, int(round(H * 0.011)))
        dx = bbox[2] + int(round(12 * ss))
        dy = bbox[3] - dot_r * 2
        draw.ellipse((dx, dy, dx + dot_r * 2, dy + dot_r * 2), fill=(*RGB_ACCENT, int(round(255 * u))))

        if local_i < 6:
            mp = ease_out_cubic(local_i / 5.0)
            wx = int(round(W * mp))
            draw.rectangle((wx, 0, W, H), fill=(*RGB_DARK, 255))
            draw.rectangle((wx, 0, wx + max(3, int(sw * 1.6)), H), fill=(*RGB_ACCENT, 255))

    return img.resize((w, h), Image.Resampling.LANCZOS)


def run_pillow_benchmark() -> dict:
    OUT_PIL.mkdir(parents=True, exist_ok=True)
    sizes = []
    t0 = time.perf_counter()
    for fi in range(24):
        mode = "shot03_waves_typo" if fi < 12 else "shot05_packshot"
        im = build_pillow_frame(960, 540, fi, mode)
        p = OUT_PIL / f"bm3_pil_f{fi:02d}.png"
        im.save(p, "PNG")
        sizes.append(p.stat().st_size)
    dt_24f = round(time.perf_counter() - t0, 3)

    t1 = time.perf_counter()
    im1080 = build_pillow_frame(1920, 1080, 23, "shot05_packshot")
    p1080 = OUT_PIL / "bm3_pil_shot05_1080p.png"
    im1080.save(p1080, "PNG")
    dt_1080 = round(time.perf_counter() - t1, 3)

    alpha_stats = inspect_alpha(p1080)
    return {
        "engine": "Python Pillow 13.0.0 (SS 2x LANCZOS)",
        "frames_24_540p_s": dt_24f,
        "ms_per_frame_540p": round((dt_24f / 24.0) * 1000.0, 2),
        "proj_312f_540p_s": round((dt_24f / 24.0) * 312.0, 2),
        "single_1080p_s": dt_1080,
        "avg_png_540p_kb": round((sum(sizes) / len(sizes)) / 1024.0, 2),
        "hero_1080p_kb": round(p1080.stat().st_size / 1024.0, 2),
        "alpha_stats_1080p": alpha_stats,
        "peak_rss_mb": rss_mb(),
    }


def inspect_alpha(png_path: Path) -> dict:
    arr = np.asarray(Image.open(png_path).convert("RGBA"))
    a = arr[..., 3]
    semi = int(np.sum((a > 0) & (a < 255)))
    opaque = int(np.sum(a == 255))
    return {
        "min_alpha": int(a.min()),
        "max_alpha": int(a.max()),
        "opaque_pixels": opaque,
        "antialiased_edge_pixels": semi,
    }


def main():
    m_svg = run_svg_benchmark()
    m_pil = run_pillow_benchmark()
    data = {
        "svg_rsvg": m_svg,
        "pillow_ss2x": m_pil,
        "absent_candidates_not_installed": ["Motion Canvas", "Remotion"],
    }
    METRICS_JSON.parent.mkdir(parents=True, exist_ok=True)
    METRICS_JSON.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
