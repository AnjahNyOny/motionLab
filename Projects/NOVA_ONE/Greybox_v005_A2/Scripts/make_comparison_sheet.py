"""
MISSION 05 — NOVA ONE A2 v2 Comparison Contact Sheet Generator
Version: 1.0.0

Assembles all 14 rendered control views into a clean, annotated contact sheet
with projection labels (PERSP / ORTHO) and explicit human-validation status.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIEWS = [
    ("01a_three_quarter_R.png", "1a. Écouteur Droit 3/4 [PERSP 85mm]"),
    ("01b_three_quarter_L.png", "1b. Écouteur Gauche 3/4 [PERSP 85mm]"),
    ("02_ortho_front.png", "2. Vue de face [ORTHO]"),
    ("03_ortho_profile.png", "3. Profil externe +X [ORTHO]"),
    ("04_ortho_rear.png", "4. Vue arrière +Y — Micro-évent A1 [ORTHO]"),
    ("05_closeup_head_stem.png", "5. Gros plan transition tête/tige [PERSP]"),
    ("06_closeup_double_facet.png", "6. Gros plan double facette A2 [PERSP]"),
    ("07_closeup_nozzle_flange_B1.png", "7. Gros plan canule/collerette B1 [ORTHO]"),
    ("08_closeup_tip_free.png", "8. Gros plan embout TIP_FREE [PERSP]"),
    ("08b_section_nozzle_tip_B1.png", "8b. Coupe axiale canule B1 / TIP_FREE [ORTHO]"),
    ("09_earbuds_in_case_open.png", "9. Écouteurs dans boîtier ouvert -95° [PERSP]"),
    ("10_case_closed.png", "10. Boîtier fermé 0° [PERSP]"),
    ("11_wireframe_topology.png", "11. Wireframe / topologie A2 v2 [PERSP]"),
    ("12_clearance_section_closed.png", "12. Coupe dégagements boîtier fermé [ORTHO]"),
]


def main() -> None:
    renders_dir = Path(__file__).resolve().parent.parent / "Renders"
    out_path = renders_dir / "NOVA_ONE_Greybox_v005_A2_Comparison_Sheet.png"

    cols = 4
    rows = 4
    cell_w, cell_h = 560, 315
    label_h = 34
    pad = 16
    header_h = 84
    footer_h = 38

    sheet_w = cols * cell_w + (cols + 1) * pad
    sheet_h = header_h + rows * (cell_h + label_h) + (rows + 1) * pad + footer_h

    canvas = Image.new("RGB", (sheet_w, sheet_h), (24, 25, 28))
    draw = ImageDraw.Draw(canvas)

    try:
        font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
        font_sub = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
        font_label = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        font_label = ImageFont.load_default()

    # Header bar
    draw.rectangle([(0, 0), (sheet_w, header_h)], fill=(34, 36, 40))
    draw.text(
        (pad, 16),
        "NOVA ONE A2 v2 — GREYBOX v005 (OPTION B / CANULE B1 / TIP_FREE) — PLANCHE DE CONTRÔLE",
        fill=(238, 240, 244),
        font=font_title,
    )
    draw.text(
        (pad, 50),
        "H=31,00mm · Tête 12,80×15,00×14,00mm · Canule Ø4,50/Ø4,90 L=3,60 (45°/0,55/30°, sans épaulement) · TIP_FREE Ø11,20 · Clay neutre (sans LookDev)",
        fill=(182, 188, 198),
        font=font_sub,
    )

    for idx, (fname, title) in enumerate(VIEWS):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (cell_w + pad)
        y0 = header_h + pad + r * (cell_h + label_h + pad)

        draw.rectangle([(x0, y0), (x0 + cell_w, y0 + label_h + cell_h)], fill=(36, 38, 43), outline=(65, 68, 76))
        draw.text((x0 + 10, y0 + 8), title, fill=(228, 232, 238), font=font_label)

        img_path = renders_dir / fname
        if img_path.exists():
            im = Image.open(img_path).convert("RGB")
            im = im.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            canvas.paste(im, (x0, y0 + label_h))
        else:
            draw.text((x0 + 20, y0 + label_h + 20), f"MISSING: {fname}", fill=(240, 90, 90), font=font_sub)

    # Empty info panel in remaining 2 slots (row 3, cols 2-3)
    info_x0 = pad + 2 * (cell_w + pad)
    info_y0 = header_h + pad + 3 * (cell_h + label_h + pad)
    info_x1 = pad + 4 * cell_w + 3 * pad
    info_y1 = info_y0 + label_h + cell_h
    draw.rectangle([(info_x0, info_y0), (info_x1, info_y1)], fill=(30, 32, 36), outline=(65, 68, 76))
    notes = [
        "PORTÉE & STATUT DE VALIDATION — MISSION 05",
        "",
        "• Géométrie Greybox construite : A2 v2 + Canule B1 + Embout TIP_FREE uniquement.",
        "• Boîtier v004 Stage 1 : repris intact sans modification (aucun logement moulé Étape 3).",
        "• Matériaux : argile neutre Greybox uniquement (aucun LookDev ni texture finale).",
        "• L'inspection technique par l'agent NE vaut PAS validation esthétique.",
        "",
        "STATUT ESTHÉTIQUE : TESTÉ — EN ATTENTE DE VALIDATION VISUELLE HUMAINE",
    ]
    for li, line in enumerate(notes):
        col_txt = (245, 200, 110) if "ATTENTE" in line else (210, 214, 222)
        draw.text((info_x0 + 24, info_y0 + 36 + li * 30), line, fill=col_txt, font=font_sub)

    # Footer
    draw.rectangle([(0, sheet_h - footer_h), (sheet_w, sheet_h)], fill=(34, 36, 40))
    draw.text(
        (pad, sheet_h - footer_h + 11),
        "Blender 5.1.0 Cycles Metal · Unités METRIC (1 BU = 1000 mm, affichage mm) · Aucun fichier antérieur modifié",
        fill=(160, 166, 176),
        font=font_sub,
    )

    canvas.save(out_path)
    print(f"Saved comparison sheet: {out_path}")


if __name__ == "__main__":
    main()
