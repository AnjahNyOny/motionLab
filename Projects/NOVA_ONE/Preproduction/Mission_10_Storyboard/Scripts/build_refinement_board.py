#!/usr/bin/env python3
"""
Mission 10.1 — Planche visuelle comparative SHOT_04 (4A vs 4B) & SHOT_05 (3 solutions).

Entrées (lecture seule strictement) :
  - v006 Variant B : 01_three_quarter_ext.png, 02_ortho_front.png, 03_ortho_profile.png
  - v007 Balanced B : 14_case_open_earbuds.png

Sortie :
  - Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Visuals/Refinement_Board_SHOT04_SHOT05.png
"""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
MISSION_DIR = LAB_ROOT / "Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard"
OUT_PNG = MISSION_DIR / "Visuals/Refinement_Board_SHOT04_SHOT05.png"

V006_DIR = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Renders/Variant_B"
V007_DIR = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Renders"

IMG_3Q = V006_DIR / "01_three_quarter_ext.png"
IMG_FRONT = V006_DIR / "02_ortho_front.png"
IMG_PROFILE = V006_DIR / "03_ortho_profile.png"
IMG_CASE_OPEN = V007_DIR / "14_case_open_earbuds.png"

COL_DARK = (22, 24, 28)       # #16181C
COL_LIGHT = (234, 228, 220)   # #EAE4DC
COL_ACCENT = (201, 138, 84)   # #C98A54
COL_INK = (26, 28, 32)
COL_MUTED = (104, 98, 90)
COL_BORDER = (192, 184, 172)


def load_font(path: str, style_keywords: list[str], size: int) -> ImageFont.FreeTypeFont:
    p = Path(path)
    if p.exists():
        max_idx = 24 if p.suffix.lower() == ".ttc" else 1
        found = []
        for idx in range(max_idx):
            try:
                f = ImageFont.truetype(str(p), size=size, index=idx)
                fam, sty = f.getname()
                found.append((f, f"{fam} {sty}".lower()))
            except Exception:
                break
        if found:
            for kw in style_keywords:
                for f, full in found:
                    if kw.lower() in full:
                        return f
            return found[0][0]
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size=size)


def apply_tritone_lut(gray: np.ndarray, c0: tuple, c1: tuple, c2: tuple) -> np.ndarray:
    t = np.clip(gray, 0.0, 1.0)
    out = np.zeros((*t.shape, 3), dtype=np.float32)
    m = t < 0.5
    tl = np.clip(t * 2.0, 0.0, 1.0)[..., None]
    th = np.clip((t - 0.5) * 2.0, 0.0, 1.0)[..., None]
    a, b, c = np.array(c0, np.float32), np.array(c1, np.float32), np.array(c2, np.float32)
    out[m] = (a * (1.0 - tl) + b * tl)[m]
    out[~m] = (b * (1.0 - th) + c * th)[~m]
    return np.clip(out, 0, 255).astype(np.uint8)


def extract_darkbg_bud(path: Path, target_h: int, mode: str = "profile") -> Image.Image:
    src = Image.open(path).convert("L")
    if mode == "front_left":
        src = src.crop((0, 0, src.width // 2, src.height))
    elif mode == "front_right":
        src = src.crop((src.width // 2, 0, src.width, src.height))
    tw = int(round(target_h * src.width / src.height))
    src = src.resize((tw, target_h), Image.Resampling.LANCZOS).filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(src, dtype=np.float32) / 255.0
    alpha = np.clip((arr - 0.24) / 0.14, 0.0, 1.0)
    lum = np.clip((arr - 0.24) / 0.70, 0.0, 1.0)
    rgb = apply_tritone_lut(lum, (112, 108, 102), (186, 180, 172), (244, 240, 234))
    rgba = np.dstack([rgb, (alpha * 255.0).astype(np.uint8)])
    img = Image.fromarray(rgba, mode="RGBA")
    return img.crop(img.getbbox())


def render_4a_case(w: int, h: int) -> Image.Image:
    """Variante 4A : Boîtier v007 en silhouette douce sur #EAE4DC."""
    src = Image.open(IMG_CASE_OPEN).convert("L")
    sw = int(src.height * (w / h))
    left = (src.width - sw) // 2
    cropped = src.crop((left, 0, left + sw, src.height)).resize((w, h), Image.Resampling.LANCZOS)
    cropped = cropped.filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(cropped, dtype=np.float32) / 255.0
    arr = np.clip(0.28 + 0.72 * (arr**0.78), 0.0, 1.0)
    rgb = apply_tritone_lut(arr, (118, 112, 104), (210, 204, 196), (246, 242, 236))

    yy, xx = np.mgrid[0:h, 0:w]
    dx = (xx - w * 0.50) / (w * 0.44)
    dy = (yy - h * 0.50) / (h * 0.45)
    mask = np.clip(1.0 - (dx**2 + dy**2) ** 1.4, 0.0, 1.0)[..., None]
    bg = np.full((h, w, 3), COL_LIGHT, dtype=np.float32)
    return Image.fromarray(np.clip(bg * (1.0 - mask) + rgb.astype(np.float32) * mask, 0, 255).astype(np.uint8))


def render_4b_duo(w: int, h: int) -> Image.Image:
    """Variante 4B : Duo sculptural v006 B sans boîtier (DoF f/2.8 + fine onde cuivre)."""
    canvas = Image.new("RGB", (w, h), COL_LIGHT)
    draw = ImageDraw.Draw(canvas)

    # Onde cuivre discrète centrée en arrière-plan
    cx, cy = int(w * 0.48), int(h * 0.50)
    r1 = int(h * 0.34)
    draw.ellipse((cx - r1, cy - r1, cx + r1, cy + r1), outline=(212, 198, 182), width=1)
    r2 = int(h * 0.23)
    draw.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), outline=COL_ACCENT, width=2)

    # Écouteur arrière gauche flouté (marge transparente avant GaussianBlur pour éviter toute coupe rectangulaire)
    bud_back = extract_darkbg_bud(IMG_FRONT, int(h * 0.62), mode="front_left")
    bud_back = ImageOps.expand(bud_back, border=18, fill=(0, 0, 0, 0)).filter(ImageFilter.GaussianBlur(radius=4.5))
    arr_b = np.asarray(bud_back, dtype=np.float32)
    arr_b[..., 3] *= 0.78
    bud_back = Image.fromarray(arr_b.astype(np.uint8), mode="RGBA")
    canvas.paste(bud_back, (int(w * 0.24) - 18, int(h * 0.16) - 18), bud_back)

    # Écouteur premier plan droite net (profil sculptural v006 B)
    bud_front = extract_darkbg_bud(IMG_PROFILE, int(h * 0.78), mode="profile")
    canvas.paste(bud_front, (int(w * 0.54), int(h * 0.11)), bud_front)
    return canvas


def prepare_shot05_bud_masked(w: int, h: int, style: str) -> Image.Image:
    """
    Simule en 2D sur la silhouette réelle v006 B (01_three_quarter_ext / 02_ortho_front)
    les 3 solutions de séparation sur fond #EAE4DC.
    """
    canvas = Image.new("RGB", (w, h), COL_LIGHT)

    if style == "sol3_bg_grad":
        # Solution 3 : légère variation tonale de fond (#EAE4DC -> #DDD6CC derrière produit)
        yy, xx = np.mgrid[0:h, 0:w]
        dx = (xx - w * 0.27) / (w * 0.28)
        dy = (yy - h * 0.50) / (h * 0.46)
        spot = np.exp(-(dx**2 + dy**2))
        bg = np.full((h, w, 3), COL_LIGHT, dtype=np.float32)
        bg -= spot[..., None] * np.array([13.0, 14.0, 16.0], dtype=np.float32)  # ~ -5% -> #DDD6CC
        canvas = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))

    # Extraire l'écouteur net depuis 02_ortho_front (gauche, fond sombre propre -> détourage exact sans halo)
    # et 01_three_quarter_ext uniquement si besoin ; ici front_left donne une arête propre sans contour sale
    bud = extract_darkbg_bud(IMG_FRONT, int(h * 0.78), mode="front_left")
    arr = np.asarray(bud, dtype=np.float32)

    if style == "sol1_lateral_negfill":
        # Simulation 2D d'éclairage latéral + Negative Fill à droite du fût/tête
        bh, bw = arr.shape[:2]
        yy, xx = np.mgrid[0:bh, 0:bw]
        nx = xx / max(1, bw - 1)
        # Côté gauche éclairé (#EAE5DE), flanc droit modelé par Negative Fill (#6E6A66)
        shade = 1.08 - 0.42 * (nx**1.15)
        arr[..., 0] = np.clip(arr[..., 0] * shade, 36, 246)
        arr[..., 1] = np.clip(arr[..., 1] * shade, 35, 243)
        arr[..., 2] = np.clip(arr[..., 2] * shade, 34, 238)
        bud = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    elif style == "sol2_contact_shadow":
        # Solution 2 : ombre de contact elliptique douce au sol sous la tige + contraste modéré
        sh_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh_draw = ImageDraw.Draw(sh_layer)
        cx_sh, cy_sh = int(w * 0.25), int(h * 0.87)
        sh_draw.ellipse((cx_sh - 78, cy_sh - 12, cx_sh + 78, cy_sh + 12), fill=(72, 66, 58, 130))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=9))
        canvas = Image.alpha_composite(canvas.convert("RGBA"), sh_layer).convert("RGB")
    elif style == "sol3_bg_grad":
        pass

    draw = ImageDraw.Draw(canvas)
    # Fine onde cuivre statique en écho discret
    cx_b = int(w * 0.26)
    r_e = int(h * 0.34)
    draw.ellipse((cx_b - r_e, h // 2 - r_e, cx_b + r_e, h // 2 + r_e), outline=(212, 198, 182), width=1)

    canvas.paste(bud, (int(w * 0.14), int(h * 0.10)), bud)

    # Typo finale NOVA ONE + point cuivre à droite
    f_b = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Bold"], int(h * 0.115))
    f_s = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], int(h * 0.052))
    tx, ty = int(w * 0.48), int(h * 0.38)
    draw.text((tx, ty), "NOVA ONE", font=f_b, fill=COL_INK)
    bbox = draw.textbbox((tx, ty), "NOVA ONE", font=f_b)
    dr = 5
    draw.ellipse((bbox[2] + 10, bbox[3] - dr * 2, bbox[2] + 10 + dr * 2, bbox[3]), fill=COL_ACCENT)
    draw.text((tx + 2, ty + int(h * 0.15)), "Sous-titre provisoire", font=f_s, fill=COL_MUTED)
    return canvas


def main():
    W, H = 2200, 1260
    BG = (242, 238, 232)
    CARD = (255, 255, 255)
    board = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(board)

    f_title = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Bold", "Medium"], 34)
    f_sub = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 18)
    f_sec = load_font("/System/Library/Fonts/SFNSMono.ttf", ["Bold", "Regular"], 14)
    f_mono = load_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 13)
    f_body = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 16)

    # Bandeau supérieur honnête
    draw.rectangle((0, 0, W, 42), fill=COL_DARK)
    draw.rectangle((0, 0, 14, 42), fill=COL_ACCENT)
    draw.text(
        (36, 12),
        "MISSION 10.1 · ÉTUDE VISUELLE SHOT_04 (4A vs 4B) & SHOT_05 (3 SOLUTIONS) · BASE GÉOMÉTRIE RÉELLE v006 B / v007 (SIMULATION 2D — NON RENDU 3D FINAL)",
        font=f_mono,
        fill=(230, 226, 220),
    )

    draw.text((48, 60), "REFINEMENT VISUEL : VARIANTES SHOT_04 & SOLUTIONS DE CONTRASTE SHOT_05", font=f_title, fill=COL_INK)
    draw.text((48, 102), "Toutes les propositions respectent la palette #EAE4DC / #16181C / #C98A54 sans ajout géométrique ni nouvelle matière", font=f_sub, fill=COL_MUTED)
    draw.line((48, 138, W - 48, 138), fill=COL_BORDER, width=1)

    # Rangée 1 : SHOT_04 (2 cartes larges : 1036 px de large chacune)
    draw.text((48, 156), "1 · ALTERNATIVES SHOT_04 (08,00–10,50 s · f192–f251 · 60 frames)", font=f_sec, fill=COL_ACCENT)
    c4_w, c4_h = 1036, 480
    img4_w, img4_h = 640, 360  # 16:9 exact
    cards4 = [
        (
            48, 186,
            "VARIANTE 4A — AVEC BOÎTIER v007 (SILHOUETTE DOUCE)",
            render_4a_case(img4_w, img4_h),
            [
                "Actif : v007 (silhouette douce)",
                "Focale : 50 mm · recul 1.05 -> 1.00",
                "Anim : ouverture fluide f198–f228",
                "Atout : prouve l'objet True Wireless",
                "Risque : boîtier lisse NON CERTIFIÉ",
            ],
        ),
        (
            1116, 186,
            "VARIANTE 4B — SANS BOÎTIER (DUO v006 B EN DoF f/2.8)",
            render_4b_duo(img4_w, img4_h),
            [
                "Actif : 100 % v006 Variant B validé",
                "Focale : 85 mm · DoF + rack focus",
                "Anim : mise au point AR -> AV f198–f228",
                "Atout : zéro risque esthétique v007",
                "Limite : boîtier absent du film",
            ],
        ),
    ]
    for cx, cy, title, im, bullets in cards4:
        draw.rounded_rectangle((cx, cy, cx + c4_w, cy + c4_h), radius=6, fill=CARD, outline=COL_BORDER, width=2)
        draw.text((cx + 20, cy + 16), title, font=f_sec, fill=COL_INK)
        board.paste(im, (cx + 20, cy + 52))
        draw.rectangle((cx + 20, cy + 52, cx + 20 + img4_w - 1, cy + 52 + img4_h - 1), outline=COL_BORDER, width=1)
        bx, by = cx + img4_w + 42, cy + 68
        for b in bullets:
            draw.ellipse((bx, by + 6, bx + 6, by + 12), fill=COL_ACCENT)
            draw.text((bx + 16, by), b, font=f_body, fill=COL_INK)
            by += 44

    # Rangée 2 : SHOT_05 (3 cartes de 680 px de large)
    draw.text((48, 694), "2 · SOLUTIONS DE SÉPARATION VISUELLE SHOT_05 SUR FOND #EAE4DC (10,50–13,00 s · f252–f311)", font=f_sec, fill=COL_ACCENT)
    c5_w, c5_h = 680, 496
    img5_w, img5_h = 640, 360  # 16:9 exact
    cards5 = [
        (
            48, 724,
            "SOL. 1 — ÉCLAIRAGE LATÉRAL + NEGATIVE FILL",
            prepare_shot05_bud_masked(img5_w, img5_h, "sol1_lateral_negfill"),
            "Drapeaux noirs créant un flanc droit ombré sur le titane argent. Gardé fond #EAE4DC pur. [RECOMMANDÉ AVEC SOL. 2]",
        ),
        (
            760, 724,
            "SOL. 2 — OMBRE DE CONTACT DOUCE AU SOL",
            prepare_shot05_bud_masked(img5_w, img5_h, "sol2_contact_shadow"),
            "Ancrage physique par ombre portée douce sous l'embout et le fût. Renforce l'assise et la séparation tonale basse.",
        ),
        (
            1472, 724,
            "SOL. 3 — VARIATION LÉGÈRE DU FOND (-5 %)",
            prepare_shot05_bud_masked(img5_w, img5_h, "sol3_bg_grad"),
            "Dégradé studio #EAE4DC -> #DDD6CC sous le produit. Efficace en secours, mais attention au color banding.",
        ),
    ]
    for cx, cy, title, im, note in cards5:
        draw.rounded_rectangle((cx, cy, cx + c5_w, cy + c5_h), radius=6, fill=CARD, outline=COL_BORDER, width=2)
        draw.text((cx + 20, cy + 16), title, font=f_sec, fill=COL_INK)
        board.paste(im, (cx + 20, cy + 50))
        draw.rectangle((cx + 20, cy + 50, cx + 20 + img5_w - 1, cy + 50 + img5_h - 1), outline=COL_BORDER, width=1)
        # Découpage propre en 2 lignes
        words = note.split(" ")
        line1, line2 = "", ""
        for wd in words:
            test = f"{line1} {wd}".strip()
            bb = draw.textbbox((0, 0), test, font=f_body)
            if bb[2] - bb[0] <= c5_w - 40 and not line2:
                line1 = test
            else:
                line2 = f"{line2} {wd}".strip()
        draw.text((cx + 20, cy + 428), line1, font=f_body, fill=COL_MUTED)
        draw.text((cx + 20, cy + 452), line2, font=f_body, fill=COL_MUTED)

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    board.save(OUT_PNG, "PNG")
    print(f"Saved refinement board: {OUT_PNG}")


if __name__ == "__main__":
    main()
