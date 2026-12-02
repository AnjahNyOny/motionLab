#!/usr/bin/env python3
"""
Mission 13A-R4 — Évaluation objective et planches comparatives des deux micro-contrôles Cycles 1080p :
  - Board_R4_01_MicroControl_SHOT02_Silicone_1080p.png (M13A Ref vs R2 Proto vs R4 D7)
  - Board_R4_02_MicroControl_SHOT05_ShadowFloor_1080p.png (M12.1 Ref vs R2 Rejeté 380mm vs R4 D8 1200mm + fondu alpha)
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib_r4 as rpl  # noqa: E402

LAB_ROOT = rpl.LAB_ROOT
R4_DIR = rpl.R4_DIR
MC_DIR = R4_DIR / "Renders/Micro_Controls_Cycles_1080p"
BOARDS_DIR = R4_DIR / "Boards"
METRICS_DIR = R4_DIR / "Metrics"
M13AR2_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes"
M12_1_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev"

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


def comp_over_hex(fg_rgba: Path, bg_hex: str, out_png: Path) -> Image.Image:
    hex_raw = bg_hex.lstrip("#")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"color=c=0x{hex_raw}:s=1920x1080:d=0.04,format=rgb24",
            "-i", str(fg_rgba),
            "-filter_complex", "[0:v][1:v]overlay=0:0:format=rgb",
            "-frames:v", "1", str(out_png),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return Image.open(out_png).convert("RGB")


def apply_d8_fade_ffmpeg(fg_rgba: Path, x0_norm: float, x1_norm: float, out_rgba: Path) -> Image.Image:
    dx_norm = x1_norm - x0_norm
    expr = (
        f"if(lte(X,{x0_norm:.4f}*W),alpha(X,Y),"
        f"if(gte(X,{x1_norm:.4f}*W),0,"
        f"alpha(X,Y)*0.5*(1+cos(PI*(X-{x0_norm:.4f}*W)/({dx_norm:.4f}*W)))))"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(fg_rgba),
            "-vf", f"format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{expr}'",
            "-frames:v", "1", str(out_rgba),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return Image.open(out_rgba).convert("RGBA")


def lum_stats_mask(im_rgb: Image.Image, mask_bool: np.ndarray) -> dict:
    arr = np.asarray(im_rgb, dtype=np.float32)
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    vals = lum[mask_bool]
    return {
        "pixels": int(vals.size),
        "mean": round(float(vals.mean()), 2),
        "median": round(float(np.median(vals)), 2),
        "p90": round(float(np.percentile(vals, 90)), 2),
        "max": round(float(vals.max()), 2),
    }


def evaluate_shot02(preset: dict, tmp_dir: Path) -> dict:
    dark_hex = preset["shots"]["SHOT_02"]["comp_bg_hex"]
    ref_im = Image.open(M13AR2_DIR / "Renders/Cycles_1080p/Family_C2_SHOT02/SHOT_02_Ref_f090.png").convert("RGB")
    r2_im = comp_over_hex(M13AR2_DIR / "Renders/Cycles_1080p/Family_C2_SHOT02/SHOT_02_Proto_f090.png", "#16181C", tmp_dir / "s02_r2_comp.png")
    r4_rgba_path = MC_DIR / "SHOT_02_r4_cycles_1080p_f090.png"
    r4_im = comp_over_hex(r4_rgba_path, dark_hex, tmp_dir / "s02_r4_comp.png")

    tip_mask = np.asarray(Image.open(MC_DIR / "SHOT_02_mask_tip_f090.png").convert("RGBA"))[..., 3] > 200
    body_mask = (np.asarray(Image.open(MC_DIR / "SHOT_02_mask_body_f090.png").convert("RGBA"))[..., 3] > 200) & (~tip_mask)

    metrics = {
        "M13A_Ref": {"tip": lum_stats_mask(ref_im, tip_mask), "body": lum_stats_mask(ref_im, body_mask)},
        "R2_Proto": {"tip": lum_stats_mask(r2_im, tip_mask), "body": lum_stats_mask(r2_im, body_mask)},
        "R4_D7": {"tip": lum_stats_mask(r4_im, tip_mask), "body": lum_stats_mask(r4_im, body_mask)},
    }
    r4_tip = metrics["R4_D7"]["tip"]
    r4_body = metrics["R4_D7"]["body"]
    # Vérifier le fond #0B0C0F aux coins
    r4_arr = np.asarray(r4_im, dtype=np.int16)
    bg_err = int(np.max(np.abs(r4_arr[10:60, 10:60] - np.array([11, 12, 15], dtype=np.int16))))
    metrics["R4_D7"]["bg_0B0C0F_max_err"] = bg_err
    metrics["D7_pass"] = (125.0 <= r4_tip["mean"] <= 180.0) and (r4_body["p90"] >= 200.0) and (bg_err == 0)

    # Planche comparative
    b = Image.new("RGB", (2200, 1140), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 14, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 20), "MICRO-CONTRÔLE #1 (D7) — SHOT_02 f090 CYCLES 1080p : EMBout SILICONE & FOND #0B0C0F", font=ft, fill=COL_TEXT)
    dr.text(
        (32, 56),
        (
            f"Embout silicone (tip_mean) : M13A Ref={metrics['M13A_Ref']['tip']['mean']} | "
            f"R2 Proto={metrics['R2_Proto']['tip']['mean']} | R4 D7={r4_tip['mean']} (p90={r4_tip['p90']}) | "
            f"Titane R4 p90={r4_body['p90']} | Fond #0B0C0F err={bg_err}"
        ),
        font=fs,
        fill=COL_ACCENT,
    )

    cw, ch = 680, 383
    for idx, (lbl, im, key, is_r4) in enumerate([
        ("AVANT · M13A Ref (RGB #16181C)", ref_im, "M13A_Ref", False),
        ("R2 Proto (Sweep 34° sans drapeau)", r2_im, "R2_Proto", False),
        ("APRÈS · R4 D7 (Flag_Tip_Shield + #0B0C0F)", r4_im, "R4_D7", True),
    ]):
        px = 32 + idx * 720
        dr.text((px, 96), lbl, font=fs, fill=COL_ACCENT if is_r4 else COL_TEXT)
        b.paste(im.resize((cw, ch), Image.Resampling.LANCZOS), (px, 122))
        dr.rectangle((px, 122, px + cw - 1, 122 + ch - 1), outline=COL_ACCENT if is_r4 else (76, 80, 88), width=2)
        z = im.crop((600, 170, 1250, 620)).resize((cw, 470), Image.Resampling.LANCZOS)
        b.paste(z, (px, 536))
        dr.rectangle((px, 536, px + cw - 1, 1005), outline=(76, 80, 88))
        st = metrics[key]
        dr.text((px, 1020), f"Tip mean={st['tip']['mean']} p90={st['tip']['p90']} | Body mean={st['body']['mean']} p90={st['body']['p90']}", font=fm, fill=COL_ACCENT if is_r4 else COL_TEXT)

    b.save(BOARDS_DIR / "Board_R4_01_MicroControl_SHOT02_Silicone_1080p.png")
    return metrics


def evaluate_shot05(preset: dict, tmp_dir: Path) -> dict:
    fade_cfg = preset["shots"]["SHOT_05"]["per_profile_overrides"]["CYCLES"]["shadow_alpha_fade"]
    x0_n, x1_n = float(fade_cfg["x0_norm"]), float(fade_cfg["x1_norm"])

    raw_r4_path = MC_DIR / "SHOT_05_r4_cycles_1080p_f285.png"
    faded_r4_path = MC_DIR / "SHOT_05_r4_cycles_1080p_f285_faded.png"
    raw_im = Image.open(raw_r4_path).convert("RGBA")
    faded_im = apply_d8_fade_ffmpeg(raw_r4_path, x0_n, x1_n, faded_r4_path)

    # Vérifier 0 pixel rogné sur l'écouteur via SHOT_05_mask_earbud_f285.png
    eb_mask = np.asarray(Image.open(MC_DIR / "SHOT_05_mask_earbud_f285.png").convert("RGBA"))[..., 3] > 0
    raw_arr = np.asarray(raw_im)
    faded_arr = np.asarray(faded_im)
    clipped_px = int(np.sum(eb_mask & (raw_arr[..., 3] != faded_arr[..., 3])))

    eb_y, eb_x = np.where(eb_mask)
    eb_xmax = int(eb_x.max())

    # Alpha sous NOVA ONE. (x >= 960 = 50% W, y >= 450)
    a_raw = raw_arr[..., 3]
    a_fad = faded_arr[..., 3]
    logo_max_raw = int(a_raw[450:1080, 960:1920].max())
    logo_max_fad = int(a_fad[450:1080, 960:1920].max())
    contact_shadow_max_a = int(a_fad[820:1050, 500:830].max())

    # Compositing final 1080p avec onde D1_sober + NOVA ONE. pour contrôle visuel exact
    comp_cfg = preset["global"]["compositing"]
    w, h = 1920, 1080
    cx, cy, r = w * 0.279, h * 0.352, h * 0.255
    tx, ty, fs_svg = w * 0.50, h * 0.53, h * 0.105
    svg_txt = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{comp_cfg["accent_hex"]}" stroke-width="2.20" stroke-opacity="0.90"/>'
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r * 1.24:.2f}" fill="none" stroke="{comp_cfg["stone_ring_light_hex"]}" stroke-width="1.80" stroke-opacity="0.72"/>'
        f'<text x="{tx:.2f}" y="{ty:.2f}" font-family="Helvetica Neue, Helvetica, sans-serif" font-size="{fs_svg:.2f}" font-weight="700" fill="{comp_cfg["ink_hex"]}">NOVA ONE</text>'
        f'<circle cx="{tx + fs_svg * 5.36:.2f}" cy="{ty - fs_svg * 0.09:.2f}" r="{fs_svg * 0.108:.2f}" fill="{comp_cfg["accent_hex"]}"/>'
        f'</svg>'
    )
    svg_p = tmp_dir / "s05_1080.svg"
    png2d_p = tmp_dir / "s05_1080_2d.png"
    svg_p.write_text(svg_txt, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-o", str(png2d_p), str(svg_p)], check=True)
    im2d = Image.open(png2d_p).convert("RGBA")

    # Comparer M12.1 Ref, R2 Rejeté (380mm), R4 Raw (1200mm), R4 Faded (1200mm + fondu alpha)
    m12_raw = Image.open(M12_1_DIR / "Renders/Cycles_1080p/SHOT_05/SHOT_05_f014.png").convert("RGBA")
    r2_380_raw = Image.open(M13AR2_DIR / "Renders/Cycles_1080p/Family_C3_Lighting/SHOT_05_Proto_w0.62_f285.png").convert("RGBA")

    def comp_s05(fg_im: Image.Image) -> Image.Image:
        c = Image.new("RGBA", (w, h), (234, 228, 220, 255))
        c = Image.alpha_composite(c, im2d)
        c = Image.alpha_composite(c, fg_im)
        return c.convert("RGB")

    im_m12 = comp_s05(m12_raw)
    im_r2 = comp_s05(r2_380_raw)
    im_r4_faded = comp_s05(faded_im)

    # Pureté #EAE4DC sous NOVA ONE. (x >= 1000, y >= 650, hors texte/ondes)
    arr_r4 = np.asarray(im_r4_faded, dtype=np.int16)
    a2d = np.asarray(im2d)[..., 3]
    pure_zone = (a2d[650:1080, 1000:1920] == 0) & (a_fad[650:1080, 1000:1920] == 0)
    bg_err = int(np.max(np.abs(arr_r4[650:1080, 1000:1920][pure_zone] - np.array([234, 228, 220], dtype=np.int16))))

    metrics = {
        "earbud_xmax_px": eb_xmax,
        "fade_x0_px": round(x0_n * w, 1),
        "fade_x1_px": round(x1_n * w, 1),
        "earbud_clipped_px": clipped_px,
        "logo_zone_max_alpha_raw_1200mm": logo_max_raw,
        "logo_zone_max_alpha_faded": logo_max_fad,
        "contact_shadow_max_alpha": contact_shadow_max_a,
        "bg_pure_EAE4DC_max_err": bg_err,
        "D8_pass": (clipped_px == 0) and (logo_max_fad == 0) and (bg_err == 0) and (contact_shadow_max_a >= 40),
    }

    b = Image.new("RGB", (2200, 1140), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 25)
    fs = load_font(True, 14, mono=True)
    fm = load_font(False, 12, mono=True)
    dr.text((32, 20), "MICRO-CONTRÔLE #2 (D8) — SHOT_05 f285 CYCLES 1080p : SHADOW_FLOOR 1200mm + FONDU ALPHA", font=ft, fill=COL_TEXT)
    dr.text(
        (32, 56),
        (
            f"earbud_xmax={eb_xmax}px < fade_x0={metrics['fade_x0_px']}px | clipped_px={clipped_px} | "
            f"alpha_logo raw={logo_max_raw} -> faded={logo_max_fad} | ombre_contact={contact_shadow_max_a}/255 | err_EAE4DC={bg_err}"
        ),
        font=fs,
        fill=COL_ACCENT,
    )

    cw, ch = 680, 383
    for idx, (lbl, im, is_r4) in enumerate([
        ("M12.1 Ref (1200mm sans fondu · alpha_logo=72)", im_m12, False),
        ("R2 Rejeté (380mm · coupure droite dans logo)", im_r2, False),
        ("APRÈS · R4 D8 (1200mm + fondu 44.5%..50% W)", im_r4_faded, True),
    ]):
        px = 32 + idx * 720
        dr.text((px, 96), lbl, font=fs, fill=COL_ACCENT if is_r4 else COL_TEXT)
        b.paste(im.resize((cw, ch), Image.Resampling.LANCZOS), (px, 122))
        dr.rectangle((px, 122, px + cw - 1, 122 + ch - 1), outline=COL_ACCENT if is_r4 else (76, 80, 88), width=2)
        # Zoom bas-droite / transition ombre -> NOVA ONE.
        z = im.crop((680, 440, 1680, 1040)).resize((cw, 450), Image.Resampling.LANCZOS)
        b.paste(z, (px, 536))
        dr.rectangle((px, 536, px + cw - 1, 985), outline=(76, 80, 88))
        dr.text((px, 1000), "Zoom jonction ombre de contact -> zone NOVA ONE.", font=fm, fill=COL_ACCENT if is_r4 else COL_TEXT)

    b.save(BOARDS_DIR / "Board_R4_02_MicroControl_SHOT05_ShadowFloor_1080p.png")
    return metrics


def main():
    preset = rpl.load_preset()
    BOARDS_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        res = {
            "SHOT_02_D7": evaluate_shot02(preset, tmp_dir),
            "SHOT_05_D8": evaluate_shot05(preset, tmp_dir),
        }
    out = METRICS_DIR / "micro_controls_evaluation.json"
    out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    if not (res["SHOT_02_D7"]["D7_pass"] and res["SHOT_05_D8"]["D8_pass"]):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
