#!/usr/bin/env python3
"""
Mission 09 — Construction des 4 planches visuelles de Direction Artistique NOVA ONE.

Entrées (lecture seule) :
  - 5 concepts IA générés (.jpg) convertis en PNG dans Moodboards/Concepts_IA/
  - Rendus Greybox réels existants (v006 Variant B & v007) pour les 4 études tonales/graphiques 2D

Sorties (exclusivement dans Mission_09_Art_Direction/Moodboards/) :
  - Moodboard_A_Sculptural_Monolith.png (2400x1600)
  - Moodboard_B_Tactile_Daylight_Atelier.png (2400x1600)
  - Moodboard_C_Kinetic_Acoustic_Lab.png (2400x1600)
  - Comparison_Board_A_B_C.png (2400x1500)
"""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Chemins
# ---------------------------------------------------------------------------
LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
MISSION_DIR = LAB_ROOT / "Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction"
CONCEPTS_DIR = MISSION_DIR / "Moodboards/Concepts_IA"
MOODBOARDS_DIR = MISSION_DIR / "Moodboards"

ARTIFACT_DIR = Path("/Users/mac/.gemini/antigravity/brain/74677c0f-143c-4f21-b30d-ebe3be7abb3d")
IA_SOURCES = {
    "A1_hero_monolith.png": ARTIFACT_DIR / "a1_hero_monolith_1796181528690.jpg",
    "A2_macro_material_sweep.png": ARTIFACT_DIR / "a2_macro_material_sweep_1796181536332.jpg",
    "B1_hero_daylight_travertine.png": ARTIFACT_DIR / "b1_hero_daylight_travertine_1796181531635.jpg",
    "B2_macro_ceramic_silicone.png": ARTIFACT_DIR / "b2_macro_ceramic_silicone_1796181539185.jpg",
    "C1_hero_kinetic_swiss.png": ARTIFACT_DIR / "c1_hero_kinetic_swiss_1796181532535.jpg",
}

GREYBOX_V007_CASE = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Renders/14_case_open_earbuds.png"
GREYBOX_V006_ORTHO = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Renders/Variant_B/03_ortho_profile.png"

# ---------------------------------------------------------------------------
# Utilitaires Polices & Texte
# ---------------------------------------------------------------------------
_FONT_CACHE = {}


def load_ttc_font(path: str, style_keywords: list[str], size: int) -> ImageFont.FreeTypeFont:
    """Charge une police macOS (.ttf/.ttc) en inspectant .getname() pour éviter les index fragiles."""
    key = (path, tuple(style_keywords), size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    p = Path(path)
    if p.exists():
        # Pour .ttf/.otf simples, index=0 suffit ; pour .ttc on scanne 0..24
        max_idx = 24 if p.suffix.lower() == ".ttc" else 1
        candidates = []
        for idx in range(max_idx):
            try:
                f = ImageFont.truetype(str(p), size=size, index=idx)
                family, style = f.getname()
                candidates.append((idx, f, f"{family} {style}".lower()))
            except Exception:
                break
        if candidates:
            for kw in style_keywords:
                kw_l = kw.lower()
                for _, f, full in candidates:
                    if kw_l in full:
                        _FONT_CACHE[key] = f
                        return f
            _FONT_CACHE[key] = candidates[0][1]
            return candidates[0][1]

    # Fallback sûr macOS
    for fb in [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]:
        if Path(fb).exists():
            f = ImageFont.truetype(fb, size=size)
            _FONT_CACHE[key] = f
            return f
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    """Découpe un texte en lignes respectant strictement max_width en pixels."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            test = f"{cur} {w}"
            bbox = draw.textbbox((0, 0), test, font=font)
            if (bbox[2] - bbox[0]) <= max_width:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    max_width: int,
    line_gap: int = 6,
) -> int:
    """Dessine du texte multi-ligne et retourne la coordonnée Y finale."""
    x, y = xy
    lines = wrap_text(draw, text, font, max_width)
    sample_bbox = draw.textbbox((0, 0), "Ag", font=font)
    line_h = (sample_bbox[3] - sample_bbox[1]) + line_gap
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_h
    return y


def draw_pill(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.ImageFont,
    bg: tuple[int, int, int],
    fg: tuple[int, int, int],
    outline: tuple[int, int, int] | None = None,
    pad_x: int = 12,
    pad_y: int = 6,
    radius: int = 4,
) -> tuple[int, int, int, int]:
    """Dessine un badge/pilule aux dimensions exactes du texte."""
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    box = (x, y, x + tw + 2 * pad_x, y + th + 2 * pad_y)
    draw.rounded_rectangle(box, radius=radius, fill=bg, outline=outline, width=1 if outline else 0)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, font=font, fill=fg)
    return box


def cover_crop(
    img: Image.Image,
    target_w: int,
    target_h: int,
    anchor_x: float = 0.5,
    anchor_y: float = 0.5,
) -> Image.Image:
    """Recadre et redimensionne en préservant le ratio (mode cover avec ancre configurable)."""
    src_w, src_h = img.size
    src_ratio = src_w / src_h
    dst_ratio = target_w / target_h
    if src_ratio > dst_ratio:
        new_w = int(src_h * dst_ratio)
        max_left = src_w - new_w
        left = int(round(max_left * max(0.0, min(1.0, anchor_x))))
        cropped = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / dst_ratio)
        max_top = src_h - new_h
        top = int(round(max_top * max(0.0, min(1.0, anchor_y))))
        cropped = img.crop((0, top, src_w, top + new_h))
    return cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)


def paste_card_image(
    canvas: Image.Image,
    img: Image.Image,
    box: tuple[int, int, int, int],
    badge_text: str,
    badge_bg: tuple[int, int, int],
    badge_fg: tuple[int, int, int],
    border_color: tuple[int, int, int],
    font_badge: ImageFont.ImageFont,
    badge_outline: tuple[int, int, int] | None = None,
    anchor_x: float = 0.5,
    anchor_y: float = 0.5,
) -> None:
    """Colle une vignette recadrée avec bordure nette et badge honnête en bas à gauche."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    fitted = cover_crop(img.convert("RGB"), w, h, anchor_x=anchor_x, anchor_y=anchor_y)
    canvas.paste(fitted, (x0, y0))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((x0, y0, x1 - 1, y1 - 1), outline=border_color, width=2)
    # Badge positionné en bas à gauche avec marge interne
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bh = (bbox[3] - bbox[1]) + 12
    draw_pill(
        draw,
        (x0 + 14, y1 - bh - 14),
        badge_text,
        font_badge,
        bg=badge_bg,
        fg=badge_fg,
        outline=badge_outline,
        pad_x=10,
        pad_y=5,
        radius=3,
    )


# ---------------------------------------------------------------------------
# Études tonales / graphiques 2D à partir des Greybox réels (lecture seule)
# ---------------------------------------------------------------------------
def apply_tritone_lut(gray_arr: np.ndarray, c_dark: tuple, c_mid: tuple, c_light: tuple) -> np.ndarray:
    """Applique une LUT tritone lisse sur une matrice float32 [0..1]."""
    t = np.clip(gray_arr, 0.0, 1.0)
    out = np.zeros((*t.shape, 3), dtype=np.float32)
    low_mask = t < 0.5
    t_low = np.clip(t * 2.0, 0.0, 1.0)[..., None]
    t_high = np.clip((t - 0.5) * 2.0, 0.0, 1.0)[..., None]
    cd = np.array(c_dark, dtype=np.float32)
    cm = np.array(c_mid, dtype=np.float32)
    cl = np.array(c_light, dtype=np.float32)
    low_rgb = cd * (1.0 - t_low) + cm * t_low
    high_rgb = cm * (1.0 - t_high) + cl * t_high
    out[low_mask] = low_rgb[low_mask]
    out[~low_mask] = high_rgb[~low_mask]
    return np.clip(out, 0, 255).astype(np.uint8)


def make_vignette_A3(w: int, h: int) -> Image.Image:
    """Étude tonale sombre obsidienne du boîtier v007 + reflet ambre discret."""
    src = Image.open(GREYBOX_V007_CASE).convert("L")
    src = cover_crop(src, w, h).filter(ImageFilter.MedianFilter(size=3))
    arr = np.asarray(src, dtype=np.float32) / 255.0
    # Renforcement du contraste sombre obsidienne
    arr = np.clip((arr - 0.12) / 0.84, 0.0, 1.0) ** 1.25
    rgb = apply_tritone_lut(arr, (10, 11, 14), (38, 43, 52), (186, 196, 208))

    # Vignette sombre + micro-lueur chaude ambre près de la tranche centrale
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx - w * 0.50) / (w * 0.52)
    ny = (yy - h * 0.52) / (h * 0.55)
    rad = np.clip(1.0 - 0.65 * (nx**2 + ny**2), 0.25, 1.0)[..., None]
    amber_spot = np.exp(-(((xx - w * 0.49) / (w * 0.26)) ** 2 + ((yy - h * 0.55) / (h * 0.18)) ** 2))[..., None]
    out = rgb.astype(np.float32) * rad + amber_spot * np.array([38.0, 22.0, 10.0], dtype=np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def make_vignette_B3(w: int, h: int) -> Image.Image:
    """Étude tonale minérale chaude du boîtier v007 + ombres douces de persiennes."""
    src = Image.open(GREYBOX_V007_CASE).convert("L")
    src = cover_crop(src, w, h).filter(ImageFilter.MedianFilter(size=3))
    arr = np.asarray(src, dtype=np.float32) / 255.0
    # Remontée high-key douce pour aspect céramique/travertin
    arr = np.clip(0.24 + 0.76 * (arr**0.72), 0.0, 1.0)
    rgb = apply_tritone_lut(arr, (128, 115, 100), (214, 203, 190), (245, 240, 234))

    # Ombres diagonales douces de persiennes architecturales
    yy, xx = np.mgrid[0:h, 0:w]
    phase = (xx * 0.011 + yy * 0.016)
    slats = 0.5 + 0.5 * np.sin(phase * 2.0 * np.pi)
    slats = np.where(slats > 0.55, 1.0, 0.88)
    slat_img = Image.fromarray((slats * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=14))
    slat_f = (np.asarray(slat_img, dtype=np.float32) / 255.0)[..., None]

    out = rgb.astype(np.float32) * slat_f
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def make_vignette_C2(w: int, h: int) -> Image.Image:
    """Compo graphique suisse sur fond noir #111317 avec vrai profil ortho v006 Variant B."""
    canvas = Image.new("RGB", (w, h), (17, 19, 23))
    draw = ImageDraw.Draw(canvas)

    # Grille suisse fine
    step = 60
    for gx in range(step, w, step):
        draw.line((gx, 0, gx, h), fill=(28, 31, 38), width=1)
    for gy in range(step, h, step):
        draw.line((0, gy, w, gy), fill=(28, 31, 38), width=1)

    # Anneaux concentriques d'onde acoustique + 1 anneau vermillon signal
    cx, cy = int(w * 0.50), int(h * 0.45)
    for r in [80, 130, 185, 245, 310]:
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(52, 57, 68), width=1)
    draw.ellipse((cx - 155, cy - 155, cx + 155, cy + 155), outline=(255, 68, 26), width=3)

    # Extraction propre de la silhouette blanche du rendu ortho v006
    src = Image.open(GREYBOX_V006_ORTHO).convert("L")
    # Légère coupe pour isoler l'écouteur centré et le scaler proprement
    src_h = int(h * 0.84)
    src_w = int(src_h * src.width / src.height)
    src_resized = src.resize((src_w, src_h), Image.Resampling.LANCZOS).filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(src_resized, dtype=np.float32) / 255.0
    # Le fond v006 est autour de 0.14 ; l'écouteur > 0.30
    alpha = np.clip((arr - 0.22) / 0.18, 0.0, 1.0)
    silver = apply_tritone_lut(np.clip((arr - 0.20) / 0.72, 0.0, 1.0), (50, 56, 66), (176, 183, 194), (236, 239, 244))
    bud_rgba = np.dstack([silver, (alpha * 255).astype(np.uint8)])
    bud_img = Image.fromarray(bud_rgba, mode="RGBA")
    canvas.paste(bud_img, (cx - src_w // 2, (h - src_h) // 2), bud_img)

    # Micro-repères techniques suisses dans un cartouche net
    font_mono = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 13)
    draw.rectangle((14, 14, 330, 40), fill=(17, 19, 23))
    draw.text((22, 19), "ORTHO PROFILE · REF v006 VARIANT B", font=font_mono, fill=(170, 178, 190))
    draw.ellipse((w - 36, 20, w - 22, 34), fill=(255, 68, 26))
    return canvas


def make_vignette_C3(w: int, h: int) -> Image.Image:
    """Compo graphique suisse bicolore + boîtier v007 complet + barre Hard Masking."""
    canvas = Image.new("RGB", (w, h), (230, 232, 236))
    draw = ImageDraw.Draw(canvas)

    # Découpe bicolore horizontale nette : haut typo suisse claire, bas boîtier sombre
    split_y = int(h * 0.34)
    draw.rectangle((0, split_y, w, h), fill=(17, 19, 23))
    draw.rectangle((0, split_y - 6, w, split_y), fill=(255, 68, 26))

    # Typo cinétique en haut (Dynamic Push)
    f_big = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Condensed Bold", "Bold"], 64)
    f_mono = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 14)
    draw.text((28, 22), "NOVA", font=f_big, fill=(17, 19, 23))
    draw.text((205, 22), "ONE", font=f_big, fill=(255, 68, 26))
    draw.text((28, 108), "HARD MASKING · MATCH CUT 01->02", font=f_mono, fill=(42, 46, 53))
    draw.text((28, 132), "ALTERNANCE FOND CLAIR #E6E8EC <-> NOIR #111317", font=f_mono, fill=(90, 96, 108))

    # Boîtier v007 complet dans le bloc sombre (sans couper les bords du galet)
    box_w = w - 48
    box_h = h - split_y - 64
    src = Image.open(GREYBOX_V007_CASE).convert("L")
    src = cover_crop(src, box_w, box_h, anchor_x=0.5, anchor_y=0.45).filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(src, dtype=np.float32) / 255.0
    arr = np.clip((arr - 0.14) / 0.80, 0.0, 1.0) ** 1.15
    case_rgb = apply_tritone_lut(arr, (17, 19, 23), (112, 120, 134), (232, 235, 240))
    canvas.paste(Image.fromarray(case_rgb), (24, split_y + 14))
    return canvas


# ---------------------------------------------------------------------------
# Schémas vectoriels Lumière & Caméra + Spécimens + Palettes
# ---------------------------------------------------------------------------
def draw_palette_block(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    swatches: list[tuple[str, str, str]],
    fg: tuple[int, int, int],
    sub_fg: tuple[int, int, int],
    border: tuple[int, int, int],
    f_label: ImageFont.ImageFont,
    f_mono: ImageFont.ImageFont,
) -> int:
    """Dessine 5 pastilles couleur avec code HEX et ratio."""
    gap = 10
    sw_w = (w - gap * (len(swatches) - 1)) // len(swatches)
    sw_h = 62
    for i, (hex_code, role, ratio) in enumerate(swatches):
        sx = x + i * (sw_w + gap)
        rgb = tuple(int(hex_code.lstrip("#")[j : j + 2], 16) for j in (0, 2, 4))
        draw.rounded_rectangle((sx, y, sx + sw_w, y + sw_h), radius=4, fill=rgb, outline=border, width=1)
        draw.text((sx, y + sw_h + 7), hex_code, font=f_mono, fill=fg)
        draw.text((sx, y + sw_h + 25), f"{ratio} {role}", font=f_label, fill=sub_fg)
    return y + sw_h + 52


def draw_camera_light_diagram(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    variant: str,
    bg: tuple[int, int, int],
    border: tuple[int, int, int],
    fg: tuple[int, int, int],
    accent: tuple[int, int, int],
    f_mono: ImageFont.ImageFont,
) -> None:
    """Schéma top-down vectoriel propre du setup Lumière & Caméra."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=6, fill=bg, outline=border, width=1)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 8

    # Axe optique vertical léger
    draw.line((cx, y0 + 28, cx, y1 - 14), fill=border, width=1)
    draw.line((x0 + 24, cy, x1 - 24, cy), fill=border, width=1)

    # Produit au centre
    draw.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=accent, outline=fg, width=2)
    draw.text((cx + 24, cy - 22), "NOVA ONE", font=f_mono, fill=fg)

    # Caméra en bas avec arc de mouvement
    cam_y = y1 - 36
    draw.arc((cx - 120, cy - 10, cx + 120, cam_y + 15), start=25, end=155, fill=fg, width=2)
    draw.polygon([(cx - 14, cam_y + 8), (cx + 14, cam_y + 8), (cx, cam_y - 10)], fill=fg)

    if variant == "A":
        # Light Sweep strip mobile + Rim Light
        draw.rounded_rectangle((cx - 95, y0 + 34, cx + 95, y0 + 48), radius=3, fill=(220, 226, 234))
        draw.text((x0 + 16, y0 + 12), "SETUP LUMIÈRE & CAMÉRA (VUE DE DESSUS)", font=f_mono, fill=fg)
        draw.text((cx - 95, y0 + 54), "STRIP LIGHT SWEEP ->", font=f_mono, fill=accent)
        draw.text((x0 + 18, cam_y - 4), "CAM 85-135mm (ARC LENT)", font=f_mono, fill=fg)
        # Rim light droite
        draw.line((x1 - 34, y0 + 55, x1 - 34, cy + 25), fill=accent, width=4)
        draw.text((x1 - 128, cy + 28), "RIM CUIVRE", font=f_mono, fill=accent)
    elif variant == "B":
        # Soleil oblique + Gobo persienne + Bounce
        draw.text((x0 + 16, y0 + 12), "SETUP LUMIÈRE NATURELLE & CAMÉRA", font=f_mono, fill=fg)
        for k in range(4):
            lx = x0 + 36 + k * 22
            draw.line((lx, y0 + 44, lx + 42, y0 + 82), fill=accent, width=3)
        draw.text((x0 + 24, y0 + 90), "SOLEIL + GOBO PERSIENNE", font=f_mono, fill=accent)
        draw.line((x1 - 32, y0 + 45, x1 - 32, y1 - 50), fill=fg, width=4)
        draw.text((x1 - 156, cy + 24), "BOUNCE PLÂTRE", font=f_mono, fill=fg)
        draw.text((x0 + 18, cam_y - 4), "CAM 50-85mm (GLISSÉ)", font=f_mono, fill=fg)
    else:
        # Panneaux graphiques + Negative fill + Ortho/35mm
        draw.text((x0 + 16, y0 + 12), "SETUP STUDIO GRAPHIQUE & CAMÉRA", font=f_mono, fill=fg)
        draw.rectangle((x0 + 28, y0 + 44, x0 + 140, y0 + 58), fill=(255, 255, 255), outline=fg, width=2)
        draw.text((x0 + 28, y0 + 64), "SOFTBOX NETTE", font=f_mono, fill=fg)
        draw.rectangle((x1 - 135, y0 + 44, x1 - 28, y0 + 58), fill=fg)
        draw.text((x1 - 140, y0 + 64), "NEGATIVE FILL", font=f_mono, fill=fg)
        draw.text((x0 + 18, cam_y - 4), "ORTHO 90° <-> 35-50mm", font=f_mono, fill=accent)


# ---------------------------------------------------------------------------
# Génération des 3 Moodboards + 1 Planche Comparative
# ---------------------------------------------------------------------------
def build_moodboard_A():
    W, H = 2400, 1600
    BG = (10, 11, 14)
    PANEL = (18, 21, 27)
    BORDER = (46, 52, 62)
    FG = (232, 236, 242)
    SUB = (148, 158, 172)
    ACCENT = (201, 138, 84)

    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)

    f_title = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Light", "Regular"], 42)
    f_sub = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 21)
    f_sec = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Bold", "Regular"], 15)
    f_body = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 18)
    f_mono = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 14)
    f_spec_big = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Light", "Thin"], 46)

    # Bandeau supérieur honnête
    draw.rectangle((0, 0, W, 44), fill=(22, 25, 31))
    draw.text(
        (48, 13),
        "MISSION 09 · DIRECTION ARTISTIQUE NOVA ONE (10–15 s) · VISUELS PRINCIPAUX = CONCEPTS GÉNÉRÉS PAR IA (NON RÉFÉRENCES RÉELLES)",
        font=f_mono,
        fill=ACCENT,
    )
    draw.line((0, 44, W, 44), fill=BORDER, width=1)

    # En-tête
    draw.text((48, 66), "DIRECTION A — SCULPTURAL MONOLITH", font=f_title, fill=FG)
    draw.text((48, 120), "Chiaroscuro architectural · Titane graphite micro-sablé, double facette platine & lame de lumière", font=f_sub, fill=SUB)
    draw_pill(draw, (W - 220, 74), "STATUT : PROPOSÉ", f_sec, bg=(35, 26, 18), fg=ACCENT, outline=ACCENT)
    draw.line((48, 162, W - 48, 162), fill=BORDER, width=1)

    # Grille visuelle gauche + centre
    a1 = Image.open(CONCEPTS_DIR / "A1_hero_monolith.png")
    a2 = Image.open(CONCEPTS_DIR / "A2_macro_material_sweep.png")
    a3 = make_vignette_A3(640, 620)

    paste_card_image(
        canvas, a1, (48, 190, 960, 1490),
        "CONCEPT IA — HERO MONOLITH (NON RÉFÉRENCE RÉELLE)",
        badge_bg=(14, 16, 20), badge_fg=FG, border_color=BORDER, font_badge=f_mono, badge_outline=ACCENT
    )
    paste_card_image(
        canvas, a2, (988, 190, 1628, 825),
        "CONCEPT IA — MACRO LIGHT SWEEP",
        badge_bg=(14, 16, 20), badge_fg=FG, border_color=BORDER, font_badge=f_mono, badge_outline=ACCENT
    )
    paste_card_image(
        canvas, a3, (988, 855, 1628, 1490),
        "ÉTUDE TONALE 2D — BASE GREYBOX RÉEL v007",
        badge_bg=(32, 24, 16), badge_fg=ACCENT, border_color=BORDER, font_badge=f_mono, badge_outline=ACCENT
    )

    # Légende discrète sous images
    draw.text((48, 1515), "HERO : ÉCOUTEUR TITANE SUR BASALTE HUMIDE (100mm f/2.2)", font=f_mono, fill=SUB)
    draw.text((988, 1515), "BOÎTIER GALET OUVERT : RÉVÉLATION PAR LISERÉ CHAUD", font=f_mono, fill=SUB)

    # Colonne droite analytique (x=1660..2352)
    rx, rw = 1660, 692
    y = 190
    draw.text((rx, y), "01 · PALETTE CHROMATIQUE (HEX)", font=f_sec, fill=ACCENT)
    y = draw_palette_block(
        draw, rx, y + 28, rw,
        [
            ("#0A0B0E", "Fond", "55%"),
            ("#16191F", "Basalte", "20%"),
            ("#2B3038", "Titane", "15%"),
            ("#B8C1CC", "Platine", "8%"),
            ("#C98A54", "Cuivre", "2%"),
        ],
        FG, SUB, BORDER, f_mono, f_mono
    )

    y += 14
    draw.text((rx, y), "02 · SPÉCIMEN TYPOGRAPHIQUE (HELVETICA NEUE LIGHT + SF MONO)", font=f_sec, fill=ACCENT)
    draw.rounded_rectangle((rx, y + 26, rx + rw, y + 178), radius=6, fill=PANEL, outline=BORDER, width=1)
    draw.text((rx + 28, y + 50), "N O V A   O N E", font=f_spec_big, fill=FG)
    draw.text((rx + 30, y + 124), "SILENCE SCULPTÉ · DOUBLE FACETTE 8.5° · 10–15 S", font=f_mono, fill=SUB)
    y += 202

    draw.text((rx, y), "03 · SCHÉMA LUMIÈRE & CAMÉRA", font=f_sec, fill=ACCENT)
    draw_camera_light_diagram(draw, (rx, y + 26, rx + rw, y + 292), "A", PANEL, BORDER, FG, ACCENT, f_mono)
    y += 316

    draw.text((rx, y), "04 · INTENTIONS SYNTHÉTIQUES & STUDIOS RÉFÉRENCES", font=f_sec, fill=ACCENT)
    draw.rounded_rectangle((rx, y + 26, rx + rw, 1490), radius=6, fill=PANEL, outline=BORDER, width=1)
    ty = y + 46
    for label, txt in [
        ("ÉMOTION :", "Gravité calme, précision d'horlogerie, révélation soustractive sans artifice."),
        ("MATIÈRES :", "Titane graphite micro-sablé, facette platine brossée, silicone charbon mat."),
        ("MOUVEMENT :", "Light sweep continu, arc orbital lent, Match Cut géométrique."),
        ("SON :", "Sub-bass 45 Hz feutré, micro-frottement métal, clic magnétique sec."),
        ("RÉFÉRENCES :", "Tendril (IBM / Figure), Anti Studio (Devialet Gemini), ManvsMachine (iMac Pro)."),
    ]:
        draw.text((rx + 20, ty), label, font=f_sec, fill=ACCENT)
        ty = draw_wrapped_text(draw, (rx + 150, ty - 2), txt, f_body, FG, rw - 174, line_gap=5) + 12

    out_path = MOODBOARDS_DIR / "Moodboard_A_Sculptural_Monolith.png"
    canvas.save(out_path, "PNG")
    print(f"Saved: {out_path}")


def build_moodboard_B():
    W, H = 2400, 1600
    BG = (234, 228, 220)
    PANEL = (244, 240, 234)
    BORDER = (196, 185, 171)
    FG = (30, 27, 24)
    SUB = (110, 99, 88)
    ACCENT = (146, 118, 86)

    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)

    f_title = load_ttc_font("/System/Library/Fonts/NewYork.ttf", ["Regular"], 42)
    f_sub = load_ttc_font("/System/Library/Fonts/Avenir Next.ttc", ["Regular", "Medium"], 21)
    f_sec = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Bold", "Regular"], 15)
    f_body = load_ttc_font("/System/Library/Fonts/Avenir Next.ttc", ["Regular"], 18)
    f_mono = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 14)
    f_spec_serif = load_ttc_font("/System/Library/Fonts/NewYorkItalic.ttf", ["Italic", "Regular"], 44)
    f_spec_sans = load_ttc_font("/System/Library/Fonts/Avenir Next.ttc", ["Medium", "Demi Bold"], 20)

    # Bandeau supérieur honnête
    draw.rectangle((0, 0, W, 44), fill=(219, 210, 198))
    draw.text(
        (48, 13),
        "MISSION 09 · DIRECTION ARTISTIQUE NOVA ONE (10–15 s) · VISUELS PRINCIPAUX = CONCEPTS GÉNÉRÉS PAR IA (NON RÉFÉRENCES RÉELLES)",
        font=f_mono,
        fill=FG,
    )
    draw.line((0, 44, W, 44), fill=BORDER, width=1)

    draw.text((48, 64), "DIRECTION B · TACTILE DAYLIGHT ATELIER", font=f_title, fill=FG)
    draw.text((48, 120), "Chaleur minérale · Céramique ivoire satinée, champagne brossé, travertin & lumière naturelle", font=f_sub, fill=SUB)
    draw_pill(draw, (W - 220, 74), "STATUT : PROPOSÉ", f_sec, bg=PANEL, fg=FG, outline=ACCENT)
    draw.line((48, 162, W - 48, 162), fill=BORDER, width=1)

    b1 = Image.open(CONCEPTS_DIR / "B1_hero_daylight_travertine.png")
    b2 = Image.open(CONCEPTS_DIR / "B2_macro_ceramic_silicone.png")
    b3 = make_vignette_B3(640, 620)

    paste_card_image(
        canvas, b1, (48, 190, 960, 1490),
        "CONCEPT IA — HERO TRAVERTIN (NON RÉFÉRENCE RÉELLE)",
        badge_bg=(244, 240, 234), badge_fg=FG, border_color=BORDER, font_badge=f_mono, badge_outline=ACCENT,
        anchor_x=0.82, anchor_y=0.50,
    )
    paste_card_image(
        canvas, b2, (988, 190, 1628, 825),
        "CONCEPT IA — MACRO CÉRAMIQUE & SILICONE",
        badge_bg=(244, 240, 234), badge_fg=FG, border_color=BORDER, font_badge=f_mono, badge_outline=ACCENT
    )
    paste_card_image(
        canvas, b3, (988, 855, 1628, 1490),
        "ÉTUDE TONALE 2D — BASE GREYBOX RÉEL v007",
        badge_bg=(230, 221, 209), badge_fg=FG, border_color=BORDER, font_badge=f_mono, badge_outline=ACCENT
    )

    draw.text((48, 1515), "HERO : CÉRAMIQUE IVOIRE SUR PIERRE TRAVERTIN (OMBRES SOLAIRES)", font=f_mono, fill=SUB)
    draw.text((988, 1515), "BOÎTIER OUVERT : OMBRES DE PERSIENNES & TONS MINÉRAUX CHAUDS", font=f_mono, fill=SUB)

    rx, rw = 1660, 692
    y = 190
    draw.text((rx, y), "01 · PALETTE CHROMATIQUE (HEX)", font=f_sec, fill=ACCENT)
    y = draw_palette_block(
        draw, rx, y + 28, rw,
        [
            ("#EAE4DC", "Plâtre", "45%"),
            ("#D8CFC4", "Pierre", "25%"),
            ("#F3EFEA", "Céram.", "20%"),
            ("#C5B49B", "Champ.", "6%"),
            ("#1E1B18", "Encre", "4%"),
        ],
        FG, SUB, BORDER, f_mono, f_mono
    )

    y += 14
    draw.text((rx, y), "02 · SPÉCIMEN TYPOGRAPHIQUE (NEW YORK ITALIC + AVENIR NEXT)", font=f_sec, fill=ACCENT)
    draw.rounded_rectangle((rx, y + 26, rx + rw, y + 178), radius=6, fill=PANEL, outline=BORDER, width=1)
    draw.text((rx + 28, y + 46), "Pureté tactile.", font=f_spec_serif, fill=FG)
    draw.text((rx + 30, y + 120), "NOVA ONE   —   OBJET ACOUSTIQUE SCULPTÉ", font=f_spec_sans, fill=SUB)
    y += 202

    draw.text((rx, y), "03 · SCHÉMA LUMIÈRE & CAMÉRA", font=f_sec, fill=ACCENT)
    draw_camera_light_diagram(draw, (rx, y + 26, rx + rw, y + 292), "B", PANEL, BORDER, FG, ACCENT, f_mono)
    y += 316

    draw.text((rx, y), "04 · INTENTIONS SYNTHÉTIQUES & STUDIOS RÉFÉRENCES", font=f_sec, fill=ACCENT)
    draw.rounded_rectangle((rx, y + 26, rx + rw, 1490), radius=6, fill=PANEL, outline=BORDER, width=1)
    ty = y + 46
    for label, txt in [
        ("ÉMOTION :", "Sérénité organique, luxe architectural, chaleur tactile respirante."),
        ("MATIÈRES :", "Céramique ivoire satinée, champagne brossé, silicone taupe SSS léger."),
        ("MOUVEMENT :", "Travellings glissés 50–85 mm, transitions par balayage d'ombres."),
        ("SON :", "Air calme d'atelier, toucher minéral/céramique, note de piano feutré."),
        ("RÉFÉRENCES :", "FutureDeluxe (Sonos Ace / Roam), Blonde Inc. (B&O Beoplay Eleven), MvsM (B&O)."),
    ]:
        draw.text((rx + 20, ty), label, font=f_sec, fill=ACCENT)
        ty = draw_wrapped_text(draw, (rx + 150, ty - 2), txt, f_body, FG, rw - 174, line_gap=5) + 12

    out_path = MOODBOARDS_DIR / "Moodboard_B_Tactile_Daylight_Atelier.png"
    canvas.save(out_path, "PNG")
    print(f"Saved: {out_path}")


def build_moodboard_C():
    W, H = 2400, 1600
    BG = (230, 232, 236)
    PANEL = (255, 255, 255)
    DARK = (17, 19, 23)
    BORDER = (182, 188, 198)
    FG = (17, 19, 23)
    SUB = (78, 84, 96)
    ACCENT = (255, 68, 26)

    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)

    # Grille suisse de fond subtile
    for gx in range(48, W, 120):
        draw.line((gx, 44, gx, H), fill=(214, 218, 224), width=1)

    f_title = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Condensed Bold", "Bold"], 44)
    f_sub = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Medium", "Regular"], 21)
    f_sec = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Bold", "Regular"], 15)
    f_body = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 18)
    f_mono = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 14)
    f_spec_bold = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Condensed Bold", "Bold"], 64)

    # Bandeau supérieur brutaliste noir + vermillon
    draw.rectangle((0, 0, W, 44), fill=DARK)
    draw.rectangle((0, 0, 16, 44), fill=ACCENT)
    draw.text(
        (48, 13),
        "MISSION 09 · DIRECTION ARTISTIQUE NOVA ONE (10–15 s) · HERO = CONCEPT GÉNÉRÉ PAR IA · VIGNETTES 2 & 3 = COMPOS 2D SUR GREYBOX RÉELS",
        font=f_mono,
        fill=(235, 238, 242),
    )

    draw.text((48, 66), "DIRECTION C — KINETIC ACOUSTIC LAB", font=f_title, fill=FG)
    draw.text((48, 120), "Graphisme suisse · Aluminium anodisé argent, onde sonore géométrique & typographie physique", font=f_sub, fill=SUB)
    draw_pill(draw, (W - 220, 74), "STATUT : PROPOSÉ", f_sec, bg=DARK, fg=(255, 255, 255), outline=ACCENT)
    draw.line((48, 162, W - 48, 162), fill=FG, width=2)

    c1 = Image.open(CONCEPTS_DIR / "C1_hero_kinetic_swiss.png")
    c2 = make_vignette_C2(640, 635)
    c3 = make_vignette_C3(640, 635)

    paste_card_image(
        canvas, c1, (48, 190, 960, 1490),
        "CONCEPT IA — HERO STUDIO SUISSE (NON RÉFÉRENCE RÉELLE)",
        badge_bg=DARK, badge_fg=(255, 255, 255), border_color=FG, font_badge=f_mono, badge_outline=ACCENT
    )
    paste_card_image(
        canvas, c2, (988, 190, 1628, 825),
        "COMPO GRAPHIQUE 2D — BASE GREYBOX v006 B",
        badge_bg=DARK, badge_fg=ACCENT, border_color=FG, font_badge=f_mono, badge_outline=ACCENT
    )
    paste_card_image(
        canvas, c3, (988, 855, 1628, 1490),
        "COMPO GRAPHIQUE 2D — BASE GREYBOX v007",
        badge_bg=DARK, badge_fg=ACCENT, border_color=FG, font_badge=f_mono, badge_outline=ACCENT
    )

    draw.text((48, 1515), "HERO : ALUMINIUM ANODISÉ & ONDES CONCENTRIQUES (CYCLORAMA GRIS)", font=f_mono, fill=SUB)
    draw.text((988, 1515), "PROFIL ORTHO + BOÎTIER : HARD MASKING & ACCENT VERMILLON #FF441A", font=f_mono, fill=SUB)

    rx, rw = 1660, 692
    y = 190
    draw.text((rx, y), "01 · PALETTE CHROMATIQUE (HEX)", font=f_sec, fill=ACCENT)
    y = draw_palette_block(
        draw, rx, y + 28, rw,
        [
            ("#E6E8EC", "Cyclo", "48%"),
            ("#111317", "Encre", "25%"),
            ("#D4D8DF", "Alu", "17%"),
            ("#2A2E35", "Graph.", "7%"),
            ("#FF441A", "Signal", "3%"),
        ],
        FG, SUB, FG, f_mono, f_mono
    )

    y += 14
    draw.text((rx, y), "02 · SPÉCIMEN TYPOGRAPHIQUE (CONTRASTE D'ÉCHELLE & DYNAMIC PUSH)", font=f_sec, fill=ACCENT)
    draw.rounded_rectangle((rx, y + 26, rx + rw, y + 178), radius=4, fill=DARK, outline=FG, width=2)
    draw.text((rx + 26, y + 40), "NOVA ONE", font=f_spec_bold, fill=(255, 255, 255))
    draw.ellipse((rx + 425, y + 66, rx + 445, y + 86), fill=ACCENT)
    draw.text((rx + 28, y + 132), "01 / ACOUSTIC PRECISION · HARD MASKING · SPEED RAMP", font=f_mono, fill=(175, 182, 192))
    y += 202

    draw.text((rx, y), "03 · SCHÉMA LUMIÈRE & CAMÉRA", font=f_sec, fill=ACCENT)
    draw_camera_light_diagram(draw, (rx, y + 26, rx + rw, y + 292), "C", PANEL, FG, FG, ACCENT, f_mono)
    y += 316

    draw.text((rx, y), "04 · INTENTIONS SYNTHÉTIQUES & STUDIOS RÉFÉRENCES", font=f_sec, fill=ACCENT)
    draw.rounded_rectangle((rx, y + 26, rx + rw, 1490), radius=4, fill=PANEL, outline=FG, width=2)
    ty = y + 46
    for label, txt in [
        ("ÉMOTION :", "Clarté radicale, rythme intelligent, précision d'ingénierie audible."),
        ("MATIÈRES :", "Aluminium anodisé argent, silicone gris fumé, repère vermillon unique."),
        ("MOUVEMENT :", "Speed ramping, Hard Masking, Match Cut ortho <-> onde 2D."),
        ("SON :", "Synthèse modulaire sèche, clics calés au frame, impulsion basse nette."),
        ("RÉFÉRENCES :", "Nothing / Teenage Engineering, BUCK (iMac Pro), FutureDeluxe (Sonos Era 300)."),
    ]:
        draw.text((rx + 20, ty), label, font=f_sec, fill=ACCENT)
        ty = draw_wrapped_text(draw, (rx + 150, ty - 2), txt, f_body, FG, rw - 174, line_gap=5) + 12

    out_path = MOODBOARDS_DIR / "Moodboard_C_Kinetic_Acoustic_Lab.png"
    canvas.save(out_path, "PNG")
    print(f"Saved: {out_path}")


def draw_meter_row(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    label: str,
    score: int,
    max_score: int,
    fg: tuple[int, int, int],
    track: tuple[int, int, int],
    fill_col: tuple[int, int, int],
    font_label: ImageFont.ImageFont,
) -> int:
    """Dessine une jauge à 5 segments pour comparer objectivement les 3 DA."""
    draw.text((x, y), label, font=font_label, fill=fg)
    bar_x = x + 280
    seg_w = 62
    gap = 8
    for i in range(max_score):
        sx = bar_x + i * (seg_w + gap)
        col = fill_col if i < score else track
        draw.rounded_rectangle((sx, y + 2, sx + seg_w, y + 16), radius=3, fill=col)
    return y + 32


def build_comparison_board():
    W, H = 2400, 1500
    BG = (24, 26, 31)
    FG = (238, 240, 244)
    SUB = (162, 168, 178)
    BORDER = (58, 63, 74)

    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)

    f_title = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Bold", "Medium"], 36)
    f_sub = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 19)
    f_col_t = load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Bold"], 26)
    f_mono = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 13)
    f_sec = load_ttc_font("/System/Library/Fonts/SFNSMono.ttf", ["Bold", "Regular"], 14)

    # En-tête neutre
    draw.text((48, 32), "NOVA ONE — COMPARATIF VISUEL DES 3 DIRECTIONS ARTISTIQUES (FILM 10–15 s)", font=f_title, fill=FG)
    draw.text(
        (48, 80),
        "Toutes les propositions ont le statut PROPOSÉ (en attente d'arbitrage humain) · Concepts IA & études 2D clairement distincts des rendus Blender finaux",
        font=f_sub,
        fill=SUB,
    )
    draw_pill(draw, (W - 330, 38), "VALIDATION HUMAINE REQUISE", f_sec, bg=(44, 34, 24), fg=(245, 190, 120), outline=(245, 190, 120))
    draw.line((48, 118, W - 48, 118), fill=BORDER, width=1)

    cols = [
        {
            "title": "A · SCULPTURAL MONOLITH",
            "promise": "Chiaroscuro horloger & lame de lumière",
            "bg": (12, 14, 18),
            "fg": (235, 238, 244),
            "sub": (150, 158, 172),
            "accent": (201, 138, 84),
            "border": (55, 62, 74),
            "img1": Image.open(CONCEPTS_DIR / "A1_hero_monolith.png"),
            "b1": "CONCEPT IA — HERO",
            "img2": Image.open(CONCEPTS_DIR / "A2_macro_material_sweep.png"),
            "b2": "CONCEPT IA — MACRO",
            "palette": ["#0A0B0E", "#16191F", "#2B3038", "#B8C1CC", "#C98A54"],
            "typo_label": "Helvetica Neue Light + SF Mono",
            "typo_sample": "N O V A   O N E",
            "typo_font": load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Light"], 30),
            "scores": [("Clarté / Lumière", 2), ("Sollicitation 2D / Typo", 2), ("Sobriété M1 (8 Go)", 4), ("Différenciation marché", 2), ("Couverture chaîne Lab", 3)],
            "refs": "Tendril · Anti Studio (Devialet) · ManvsMachine",
            "tag": "OPTION CLASSIQUE SÛRE",
            "tag_bg": (201, 138, 84),
            "tag_fg": (12, 14, 18),
        },
        {
            "title": "B · TACTILE DAYLIGHT ATELIER",
            "promise": "Céramique ivoire, pierre & soleil naturel",
            "bg": (234, 228, 220),
            "fg": (30, 27, 24),
            "sub": (105, 95, 84),
            "accent": (146, 118, 86),
            "border": (190, 178, 164),
            "img1": Image.open(CONCEPTS_DIR / "B1_hero_daylight_travertine.png"),
            "b1": "CONCEPT IA — HERO",
            "img2": Image.open(CONCEPTS_DIR / "B2_macro_ceramic_silicone.png"),
            "b2": "CONCEPT IA — MACRO",
            "palette": ["#EAE4DC", "#D8CFC4", "#F3EFEA", "#C5B49B", "#1E1B18"],
            "typo_label": "New York Italic + Avenir Next",
            "typo_sample": "Pureté tactile.",
            "typo_font": load_ttc_font("/System/Library/Fonts/NewYorkItalic.ttf", ["Italic", "Regular"], 32),
            "scores": [("Clarté / Lumière", 5), ("Sollicitation 2D / Typo", 2), ("Sobriété M1 (8 Go)", 2), ("Différenciation marché", 5), ("Couverture chaîne Lab", 3)],
            "refs": "FutureDeluxe (Sonos Ace/Roam) · Blonde Inc. (B&O)",
            "tag": "OPTION LUXE ÉDITORIAL",
            "tag_bg": (110, 88, 64),
            "tag_fg": (255, 255, 255),
        },
        {
            "title": "C · KINETIC ACOUSTIC LAB",
            "promise": "Grille suisse, alu anodisé & typo physique",
            "bg": (230, 232, 236),
            "fg": (17, 19, 23),
            "sub": (78, 84, 96),
            "accent": (255, 68, 26),
            "border": (40, 44, 52),
            "img1": Image.open(CONCEPTS_DIR / "C1_hero_kinetic_swiss.png"),
            "b1": "CONCEPT IA — HERO",
            "img2": make_vignette_C2(720, 320),
            "b2": "COMPO 2D — BASE GREYBOX v006 B",
            "palette": ["#E6E8EC", "#111317", "#D4D8DF", "#2A2E35", "#FF441A"],
            "typo_label": "Helvetica Neue Bold + SF Mono",
            "typo_sample": "NOVA ONE / 01",
            "typo_font": load_ttc_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Condensed Bold", "Bold"], 34),
            "scores": [("Clarté / Lumière", 4), ("Sollicitation 2D / Typo", 5), ("Sobriété M1 (8 Go)", 5), ("Différenciation marché", 4), ("Couverture chaîne Lab", 5)],
            "refs": "Teenage Eng. / Nothing · BUCK · FutureDeluxe (Era 300)",
            "tag": "RECOMMANDÉ PILOTE LAB",
            "tag_bg": (255, 68, 26),
            "tag_fg": (255, 255, 255),
        },
    ]

    col_w = 748
    gap = 30
    start_x = 48
    top_y = 144
    bot_y = 1462

    for idx, c in enumerate(cols):
        cx = start_x + idx * (col_w + gap)
        draw.rounded_rectangle((cx, top_y, cx + col_w, bot_y), radius=8, fill=c["bg"], outline=c["border"], width=2)

        # Titre colonne + pilule recommandation
        draw.text((cx + 24, top_y + 20), c["title"], font=f_col_t, fill=c["fg"])
        draw.text((cx + 24, top_y + 54), c["promise"], font=f_sub, fill=c["sub"])
        draw_pill(draw, (cx + 24, top_y + 88), c["tag"], f_mono, bg=c["tag_bg"], fg=c["tag_fg"])

        # Vignette 1 (Hero)
        paste_card_image(
            canvas, c["img1"], (cx + 24, top_y + 132, cx + col_w - 24, top_y + 472),
            c["b1"], badge_bg=(17, 19, 23), badge_fg=(245, 245, 245), border_color=c["border"], font_badge=f_mono, badge_outline=c["accent"]
        )
        # Vignette 2
        paste_card_image(
            canvas, c["img2"], (cx + 24, top_y + 492, cx + col_w - 24, top_y + 812),
            c["b2"], badge_bg=(17, 19, 23), badge_fg=c["accent"], border_color=c["border"], font_badge=f_mono, badge_outline=c["accent"]
        )

        # Palette 5 couleurs
        py = top_y + 834
        sw_w = (col_w - 48 - 4 * 10) // 5
        for k, hx in enumerate(c["palette"]):
            sx = cx + 24 + k * (sw_w + 10)
            rgb = tuple(int(hx.lstrip("#")[j : j + 2], 16) for j in (0, 2, 4))
            draw.rounded_rectangle((sx, py, sx + sw_w, py + 44), radius=3, fill=rgb, outline=c["border"], width=1)
            draw.text((sx, py + 50), hx, font=f_mono, fill=c["sub"])

        # Spécimen typo
        ty = py + 84
        draw.rounded_rectangle((cx + 24, ty, cx + col_w - 24, ty + 86), radius=4, fill=(255, 255, 255) if idx != 0 else (22, 25, 31), outline=c["border"], width=1)
        draw.text((cx + 40, ty + 14), c["typo_sample"], font=c["typo_font"], fill=c["fg"])
        draw.text((cx + 40, ty + 58), c["typo_label"], font=f_mono, fill=c["sub"])

        # Jauges comparatives
        my = ty + 108
        track_col = (44, 48, 56) if idx == 0 else (206, 200, 192)
        for lbl, sc in c["scores"]:
            my = draw_meter_row(draw, cx + 24, my, col_w - 48, lbl, sc, 5, c["fg"], track_col, c["accent"], f_mono)

        # Studios
        draw.line((cx + 24, bot_y - 54, cx + col_w - 24, bot_y - 54), fill=c["border"], width=1)
        draw.text((cx + 24, bot_y - 40), f"RÉF. : {c['refs']}", font=f_mono, fill=c["sub"])

    out_path = MOODBOARDS_DIR / "Comparison_Board_A_B_C.png"
    canvas.save(out_path, "PNG")
    print(f"Saved: {out_path}")


def main():
    CONCEPTS_DIR.mkdir(parents=True, exist_ok=True)
    MOODBOARDS_DIR.mkdir(parents=True, exist_ok=True)

    # Conversion propre des 5 JPG générés par IA vers PNG dans Concepts_IA/
    for dst_name, src_path in IA_SOURCES.items():
        if not src_path.exists():
            raise FileNotFoundError(f"Concept IA introuvable : {src_path}")
        img = Image.open(src_path).convert("RGB")
        dst_path = CONCEPTS_DIR / dst_name
        img.save(dst_path, "PNG")
        print(f"Converted concept IA: {dst_path} ({img.size[0]}x{img.size[1]})")

    build_moodboard_A()
    build_moodboard_B()
    build_moodboard_C()
    build_comparison_board()


if __name__ == "__main__":
    main()
