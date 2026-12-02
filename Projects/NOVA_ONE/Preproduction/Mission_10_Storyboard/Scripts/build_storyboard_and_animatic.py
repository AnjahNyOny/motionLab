#!/usr/bin/env python3
"""
Mission 10 — Génération de la planche Storyboard 16:9, de l'animatique 540p 24fps
avec audio maquette stéréo et de la planche de contrôle temporel (Contact Sheet).

Entrées (lecture seule strictement) :
  - Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Renders/Variant_B/01_three_quarter_ext.png
  - Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Renders/Variant_B/02_ortho_front.png
  - Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Renders/Variant_B/03_ortho_profile.png
  - Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Renders/14_case_open_earbuds.png
  - Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Renders/15_case_closed.png

Sorties (exclusivement dans Mission_10_Storyboard/) :
  - Visuals/Storyboard_Board_16x9.png (2400x1500)
  - Animatic/Animatic_NOVA_ONE_v01_540p_24fps.mp4 (960x540, 24fps, 13.00s, H.264 + AAC)
  - Animatic/Animatic_Contact_Sheet_24fps.png (2000x1000, 10 frames clés extraites du MP4)
"""

from pathlib import Path
import subprocess
import tempfile
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Chemins & Palette validée (06_Validated_Art_Direction_C_Revised.md)
# ---------------------------------------------------------------------------
LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
MISSION_DIR = LAB_ROOT / "Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard"
VISUALS_DIR = MISSION_DIR / "Visuals"
ANIMATIC_DIR = MISSION_DIR / "Animatic"

V006_DIR = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Renders/Variant_B"
V007_DIR = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Renders"

IMG_3Q = V006_DIR / "01_three_quarter_ext.png"
IMG_FRONT = V006_DIR / "02_ortho_front.png"
IMG_PROFILE = V006_DIR / "03_ortho_profile.png"
IMG_CASE_OPEN = V007_DIR / "14_case_open_earbuds.png"
IMG_CASE_CLOSED = V007_DIR / "15_case_closed.png"

# Couleurs DA C révisée ("Sculpted Acoustic Studio")
COL_DARK = (22, 24, 28)        # #16181C Anthracite profond
COL_LIGHT = (234, 228, 220)    # #EAE4DC Pierre / lin clair
COL_ACCENT = (201, 138, 84)    # #C98A54 Cuivre-ambre satiné
COL_TITANIUM = (207, 203, 196) # Titane argent chaud satiné
COL_INK = (26, 28, 32)         # Texte sur fond clair
COL_MUTED_LIGHT = (146, 148, 154)
COL_MUTED_DARK = (112, 106, 98)

FPS = 24
TOTAL_FRAMES = 312  # 13.00 s exactement à 24 fps
ANIM_W, ANIM_H = 960, 540

# ---------------------------------------------------------------------------
# Utilitaires Polices, Easing & Traitement d'images
# ---------------------------------------------------------------------------
_FONT_CACHE = {}


def load_font(path: str, style_keywords: list[str], size: int) -> ImageFont.FreeTypeFont:
    key = (path, tuple(style_keywords), size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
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
                kw_l = kw.lower()
                for f, full in found:
                    if kw_l in full:
                        _FONT_CACHE[key] = f
                        return f
            _FONT_CACHE[key] = found[0][0]
            return found[0][0]
    fb = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size=size)
    _FONT_CACHE[key] = fb
    return fb


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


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


def extract_darkbg_silhouette(path: Path, target_h: int, tone: str = "warm_silver") -> Image.Image:
    """Isole proprement un écouteur v006 B rendu sur fond sombre (#232629) en RGBA."""
    src = Image.open(path).convert("L")
    tw = int(round(target_h * src.width / src.height))
    src = src.resize((tw, target_h), Image.Resampling.LANCZOS).filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(src, dtype=np.float32) / 255.0
    alpha = np.clip((arr - 0.21) / 0.16, 0.0, 1.0)
    lum = np.clip((arr - 0.18) / 0.75, 0.0, 1.0)
    if tone == "warm_silver":
        rgb = apply_tritone_lut(lum, (56, 54, 52), (168, 162, 154), (242, 238, 232))
    else:
        rgb = apply_tritone_lut(lum, (44, 46, 52), (156, 152, 146), (235, 231, 225))
    rgba = np.dstack([rgb, (alpha * 255.0).astype(np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def extract_pair_from_front(target_h: int) -> tuple[Image.Image, Image.Image]:
    """Extrait séparément l'écouteur gauche et l'écouteur droit de 02_ortho_front.png."""
    full = extract_darkbg_silhouette(IMG_FRONT, target_h, tone="warm_silver")
    w, h = full.size
    left = full.crop((0, 0, w // 2, h))
    right = full.crop((w // 2, 0, w, h))
    # Rogner aux boites englobantes alpha
    left = left.crop(left.getbbox())
    right = right.crop(right.getbbox())
    return left, right


def prepare_3q_dark(w: int, h: int) -> np.ndarray:
    """Prépare 01_three_quarter_ext (v006 B) sur fond fondu anthracite #16181C sans barre d'horizon dure."""
    src = Image.open(IMG_3Q).convert("L")
    ratio = w / h
    sw = int(src.height * ratio)
    left = (src.width - sw) // 2
    src = src.crop((left, 0, left + sw, src.height)).resize((w, h), Image.Resampling.LANCZOS)
    src = src.filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(src, dtype=np.float32) / 255.0

    # Isolation douce centrée sur la silhouette réelle de l'écouteur (pas d'ovale dur sur l'horizon)
    yy, xx = np.mgrid[0:h, 0:w]
    # L'écouteur est centré autour de x=0.50w (tête à gauche 0.30..0.55, tige 0.50..0.68)
    dx = (xx - w * 0.49) / (w * 0.24)
    dy = (yy - h * 0.50) / (h * 0.46)
    soft_ell = np.clip(1.0 - (dx**2 + dy**2) ** 1.25, 0.0, 1.0)
    # Atténuer fortement le sol horizontal en dehors du sujet
    horiz_band = np.clip((yy / h - 0.38) / 0.14, 0.0, 1.0)
    floor_atten = 1.0 - 0.72 * horiz_band * (1.0 - soft_ell * 0.85)
    # Luminance cible sur fond sombre
    lum = np.clip((arr * floor_atten - 0.16) / 0.80, 0.0, 1.0)
    rgb = apply_tritone_lut(lum, COL_DARK, (124, 118, 110), (242, 238, 232))
    bg = np.full((h, w, 3), COL_DARK, dtype=np.float32)
    mask = np.clip(soft_ell * 1.15, 0.0, 1.0)[..., None]
    out = bg * (1.0 - mask) + rgb.astype(np.float32) * mask
    return np.clip(out, 0, 255).astype(np.uint8)


def prepare_3q_light(w: int, h: int) -> Image.Image:
    """Prépare 01_three_quarter_ext (v006 B) en high-key propre fondu sans couture dans #EAE4DC."""
    src = Image.open(IMG_3Q).convert("L")
    crop_box = (int(src.width * 0.24), 0, int(src.width * 0.76), src.height)
    cropped = src.crop(crop_box)
    nh = int(h * 0.86)
    nw = int(round(nh * cropped.width / cropped.height))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS).filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(resized, dtype=np.float32) / 255.0

    # Contraste satiné lisible du titane argent chaud sur fond #EAE4DC
    lum = np.clip(0.22 + 0.78 * (arr**0.88), 0.0, 1.0)
    rgb = apply_tritone_lut(lum, (74, 70, 66), (186, 180, 172), (246, 243, 238))

    yy, xx = np.mgrid[0:nh, 0:nw]
    dx = (xx - nw * 0.49) / (nw * 0.44)
    dy = (yy - nh * 0.49) / (nh * 0.46)
    ell = np.clip(1.0 - (dx**2 + dy**2) ** 1.3, 0.0, 1.0)
    # Sur les bords de l'ellipse, fondre les couleurs de fond directement dans COL_LIGHT
    alpha = (ell ** 1.4) * 255.0
    rgba = np.dstack([rgb, np.clip(alpha, 0, 255).astype(np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def prepare_case_light(path: Path, target_w: int, target_h: int) -> Image.Image:
    """Prépare le boîtier v007 en silhouette douce sur fond #EAE4DC (zéro macro agressive)."""
    src = Image.open(path).convert("L")
    ratio = target_w / target_h
    sw = int(src.height * ratio)
    left = (src.width - sw) // 2
    cropped = src.crop((left, 0, left + sw, src.height)).resize((target_w, target_h), Image.Resampling.LANCZOS)
    cropped = cropped.filter(ImageFilter.MedianFilter(3))
    arr = np.asarray(cropped, dtype=np.float32) / 255.0
    # Remontée high-key douce pour intégration pierre claire #EAE4DC
    arr = np.clip(0.28 + 0.72 * (arr**0.78), 0.0, 1.0)
    rgb = apply_tritone_lut(arr, (118, 112, 104), (210, 204, 196), (246, 242, 236))

    yy, xx = np.mgrid[0:target_h, 0:target_w]
    dx = (xx - target_w * 0.50) / (target_w * 0.44)
    dy = (yy - target_h * 0.50) / (target_h * 0.45)
    mask = np.clip(1.0 - (dx**2 + dy**2) ** 1.4, 0.0, 1.0)[..., None]
    bg = np.full((target_h, target_w, 3), COL_LIGHT, dtype=np.float32)
    out = bg * (1.0 - mask) + rgb.astype(np.float32) * mask
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------------------
# Générateur de frame unifiée (utilisé pour l'animatique ET le storyboard)
# ---------------------------------------------------------------------------
class AnimaticRenderer:
    def __init__(self, w: int = ANIM_W, h: int = ANIM_H):
        self.w = w
        self.h = h
        self.profile_rgba = extract_darkbg_silhouette(IMG_PROFILE, int(h * 0.72), tone="warm_silver")
        self.profile_rgba = self.profile_rgba.crop(self.profile_rgba.getbbox())
        self.ear_l, self.ear_r = extract_pair_from_front(int(h * 0.68))
        self.shot2_base = prepare_3q_dark(w, h)
        self.case_closed = prepare_case_light(IMG_CASE_CLOSED, w, h)
        self.case_open = prepare_case_light(IMG_CASE_OPEN, w, h)
        self.packshot_bud = prepare_3q_light(w, h)

        self.f_bold = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Bold", "Medium"], int(h * 0.095))
        self.f_sub = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular", "Light"], int(h * 0.044))
        self.f_mono = load_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], max(11, int(h * 0.022)))

    def draw_acoustic_waves(self, draw: ImageDraw.ImageDraw, cx: int, cy: int, radii: list[int], color: tuple, width: int = 2, alpha_Img: Image.Image | None = None):
        for idx, r in enumerate(radii):
            if r > 4:
                draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, width=width)

    def render_frame(self, f_idx: int, show_hud: bool = True) -> Image.Image:
        w, h = self.w, self.h

        # -------------------------------------------------------------------
        # SHOT_01 : f000..f059 (0.00 - 2.50 s) — Éveil & Silhouette
        # -------------------------------------------------------------------
        if 0 <= f_idx < 60:
            shot_id = "SHOT_01"
            t = f_idx / 59.0
            canvas = Image.new("RGB", (w, h), COL_DARK)
            draw = ImageDraw.Draw(canvas)

            # L'onde s'étend de f006 à f042, puis hang time f042..f059
            wave_p = ease_out_cubic((f_idx - 4) / 38.0)
            r1 = int(h * 0.14 + wave_p * h * 0.24)
            r2 = int(h * 0.10 + wave_p * h * 0.15)
            draw.ellipse((w // 2 - r1, h // 2 - r1, w // 2 + r1, h // 2 + r1), outline=(92, 68, 48), width=1)
            draw.ellipse((w // 2 - r2, h // 2 - r2, w // 2 + r2, h // 2 + r2), outline=COL_ACCENT, width=2)

            # Légère entrée en échelle de la silhouette v006 B (0.94 -> 1.00 jusqu'à f042)
            scale = 0.94 + 0.06 * ease_out_cubic(f_idx / 42.0)
            pw = int(self.profile_rgba.width * scale)
            ph = int(self.profile_rgba.height * scale)
            bud = self.profile_rgba.resize((pw, ph), Image.Resampling.LANCZOS)
            # Éveil progressif de luminosité sur les 16 premières frames
            if f_idx < 16:
                gain = 0.35 + 0.65 * ease_out_cubic(f_idx / 15.0)
                arr = np.asarray(bud, dtype=np.float32)
                arr[..., :3] *= gain
                bud = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
            canvas.paste(bud, ((w - pw) // 2, (h - ph) // 2), bud)

        # -------------------------------------------------------------------
        # SHOT_02 : f060..f119 (2.50 - 5.00 s) — Sculpture de la facette
        # -------------------------------------------------------------------
        elif 60 <= f_idx < 120:
            shot_id = "SHOT_02"
            lt = (f_idx - 60) / 59.0
            # Light Sweep diagonal doux sur 01_three_quarter_ext
            arr = self.shot2_base.astype(np.float32)
            yy, xx = np.mgrid[0:h, 0:w]
            sweep_x = w * (0.18 + 0.64 * ease_in_out_cubic(lt))
            band = np.exp(-(((xx - sweep_x) + (yy - h * 0.5) * 0.22) / (w * 0.075)) ** 2)
            # N'éclairer que les zones produit (luminance > 36)
            prod_mask = np.clip((arr.mean(axis=2) - 34.0) / 50.0, 0.0, 1.0)
            highlight = (band * prod_mask)[..., None] * np.array([56.0, 44.0, 32.0], dtype=np.float32)
            frame_arr = np.clip(arr + highlight, 0, 255).astype(np.uint8)
            canvas = Image.fromarray(frame_arr)
            # Légère poussée caméra (1.00 -> 1.06)
            zoom = 1.0 + 0.06 * ease_in_out_cubic(lt)
            zw, zh = int(w / zoom), int(h / zoom)
            zx = (w - zw) // 2
            zy = (h - zh) // 2
            canvas = canvas.crop((zx, zy, zx + zw, zy + zh)).resize((w, h), Image.Resampling.LANCZOS)

            # Début d'amorce Match Cut sur les 4 dernières frames (f116..f119)
            if f_idx >= 116:
                p = (f_idx - 115) / 4.0
                draw = ImageDraw.Draw(canvas)
                r = int(h * (0.36 - 0.08 * p))
                draw.ellipse((w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r), outline=COL_ACCENT, width=2)

        # -------------------------------------------------------------------
        # SHOT_03 : f120..f191 (5.00 - 8.00 s) — Clarté & Espace Stéréo
        # -------------------------------------------------------------------
        elif 120 <= f_idx < 192:
            shot_id = "SHOT_03"
            # Transition Match Cut à f120 vers fond clair #EAE4DC
            canvas = Image.new("RGB", (w, h), COL_LIGHT)
            draw = ImageDraw.Draw(canvas)

            # Écartement stéréo G/D de f120 à f156, puis hang time f156..f191 (zéro collision dès f120)
            sep_p = ease_out_cubic((f_idx - 120) / 36.0)
            offset_x = int(w * (0.128 + 0.082 * sep_p))
            cy = int(h * 0.44)

            # Fines ondes 2D concentriques en alpha visuel (ton doux pierre + cuivre)
            w_p = ease_out_cubic((f_idx - 120) / 40.0)
            for idx, mult in enumerate([0.16, 0.25, 0.34]):
                rad = int(h * mult * (0.6 + 0.4 * w_p))
                col = COL_ACCENT if idx == 0 else (196, 188, 178)
                draw.ellipse((w // 2 - rad, cy - rad, w // 2 + rad, cy + rad), outline=col, width=2 if idx == 0 else 1)

            # Collage paire symétrique v006 B
            lx = w // 2 - offset_x - self.ear_l.width // 2
            rx = w // 2 + offset_x - self.ear_r.width // 2
            canvas.paste(self.ear_l, (lx, cy - self.ear_l.height // 2), self.ear_l)
            canvas.paste(self.ear_r, (rx, cy - self.ear_r.height // 2), self.ear_r)

            # Accroche typographique sobre (entrée f134..f154, stable f154..f191)
            if f_idx >= 134:
                ty_p = ease_out_cubic((f_idx - 134) / 20.0)
                txt = "Sound, sculpted."
                bbox = draw.textbbox((0, 0), txt, font=self.f_sub)
                tw = bbox[2] - bbox[0]
                ty = int(h * 0.80 + (1.0 - ty_p) * 14)
                # Fondu d'entrée couleur vers COL_INK
                c_txt = tuple(int(COL_LIGHT[k] * (1 - ty_p) + COL_INK[k] * ty_p) for k in range(3))
                draw.text(((w - tw) // 2, ty), txt, font=self.f_sub, fill=c_txt)

        # -------------------------------------------------------------------
        # SHOT_04 : f192..f251 (8.00 - 10.50 s) — Présence de l'écrin
        # -------------------------------------------------------------------
        elif 192 <= f_idx < 252:
            shot_id = "SHOT_04"
            lt = (f_idx - 192) / 59.0
            # Transition fluide du boîtier fermé -> ouvert (f198..f228), puis tenue douce
            blend_p = ease_in_out_cubic((f_idx - 198) / 30.0)
            canvas = Image.blend(self.case_closed, self.case_open, blend_p)
            # Léger recul caméra respirant (1.05 -> 1.00)
            zoom = 1.05 - 0.05 * ease_out_cubic(lt)
            zw, zh = int(w / zoom), int(h / zoom)
            zx, zy = (w - zw) // 2, (h - zh) // 2
            canvas = canvas.crop((zx, zy, zx + zw, zy + zh)).resize((w, h), Image.Resampling.LANCZOS)

            # Amorce du Hard Masking continu gauche -> droite sur f244..f251
            if f_idx >= 244:
                mp = ease_in_out_cubic((f_idx - 244) / 7.0)
                wipe_x = int(w * mp)
                draw = ImageDraw.Draw(canvas)
                if wipe_x > 0:
                    draw.rectangle((0, 0, wipe_x, h), fill=COL_DARK)
                    draw.line((wipe_x, 0, wipe_x, h), fill=COL_ACCENT, width=3)

        # -------------------------------------------------------------------
        # SHOT_05 : f252..f311 (10.50 - 13.00 s) — Packshot & Signature
        # -------------------------------------------------------------------
        else:
            shot_id = "SHOT_05"
            canvas = Image.new("RGB", (w, h), COL_LIGHT)
            draw = ImageDraw.Draw(canvas)

            # Fin du Hard Masking (f252..f262) puis respiration immobile (f272..f311)
            settle_p = ease_out_cubic((f_idx - 252) / 20.0)
            bud_x = int(w * (0.06 + 0.04 * settle_p))
            bud_y = (h - self.packshot_bud.height) // 2
            canvas.paste(self.packshot_bud, (bud_x, bud_y), self.packshot_bud)

            # Fine onde cuivre statique en écho discret derrière l'écouteur
            r_echo = int(h * 0.34)
            cx_bud = bud_x + self.packshot_bud.width // 2
            draw.ellipse((cx_bud - r_echo, h // 2 - r_echo, cx_bud + r_echo, h // 2 + r_echo), outline=(212, 198, 182), width=1)

            # Logotype NOVA ONE à droite + point cuivre unique #C98A54
            tx = int(w * 0.52)
            ty = int(h * 0.40)
            slide_x = int((1.0 - ease_out_cubic((f_idx - 252) / 18.0)) * 22)
            draw.text((tx + slide_x, ty), "NOVA ONE", font=self.f_bold, fill=COL_INK)
            # Point cuivre signature aligné
            dot_r = max(5, int(h * 0.011))
            bbox_t = draw.textbbox((tx + slide_x, ty), "NOVA ONE", font=self.f_bold)
            dx_dot = bbox_t[2] + 14
            dy_dot = bbox_t[3] - dot_r * 2
            draw.ellipse((dx_dot, dy_dot, dx_dot + dot_r * 2, dy_dot + dot_r * 2), fill=COL_ACCENT)

            if f_idx >= 264:
                sp = ease_out_cubic((f_idx - 264) / 14.0)
                sub_col = tuple(int(COL_LIGHT[k] * (1 - sp) + COL_MUTED_DARK[k] * sp) for k in range(3))
                draw.text((tx + 2, ty + int(h * 0.13)), "Sculpted Acoustic Studio", font=self.f_sub, fill=sub_col)

            # Suite continue du Hard Masking gauche -> droite (découvre SHOT_05 de f252 à f259)
            if f_idx < 260:
                mp = ease_out_cubic((f_idx - 252) / 8.0)
                cur_x = int(w * mp)
                if cur_x < w:
                    draw.rectangle((cur_x, 0, w, h), fill=COL_DARK)
                    draw.line((cur_x, 0, cur_x, h), fill=COL_ACCENT, width=3)

        # HUD discret de préproduction sur l'animatique uniquement
        if show_hud:
            draw = ImageDraw.Draw(canvas)
            tc = f_idx / float(FPS)
            hud_txt = f"{shot_id}  |  f{f_idx:03d}/{TOTAL_FRAMES - 1}  |  {tc:05.2f}s / 13.00s  |  ANIMATIQUE 2D (NON RENDU 3D)"
            is_dark = f_idx < 120
            pill_bg = (32, 35, 42) if is_dark else (220, 213, 204)
            pill_fg = (210, 212, 216) if is_dark else (48, 45, 42)
            draw.rectangle((0, 0, w, 26), fill=pill_bg)
            draw.text((12, 6), hud_txt, font=self.f_mono, fill=pill_fg)

        return canvas


# ---------------------------------------------------------------------------
# Audio maquette stéréo (48 kHz WAV) : matière musicale chaude + 3 transitoires
# ---------------------------------------------------------------------------
def build_mock_audio_wav(out_wav: Path):
    sr = 48000
    dur = TOTAL_FRAMES / float(FPS)  # 13.00 s
    n = int(round(sr * dur))
    t = np.linspace(0.0, dur, n, endpoint=False)

    # 1. Nappe grave chaude (0..5s : D2 + A2 feutré) -> Accord majeur ouvert (5..13s : D3 + F#3 + A3 + E4)
    # Enveloppe douce
    pad_low = (
        0.22 * np.sin(2 * np.pi * 73.42 * t)   # D2
        + 0.14 * np.sin(2 * np.pi * 110.00 * t) # A2
        + 0.08 * np.sin(2 * np.pi * 146.83 * t) # D3
    )
    # Mouvement lent de filtre simulé par ouverture d'harmoniques après t = 5.00 s (f120)
    bright_env = np.clip((t - 4.95) / 0.45, 0.0, 1.0)
    pad_warm = (
        0.14 * np.sin(2 * np.pi * 220.00 * t)   # A3
        + 0.11 * np.sin(2 * np.pi * 293.66 * t) # D4
        + 0.09 * np.sin(2 * np.pi * 369.99 * t) # F#4
        + 0.06 * np.sin(2 * np.pi * 440.00 * t) # A4
    ) * bright_env

    # Légère largeur stéréo (décalage de phase subtil G/D sur les harmoniques chaudes)
    stereo_detune = 0.03 * np.sin(2 * np.pi * 369.99 * (t + 0.004)) * bright_env

    # Enveloppe globale (fade in 0.35s, fade out final 12.1..13.0s)
    master_env = np.clip(t / 0.35, 0.0, 1.0) * np.clip((dur - t) / 0.85, 0.0, 1.0)
    left = (pad_low + pad_warm) * master_env
    right = (pad_low + pad_warm + stereo_detune) * master_env

    # 2. Trois transitoires précis (f120 = 5.00s, f198 = 8.25s, f252 = 10.50s)
    def add_transient(sig_l, sig_r, t0, freq_start, freq_end, decay, amp, pan=0.0):
        idx0 = int(t0 * sr)
        len_s = int(0.45 * sr)
        idx1 = min(n, idx0 + len_s)
        dt = np.arange(idx1 - idx0) / float(sr)
        # Pitch drop doux + clic bois/métal propre
        inst_freq = freq_end + (freq_start - freq_end) * np.exp(-dt * 45.0)
        phase = 2 * np.pi * np.cumsum(inst_freq) / float(sr)
        pulse = amp * np.sin(phase) * np.exp(-dt * decay)
        sig_l[idx0:idx1] += pulse * (1.0 - 0.25 * max(0.0, pan))
        sig_r[idx0:idx1] += pulse * (1.0 + 0.25 * min(0.0, pan))

    # Transitoire #1 à 5.00s (Match Cut sombre -> clair)
    add_transient(left, right, 120 / FPS, 480.0, 95.0, 18.0, 0.36)
    # Transitoire #2 à 8.25s (Ouverture fluide boîtier)
    add_transient(left, right, 198 / FPS, 320.0, 140.0, 24.0, 0.22)
    # Transitoire #3 à 10.50s (Hard Masking signature finale)
    add_transient(left, right, 252 / FPS, 560.0, 110.0, 16.0, 0.38)

    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo))
    if peak > 0.88:
        stereo = stereo * (0.88 / peak)
    pcm = (stereo * 32767.0).astype(np.int16)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


# ---------------------------------------------------------------------------
# Planche Storyboard 16:9 haute définition (2400x1500)
# ---------------------------------------------------------------------------
def build_storyboard_board(renderer: AnimaticRenderer):
    W, H = 2400, 1500
    BG = (242, 238, 232)
    CARD_BG = (255, 255, 255)
    BORDER = (194, 186, 174)
    FG = (24, 26, 30)
    SUB = (104, 98, 90)

    board = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(board)

    f_title = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Bold", "Medium"], 36)
    f_sub = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 19)
    f_sec = load_font("/System/Library/Fonts/SFNSMono.ttf", ["Bold", "Regular"], 14)
    f_mono = load_font("/System/Library/Fonts/SFNSMono.ttf", ["Regular"], 13)
    f_body = load_font("/System/Library/Fonts/HelveticaNeue.ttc", ["Regular"], 16)

    # Bandeau supérieur honnête
    draw.rectangle((0, 0, W, 42), fill=COL_DARK)
    draw.rectangle((0, 0, 14, 42), fill=COL_ACCENT)
    draw.text(
        (36, 12),
        "MISSION 10 · STORYBOARD NOVA ONE (13,00 s · 24 FPS) · BASE GÉOMÉTRIE RÉELLE v006 B & v007 (MAQUETTE 2D — NON RENDU FINAL)",
        font=f_mono,
        fill=(230, 226, 220),
    )

    draw.text((48, 62), "NOVA ONE — « THRESHOLD OF SILENCE » (SCULPTED ACOUSTIC STUDIO)", font=f_title, fill=FG)
    draw.text((48, 108), "5 plans · 2 transitions majeures (Match Cut 5,00 s · Hard Masking 10,50 s) · 2 hang times · Palette #EAE4DC / #16181C / #C98A54", font=f_sub, fill=SUB)
    draw.line((48, 146, W - 48, 146), fill=BORDER, width=1)

    shots = [
        {
            "id": "SHOT_01 · 00:00–02:50 (2,50 s · f000–059)",
            "title": "Éveil & Silhouette — Profil ortho v006 B",
            "frame": 42,
            "meta": "CAM : Ortho profil | 2D : Onde cuivre | SON : Nappe grave | HANG : f042–059",
            "pos": (48, 170),
        },
        {
            "id": "SHOT_02 · 02:50–05:00 (2,50 s · f060–119)",
            "title": "Sculpture de la facette — 3/4 85 mm (Light Sweep)",
            "frame": 90,
            "meta": "CAM : Push-in +6% | LUM : Sweep rasant | TRANS : Amorce Match Cut",
            "pos": (826, 170),
        },
        {
            "id": "SHOT_03 · 05:00–08:00 (3,00 s · f120–191)",
            "title": "Clarté & Espace Stéréo — Paire symétrique + Accroche",
            "frame": 164,
            "meta": "TRANS IN : Match Cut #1 | SON : Transitoire #1 + Accord chaud | HANG : f156–191",
            "pos": (1604, 170),
        },
        {
            "id": "SHOT_04 · 08:00–10:50 (2,50 s · f192–251)",
            "title": "Présence de l'écrin — Boîtier v007 silhouette douce",
            "frame": 226,
            "meta": "CAM : 50 mm recul doux | ANIM : Ouverture fluide | SON : Transitoire #2 (8,25 s)",
            "pos": (48, 725),
        },
        {
            "id": "SHOT_05 · 10:50–13:00 (2,50 s · f252–311)",
            "title": "Packshot & Signature — NOVA ONE + Cuivre #C98A54",
            "frame": 290,
            "meta": "TRANS IN : Hard Masking #2 | SON : Transitoire #3 | HANG FINAL : f272–311",
            "pos": (826, 725),
        },
    ]

    card_w = 748
    img_w = 716
    img_h = 403  # ratio exact 16:9

    for s in shots:
        x0, y0 = s["pos"]
        card_h = 528
        draw.rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=6, fill=CARD_BG, outline=BORDER, width=2)
        draw.text((x0 + 16, y0 + 14), s["id"], font=f_sec, fill=COL_ACCENT)
        draw.text((x0 + 16, y0 + 36), s["title"], font=f_body, fill=FG)

        thumb = renderer.render_frame(s["frame"], show_hud=False).resize((img_w, img_h), Image.Resampling.LANCZOS)
        board.paste(thumb, (x0 + 16, y0 + 68))
        draw.rectangle((x0 + 16, y0 + 68, x0 + 16 + img_w - 1, y0 + 68 + img_h - 1), outline=BORDER, width=1)
        draw.text((x0 + 16, y0 + 488), s["meta"], font=f_mono, fill=SUB)

    # Bloc synthèse DA bas-droite (x=1604, y=725)
    bx, by = 1604, 725
    draw.rounded_rectangle((bx, by, bx + card_w, by + 528), radius=6, fill=COL_DARK, outline=COL_ACCENT, width=2)
    draw.text((bx + 24, by + 22), "SPÉCIFICATIONS CLÉS DU STORYBOARD", font=f_sec, fill=COL_ACCENT)
    notes = [
        ("DURÉE TOTALE :", "13,00 s · 312 frames à 24 fps [À CONFIRMER]"),
        ("ACTIFS 3D :", "v006 Variant B (SHOT 01/02/03/05) · v007 silhouette (SHOT 04)"),
        ("PALETTE :", "#EAE4DC (lin) · #16181C (anthracite) · #C98A54 (cuivre)"),
        ("TRANSITIONS :", "2 max : Match Cut (5,00 s) + Hard Masking (10,50 s)"),
        ("RESPIRATIONS :", "f042–059 (0,75 s) · f156–191 (1,50 s) · f272–311 (1,67 s)"),
        ("SON (48 KHZ) :", "Nappe chaude + 3 transitoires (5,00 s · 8,25 s · 10,50 s)"),
        ("GARDE-FOU :", "Zéro macro boîtier · Zéro faux insert · Zéro jargon"),
    ]
    ny = by + 64
    for lbl, val in notes:
        draw.text((bx + 24, ny), lbl, font=f_sec, fill=COL_ACCENT)
        draw.text((bx + 178, ny + 1), val, font=f_mono, fill=(232, 228, 222))
        ny += 58

    # Frise chronologique en bas (0s .. 13s)
    ty0 = 1284
    tx0, tx1 = 48, W - 48
    tw = tx1 - tx0
    draw.rounded_rectangle((tx0, ty0, tx1, 1468), radius=6, fill=CARD_BG, outline=BORDER, width=1)
    draw.text((tx0 + 20, ty0 + 14), "FRISE TEMPORELLE & SYNCHRONISATIONS AUDIO / TRANSITIONS (0.00 s -> 13.00 s)", font=f_sec, fill=FG)

    bar_y = ty0 + 54
    bar_h = 46
    spans = [
        ("SHOT_01 (2.5s)", 0.0, 2.5, COL_DARK, (235, 232, 226)),
        ("SHOT_02 (2.5s)", 2.5, 5.0, (42, 46, 54), (235, 232, 226)),
        ("SHOT_03 (3.0s)", 5.0, 8.0, COL_LIGHT, FG),
        ("SHOT_04 (2.5s)", 8.0, 10.5, (218, 210, 200), FG),
        ("SHOT_05 (2.5s)", 10.5, 13.0, COL_LIGHT, FG),
    ]
    for label, s0, s1, fill_c, txt_c in spans:
        px0 = tx0 + 20 + int((tw - 40) * (s0 / 13.0))
        px1 = tx0 + 20 + int((tw - 40) * (s1 / 13.0))
        draw.rectangle((px0, bar_y, px1, bar_y + bar_h), fill=fill_c, outline=BORDER, width=1)
        # Centrer le texte dans chaque bloc pour éviter toute collision avec les marqueurs de bord
        lbbox = draw.textbbox((0, 0), label, font=f_mono)
        lw = lbbox[2] - lbbox[0]
        draw.text((px0 + (px1 - px0 - lw) // 2, bar_y + 15), label, font=f_mono, fill=txt_c)

    # Marqueurs transitions & transitoires audio
    markers = [
        (5.00, "MATCH CUT #1 + TRANSITOIRE SON #1 (f120)"),
        (8.25, "OUVERTURE + TRANSITOIRE #2 (f198)"),
        (10.50, "HARD MASKING #2 + TRANSITOIRE #3 (f252)"),
    ]
    for sec, m_txt in markers:
        mx = tx0 + 20 + int((tw - 40) * (sec / 13.0))
        draw.line((mx, bar_y - 8, mx, bar_y + bar_h + 26), fill=COL_ACCENT, width=3)
        draw.ellipse((mx - 5, bar_y - 10, mx + 5, bar_y), fill=COL_ACCENT)
        draw.text((mx + 8, bar_y + bar_h + 14), m_txt, font=f_mono, fill=COL_ACCENT)

    out_path = VISUALS_DIR / "Storyboard_Board_16x9.png"
    board.save(out_path, "PNG")
    print(f"Saved storyboard: {out_path}")


# ---------------------------------------------------------------------------
# Export MP4 + Contact Sheet QA extraite du MP4 réel
# ---------------------------------------------------------------------------
def build_animatic_video_and_sheet(renderer: AnimaticRenderer):
    out_mp4 = ANIMATIC_DIR / "Animatic_NOVA_ONE_v01_540p_24fps.mp4"
    out_sheet = ANIMATIC_DIR / "Animatic_Contact_Sheet_24fps.png"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        wav_path = tmp_dir / "mock_audio.wav"
        build_mock_audio_wav(wav_path)

        # Pipe raw RGB24 vers ffmpeg pour éviter 312 PNG sur disque
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{ANIM_W}x{ANIM_H}",
            "-pix_fmt", "rgb24",
            "-r", str(FPS),
            "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "18",
            "-preset", "medium",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(out_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        for f_idx in range(TOTAL_FRAMES):
            frame_img = renderer.render_frame(f_idx, show_hud=True)
            proc.stdin.write(frame_img.tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore")
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed ({rc}): {stderr}")
        print(f"Saved animatic MP4: {out_mp4}")

        # Extraction réelle depuis le MP4 final de 10 frames clés (2x5) pour QA visuelle
        key_frames = [10, 48, 75, 115, 122, 168, 204, 246, 256, 296]
        sheet_w, sheet_h = 2000, 740
        sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 26, 30))
        draw = ImageDraw.Draw(sheet)
        f_title = load_font("/System/Library/Fonts/SFNSMono.ttf", ["Bold", "Regular"], 15)
        draw.text(
            (24, 16),
            "QA TEMPORELLE ANIMATIQUE (10 FRAMES EXTRAITES DIRECTEMENT DE Animatic_NOVA_ONE_v01_540p_24fps.mp4)",
            font=f_title,
            fill=(232, 228, 220),
        )
        tw, th = 376, 212
        for idx, kf in enumerate(key_frames):
            ts = kf / float(FPS)
            ex_png = tmp_dir / f"kf_{kf:03d}.png"
            subprocess.run(
                ["ffmpeg", "-y", "-ss", f"{ts:.4f}", "-i", str(out_mp4), "-frames:v", "1", str(ex_png)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            thumb = Image.open(ex_png).resize((tw, th), Image.Resampling.LANCZOS)
            col = idx % 5
            row = idx // 5
            px = 24 + col * (tw + 18)
            py = 56 + row * (th + 54)
            sheet.paste(thumb, (px, py))
            draw.rectangle((px, py, px + tw - 1, py + th - 1), outline=(92, 94, 100), width=1)
            draw.text((px, py + th + 10), f"f{kf:03d} ({ts:05.2f}s)", font=f_title, fill=(201, 138, 84))

        sheet.save(out_sheet, "PNG")
        print(f"Saved contact sheet: {out_sheet}")


def main():
    VISUALS_DIR.mkdir(parents=True, exist_ok=True)
    ANIMATIC_DIR.mkdir(parents=True, exist_ok=True)

    renderer = AnimaticRenderer(ANIM_W, ANIM_H)
    build_storyboard_board(renderer)
    build_animatic_video_and_sheet(renderer)


if __name__ == "__main__":
    main()
