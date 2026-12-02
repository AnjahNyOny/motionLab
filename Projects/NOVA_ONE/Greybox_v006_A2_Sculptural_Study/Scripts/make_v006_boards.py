"""
MISSION 06 — Comparative Contact Sheets Generator (Variant Sheets + A/B/C Side-by-Side Board)
Version: 1.0.0
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIEWS = [
    ("01_three_quarter_ext.png", "1. Trois-quarts ext. [PERSP 85mm]"),
    ("02_ortho_front.png", "2. Face [ORTHO]"),
    ("03_ortho_profile.png", "3. Profil +X [ORTHO]"),
    ("04_ortho_rear.png", "4. Arrière +Y [ORTHO]"),
    ("05_ortho_top.png", "5. Dessus +Z [ORTHO]"),
    ("06_ortho_bottom.png", "6. Dessous -Z [ORTHO]"),
    ("07_closeup_head_stem.png", "7. Gros plan tête-tige [PERSP]"),
    ("08_closeup_double_facet.png", "8. Gros plan double facette [PERSP]"),
    ("09_closeup_nozzle.png", "9. Gros plan nozzle B1 + collet [ORTHO]"),
    ("10_closeup_microvent.png", "10. Gros plan micro-évent A1 [PERSP]"),
    ("11_section_tip_free.png", "11. Coupe TIP_FREE G1 / B1 [ORTHO]"),
    ("12_wireframe.png", "12. Wireframe quads réels [PERSP]"),
]

VARIANTS = [
    ("A", "VARIANTE A — ORGANIC FLOW", "Transition large · Facette 4,5° très subtile · Silhouette organique prioritaire"),
    ("B", "VARIANTE B — BALANCED A2", "Transition S fluide · Double facette 8,5° adoucie · Équilibre 80/20"),
    ("C", "VARIANTE C — ARCHITECTURAL A2", "Surfaces tendues · Double facette 12,5° lisible · Crête définie"),
]

COMPARE_ROWS = [
    ("01_three_quarter_ext.png", "Trois-quarts extérieur [PERSP]"),
    ("02_ortho_front.png", "Vue de face [ORTHO]"),
    ("03_ortho_profile.png", "Profil externe +X [ORTHO]"),
    ("04_ortho_rear.png", "Vue arrière +Y [ORTHO]"),
    ("05_ortho_top.png", "Vue de dessus +Z [ORTHO]"),
    ("07_closeup_head_stem.png", "Gros plan tête / tige [PERSP]"),
    ("08_closeup_double_facet.png", "Gros plan double facette [PERSP]"),
    ("09_closeup_nozzle.png", "Gros plan nozzle + collet [ORTHO]"),
]


def _load_fonts():
    try:
        return (
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14),
        )
    except Exception:
        d = ImageFont.load_default()
        return d, d, d


def make_variant_sheet(renders_dir: Path, var: str, title: str, subtitle: str) -> None:
    font_title, font_sub, font_label = _load_fonts()
    var_dir = renders_dir / f"Variant_{var}"
    out_path = renders_dir / f"Variant_{var}_12views_Sheet.png"

    cols, rows = 4, 3
    cell_w, cell_h = 540, 338
    label_h, pad, header_h, footer_h = 32, 14, 78, 34

    w = cols * cell_w + (cols + 1) * pad
    h = header_h + rows * (cell_h + label_h) + (rows + 1) * pad + footer_h
    canvas = Image.new("RGB", (w, h), (24, 25, 28))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([(0, 0), (w, header_h)], fill=(34, 36, 40))
    draw.text((pad, 14), f"NOVA ONE A2 v2 — MISSION 06 : {title}", fill=(240, 242, 246), font=font_title)
    draw.text((pad, 46), f"{subtitle} · Argile neutre Greybox (sans LookDev)", fill=(182, 188, 198), font=font_sub)

    for idx, (fname, vtitle) in enumerate(VIEWS):
        r, c = idx // cols, idx % cols
        x0 = pad + c * (cell_w + pad)
        y0 = header_h + pad + r * (cell_h + label_h + pad)
        draw.rectangle([(x0, y0), (x0 + cell_w, y0 + label_h + cell_h)], fill=(36, 38, 43), outline=(65, 68, 76))
        draw.text((x0 + 10, y0 + 8), vtitle, fill=(228, 232, 238), font=font_label)
        im_path = var_dir / fname
        if im_path.exists():
            im = Image.open(im_path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            canvas.paste(im, (x0, y0 + label_h))

    draw.rectangle([(0, h - footer_h), (w, h)], fill=(34, 36, 40))
    draw.text((pad, h - footer_h + 9), "ÉTUDE COMPARATIVE NON APPROUVÉE — Décision esthétique finale réservée à l'utilisateur", fill=(235, 195, 110), font=font_label)
    canvas.save(out_path)
    print(f"Saved {out_path}")


def make_abc_comparison_board(renders_dir: Path) -> None:
    font_title, font_sub, font_label = _load_fonts()
    out_path = renders_dir / "NOVA_ONE_A2_v006_ABC_Comparison_Board.png"

    cols = 3
    rows = len(COMPARE_ROWS)
    cell_w, cell_h = 560, 350
    row_lbl_w = 240
    col_hdr_h = 56
    pad = 12
    header_h = 84
    footer_h = 38

    w = row_lbl_w + cols * cell_w + (cols + 2) * pad
    h = header_h + col_hdr_h + rows * cell_h + (rows + 2) * pad + footer_h

    canvas = Image.new("RGB", (w, h), (22, 23, 26))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([(0, 0), (w, header_h)], fill=(34, 36, 40))
    draw.text((pad, 15), "NOVA ONE A2 v2 — MISSION 06 : PLANCHE COMPARATIVE SCULPTURALE A / B / C", fill=(242, 244, 248), font=font_title)
    draw.text((pad, 48), "Cotes nominales identiques (31,00 mm · Canule B1 · TIP_FREE G1) · Cadrages et éclairage neutre strictement identiques · Sans LookDev", fill=(185, 190, 200), font=font_sub)

    for c_idx, (var, vtitle, vsub) in enumerate(VARIANTS):
        x0 = row_lbl_w + pad + c_idx * (cell_w + pad)
        y0 = header_h + pad
        draw.rectangle([(x0, y0), (x0 + cell_w, y0 + col_hdr_h)], fill=(38, 41, 47), outline=(72, 76, 86))
        draw.text((x0 + 12, y0 + 8), vtitle, fill=(240, 242, 246), font=font_sub)
        draw.text((x0 + 12, y0 + 30), vsub, fill=(175, 182, 192), font=font_label)

    for r_idx, (fname, rtitle) in enumerate(COMPARE_ROWS):
        y0 = header_h + col_hdr_h + pad * 2 + r_idx * (cell_h + pad)
        draw.rectangle([(pad, y0), (pad + row_lbl_w - pad, y0 + cell_h)], fill=(32, 34, 38), outline=(60, 64, 72))
        draw.text((pad + 12, y0 + cell_h // 2 - 10), rtitle, fill=(224, 228, 235), font=font_sub)

        for c_idx, (var, _, _) in enumerate(VARIANTS):
            x0 = row_lbl_w + pad + c_idx * (cell_w + pad)
            im_path = renders_dir / f"Variant_{var}" / fname
            if im_path.exists():
                im = Image.open(im_path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
                canvas.paste(im, (x0, y0))
            draw.rectangle([(x0, y0), (x0 + cell_w, y0 + cell_h)], outline=(64, 68, 76))

    draw.rectangle([(0, h - footer_h), (w, h)], fill=(34, 36, 40))
    draw.text((pad, h - footer_h + 10), "EN ATTENTE DE CHOIX ET VALIDATION VISUELLE HUMAINE — Aucune variante n'est présélectionnée par l'agent", fill=(235, 195, 110), font=font_sub)
    canvas.save(out_path)
    print(f"Saved {out_path}")


def main() -> None:
    renders_dir = Path(__file__).resolve().parent.parent / "Renders"
    for var, vtitle, vsub in VARIANTS:
        make_variant_sheet(renders_dir, var, vtitle, vsub)
    make_abc_comparison_board(renders_dir)


if __name__ == "__main__":
    main()
