#!/usr/bin/env python3
"""
Mission 13A — Contrôles intermédiaires :
  1. Reproductibilité du preset maître vs M12.1 (SHOT_02 f009 1080p en lecture seule sur scène M12).
  2. Contrôle cadrage & éclairage SHOT_01 (f000, f015, f042, f059 en EEVEE 540p) + mesure centre tête.
  3. Contrôle compositing RGBA SHOT_03 (f156 en EEVEE 540p + 1 image Cycles 1080p, f120 EEVEE 540p) :
     - ondes 2D + 'Sound, sculpted.' strictement derrière les écouteurs ;
     - fond final exact #EAE4DC (234, 228, 220) ;
     - aucune frange ni contamination alpha sur les silhouettes titane/silicone.

Modes :
  --mode blender : exécute les rendus de contrôle (hors sandbox pour Blender 5.1.0)
  --mode analyze : exécute les comparaisons pixel/PSNR, compositing RGBA et planches PNG (dans sandbox)
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib as rpl  # noqa: E402

LAB_ROOT = rpl.LAB_ROOT
M13A_DIR = rpl.M13A_DIR
CTRL_RENDERS = M13A_DIR / "Renders/Controls"
BOARDS_DIR = M13A_DIR / "Boards"
METRICS_DIR = M13A_DIR / "Metrics"

M12_SHOT02_BLEND = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scenes/NOVA_ONE_SHOT_02.blend"
M12_1_SHOT02_REF = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Renders/Cycles_1080p/SHOT_02/SHOT_02_f009.png"


def run_blender_controls() -> None:
    import bpy

    preset = rpl.load_preset()
    CTRL_RENDERS.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    render_log = {}

    # 1. Reproductibilité M12 SHOT_02 f009 1080p (lecture seule stricte sur scène M12)
    bpy.ops.wm.open_mainfile(filepath=str(M12_SHOT02_BLEND))
    sc = bpy.context.scene
    rpl.apply_preset_to_scene(sc, "SHOT_02", "master_cycles_1080p", preset=preset, apply_frame_range=False)
    rpl.verify_scene_against_preset(sc, "SHOT_02", "master_cycles_1080p", preset=preset, check_frame_range=False, strict=True)
    sc.frame_set(9)
    repro_path = CTRL_RENDERS / "repro_SHOT_02_f009_1080p.png"
    sc.render.filepath = str(repro_path)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    render_log["repro_SHOT_02_f009_1080p_s"] = round(time.perf_counter() - t0, 3)

    # 2. Contrôles SHOT_01 (f000, f015, f042, f059 en EEVEE 540p)
    s01_blend = M13A_DIR / preset["shots"]["SHOT_01"]["blend_file"]
    bpy.ops.wm.open_mainfile(filepath=str(s01_blend))
    sc = bpy.context.scene
    rpl.apply_preset_to_scene(sc, "SHOT_01", "preview_eevee_540p", preset=preset)
    rpl.verify_scene_against_preset(sc, "SHOT_01", "preview_eevee_540p", preset=preset, strict=True)
    s01_dir = CTRL_RENDERS / "SHOT_01"
    s01_dir.mkdir(parents=True, exist_ok=True)
    for gf in (0, 15, 42, 59):
        lf = rpl.global_to_local(preset, "SHOT_01", gf)
        sc.frame_set(lf)
        sc.render.filepath = str(s01_dir / f"SHOT_01_ctrl_f{gf:03d}.png")
        bpy.ops.render.render(write_still=True)

    # 3. Contrôles SHOT_03 : EEVEE 540p (f120, f156) + 1 image diagnostic Cycles 1080p (f156)
    s03_blend = M13A_DIR / preset["shots"]["SHOT_03"]["blend_file"]
    bpy.ops.wm.open_mainfile(filepath=str(s03_blend))
    sc = bpy.context.scene
    rpl.apply_preset_to_scene(sc, "SHOT_03", "preview_eevee_540p", preset=preset)
    rpl.verify_scene_against_preset(sc, "SHOT_03", "preview_eevee_540p", preset=preset, strict=True)
    s03_dir = CTRL_RENDERS / "SHOT_03"
    s03_dir.mkdir(parents=True, exist_ok=True)
    for gf in (120, 156):
        lf = rpl.global_to_local(preset, "SHOT_03", gf)
        sc.frame_set(lf)
        sc.render.filepath = str(s03_dir / f"SHOT_03_ctrl_eevee_540p_f{gf:03d}.png")
        bpy.ops.render.render(write_still=True)

    # 1 image unique Cycles 1080p RGBA pour valider l'absence de frange sur alpha Cycles
    rpl.apply_preset_to_scene(sc, "SHOT_03", "master_cycles_1080p", preset=preset)
    rpl.verify_scene_against_preset(sc, "SHOT_03", "master_cycles_1080p", preset=preset, strict=True)
    lf156 = rpl.global_to_local(preset, "SHOT_03", 156)
    sc.frame_set(lf156)
    sc.render.filepath = str(s03_dir / "SHOT_03_ctrl_cycles_1080p_f156.png")
    t1 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    render_log["SHOT_03_f156_cycles_1080p_s"] = round(time.perf_counter() - t1, 3)

    (METRICS_DIR / "controls_render_timings.json").write_text(json.dumps(render_log, indent=2), encoding="utf-8")
    print("Blender control renders complete:", json.dumps(render_log))


def ensure_rgba(png_path: Path) -> None:
    from PIL import Image

    with Image.open(png_path) as im:
        if im.mode != "RGBA":
            im.convert("RGBA").save(png_path)


def build_shot03_test_svg(w: int, h: int, u_waves: float = 1.0, u_txt: float = 1.0) -> str:
    sw = max(1.3, 1.8 * (h / 720.0))
    cx, cy = w * 0.50, h * 0.44
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for idx, (mult, col, op) in enumerate([
        (0.16, "#C98A54", 0.88),
        (0.25, "#C4BCB0", 0.72),
        (0.34, "#C4BCB0", 0.48),
    ]):
        rad = h * mult * (0.6 + 0.4 * u_waves)
        parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rad:.2f}" fill="none" stroke="{col}" '
            f'stroke-width="{sw * (1.25 if idx == 0 else 0.85):.2f}" stroke-opacity="{op * (0.35 + 0.65 * u_waves):.3f}"/>'
        )
    fs = h * 0.044
    ty = h * 0.835 + (1.0 - u_txt) * (h * 0.025)
    parts.append(
        f'<text x="{w * 0.50:.2f}" y="{ty:.2f}" text-anchor="middle" '
        f'font-family="Helvetica Neue, Helvetica, sans-serif" font-size="{fs:.2f}" '
        f'font-weight="400" fill="#1A1C20" fill-opacity="{u_txt:.3f}">Sound, sculpted.</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def analyze_controls() -> None:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    BOARDS_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Comparaison reproductibilité SHOT_02 f009 1080p vs M12.1
    repro_p = CTRL_RENDERS / "repro_SHOT_02_f009_1080p.png"
    ref_im = np.asarray(Image.open(M12_1_SHOT02_REF).convert("RGB"), dtype=np.float32)
    rep_im = np.asarray(Image.open(repro_p).convert("RGB"), dtype=np.float32)
    diff = np.abs(ref_im - rep_im)
    mae = float(np.mean(diff))
    mse = float(np.mean((ref_im - rep_im) ** 2))
    psnr = 99.99 if mse == 0.0 else float(10.0 * math.log10((255.0 ** 2) / mse))
    repro_metrics = {
        "reference_file": str(M12_1_SHOT02_REF),
        "reproduced_file": str(repro_p),
        "resolution_match": list(ref_im.shape[:2]) == list(rep_im.shape[:2]),
        "mae_rgb_0_255": round(mae, 4),
        "max_abs_diff": int(np.max(diff)),
        "psnr_db": round(psnr, 2),
        "reproducible_pass": (list(ref_im.shape[:2]) == list(rep_im.shape[:2])) and psnr >= 40.0,
    }
    (METRICS_DIR / "preset_reproducibility_check.json").write_text(json.dumps(repro_metrics, indent=2), encoding="utf-8")

    # 2. Analyse cadrage SHOT_01 + planche contrôle SHOT_01
    s01_dir = CTRL_RENDERS / "SHOT_01"
    f042_im = Image.open(s01_dir / "SHOT_01_ctrl_f042.png").convert("RGB")
    arr01 = np.asarray(f042_im, dtype=np.float32)
    bg01 = arr01[4, 4]
    # Masque produit (luminance nettement au-dessus du fond sombre rendu)
    fg_mask = np.max(np.abs(arr01 - bg01), axis=2) > 8.0
    ys, xs = np.where(fg_mask)
    y_min, y_max = int(ys.min()), int(ys.max())
    x_min, x_max = int(xs.min()), int(xs.max())
    h01, w01 = arr01.shape[:2]
    height_pct = round((y_max - y_min + 1) / float(h01) * 100.0, 2)
    # Tête acoustique = tiers supérieur du profil (centre géométrique de la sphère haute)
    head_y_end = y_min + int(0.36 * (y_max - y_min))
    head_mask = fg_mask.copy()
    head_mask[head_y_end:, :] = False
    hys, hxs = np.where(head_mask)
    head_cx_norm = round(float(np.mean(hxs)) / w01, 4)
    head_cy_norm = round(float(np.mean(hys)) / h01, 4)

    # Planche SHOT_01_Control_Board.png
    f_lbl = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 14)
    f_title = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 24, index=1)
    b01 = Image.new("RGB", (2000, 740), (20, 22, 26))
    d01 = ImageDraw.Draw(b01)
    d01.text((32, 22), "CONTRÔLE INTERMÉDIAIRE SHOT_01 — PROFIL ORTHO +X (EEVEE 540p)", font=f_title, fill=(238, 234, 228))
    d01.text((32, 58), f"Cadrage f042 : hauteur produit = {height_pct}% H | centre tête mesuré = ({head_cx_norm}, {head_cy_norm})", font=f_lbl, fill=(201, 138, 84))
    for idx, gf in enumerate((0, 15, 42, 59)):
        im = Image.open(s01_dir / f"SHOT_01_ctrl_f{gf:03d}.png").resize((460, 259), Image.Resampling.LANCZOS)
        px = 32 + idx * 484
        py = 110
        b01.paste(im, (px, py))
        d01.rectangle((px, py, px + 459, py + 258), outline=(76, 80, 88))
        d01.text((px, py + 268), f"SHOT_01 f{gf:03d} ({gf / 24.0:.2f}s)", font=f_lbl, fill=(228, 224, 218))
    # Grand zoom sur f042 en bas avec repère centre tête
    z01 = f042_im.copy()
    dz01 = ImageDraw.Draw(z01)
    cx_px, cy_px = int(head_cx_norm * w01), int(head_cy_norm * h01)
    r_px = int(h01 * 0.20)
    dz01.ellipse((cx_px - r_px, cy_px - r_px, cx_px + r_px, cy_px + r_px), outline=(201, 138, 84), width=2)
    b01.paste(z01.resize((580, 326), Image.Resampling.LANCZOS), (32, 396))
    d01.text((640, 420), f"BBox produit f042 (960x540) : X=[{x_min}..{x_max}], Y=[{y_min}..{y_max}]", font=f_lbl, fill=(228, 224, 218))
    d01.text((640, 450), f"Hauteur relative : {height_pct}% H (cible storyboard ~68% H)", font=f_lbl, fill=(201, 138, 84))
    d01.text((640, 480), f"Centre tête mesuré pour ondes 2D : ({head_cx_norm}, {head_cy_norm})", font=f_lbl, fill=(228, 224, 218))
    b01.save(BOARDS_DIR / "SHOT_01_Control_Board.png")

    # 3. Analyse compositing RGBA SHOT_03 (1080p Cycles + 540p EEVEE) via FFmpeg
    s03_dir = CTRL_RENDERS / "SHOT_03"
    svg_540 = s03_dir / "test_2d_540p.svg"
    png_540 = s03_dir / "test_2d_540p.png"
    svg_1080 = s03_dir / "test_2d_1080p.svg"
    png_1080 = s03_dir / "test_2d_1080p.png"
    svg_540.write_text(build_shot03_test_svg(960, 540), encoding="utf-8")
    svg_1080.write_text(build_shot03_test_svg(1920, 1080), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-o", str(png_540), str(svg_540)], check=True)
    subprocess.run(["rsvg-convert", "-o", str(png_1080), str(svg_1080)], check=True)
    ensure_rgba(png_540)
    ensure_rgba(png_1080)

    comp_540 = s03_dir / "SHOT_03_comp_eevee_540p_f156.png"
    comp_1080 = s03_dir / "SHOT_03_comp_cycles_1080p_f156.png"
    for res_str, p2d, p3d, out_p in (
        ("960x540", png_540, s03_dir / "SHOT_03_ctrl_eevee_540p_f156.png", comp_540),
        ("1920x1080", png_1080, s03_dir / "SHOT_03_ctrl_cycles_1080p_f156.png", comp_1080),
    ):
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", f"color=c=0xEAE4DC:s={res_str}:r=24,format=rgb24",
                "-i", str(p2d),
                "-i", str(p3d),
                "-filter_complex", "[0:v][1:v]overlay=0:0:format=rgb[b];[b][2:v]overlay=0:0:format=rgb[out]",
                "-map", "[out]", "-frames:v", "1", str(out_p),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    # Vérifications programmatiques strictes sur Cycles 1080p f156
    arr_3d = np.asarray(Image.open(s03_dir / "SHOT_03_ctrl_cycles_1080p_f156.png").convert("RGBA"))
    arr_2d = np.asarray(Image.open(png_1080).convert("RGBA"))
    arr_comp = np.asarray(Image.open(comp_1080).convert("RGB"))

    alpha_3d = arr_3d[..., 3]
    alpha_2d = arr_2d[..., 3]
    pure_bg_mask = (alpha_3d == 0) & (alpha_2d == 0)
    bg_target = np.array([234, 228, 220], dtype=np.int16)
    bg_diff = np.abs(arr_comp[pure_bg_mask].astype(np.int16) - bg_target)
    bg_max_err = int(bg_diff.max()) if pure_bg_mask.any() else -1

    # Ondes derrière les écouteurs : là où alpha_3d == 255 et alpha_2d > 0, le pixel final doit égaler arr_3d RGB
    occluded_mask = (alpha_3d == 255) & (alpha_2d > 0)
    occluded_max_err = int(np.max(np.abs(arr_comp[occluded_mask].astype(np.int16) - arr_3d[occluded_mask][..., :3].astype(np.int16)))) if occluded_mask.any() else 0

    # Franges sur bordure semi-transparente (0 < alpha_3d < 255)
    edge_mask = (alpha_3d > 0) & (alpha_3d < 255)
    edge_rgb = arr_comp[edge_mask].astype(np.float32)
    edge_lum = 0.299 * edge_rgb[:, 0] + 0.587 * edge_rgb[:, 1] + 0.114 * edge_rgb[:, 2]
    # Vérifier les pixels de bordure très sombres (halo noir < 25 alors que fond=229 et silicone >= 35)
    dark_halo_px = int(np.sum(edge_lum < 25.0))
    # Position verticale des écouteurs en 1080p
    ys3, xs3 = np.where(alpha_3d > 128)
    y3_min_pct = round(float(ys3.min()) / 1080.0 * 100.0, 2)
    y3_max_pct = round(float(ys3.max()) / 1080.0 * 100.0, 2)
    center3_y_pct = round((y3_min_pct + y3_max_pct) / 2.0, 2)

    shot03_metrics = {
        "cycles_1080p_f156": {
            "pure_bg_pixels": int(np.sum(pure_bg_mask)),
            "bg_exact_EAE4DC_max_err": bg_max_err,
            "wave_occluded_pixels": int(np.sum(occluded_mask)),
            "wave_occluded_max_err": occluded_max_err,
            "edge_pixels_0_lt_a_lt_255": int(np.sum(edge_mask)),
            "edge_lum_min": round(float(edge_lum.min()), 2),
            "edge_lum_mean": round(float(edge_lum.mean()), 2),
            "dark_halo_pixels_lt25": dark_halo_px,
            "earbud_vertical_span_pct": [y3_min_pct, y3_max_pct],
            "earbud_vertical_center_pct": center3_y_pct,
            "rgba_compositing_pass": (bg_max_err == 0 and occluded_max_err == 0 and dark_halo_px == 0),
        }
    }

    # Planche SHOT_03_RGBA_Compositing_Control.png (2200x1240)
    b03 = Image.new("RGB", (2200, 1240), (20, 22, 26))
    d03 = ImageDraw.Draw(b03)
    d03.text((32, 22), "CONTRÔLE COMPOSITING RGBA SHOT_03 (f156) — ONDES DERRIÈRE DUO + FOND #EAE4DC", font=f_title, fill=(238, 234, 228))
    d03.text(
        (32, 58),
        f"bg_max_err={bg_max_err} (#EAE4DC exact) | occluded_max_err={occluded_max_err} | edge_lum_min={shot03_metrics['cycles_1080p_f156']['edge_lum_min']} | dark_halo_px={dark_halo_px} | Y=[{y3_min_pct}%..{y3_max_pct}%]",
        font=f_lbl,
        fill=(201, 138, 84),
    )

    im_c1080 = Image.open(comp_1080).convert("RGB")
    im_c540 = Image.open(comp_540).convert("RGB")
    im_alpha = Image.fromarray(alpha_3d, mode="L").convert("RGB")

    b03.paste(im_c1080.resize((680, 383), Image.Resampling.LANCZOS), (32, 108))
    d03.text((32, 90), "CYCLES 1080p COMPOSITÉ (f156)", font=f_lbl, fill=(201, 138, 84))
    b03.paste(im_c540.resize((680, 383), Image.Resampling.LANCZOS), (750, 108))
    d03.text((750, 90), "EEVEE 540p COMPOSITÉ (f156)", font=f_lbl, fill=(228, 224, 218))
    b03.paste(im_alpha.resize((680, 383), Image.Resampling.LANCZOS), (1468, 108))
    d03.text((1468, 90), "MATTE ALPHA 3D BRUTE (CYCLES 1080p)", font=f_lbl, fill=(228, 224, 218))

    # 3 zooms 4x sur les zones critiques 1080p (bord titane, bord silicone fumé, intersection onde 2D)
    z_ti = im_c1080.crop((410, 220, 580, 360)).resize((680, 560), Image.Resampling.NEAREST)
    z_sil = im_c1080.crop((610, 290, 780, 430)).resize((680, 560), Image.Resampling.NEAREST)
    z_wave = im_c1080.crop((1240, 220, 1450, 395)).resize((680, 560), Image.Resampling.NEAREST)
    for idx, (lbl, zim) in enumerate([
        ("ZOOM BORD TITANE & ONDE DERRIÈRE (L)", z_ti),
        ("ZOOM SILICONE FUMÉ SUR #EAE4DC (L)", z_sil),
        ("ZOOM BORD TITANE & ONDE DERRIÈRE (R)", z_wave),
    ]):
        px = 32 + idx * 718
        py = 560
        b03.paste(zim, (px, py))
        d03.rectangle((px, py, px + 679, py + 559), outline=(76, 80, 88))
        d03.text((px, py - 22), lbl, font=f_lbl, fill=(228, 224, 218))

    b03.save(BOARDS_DIR / "SHOT_03_RGBA_Compositing_Control.png")

    ctrl_summary = {
        "reproducibility": repro_metrics,
        "shot01": {
            "f042_height_pct": height_pct,
            "bbox_540p": [x_min, y_min, x_max, y_max],
            "head_center_norm": [head_cx_norm, head_cy_norm],
        },
        "shot03": shot03_metrics,
    }
    (METRICS_DIR / "shot01_shot03_controls.json").write_text(json.dumps(ctrl_summary, indent=2), encoding="utf-8")
    print(json.dumps(ctrl_summary, indent=2))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["blender", "analyze"])
    args = ap.parse_args(argv)
    if args.mode == "blender":
        run_blender_controls()
    else:
        analyze_controls()


if __name__ == "__main__":
    main()
