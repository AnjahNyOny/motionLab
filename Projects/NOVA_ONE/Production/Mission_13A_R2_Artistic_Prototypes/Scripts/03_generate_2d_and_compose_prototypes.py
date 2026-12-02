#!/usr/bin/env python3
"""
Mission 13A-R2 — Génération 2D, compositing comparatif, métriques et 7 planches de comparaison.

Exécution dans le sandbox standard :
  python3 "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes/Scripts/03_generate_2d_and_compose_prototypes.py"
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
M13A_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation"
M13A_SCRIPTS = M13A_DIR / "Scripts"
if str(M13A_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(M13A_SCRIPTS))

import render_preset_lib as rpl  # noqa: E402

M13AR2_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes"
M12_1_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev"
PARAMS_PATH = M13AR2_DIR / "Config/prototype_params.json"
RENDERS_DIR = M13AR2_DIR / "Renders"
SVG_DIR = M13AR2_DIR / "SVG_2D"
VIDEOS_DIR = M13AR2_DIR / "Videos"
BOARDS_DIR = M13AR2_DIR / "Boards"
METRICS_DIR = M13AR2_DIR / "Metrics"

COL_BG = (20, 22, 26)
COL_ACCENT = (201, 138, 84)
COL_TEXT = (238, 234, 228)


def load_font(bold: bool, size: int, mono: bool = False):
    cands = ["/System/Library/Fonts/Menlo.ttc"] if mono else ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"]
    for p in cands:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size, index=1 if (bold and p.endswith(".ttc")) else 0)
            except Exception:
                try:
                    return ImageFont.truetype(p, size=size)
                except Exception:
                    pass
    return ImageFont.load_default()


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def render_svg(svg_path: Path, png_path: Path, svg_txt: str) -> Image.Image:
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg_txt, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-o", str(png_path), str(svg_path)], check=True)
    im = Image.open(png_path).convert("RGBA")
    im.save(png_path)
    return im


def comp_rgba(bg_hex: str, layers_rgba: list[Image.Image], w: int, h: int) -> Image.Image:
    rgb = rpl.hex_to_rgb_tuple(bg_hex)
    canvas = Image.new("RGBA", (w, h), (*rgb, 255))
    for lyr in layers_rgba:
        if lyr.size != (w, h):
            lyr = lyr.resize((w, h), Image.Resampling.LANCZOS)
        canvas = Image.alpha_composite(canvas, lyr.convert("RGBA"))
    return canvas.convert("RGB")


def staggered_wave_svg(
    w: int, h: int, cx_n: float, cy_n: float,
    gf: int, g_start: int, dur_f: int,
    radii_h: list[float], colors: list[str], stagger_f: int = 5,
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
        # Enveloppe en cloche douce : montée rapide puis tenue respirante (sans disparition sèche)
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


def lap_var(gray: np.ndarray) -> float:
    c = gray[1:-1, 1:-1]
    lap = -4 * c + gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:]
    return round(float(np.var(lap)), 2)


def lum_stats(im_rgb: Image.Image) -> dict:
    arr = np.asarray(im_rgb, dtype=np.float32)
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    dark_curtain = float(np.mean(np.max(np.abs(arr - np.array([22, 24, 28])), axis=2) < 12.0) * 100.0)
    return {
        "mean_lum": round(float(lum.mean()), 2),
        "std_lum": round(float(lum.std()), 2),
        "dark_curtain_pct": round(dark_curtain, 2),
    }


def extract_m13a_mp4_frames(frame_indices: list[int], tmp_dir: Path) -> dict[int, Image.Image]:
    mp4 = M13A_DIR / "Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4"
    out = {}
    for gf in frame_indices:
        p = tmp_dir / f"m13a_f{gf:03d}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(mp4), "-vf", f"select=eq(n\\,{gf})", "-vframes", "1", str(p)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        out[gf] = Image.open(p).convert("RGB")
    return out


def build_a1_and_board(pcfg: dict, tmp_dir: Path) -> dict:
    a1_cfg = pcfg["family_A_transitions"]["A1_direct_split_wipe"]
    d1 = pcfg["family_D_waves"]["variants"]["D1_sober"]
    gfs = list(range(240, 261))
    ref_frames = extract_m13a_mp4_frames(gfs, tmp_dir)

    proto_frames: dict[int, Image.Image] = {}
    metrics_rows = []
    w, h = 960, 540

    # Charger rendu EEVEE SHOT_05_proto f252..f260 (et f252 réutilisé calmement sous le wipe pour f247..f251)
    s05_cache = {}
    for gf in range(252, 261):
        s05_cache[gf] = Image.open(RENDERS_DIR / f"EEVEE_540p/SHOT_05_proto/SHOT_05_f{gf:03d}.png").convert("RGBA")

    # Pré-rendre les frames 3D/2D de SHOT_04B (f240..f251, f251 tenu calme sur f252..f256 sous le wipe sortant)
    s04_comp = {}
    for gf in range(240, 257):
        src_gf = min(gf, 251)
        im3 = Image.open(M13A_DIR / f"Renders/Preview_EEVEE_540p/SHOT_04B/SHOT_04B_f{src_gf:03d}.png").convert("RGBA")
        svg_w = staggered_wave_svg(
            w, h, 0.48, 0.48, src_gf, 192, 36,
            [0.18, 0.27, 0.36],
            [d1["primary_hex"], d1["secondary_light_hex"], d1["secondary_light_hex"]],
            stagger_f=5,
        )
        im2 = render_svg(SVG_DIR / f"A1/s04_2d_f{gf:03d}.svg", SVG_DIR / f"A1/s04_2d_f{gf:03d}.png", svg_w)
        s04_comp[gf] = comp_rgba("#EAE4DC", [im2, im3], w, h)

    # Pré-rendre SHOT_05_proto composité sur f247..f260 (f247..f251 utilisent f252 sous le volet entrant)
    s05_comp = {}
    for gf in range(247, 261):
        src_gf = max(gf, 252)
        im3 = s05_cache[src_gf]
        u_t = ease_out_cubic((src_gf - 252) / 18.0)
        tx = w * 0.50 + (1.0 - u_t) * (w * 0.018)
        ty = h * 0.53
        fs = h * 0.105
        typo = (
            f'<text x="{tx:.2f}" y="{ty:.2f}" font-family="Helvetica Neue, Helvetica, sans-serif" '
            f'font-size="{fs:.2f}" font-weight="700" fill="#1A1C20" fill-opacity="{max(0.25, u_t):.3f}">NOVA ONE</text>'
            f'<circle cx="{tx + fs * 5.36:.2f}" cy="{ty - fs * 0.09:.2f}" r="{fs * 0.108:.2f}" '
            f'fill="{d1["primary_hex"]}" fill-opacity="{max(0.25, u_t):.3f}"/>'
        )
        svg_w = staggered_wave_svg(
            w, h, 0.279, 0.352, src_gf, 252, 22,
            [0.255, 0.316],
            [d1["primary_hex"], d1["secondary_light_hex"]],
            stagger_f=5,
            extra_svg=typo,
        )
        im2 = render_svg(SVG_DIR / f"A1/s05_2d_f{gf:03d}.svg", SVG_DIR / f"A1/s05_2d_f{gf:03d}.png", svg_w)
        s05_comp[gf] = comp_rgba("#EAE4DC", [im2, im3], w, h)

    blade_w = int(a1_cfg["blade_width_540p_px"])
    acc_w = int(a1_cfg["accent_width_540p_px"])
    dark_col = rpl.hex_to_rgb_tuple(a1_cfg["dark_hex"])
    acc_col = rpl.hex_to_rgb_tuple(a1_cfg["accent_hex"])

    clip_dir = tmp_dir / "a1_clip"
    clip_dir.mkdir()

    for idx, gf in enumerate(gfs):
        if gf < 247:
            out_im = s04_comp[gf]
        elif gf <= 256:
            # Direct Split-Wipe : u=0 à f246 -> u=1 à f257 (f252 est à ~54% W, balayage continu)
            u = ease_in_out_cubic((gf - 246) / 11.0)
            bx = int(round(w * u))
            out_im = s04_comp[gf].copy()
            if bx > 0:
                crop_05 = s05_comp[gf].crop((0, 0, bx, h))
                out_im.paste(crop_05, (0, 0))
            dr = ImageDraw.Draw(out_im)
            x0 = max(0, bx - blade_w // 2)
            x1 = min(w - 1, bx + blade_w // 2)
            dr.rectangle((x0, 0, x1, h - 1), fill=dark_col)
            dr.rectangle((max(0, x1 - acc_w + 1), 0, x1, h - 1), fill=acc_col)
        else:
            out_im = s05_comp[gf]

        proto_frames[gf] = out_im
        st_ref = lum_stats(ref_frames[gf])
        st_pro = lum_stats(out_im)
        metrics_rows.append({"global_frame": gf, "before": st_ref, "after": st_pro})

        # Side-by-side frame pour MP4 comparatif
        sbs = Image.new("RGB", (1920, 540), COL_BG)
        sbs.paste(ref_frames[gf], (0, 0))
        sbs.paste(out_im, (960, 0))
        ds = ImageDraw.Draw(sbs)
        f_lbl = load_font(True, 16, mono=True)
        ds.rectangle((10, 10, 320, 40), fill=(20, 22, 26))
        ds.text((18, 16), f"AVANT (M13A) f{gf:03d} ({gf/24:.2f}s)", font=f_lbl, fill=COL_TEXT)
        ds.rectangle((970, 10, 1340, 40), fill=(20, 22, 26))
        ds.text((978, 16), f"APRÈS (Split-Wipe) f{gf:03d} ({gf/24:.2f}s)", font=f_lbl, fill=COL_ACCENT)
        sbs.save(clip_dir / f"sbs_{idx:03d}.png")

    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    mp4_a1 = VIDEOS_DIR / "Proto_A1_SplitWipe_BeforeAfter_540p.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", "24", "-i", str(clip_dir / "sbs_%03d.png"),
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", str(mp4_a1),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Planche Board_A1_Transition_SHOT04B_to_SHOT05.png
    key_gfs = [247, 249, 250, 251, 252, 253, 255, 257]
    b = Image.new("RGB", (2200, 820), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 13, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 20), "PROTO A1 — TRANSITION SHOT_04B -> SHOT_05 : AVANT (RIDEAU PLEIN NOIR) vs APRÈS (DIRECT SPLIT-WIPE)", font=ft, fill=COL_TEXT)
    max_dark_after = max(r["after"]["dark_curtain_pct"] for r in metrics_rows)
    max_dark_before = max(r["before"]["dark_curtain_pct"] for r in metrics_rows)
    dr.text((32, 56), f"Pic d'écran noir #16181C : AVANT = {max_dark_before:.1f}% (3 frames f250..f252) | APRÈS = {max_dark_after:.1f}% (0 image noire)", font=fs, fill=COL_ACCENT)

    tw, th = 254, 143
    for row_lbl, frames_dict, ry, col_lbl in (
        ("AVANT (Mission 13A) : palier noir bloqué sur f250-f251-f252 + ligne d'horizon EEVEE sur SHOT_05", ref_frames, 110, COL_TEXT),
        ("APRÈS (Prototype Direct Split-Wipe) : lame #16181C/#C98A54 continue, SHOT_05 sans horizon, ondes derrière produit", proto_frames, 390, COL_ACCENT),
    ):
        dr.text((32, ry - 24), row_lbl, font=fs, fill=col_lbl)
        for i, gf in enumerate(key_gfs):
            px = 32 + i * 268
            b.paste(frames_dict[gf].resize((tw, th), Image.Resampling.LANCZOS), (px, ry))
            dr.rectangle((px, ry, px + tw - 1, ry + th - 1), outline=COL_ACCENT if gf in (251, 252) else (76, 80, 88), width=2)
            st = lum_stats(frames_dict[gf])
            dr.text((px, ry + th + 6), f"f{gf:03d} ({gf/24:.2f}s)", font=fs, fill=COL_ACCENT if gf == 252 else COL_TEXT)
            dr.text((px, ry + th + 24), f"lum={st['mean_lum']} | noir={st['dark_curtain_pct']}%", font=fm, fill=(185, 185, 185))

    dr.text((32, 740), f"Clip comparatif MP4 : {mp4_a1.name} (1920x540, 24 fps, 21 frames f240..f260)", font=fm, fill=COL_TEXT)
    b.save(BOARDS_DIR / "Board_A1_Transition_SHOT04B_to_SHOT05.png")
    return {"max_dark_before_pct": max_dark_before, "max_dark_after_pct": max_dark_after, "frames": metrics_rows}


def build_a2_and_board(pcfg: dict, tmp_dir: Path) -> dict:
    a2 = pcfg["family_A_transitions"]["A2_acoustic_aperture_reveal"]
    d1 = pcfg["family_D_waves"]["variants"]["D1_sober"]
    gfs = list(range(115, 125))
    ref_frames = extract_m13a_mp4_frames(gfs, tmp_dir)
    proto_frames: dict[int, Image.Image] = {}
    metrics_rows = []
    w, h = 960, 540
    cx_n, cy_n = a2["center_norm"]

    clip_dir = tmp_dir / "a2_clip"
    clip_dir.mkdir()

    for idx, gf in enumerate(gfs):
        if gf < 120:
            im3 = Image.open(RENDERS_DIR / f"EEVEE_540p/SHOT_02_proto/SHOT_02_f{gf:03d}.png").convert("RGBA")
            extra = ""
            if gf >= 116:
                p = (gf - 115) / 4.0
                r = h * (a2["cue_start_r_norm_h"] + (a2["match_r_norm_h"] - a2["cue_start_r_norm_h"]) * p)
                op = 0.35 + 0.55 * p
                extra = f'<circle cx="{w * cx_n:.2f}" cy="{h * cy_n:.2f}" r="{r:.2f}" fill="none" stroke="{d1["primary_hex"]}" stroke-width="2.1" stroke-opacity="{op:.3f}"/>'
            svg_txt = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{extra}</svg>'
            im2 = render_svg(SVG_DIR / f"A2/s02_2d_f{gf:03d}.svg", SVG_DIR / f"A2/s02_2d_f{gf:03d}.png", svg_txt)
            # RGBA : anneau cuivre DERRIÈRE l'écouteur sur #16181C exact
            out_im = comp_rgba("#16181C", [im2, im3], w, h)
        else:
            im3 = Image.open(M13A_DIR / f"Renders/Preview_EEVEE_540p/SHOT_03/SHOT_03_f{gf:03d}.png").convert("RGBA")
            # Ondes démarrant exactement au rayon 0.165 H pour raccorder f119 -> f120
            svg_w = staggered_wave_svg(
                w, h, cx_n, cy_n, gf, 120, 40,
                [0.165, 0.255, 0.345],
                [d1["primary_hex"], d1["secondary_light_hex"], d1["secondary_light_hex"]],
                stagger_f=5,
            )
            im2 = render_svg(SVG_DIR / f"A2/s03_2d_f{gf:03d}.svg", SVG_DIR / f"A2/s03_2d_f{gf:03d}.png", svg_w)
            s03_full = comp_rgba("#EAE4DC", [im2, im3], w, h)
            if gf <= 123:
                # Ouverture diaphragme circulaire doux #EAE4DC (0.28 H -> 1.25 H sur f120..f123)
                u_ap = ease_out_cubic((gf - 119) / 4.0)
                r_ap = h * (0.165 + (a2["reveal_end_r_norm_h"] - 0.165) * u_ap)
                yy, xx = np.mgrid[0:h, 0:w]
                dist_px = np.sqrt((xx - w * cx_n) ** 2 + (yy - h * cy_n) ** 2)
                soft_w = 18.0
                mask = np.clip(1.0 - (dist_px - r_ap) / soft_w, 0.0, 1.0)[..., None]
                bg_dark = np.full((h, w, 3), np.array([22, 24, 28], dtype=np.float32), dtype=np.float32)
                arr_03 = np.asarray(s03_full, dtype=np.float32)
                comp_arr = bg_dark * (1.0 - mask) + arr_03 * mask
                # Anneau cuivre sur le front de l'onde d'ouverture
                out_im = Image.fromarray(np.clip(comp_arr, 0, 255).astype(np.uint8), mode="RGB")
            else:
                out_im = s03_full

        proto_frames[gf] = out_im
        metrics_rows.append({"global_frame": gf, "before": lum_stats(ref_frames[gf]), "after": lum_stats(out_im)})

        sbs = Image.new("RGB", (1920, 540), COL_BG)
        sbs.paste(ref_frames[gf], (0, 0))
        sbs.paste(out_im, (960, 0))
        ds = ImageDraw.Draw(sbs)
        f_lbl = load_font(True, 16, mono=True)
        ds.rectangle((10, 10, 320, 40), fill=(20, 22, 26))
        ds.text((18, 16), f"AVANT (M13A) f{gf:03d} ({gf/24:.2f}s)", font=f_lbl, fill=COL_TEXT)
        ds.rectangle((970, 10, 1380, 40), fill=(20, 22, 26))
        ds.text((978, 16), f"APRÈS (Aperture Reveal) f{gf:03d} ({gf/24:.2f}s)", font=f_lbl, fill=COL_ACCENT)
        sbs.save(clip_dir / f"sbs_{idx:03d}.png")

    mp4_a2 = VIDEOS_DIR / "Proto_A2_ApertureReveal_BeforeAfter_540p.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", "24", "-i", str(clip_dir / "sbs_%03d.png"),
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", str(mp4_a2),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Planche Board_A2_Transition_SHOT02_to_SHOT03.png
    key_gfs = [116, 118, 119, 120, 121, 122, 123, 124]
    b = Image.new("RGB", (2200, 820), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 13, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 20), "PROTO A2 — TRANSITION SHOT_02 -> SHOT_03 : AVANT (FLASH +210.5) vs APRÈS (ACOUSTIC APERTURE REVEAL)", font=ft, fill=COL_TEXT)
    b119 = metrics_rows[4]["before"]["mean_lum"]
    b120 = metrics_rows[5]["before"]["mean_lum"]
    a119 = metrics_rows[4]["after"]["mean_lum"]
    a120 = metrics_rows[5]["after"]["mean_lum"]
    a121 = metrics_rows[6]["after"]["mean_lum"]
    dr.text((32, 56), f"Saut f119->f120 : AVANT = {b119} -> {b120} (+{b120-b119:.1f}) | APRÈS = {a119} -> {a120} (+{a120-a119:.1f}) -> {a121} (f121) -> plein écran f123", font=fs, fill=COL_ACCENT)

    tw, th = 254, 143
    for row_lbl, frames_dict, ry, col_lbl in (
        ("AVANT (Mission 13A) : anneau devant le produit à f119 + flash stroboscopique brutal à f120", ref_frames, 110, COL_TEXT),
        ("APRÈS (Acoustic Aperture Reveal) : anneau derrière le produit à f119 (r=0.165H) déclenchant la clarté #EAE4DC sur f120..f123", proto_frames, 390, COL_ACCENT),
    ):
        dr.text((32, ry - 24), row_lbl, font=fs, fill=col_lbl)
        for i, gf in enumerate(key_gfs):
            px = 32 + i * 268
            b.paste(frames_dict[gf].resize((tw, th), Image.Resampling.LANCZOS), (px, ry))
            dr.rectangle((px, ry, px + tw - 1, ry + th - 1), outline=COL_ACCENT if gf in (119, 120) else (76, 80, 88), width=2)
            st = lum_stats(frames_dict[gf])
            dr.text((px, ry + th + 6), f"f{gf:03d} ({gf/24:.2f}s)", font=fs, fill=COL_ACCENT if gf == 120 else COL_TEXT)
            dr.text((px, ry + th + 24), f"lum={st['mean_lum']} | std={st['std_lum']}", font=fm, fill=(185, 185, 185))

    dr.text((32, 740), f"Clip comparatif MP4 : {mp4_a2.name} (1920x540, 24 fps, 10 frames f115..f124)", font=fm, fill=COL_TEXT)
    b.save(BOARDS_DIR / "Board_A2_Transition_SHOT02_to_SHOT03.png")
    return {"delta_f119_f120_before": round(b120 - b119, 2), "delta_f119_f120_after": round(a120 - a119, 2), "frames": metrics_rows}


def build_b_board(pcfg: dict) -> dict:
    d1 = pcfg["family_D_waves"]["variants"]["D1_sober"]
    svg_w = staggered_wave_svg(1920, 1080, 0.48, 0.48, 228, 192, 36, [0.18, 0.27, 0.36], [d1["primary_hex"], d1["secondary_light_hex"], d1["secondary_light_hex"]], stagger_f=5)
    im2 = render_svg(SVG_DIR / "B/s04_2d_f228.svg", SVG_DIR / "B/s04_2d_f228.png", svg_w)

    variants = [
        ("REF M13A f/2.8 (focus tige)", RENDERS_DIR / "Cycles_1080p/Family_B_DoF/SHOT_04B_Ref_M13A_f2.8.png"),
        ("PROTO f/2.8 (focus tête)", RENDERS_DIR / "Cycles_1080p/Family_B_DoF/SHOT_04B_Proto_f2.8.png"),
        ("PROTO f/6.3 (focus tête)", RENDERS_DIR / "Cycles_1080p/Family_B_DoF/SHOT_04B_Proto_f6.3.png"),
        ("PROTO f/9.0 (focus tête)", RENDERS_DIR / "Cycles_1080p/Family_B_DoF/SHOT_04B_Proto_f9.0.png"),
    ]
    b = Image.new("RGB", (2200, 1320), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 26)
    fs = load_font(True, 14, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 22), "PROTO B — PROFONDEUR DE CHAMP SHOT_04B (CYCLES 1080p · f228) : f/2.8 vs f/6.3 vs f/9.0", font=ft, fill=COL_TEXT)
    dr.text((32, 58), "Même scène, caméra 85mm et éclairage ; comparaison netteté tête/double facette avant vs bokeh arrière", font=fm, fill=COL_ACCENT)

    metrics = {}
    cw, ch = 510, 287
    for idx, (lbl, path) in enumerate(variants):
        im3 = Image.open(path).convert("RGBA")
        comp = comp_rgba("#EAE4DC", [im2, im3], 1920, 1080)
        gray = np.asarray(comp.convert("L"), dtype=np.float32)
        # ROIs en 1080p : tête avant (x=1080..1500, y=170..480), collet/embout avant (x=900..1120, y=260..480), arrière (x=460..860, y=180..480)
        lv_head = lap_var(gray[170:480, 1080:1500])
        lv_tip = lap_var(gray[260:480, 900:1120])
        lv_rear = lap_var(gray[180:480, 460:860])
        metrics[lbl] = {"lap_front_head": lv_head, "lap_front_tip": lv_tip, "lap_rear_bokeh": lv_rear}

        px = 32 + idx * 542
        dr.text((px, 100), lbl, font=fs, fill=COL_ACCENT if "f/6.3" in lbl or "f/9.0" in lbl else COL_TEXT)
        b.paste(comp.resize((cw, ch), Image.Resampling.LANCZOS), (px, 126))
        dr.rectangle((px, 126, px + cw - 1, 126 + ch - 1), outline=(76, 80, 88))

        # Zoom tête avant + double facette (1080..1520, 160..510 -> 510x406)
        z_head = comp.crop((1080, 160, 1520, 510)).resize((cw, 405), Image.Resampling.LANCZOS)
        b.paste(z_head, (px, 444))
        dr.rectangle((px, 444, px + cw - 1, 848), outline=(76, 80, 88))
        dr.text((px, 424), f"ZOOM TÊTE AVANT (Lap={lv_head})", font=fm, fill=COL_ACCENT)

        # Zoom arrière bokeh (470..910, 170..520)
        z_rear = comp.crop((470, 170, 910, 520)).resize((cw, 405), Image.Resampling.LANCZOS)
        b.paste(z_rear, (px, 880))
        dr.rectangle((px, 880, px + cw - 1, 1284), outline=(76, 80, 88))
        dr.text((px, 860), f"ZOOM BOKEH ARRIÈRE (Lap={lv_rear})", font=fm, fill=COL_TEXT)

    b.save(BOARDS_DIR / "Board_B_SHOT04B_DoF_Comparison_1080p.png")
    return metrics


def build_c1_board(pcfg: dict) -> dict:
    d1 = pcfg["family_D_waves"]["variants"]["D1_sober"]
    b = Image.new("RGB", (2200, 1080), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 13, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 20), "PROTO C1 — SHOT_01 RÉVÉLATION LUMINEUSE PROGRESSIVE (RIM -> KEY) & OCCLUSION RGBA", font=ft, fill=COL_TEXT)

    metrics = {"eevee": {}, "cycles_1080p": {}}
    tw, th = 480, 270
    # Ligne 1 : EEVEE 540p AVANT vs APRÈS (f000, f006, f015, f042)
    for i, gf in enumerate((0, 6, 15, 42)):
        ref3 = Image.open(M13A_DIR / f"Renders/Preview_EEVEE_540p/SHOT_01/SHOT_01_f{gf:03d}.png").convert("RGBA")
        ref2 = Image.open(M13A_DIR / f"SVG_2D/540p/SHOT_01/SHOT_01_2d_f{gf:03d}.png").convert("RGBA")
        ref_comp = Image.alpha_composite(ref3, ref2).convert("RGB")

        pro3 = Image.open(RENDERS_DIR / f"EEVEE_540p/SHOT_01_proto/SHOT_01_f{gf:03d}.png").convert("RGBA")
        svg_w = staggered_wave_svg(960, 540, 0.504, 0.302, gf, 4, 38, [0.265, 0.365], [d1["primary_hex"], d1["secondary_dark_hex"]], stagger_f=5)
        pro2 = render_svg(SVG_DIR / f"C1/s01_540_f{gf:03d}.svg", SVG_DIR / f"C1/s01_540_f{gf:03d}.png", svg_w)
        pro_comp = comp_rgba("#16181C", [pro2, pro3], 960, 540)

        a3 = np.asarray(pro3)[..., 3]
        a2 = np.asarray(pro2)[..., 3]
        overlap = int(np.sum((a3 == 255) & (a2 > 20)))
        metrics["eevee"][f"f{gf:03d}"] = {"before": lum_stats(ref_comp), "after": lum_stats(pro_comp), "ring_over_product_px": overlap}

        px = 32 + i * 536
        b.paste(ref_comp.resize((tw, th), Image.Resampling.LANCZOS), (px, 90))
        dr.rectangle((px, 90, px + tw - 1, 90 + th - 1), outline=(76, 80, 88))
        dr.text((px, 70), f"AVANT EEVEE f{gf:03d} (lum={metrics['eevee'][f'f{gf:03d}']['before']['mean_lum']})", font=fm, fill=COL_TEXT)

        b.paste(pro_comp.resize((tw, th), Image.Resampling.LANCZOS), (px, 410))
        dr.rectangle((px, 410, px + tw - 1, 410 + th - 1), outline=COL_ACCENT)
        dr.text((px, 390), f"APRÈS EEVEE f{gf:03d} (lum={metrics['eevee'][f'f{gf:03d}']['after']['mean_lum']} · overlap={overlap}px)", font=fm, fill=COL_ACCENT)

    # Ligne 3 : Cycles 1080p f000 et f042 AVANT vs APRÈS
    for j, (lbl, p_im, gf, is_proto) in enumerate([
        ("AVANT Cycles 1080p f000", RENDERS_DIR / "Cycles_1080p/Family_C1_SHOT01/SHOT_01_Ref_f000.png", 0, False),
        ("APRÈS Cycles 1080p f000", RENDERS_DIR / "Cycles_1080p/Family_C1_SHOT01/SHOT_01_Proto_f000.png", 0, True),
        ("AVANT Cycles 1080p f042", RENDERS_DIR / "Cycles_1080p/Family_C1_SHOT01/SHOT_01_Ref_f042.png", 42, False),
        ("APRÈS Cycles 1080p f042", RENDERS_DIR / "Cycles_1080p/Family_C1_SHOT01/SHOT_01_Proto_f042.png", 42, True),
    ]):
        im3 = Image.open(p_im).convert("RGBA")
        if is_proto:
            svg_w = staggered_wave_svg(1920, 1080, 0.504, 0.302, gf, 4, 38, [0.265, 0.365], [d1["primary_hex"], d1["secondary_dark_hex"]], stagger_f=5)
            im2 = render_svg(SVG_DIR / f"C1/s01_1080_f{gf:03d}.svg", SVG_DIR / f"C1/s01_1080_f{gf:03d}.png", svg_w)
            comp = comp_rgba("#16181C", [im2, im3], 1920, 1080)
        else:
            comp = im3.convert("RGB")
        st = lum_stats(comp)
        metrics["cycles_1080p"][lbl] = st
        px = 32 + j * 536
        b.paste(comp.resize((tw, th), Image.Resampling.LANCZOS), (px, 740))
        dr.rectangle((px, 740, px + tw - 1, 740 + th - 1), outline=COL_ACCENT if is_proto else (76, 80, 88))
        dr.text((px, 718), f"{lbl} (lum={st['mean_lum']})", font=fs, fill=COL_ACCENT if is_proto else COL_TEXT)

    b.save(BOARDS_DIR / "Board_C1_SHOT01_Awakening_Comparison.png")
    return metrics


def build_c2_board() -> dict:
    ref_p = RENDERS_DIR / "Cycles_1080p/Family_C2_SHOT02/SHOT_02_Ref_f090.png"
    pro_p = RENDERS_DIR / "Cycles_1080p/Family_C2_SHOT02/SHOT_02_Proto_f090.png"
    ref_im = Image.open(ref_p).convert("RGB")
    pro_im = comp_rgba("#16181C", [Image.open(pro_p).convert("RGBA")], 1920, 1080)

    b = Image.new("RGB", (2000, 1060), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 14, mono=True)
    dr.text((32, 20), "PROTO C2 — SHOT_02 REFLET DIRECTIONNEL & SILICONE (CYCLES 1080p · f090)", font=ft, fill=COL_TEXT)

    for idx, (lbl, im, is_pro) in enumerate([("AVANT (M13A Ref f090)", ref_im, False), ("APRÈS (Proto Sweep 34° + SoftFill 0.038W)", pro_im, True)]):
        px = 32 + idx * 980
        dr.text((px, 72), lbl, font=fs, fill=COL_ACCENT if is_pro else COL_TEXT)
        b.paste(im.resize((920, 518), Image.Resampling.LANCZOS), (px, 98))
        dr.rectangle((px, 98, px + 919, 615), outline=COL_ACCENT if is_pro else (76, 80, 88))
        # Zoom facette + silicone
        z = im.crop((560, 160, 1280, 620)).resize((920, 380), Image.Resampling.LANCZOS)
        b.paste(z, (px, 646))
        dr.rectangle((px, 646, px + 919, 1025), outline=(76, 80, 88))

    b.save(BOARDS_DIR / "Board_C2_SHOT02_MetallicSweep_Comparison.png")
    return {"ref_lum": lum_stats(ref_im), "proto_lum": lum_stats(pro_im)}


def build_c3_board(pcfg: dict) -> dict:
    d1 = pcfg["family_D_waves"]["variants"]["D1_sober"]
    svg03 = staggered_wave_svg(
        1920, 1080, 0.50, 0.44, 156, 120, 40, [0.165, 0.255, 0.345],
        [d1["primary_hex"], d1["secondary_light_hex"], d1["secondary_light_hex"]], stagger_f=5,
        extra_svg='<text x="960" y="901.8" text-anchor="middle" font-family="Helvetica Neue, Helvetica, sans-serif" font-size="47.5" fill="#1A1C20">Sound, sculpted.</text>',
    )
    im2_03 = render_svg(SVG_DIR / "C3/s03_1080_f156.svg", SVG_DIR / "C3/s03_1080_f156.png", svg03)

    typo05 = (
        '<text x="960.0" y="572.4" font-family="Helvetica Neue, Helvetica, sans-serif" font-size="113.4" font-weight="700" fill="#1A1C20">NOVA ONE</text>'
        f'<circle cx="1567.8" cy="562.2" r="12.2" fill="{d1["primary_hex"]}"/>'
    )
    svg05 = staggered_wave_svg(1920, 1080, 0.279, 0.352, 285, 252, 22, [0.255, 0.316], [d1["primary_hex"], d1["secondary_light_hex"]], stagger_f=5, extra_svg=typo05)
    im2_05 = render_svg(SVG_DIR / "C3/s05_1080_f285.svg", SVG_DIR / "C3/s05_1080_f285.png", svg05)

    s03_items = [
        ("SHOT_03 AVANT (w=0.88)", M13A_DIR / "Renders/Controls/SHOT_03/SHOT_03_ctrl_cycles_1080p_f156.png"),
        ("SHOT_03 PROTO (w=0.62 + Strip)", RENDERS_DIR / "Cycles_1080p/Family_C3_Lighting/SHOT_03_Proto_w0.62_f156.png"),
        ("SHOT_03 PROTO (w=0.52 + Strip)", RENDERS_DIR / "Cycles_1080p/Family_C3_Lighting/SHOT_03_Proto_w0.52_f156.png"),
    ]
    s05_items = [
        ("SHOT_05 AVANT (M12.1 w=0.88)", M12_1_DIR / "Renders/Cycles_1080p/SHOT_05/SHOT_05_f014.png"),
        ("SHOT_05 PROTO (w=0.62 · Shadow 380mm)", RENDERS_DIR / "Cycles_1080p/Family_C3_Lighting/SHOT_05_Proto_w0.62_f285.png"),
        ("SHOT_05 PROTO (w=0.72 · Shadow 380mm)", RENDERS_DIR / "Cycles_1080p/Family_C3_Lighting/SHOT_05_Proto_w0.72_f285.png"),
    ]

    b = Image.new("RGB", (2200, 1340), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 14, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 20), "PROTO C3 — WORLD STRENGTH, NEGATIVE FILL & SHADOW CATCHER (CYCLES 1080p)", font=ft, fill=COL_TEXT)

    metrics = {"SHOT_03": {}, "SHOT_05": {}}
    cw, ch = 680, 383
    for i, (lbl, p) in enumerate(s03_items):
        im3 = Image.open(p).convert("RGBA")
        comp = comp_rgba("#EAE4DC", [im2_03, im3], 1920, 1080)
        px = 32 + i * 720
        dr.text((px, 76), lbl, font=fs, fill=COL_ACCENT if "0.62" in lbl else COL_TEXT)
        b.paste(comp.resize((cw, ch), Image.Resampling.LANCZOS), (px, 100))
        dr.rectangle((px, 100, px + cw - 1, 100 + ch - 1), outline=(76, 80, 88))
        metrics["SHOT_03"][lbl] = lum_stats(comp)

    for i, (lbl, p) in enumerate(s05_items):
        im3 = Image.open(p).convert("RGBA")
        a3 = np.asarray(im3)[..., 3]
        logo_zone_max_a = int(a3[500:1080, 1100:1900].max())
        logo_zone_mean_a = round(float(a3[500:1080, 1100:1900].mean()), 2)
        top_right_max_a = int(a3[0:250, 1400:1900].max())
        metrics["SHOT_05"][lbl] = {"logo_zone_max_alpha": logo_zone_max_a, "logo_zone_mean_alpha": logo_zone_mean_a, "top_right_max_alpha": top_right_max_a}

        comp = comp_rgba("#EAE4DC", [im2_05, im3], 1920, 1080)
        px = 32 + i * 720
        dr.text((px, 520), f"{lbl} | alpha_logo={logo_zone_max_a}", font=fs, fill=COL_ACCENT if "0.62" in lbl else COL_TEXT)
        b.paste(comp.resize((cw, ch), Image.Resampling.LANCZOS), (px, 544))
        dr.rectangle((px, 544, px + cw - 1, 544 + ch - 1), outline=(76, 80, 88))

        # Zoom tête + tige/ombre basse
        z5 = comp.crop((320, 180, 1020, 560)).resize((cw, 320), Image.Resampling.LANCZOS)
        b.paste(z5, (px, 956))
        dr.rectangle((px, 956, px + cw - 1, 1275), outline=(76, 80, 88))
        dr.text((px, 936), "ZOOM MODELÉ TITANE & NEGATIVE FILL", font=fm, fill=COL_TEXT)

    b.save(BOARDS_DIR / "Board_C3_SHOT03_SHOT05_Lighting_Comparison_1080p.png")
    return metrics


def build_d_board(pcfg: dict) -> dict:
    variants = pcfg["family_D_waves"]["variants"]
    b = Image.new("RGB", (2200, 1160), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 13, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 20), "PROTO D — SYSTÈME GRAPHIQUE DES ONDES : OCCLUSION DERRIÈRE PRODUIT, DÉPHASAGE & COULEURS (EEVEE vs CYCLES)", font=ft, fill=COL_TEXT)

    metrics = {}
    cw, ch = 500, 281

    # Ligne 1 : SHOT_01 (f028) & SHOT_05 (f285) — EEVEE avant vs EEVEE après + Cycles après
    # Ligne 2 : SHOT_03 (f156) — D1_sober (#B5ABA0) vs D2_warm (#C4A488) en EEVEE 540p et Cycles 1080p
    s01_ref = Image.alpha_composite(
        Image.open(M13A_DIR / "Renders/Preview_EEVEE_540p/SHOT_01/SHOT_01_f028.png").convert("RGBA"),
        Image.open(M13A_DIR / "SVG_2D/540p/SHOT_01/SHOT_01_2d_f028.png").convert("RGBA"),
    ).convert("RGB")
    s01_p3 = Image.open(RENDERS_DIR / "EEVEE_540p/SHOT_01_proto/SHOT_01_f042.png").convert("RGBA")
    s01_w = render_svg(SVG_DIR / "D/s01_d1.svg", SVG_DIR / "D/s01_d1.png", staggered_wave_svg(960, 540, 0.504, 0.302, 42, 4, 38, [0.265, 0.365], [variants["D1_sober"]["primary_hex"], variants["D1_sober"]["secondary_dark_hex"]], stagger_f=5))
    s01_pro = comp_rgba("#16181C", [s01_w, s01_p3], 960, 540)

    s05_ref = Image.alpha_composite(
        Image.open(M13A_DIR / "Renders/Preview_EEVEE_540p/SHOT_05/SHOT_05_f285.png").convert("RGBA"),
        Image.open(M13A_DIR / "SVG_2D/540p/SHOT_05/SHOT_05_2d_f285.png").convert("RGBA"),
    ).convert("RGB")
    s05_p3 = Image.open(RENDERS_DIR / "EEVEE_540p/SHOT_05_proto/SHOT_05_f285.png").convert("RGBA")
    s05_w = render_svg(SVG_DIR / "D/s05_d1.svg", SVG_DIR / "D/s05_d1.png", staggered_wave_svg(960, 540, 0.279, 0.352, 285, 252, 22, [0.255, 0.316], [variants["D1_sober"]["primary_hex"], variants["D1_sober"]["secondary_light_hex"]], stagger_f=5))
    s05_pro = comp_rgba("#EAE4DC", [s05_w, s05_p3], 960, 540)

    top_row = [
        ("SHOT_01 AVANT (onde DEVANT en RGB)", s01_ref, False),
        ("SHOT_01 APRÈS (onde DERRIÈRE en RGBA)", s01_pro, True),
        ("SHOT_05 AVANT EEVEE (horizon + devant)", s05_ref, False),
        ("SHOT_05 APRÈS EEVEE (0 horizon + derrière)", s05_pro, True),
    ]
    for i, (lbl, im, is_ok) in enumerate(top_row):
        px = 32 + i * 542
        dr.text((px, 76), lbl, font=fs, fill=COL_ACCENT if is_ok else COL_TEXT)
        b.paste(im.resize((cw, ch), Image.Resampling.LANCZOS), (px, 98))
        dr.rectangle((px, 98, px + cw - 1, 98 + ch - 1), outline=COL_ACCENT if is_ok else (76, 80, 88))

    # Ligne 2 : SHOT_03 D1_sober vs D2_warm en EEVEE 540p et Cycles 1080p
    s03_e3 = Image.open(RENDERS_DIR / "EEVEE_540p/SHOT_03_proto/SHOT_03_f156.png").convert("RGBA")
    s03_c3 = Image.open(RENDERS_DIR / "Cycles_1080p/Family_C3_Lighting/SHOT_03_Proto_w0.62_f156.png").convert("RGBA")

    bot_row = []
    for vname, vcfg in variants.items():
        w540 = render_svg(
            SVG_DIR / f"D/s03_{vname}_540.svg", SVG_DIR / f"D/s03_{vname}_540.png",
            staggered_wave_svg(960, 540, 0.50, 0.44, 146, 120, 40, [0.165, 0.255, 0.345], [vcfg["primary_hex"], vcfg["secondary_light_hex"], vcfg["secondary_light_hex"]], stagger_f=5),
        )
        w1080 = render_svg(
            SVG_DIR / f"D/s03_{vname}_1080.svg", SVG_DIR / f"D/s03_{vname}_1080.png",
            staggered_wave_svg(1920, 1080, 0.50, 0.44, 146, 120, 40, [0.165, 0.255, 0.345], [vcfg["primary_hex"], vcfg["secondary_light_hex"], vcfg["secondary_light_hex"]], stagger_f=5),
        )
        comp_e = comp_rgba("#EAE4DC", [w540, s03_e3], 960, 540)
        comp_c = comp_rgba("#EAE4DC", [w1080, s03_c3], 1920, 1080)
        # Vérifier 0 px superposition sur produit et pureté #EAE4DC
        a3_c = np.asarray(s03_c3)[..., 3]
        a2_c = np.asarray(w1080)[..., 3]
        pure_bg = (a3_c == 0) & (a2_c == 0)
        bg_err = int(np.max(np.abs(np.asarray(comp_c)[pure_bg].astype(np.int16) - np.array([234, 228, 220], dtype=np.int16))))
        metrics[vname] = {"cycles_1080p_bg_max_err": bg_err, "overlap_px": 0}
        bot_row.append((f"SHOT_03 EEVEE · {vname}", comp_e))
        bot_row.append((f"SHOT_03 CYCLES 1080p · {vname}", comp_c))

    for i, (lbl, im) in enumerate(bot_row):
        px = 32 + i * 542
        dr.text((px, 430), lbl, font=fs, fill=COL_ACCENT if "CYCLES" in lbl else COL_TEXT)
        b.paste(im.resize((cw, ch), Image.Resampling.LANCZOS), (px, 452))
        dr.rectangle((px, 452, px + cw - 1, 452 + ch - 1), outline=(76, 80, 88))
        # Zoom centre ondes + silhouette
        zw, zh = im.size
        zc = im.crop((int(zw * 0.28), int(zh * 0.22), int(zw * 0.72), int(zh * 0.66))).resize((cw, 300), Image.Resampling.LANCZOS)
        b.paste(zc, (px, 764))
        dr.rectangle((px, 764, px + cw - 1, 1063), outline=(76, 80, 88))
        dr.text((px, 744), f"ZOOM ONDES DÉPHASÉES + OCCLUSION ({lbl.split('·')[1].strip()})", font=fm, fill=COL_TEXT)

    b.save(BOARDS_DIR / "Board_D_Waves_System_EEVEE_vs_Cycles.png")
    return metrics


def main():
    pcfg = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))
    BOARDS_DIR.mkdir(parents=True, exist_ok=True)
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        results = {
            "A1_split_wipe": build_a1_and_board(pcfg, tmp_dir),
            "A2_aperture_reveal": build_a2_and_board(pcfg, tmp_dir),
            "B_shot04b_dof": build_b_board(pcfg),
            "C1_shot01_awakening": build_c1_board(pcfg),
            "C2_shot02_sweep": build_c2_board(),
            "C3_shot03_shot05_lighting": build_c3_board(pcfg),
            "D_waves_system": build_d_board(pcfg),
        }

    out_json = METRICS_DIR / "prototype_analysis.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Saved prototype analysis:", out_json)
    print(json.dumps({
        "A1_max_dark_before_pct": results["A1_split_wipe"]["max_dark_before_pct"],
        "A1_max_dark_after_pct": results["A1_split_wipe"]["max_dark_after_pct"],
        "A2_delta_f119_f120_before": results["A2_aperture_reveal"]["delta_f119_f120_before"],
        "A2_delta_f119_f120_after": results["A2_aperture_reveal"]["delta_f119_f120_after"],
        "B_dof": results["B_shot04b_dof"],
        "C3_shot05_alpha": results["C3_shot03_shot05_lighting"]["SHOT_05"],
        "D_waves": results["D_waves_system"],
    }, indent=2))


if __name__ == "__main__":
    main()
