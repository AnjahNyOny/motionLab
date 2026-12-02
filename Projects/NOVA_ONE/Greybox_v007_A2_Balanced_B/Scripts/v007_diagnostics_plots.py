"""
NOVA ONE A2 v2 — Mission 07 Diagnostic Technical Diagrams & 16-View Final Board
Version: 1.0.0

Generates (from Reports/audit_v007_Balanced_B.json & Renders/*.png, pure PIL + NumPy):
1. Renders/Diag_V1_TIP_FREE_Continuity.png
2. Renders/Diag_V2_DoubleFacet_Section_Normals.png
3. Renders/Diag_V3_Nozzle_B1_Collar_Zones.png
4. Renders/NOVA_ONE_v007_A2_Balanced_B_Final_Board.png
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_DIR / "Reports"
RENDERS_DIR = PROJECT_DIR / "Renders"

BG = (22, 24, 29)
CARD_BG = (31, 34, 41)
BORDER = (62, 67, 78)
GRID = (48, 52, 61)
AXIS_COL = (125, 134, 150)
TEXT_HI = (242, 244, 248)
TEXT_DIM = (176, 184, 198)
CYAN = (82, 209, 255)
AMBER = (248, 196, 92)
GREEN = (102, 217, 152)
CORAL = (255, 120, 108)
VIOLET = (182, 146, 255)

VIEWS_16 = [
    ("01_three_quarter_ext.png", "1. Trois-quarts extérieur [PERSP 85 mm]"),
    ("02_ortho_front.png", "2. Face orthographique [ORTHO R+L]"),
    ("03_ortho_profile.png", "3. Profil externe +X [ORTHO]"),
    ("04_ortho_rear.png", "4. Vue arrière +Y [ORTHO R+L]"),
    ("05_ortho_top.png", "5. Vue supérieure +Z [ORTHO]"),
    ("06_ortho_bottom.png", "6. Vue inférieure -Z [ORTHO]"),
    ("07_inner_ear_side.png", "7. Vue intérieure côté oreille -X [ORTHO]"),
    ("08_closeup_head_stem.png", "8. Gros plan tête-tige [PERSP]"),
    ("09_closeup_double_facet.png", "9. Gros plan double facette 8,5° [PERSP]"),
    ("10_closeup_microvent.png", "10. Gros plan micro-évent A1 [PERSP]"),
    ("11_closeup_nozzle_b1.png", "11. Gros plan canule B1 + collet [ORTHO]"),
    ("12_section_tip_free.png", "12. Coupe TIP_FREE G1 / B1 [ORTHO]"),
    ("13_wireframe.png", "13. Wireframe quads réels [PERSP]"),
    ("14_case_open_earbuds.png", "14. Écouteurs dans boîtier ouvert -95°"),
    ("15_case_closed.png", "15. Boîtier fermé 0°"),
    ("16_section_clearances.png", "16. Coupe jeux & dégagements 0° [ORTHO]"),
]


def _fonts(scale: int = 1):
    try:
        return (
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22 * scale),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15 * scale),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13 * scale),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11 * scale),
        )
    except Exception:
        d = ImageFont.load_default()
        return d, d, d, d


def _draw_arrow(draw: ImageDraw.ImageDraw, p0: tuple[float, float], p1: tuple[float, float], color: tuple[int, int, int], width: int = 3, head_len: float = 12.0) -> None:
    draw.line([p0, p1], fill=color, width=width)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1e-4:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    h1 = (p1[0] - head_len * ux + 0.45 * head_len * px, p1[1] - head_len * uy + 0.45 * head_len * py)
    h2 = (p1[0] - head_len * ux - 0.45 * head_len * px, p1[1] - head_len * uy - 0.45 * head_len * py)
    draw.polygon([p1, h1, h2], fill=color)


def _eval_bez_s_r(t: float) -> tuple[float, float]:
    alpha = math.radians(30.0)
    js = 7.95 + 0.35 * math.cos(alpha)
    jr = 2.40 + 0.35 * math.sin(alpha)
    p0 = (3.19, 5.60)
    p1 = (3.19 + 1.80, 5.60)
    p2 = (js - 2.40 * math.sin(alpha), jr + 2.40 * math.cos(alpha))
    p3 = (js, jr)
    u = 1.0 - t
    s = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    r = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return s, r


def _bezier_v005_r(s: float) -> float:
    u = max(0.0, min(1.0, (s - 3.19) / (7.95 - 3.19)))
    return 2.75 + 2.85 * (max(0.0, 1.0 - (u ** 1.80)) ** (1.0 / 1.80))


def generate_diag_v1(report: dict[str, Any]) -> Path:
    """Diag V1: Axial section of TIP_FREE + nose closeup demonstrating exact G1 tangency vs chord discretization."""
    v1 = report["verification_1_tip_free_continuity"]
    S = 2  # 2x supersampling for crisp antialiased lines
    W, H = 1800 * S, 940 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_lbl, f_sm = _fonts(S)

    draw.text((34 * S, 22 * S), "VÉRIFICATION 1 - CONTINUITÉ AXIALE DU TIP_FREE (TORE DE NEZ R0,35 <-> DÔME ANTÉRIEUR)", fill=TEXT_HI, font=f_title)
    draw.text(
        (34 * S, 54 * S),
        f"Raccord analytique à alpha = +30,0° en P_join = ({v1['p_join_mm'][0]:.4f} ; {v1['p_join_mm'][1]:.4f}) mm · Écart tangentes analytiques = {v1['analytical_tangent_diff_deg']:.4f}° (G1 EXACT, non G2)",
        fill=TEXT_DIM, font=f_sub,
    )

    # Left panel: full closed axial section (s in [0.6, 8.7], r in [0.0, 6.2])
    box1 = (34 * S, 96 * S, 980 * S, 895 * S)
    draw.rectangle(box1, fill=CARD_BG, outline=BORDER, width=2 * S)
    draw.text((52 * S, 110 * S), "A. Coupe axiale complète (demi-méridienne supérieure, 1 BU = 1 mm)", fill=AMBER, font=f_sub)

    s_min, s_max = 0.7, 8.65
    r_min, r_max = -0.3, 6.15

    def m1(s: float, r: float) -> tuple[float, float]:
        px0, py0, px1, py1 = box1[0] + 65 * S, box1[3] - 58 * S, box1[2] - 32 * S, box1[1] + 55 * S
        x = px0 + (s - s_min) / (s_max - s_min) * (px1 - px0)
        y = py0 - (r - r_min) / (r_max - r_min) * (py0 - py1)
        return (x, y)

    for sv in range(1, 9):
        draw.line([m1(sv, r_min), m1(sv, r_max)], fill=GRID, width=1 * S)
        draw.text((m1(sv, r_min)[0] - 12 * S, box1[3] - 45 * S), f"s={sv}", fill=TEXT_DIM, font=f_sm)
    for rv in range(0, 7):
        draw.line([m1(s_min, rv), m1(s_max, rv)], fill=GRID, width=1 * S)
        draw.text((box1[0] + 16 * S, m1(s_min, rv)[1] - 7 * S), f"r={rv}", fill=TEXT_DIM, font=f_sm)
    draw.line([m1(s_min, 0.0), m1(s_max, 0.0)], fill=AXIS_COL, width=2 * S)

    prof = v1["mesh_meridian_profile_sr_mm"]
    poly_pts = [m1(p[0], p[1]) for p in prof] + [m1(prof[0][0], prof[0][1])]
    draw.polygon([m1(p[0], p[1]) for p in prof], fill=(44, 54, 68))
    draw.line(poly_pts, fill=CYAN, width=3 * S)

    v005_pts = [m1(3.19 + (7.95 - 3.19) * i / 80.0, _bezier_v005_r(3.19 + (7.95 - 3.19) * i / 80.0)) for i in range(81)]
    draw.line(v005_pts, fill=CORAL, width=2 * S)

    pj = m1(v1["p_join_mm"][0], v1["p_join_mm"][1])
    draw.ellipse([pj[0] - 6 * S, pj[1] - 6 * S, pj[0] + 6 * S, pj[1] + 6 * S], fill=GREEN, outline=TEXT_HI, width=2 * S)
    draw.text((pj[0] - 195 * S, pj[1] - 36 * S), f"P_join G1 ({v1['p_join_mm'][0]:.3f}; {v1['p_join_mm'][1]:.3f})", fill=GREEN, font=f_lbl)
    draw.text((m1(6.15, 5.20)[0], m1(6.15, 5.20)[1]), "v005 (cassure 67,25° en s=7,95)", fill=CORAL, font=f_sm)
    draw.text((m1(2.15, 1.85)[0], m1(2.15, 1.85)[1]), "Alésage Ø4,10 mm (r=2,05)", fill=TEXT_DIM, font=f_sm)
    draw.text((m1(3.05, 5.82)[0], m1(3.05, 5.82)[1]), "Sommet Ø11,20 mm (s=3,19)", fill=TEXT_HI, font=f_sm)

    # Right panel: Zoom around nose join (s in [7.35, 8.42], r in [1.95, 4.05])
    box2 = (1004 * S, 96 * S, 1766 * S, 895 * S)
    draw.rectangle(box2, fill=CARD_BG, outline=BORDER, width=2 * S)
    draw.text((1022 * S, 110 * S), "B. Zoom raccord nez + distinction G0 / G1 / G2", fill=AMBER, font=f_sub)

    zs0, zs1 = 7.35, 8.42
    zr0, zr1 = 1.95, 4.05

    def m2(s: float, r: float) -> tuple[float, float]:
        px0, py0, px1, py1 = box2[0] + 58 * S, box2[3] - 250 * S, box2[2] - 28 * S, box2[1] + 55 * S
        x = px0 + (s - zs0) / (zs1 - zs0) * (px1 - px0)
        y = py0 - (r - zr0) / (zr1 - zr0) * (py0 - py1)
        return (x, y)

    for k in range(6):
        sv = 7.4 + 0.2 * k
        draw.line([m2(sv, zr0), m2(sv, zr1)], fill=GRID, width=1 * S)
        draw.text((m2(sv, zr0)[0] - 14 * S, m2(sv, zr0)[1] + 8 * S), f"{sv:.1f}", fill=TEXT_DIM, font=f_sm)
    for k in range(6):
        rv = 2.0 + 0.4 * k
        draw.line([m2(zs0, rv), m2(zs1, rv)], fill=GRID, width=1 * S)
        draw.text((box2[0] + 14 * S, m2(zs0, rv)[1] - 7 * S), f"{rv:.1f}", fill=TEXT_DIM, font=f_sm)

    tor_an = [m2(7.95 + 0.35 * math.cos(math.radians(-90 + 120 * i / 120)), 2.40 + 0.35 * math.sin(math.radians(-90 + 120 * i / 120))) for i in range(121)]
    dom_an = [m2(*_eval_bez_s_r(t)) for t in (0.785 + 0.215 * i / 120 for i in range(121)) if _eval_bez_s_r(t)[0] >= zs0 and _eval_bez_s_r(t)[1] <= zr1]
    draw.line(tor_an, fill=VIOLET, width=3 * S)
    if len(dom_an) >= 2:
        draw.line(dom_an, fill=CYAN, width=3 * S)

    v006_tor = [m2(7.95 + 0.35 * math.cos(math.radians(-90 + 15 * k)), 2.40 + 0.35 * math.sin(math.radians(-90 + 15 * k))) for k in range(9)]
    v006_prev = v006_tor[-2]
    v006_join = v006_tor[-1]
    v006_next = m2(*_eval_bez_s_r(15 / 16))
    draw.line([v006_prev, v006_join, v006_next], fill=CORAL, width=2 * S)
    for pt in (v006_prev, v006_join, v006_next):
        draw.ellipse([pt[0] - 4 * S, pt[1] - 4 * S, pt[0] + 4 * S, pt[1] + 4 * S], fill=CORAL)

    pj2 = m2(v1["p_join_mm"][0], v1["p_join_mm"][1])
    tx, ty = v1["t_torus_unit"]
    _draw_arrow(draw, pj2, m2(v1["p_join_mm"][0] + 0.28 * tx, v1["p_join_mm"][1] + 0.28 * ty), GREEN, width=3 * S, head_len=11 * S)
    _draw_arrow(draw, pj2, m2(v1["p_join_mm"][0] - 0.22 * tx, v1["p_join_mm"][1] - 0.22 * ty), AMBER, width=3 * S, head_len=11 * S)
    draw.ellipse([pj2[0] - 6 * S, pj2[1] - 6 * S, pj2[0] + 6 * S, pj2[1] + 6 * S], fill=TEXT_HI, outline=GREEN, width=2 * S)
    draw.text((m2(7.42, 2.55)[0], m2(7.42, 2.55)[1]), "Courbe dôme (Bézier)", fill=CYAN, font=f_sm)
    draw.text((m2(7.42, 2.38)[0], m2(7.42, 2.38)[1]), "Tore R0,35 mm", fill=VIOLET, font=f_sm)
    draw.text((m2(7.42, 2.21)[0], m2(7.42, 2.21)[1]), "Cordes v006 (9,454°)", fill=CORAL, font=f_sm)

    ic = (1022 * S, 675 * S, 1746 * S, 878 * S)
    draw.rectangle(ic, fill=(24, 27, 33), outline=BORDER, width=1 * S)
    lines = [
        ("G0 (Position)", "EXACT - P_torus(+30°) = P_dôme(t=1) = (8,253109 ; 2,575000) mm", GREEN),
        ("G1 (Tangente)", f"EXACT - T_tore = T_dôme = ({tx:.4f} ; +{ty:.4f}) [120,0000°], écart = 0,0000°", GREEN),
        ("G2 (Courbure)", f"NON - kappa_tore = {v1['curvature_torus_mm_inv']:.4f} mm^-1 != kappa_dôme = {v1['curvature_dome_at_join_mm_inv']:.4f} mm^-1", AMBER),
        ("Signification 9,454° (v006)", f"Discrétisation polygonale (n_tor={v1['v006_sampling']['n_tor']}, pas 15° -> 7,500° + corde 1,954°)", CORAL),
        ("Raffinement v007", f"n_tor={v1['v007_sampling']['n_tor']}, n_dome={v1['v007_sampling']['n_dome']} -> angle discret réduit à {v1['v007_sampling']['discrete_chord_angle_deg']}°", CYAN),
    ]
    yy = 688 * S
    for k, desc, col in lines:
        draw.text((1036 * S, yy), f"{k} :", fill=col, font=f_lbl)
        draw.text((1250 * S, yy), desc, fill=TEXT_HI, font=f_sm)
        yy += 36 * S

    out = img.resize((1800, 940), Image.Resampling.LANCZOS)
    out_path = RENDERS_DIR / "Diag_V1_TIP_FREE_Continuity.png"
    out.save(out_path)
    return out_path


def generate_diag_v2(report: dict[str, Any]) -> Path:
    """Diag V2: Cross-sections at Z=24 & Z=16.5, face normals, and central ridge Z-profile."""
    v2 = report["verification_2_double_facet"]
    S = 2
    W, H = 1800 * S, 980 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_lbl, f_sm = _fonts(S)

    draw.text((34 * S, 22 * S), "VÉRIFICATION 2 - DOUBLE FACETTE VARIANTE B (8,5° NOMINAL VS DIÈDRE MAX 21,351° & NORMALES)", fill=TEXT_HI, font=f_title)
    draw.text(
        (34 * S, 54 * S),
        f"Pente nominale = {v2['nominal_facet_half_angle_deg']}° (angle inter-plans {v2['nominal_inter_facet_angle_deg']}°) · Mesuré Z=24 : +/-{v2['measured_mid_facet_tilt_pos_y_deg']:.2f}° (total {v2['measured_inter_facet_angle_deg']:.2f}°) · Crête Y=0 = {v2['central_ridge_y0_dihedral_z24_deg']}° · Bord latéral = {v2['max_transverse_dihedral_edge']['dihedral_deg']}°",
        fill=TEXT_DIM, font=f_sub,
    )

    def draw_section_panel(box, title: str, sec: dict[str, Any], highlight_edge: dict[str, Any] | None, ridge_deg: float):
        draw.rectangle(box, fill=CARD_BG, outline=BORDER, width=2 * S)
        draw.text((box[0] + 18 * S, box[1] + 14 * S), title, fill=AMBER, font=f_sub)
        ymin, ymax = -8.2, 8.2
        xmin, xmax = -13.6, 3.2

        def mp(x: float, y: float) -> tuple[float, float]:
            px0, py0, px1, py1 = box[0] + 55 * S, box[3] - 48 * S, box[2] - 28 * S, box[1] + 55 * S
            px = px0 + (y - ymin) / (ymax - ymin) * (px1 - px0)
            py = py0 - (x - xmin) / (xmax - xmin) * (py0 - py1)
            return (px, py)

        for yv in range(-8, 9, 2):
            draw.line([mp(xmin, yv), mp(xmax, yv)], fill=GRID, width=1 * S)
            draw.text((mp(xmin, yv)[0] - 8 * S, box[3] - 36 * S), str(yv), fill=TEXT_DIM, font=f_sm)
        for xv in range(-12, 3, 2):
            draw.line([mp(xv, ymin), mp(xv, ymax)], fill=GRID, width=1 * S)
            draw.text((box[0] + 14 * S, mp(xv, ymin)[1] - 7 * S), str(xv), fill=TEXT_DIM, font=f_sm)
        draw.line([mp(xmin, 0.0), mp(xmax, 0.0)], fill=AXIS_COL, width=1 * S)
        draw.line([mp(0.0, ymin), mp(0.0, ymax)], fill=AXIS_COL, width=1 * S)

        poly = [mp(p[0], p[1]) for p in sec["ring_xy_mm"]]
        draw.polygon(poly, fill=(44, 54, 68), outline=CYAN)
        draw.line(poly + [poly[0]], fill=CYAN, width=3 * S)

        for idx, fn in enumerate(sec["outer_face_normals"]):
            if idx % 2 == 1 and abs(fn["y_mm"]) > 0.8:
                continue
            p_base = mp(fn["x_mm"], fn["y_mm"])
            p_tip = mp(fn["x_mm"] + 1.45 * fn["nx"], fn["y_mm"] + 1.45 * fn["ny"])
            col = GREEN if 1.4 <= abs(fn["y_mm"]) <= 2.9 else (AMBER if abs(fn["y_mm"]) > 3.2 else VIOLET)
            _draw_arrow(draw, p_base, p_tip, col, width=2 * S, head_len=8 * S)

        r_pt = mp(max(p[0] for p in sec["ring_xy_mm"]), 0.0)
        draw.ellipse([r_pt[0] - 5 * S, r_pt[1] - 5 * S, r_pt[0] + 5 * S, r_pt[1] + 5 * S], fill=VIOLET)
        draw.text((r_pt[0] - 68 * S, r_pt[1] - 82 * S), f"Crête Y=0 ({ridge_deg:.2f}°)", fill=VIOLET, font=f_sm)

        if highlight_edge is not None:
            mx, my, _ = highlight_edge["mid_mm"]
            hp = mp(mx, my)
            draw.ellipse([hp[0] - 7 * S, hp[1] - 7 * S, hp[0] + 7 * S, hp[1] + 7 * S], fill=CORAL, outline=TEXT_HI, width=2 * S)
            draw.line([hp, (hp[0] + 18 * S, hp[1] + 24 * S)], fill=CORAL, width=2 * S)
            draw.text((hp[0] - 110 * S, hp[1] + 28 * S), f"Bord max {highlight_edge['dihedral_deg']}°", fill=CORAL, font=f_lbl)

    draw_section_panel(
        (34 * S, 96 * S, 610 * S, 925 * S),
        "A. Coupe tête Z=24,00 mm & normales (+X en haut)",
        v2["section_z24"],
        None,
        v2["central_ridge_y0_dihedral_z24_deg"],
    )
    ridge_165 = min(v2["ridge_profile_vs_z"], key=lambda r: abs(r["z_mm"] - 16.5))["dihedral_deg"]
    draw_section_panel(
        (630 * S, 96 * S, 1206 * S, 925 * S),
        "B. Coupe cou Z=16,50 mm · Edge max 21,351° (Z=16,125)",
        v2["section_z165"],
        v2["max_transverse_dihedral_edge"],
        ridge_165,
    )

    box3 = (1226 * S, 96 * S, 1766 * S, 925 * S)
    draw.rectangle(box3, fill=CARD_BG, outline=BORDER, width=2 * S)
    draw.text((1244 * S, 110 * S), "C. Continuité de la crête centrale Y=0 (Z=1..30 mm)", fill=AMBER, font=f_sub)

    z0, z1 = 0.0, 31.0
    d0, d1 = 0.0, 12.0

    def m3(z: float, deg: float) -> tuple[float, float]:
        px0, py0, px1, py1 = box3[0] + 62 * S, 600 * S, box3[2] - 24 * S, 165 * S
        x = px0 + (z - z0) / (z1 - z0) * (px1 - px0)
        y = py0 - (deg - d0) / (d1 - d0) * (py0 - py1)
        return (x, y)

    for zv in range(0, 32, 5):
        draw.line([m3(zv, d0), m3(zv, d1)], fill=GRID, width=1 * S)
        draw.text((m3(zv, d0)[0] - 8 * S, 608 * S), f"Z={zv}", fill=TEXT_DIM, font=f_sm)
    for dv in range(0, 13, 3):
        draw.line([m3(z0, dv), m3(z1, dv)], fill=GRID, width=1 * S)
        draw.text((box3[0] + 16 * S, m3(z0, dv)[1] - 7 * S), f"{dv}°", fill=TEXT_DIM, font=f_sm)

    rpts = [m3(r["z_mm"], r["dihedral_deg"]) for r in v2["ridge_profile_vs_z"]]
    draw.line(rpts, fill=VIOLET, width=3 * S)
    for p in rpts:
        draw.ellipse([p[0] - 3 * S, p[1] - 3 * S, p[0] + 3 * S, p[1] + 3 * S], fill=CYAN)

    ic = (1244 * S, 648 * S, 1748 * S, 905 * S)
    draw.rectangle(ic, fill=(24, 27, 33), outline=BORDER, width=1 * S)
    txt_rows = [
        ("Définition 8,5° (nominale)", "Angle entre chaque plan facette et YZ (total 17,0°)", GREEN),
        ("Plateaux mesurés Z=24", f"+{v2['measured_mid_facet_tilt_pos_y_deg']:.2f}° / -{v2['measured_mid_facet_tilt_neg_y_deg']:.2f}° (écart -Y/+Y = {v2['measured_inter_facet_angle_deg']:.2f}°)", CYAN),
        ("Crête centrale Y=0", f"Adoucie R=0,34..0,45 mm · dièdre continu {v2['central_ridge_z4_to_28_min_max_deg'][0]}°..{v2['central_ridge_z4_to_28_min_max_deg'][1]}°", VIOLET),
        ("Origine du 21,351°", "Bord périphérique bouclier/flanc à (X=-0,408; Y=+/-2,703; Z=16,125)", CORAL),
        ("Conclusion technique", "Cohérent · 8,5° conservé (phénomènes géométriques distincts)", TEXT_HI),
    ]
    yy = 664 * S
    for k, val, col in txt_rows:
        draw.text((1258 * S, yy), f"{k} :", fill=col, font=f_lbl)
        draw.text((1268 * S, yy + 19 * S), val, fill=TEXT_HI, font=f_sm)
        yy += 46 * S

    out = img.resize((1800, 980), Image.Resampling.LANCZOS)
    out_path = RENDERS_DIR / "Diag_V2_DoubleFacet_Section_Normals.png"
    out.save(out_path)
    return out_path


def generate_diag_v3(report: dict[str, Any]) -> Path:
    """Diag V3: 3-zone axial proof for organic collar, functional B1 nozzle, and TIP_FREE bore clamp."""
    v3 = report["verification_3_nozzle_b1_collar"]
    v1 = report["verification_1_tip_free_continuity"]
    S = 2
    W, H = 1800 * S, 880 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_lbl, f_sm = _fonts(S)

    z1 = v3["zone_1_aesthetic_collar"]
    z2 = v3["zone_2_functional_B1_nozzle"]
    z3 = v3["zone_3_intentional_bore_interference"]

    draw.text((34 * S, 22 * S), "VÉRIFICATION 3 - SÉPARATION FONCTIONNELLE : COLLET ORGANIQUE / CANULE B1 / ALÉSAGE TIP_FREE", fill=TEXT_HI, font=f_title)
    draw.text(
        (34 * S, 54 * S),
        f"Fût Ø{z2['D_shaft_measured_mm']:.2f} mm · Collerette Ø{z2['D_flange_measured_mm']:.2f} mm · Rampes {z2['entry_ramp_measured_deg']:.2f}° / {z2['exit_ramp_measured_deg']:.2f}° · Aucun épaulement Ø5,30 mm · Mécanique silicone : NON CERTIFIÉ",
        fill=TEXT_DIM, font=f_sub,
    )

    box = (34 * S, 96 * S, 1766 * S, 645 * S)
    draw.rectangle(box, fill=CARD_BG, outline=BORDER, width=2 * S)

    s0, s1 = -1.25, 8.65
    r0, r1 = 0.0, 6.15

    def m(s: float, r: float) -> tuple[float, float]:
        px0, py0, px1, py1 = box[0] + 68 * S, box[3] - 58 * S, box[2] - 34 * S, box[1] + 54 * S
        x = px0 + (s - s0) / (s1 - s0) * (px1 - px0)
        y = py0 - (r - r0) / (r1 - r0) * (py0 - py1)
        return (x, y)

    draw.rectangle([m(-1.0, r1)[0], m(-1.0, r1)[1], m(0.12, r0)[0], m(0.12, r0)[1]], fill=(38, 45, 58))
    draw.rectangle([m(0.12, r1)[0], m(0.12, r1)[1], m(3.60, r0)[0], m(3.60, r0)[1]], fill=(32, 49, 44))
    draw.rectangle([m(z3["overlap_s_range_mm"][0], 2.45)[0], m(z3["overlap_s_range_mm"][0], 2.45)[1], m(z3["overlap_s_range_mm"][1], 2.05)[0], m(z3["overlap_s_range_mm"][1], 2.05)[1]], fill=(86, 46, 46))

    for sv in range(-1, 9):
        draw.line([m(sv, r0), m(sv, r1)], fill=GRID, width=1 * S)
        draw.text((m(sv, r0)[0] - 12 * S, box[3] - 42 * S), f"s={sv}", fill=TEXT_DIM, font=f_sm)
    for rv in range(0, 7):
        draw.line([m(s0, rv), m(s1, rv)], fill=GRID, width=1 * S)
        draw.text((box[0] + 18 * S, m(s0, rv)[1] - 7 * S), f"r={rv}", fill=TEXT_DIM, font=f_sm)
    draw.line([m(s0, 0.0), m(s1, 0.0)], fill=AXIS_COL, width=2 * S)

    noz_pts = [m(p["s_mm"], p["r_max_mm"]) for p in v3["nozzle_outer_rings_sr"]]
    draw.line(noz_pts, fill=GREEN, width=3 * S)
    draw.line([m(0.80, 0.0), m(0.80, 1.40), m(3.52, 1.40), m(3.60, 1.48)], fill=GREEN, width=2 * S)

    tip_pts = [m(p[0], p[1]) for p in v1["mesh_meridian_profile_sr_mm"]]
    tip_pts.append(tip_pts[0])
    draw.line(tip_pts, fill=CYAN, width=3 * S)

    collar_curve = [m(0.1200, 2.25), m(0.06, 2.45), m(-0.08, 3.00), m(-0.28, 3.80), m(-0.52, 4.40)]
    draw.line(collar_curve, fill=AMBER, width=4 * S)
    draw.line([m(0.12, 0.0), m(0.12, 5.2)], fill=AMBER, width=2 * S)
    draw.line([m(1.40, 0.0), m(1.40, 3.2)], fill=VIOLET, width=2 * S)

    draw.text((m(-1.12, 5.95)[0], m(-1.12, 5.95)[1]), "ZONE 1 : Collet", fill=AMBER, font=f_lbl)
    draw.text((m(-1.12, 5.60)[0], m(-1.12, 5.60)[1]), "(s <= +0,12 mm)", fill=AMBER, font=f_sm)
    draw.text((m(0.35, 5.95)[0], m(0.35, 5.95)[1]), "ZONE 2 : Canule B1 fonctionnelle (Ø4,50 / Ø4,90, sans Ø5,30)", fill=GREEN, font=f_lbl)
    draw.text((m(1.45, 2.58)[0], m(1.45, 2.58)[1] - 22 * S), f"ZONE 3 : Serrage alésage seul (s={z3['overlap_s_range_mm'][0]}..{z3['overlap_s_range_mm'][1]})", fill=CORAL, font=f_sm)
    draw.text((m(0.22, 1.80)[0], m(0.22, 1.80)[1]), f"Fût libre: {z1['untouched_shaft_span_before_tip_mm']:.2f} mm", fill=VIOLET, font=f_sm)
    draw.text((m(4.05, 0.85)[0], m(4.05, 0.85)[1]), f"0 pénétration externe (jeu core = {z3['external_clearance_core_ext_mm']} mm, cloche = {z3['external_clearance_bell_mm']} mm)", fill=CYAN, font=f_lbl)

    cards = [
        ("ZONE 1 - TRANSITION ORGANIQUE COQUE", AMBER, [
            "Portée coque au collet : r = 4,40 mm, lift = 0,38 mm",
            f"Extension max sur fût : s_max = {z1['collar_s_range_near_shaft_mm'][1]:.4f} mm (plafond 0,12)",
            f"Fût intact avant embout : {z1['untouched_shaft_span_before_tip_mm']:.4f} mm",
            f"Jeu Body <-> TIP_FREE : {z1['body_to_tip_clearance_mm']:.4f} mm",
        ]),
        ("ZONE 2 - GÉOMÉTRIE FONCTIONNELLE B1", GREEN, [
            f"Fût lisse : Ø{z2['D_shaft_measured_mm']:.2f} mm (sans épaulement Ø5,30)",
            f"Plateau collerette : Ø{z2['D_flange_measured_mm']:.2f} mm sur {z2['flange_plateau_len_mm']:.4f} mm",
            f"Rampes : {z2['entry_ramp_measured_deg']:.2f}° arrière / {z2['exit_ramp_measured_deg']:.2f}° avant",
            f"Longueur exposée : {z2['L_exposed_measured_mm']:.2f} mm (+{z2['L_embedded_root_measured_mm']:.2f} mm ancrage)",
        ]),
        ("ZONE 3 - INTERFACE ALÉSAGE & LIMITES", CORAL, [
            f"Recouvrement : inner_bore uniquement (s in [{z3['overlap_s_range_mm'][0]}, {z3['overlap_s_range_mm'][1]}])",
            f"Pénétration externe : AUCUNE (core={z3['external_clearance_core_ext_mm']} / bell={z3['external_clearance_bell_mm']})",
            f"Géométrie B1 : {v3['status_geometry_b1']} (sur maillage final)",
            f"Déformation / rétention silicone : {v3['status_silicone_mechanics']}",
        ]),
    ]
    for i, (ct, col, rows) in enumerate(cards):
        cx0 = (34 + i * 586) * S
        cbox = (cx0, 665 * S, cx0 + 560 * S, 855 * S)
        draw.rectangle(cbox, fill=CARD_BG, outline=col, width=2 * S)
        draw.text((cx0 + 16 * S, 678 * S), ct, fill=col, font=f_lbl)
        yy = 712 * S
        for row in rows:
            draw.text((cx0 + 16 * S, yy), row, fill=TEXT_HI, font=f_sm)
            yy += 32 * S

    out = img.resize((1800, 880), Image.Resampling.LANCZOS)
    out_path = RENDERS_DIR / "Diag_V3_Nozzle_B1_Collar_Zones.png"
    out.save(out_path)
    return out_path


def generate_final_16_board(report: dict[str, Any]) -> Path:
    f_title, f_sub, f_lbl, _ = _fonts(1)
    cell_w, cell_h = 560, 350
    label_h = 28
    pad = 14
    head_h = 84
    foot_h = 40
    cols = 4
    rows = 4
    W = pad + cols * (cell_w + pad)
    H = head_h + rows * (cell_h + label_h + pad) + foot_h

    board = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(board)

    draw.text((pad, 14), "NOVA ONE A2 v2 — MISSION 07 : VARIANTE B (BALANCED A2) — PLANCHE GREYBOX FINALE (16 VUES)", fill=TEXT_HI, font=f_title)
    draw.text(
        (pad, 46),
        "Cotes 12,80×15,00×31,00 mm · Double facette 8,5° · Canule B1 (Ø4,50/Ø4,90, sans Ø5,30) · TIP_FREE G1 raffiné · Argile neutre sans LookDev",
        fill=TEXT_DIM, font=f_sub,
    )

    for idx, (fname, title) in enumerate(VIEWS_16):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cell_w + pad)
        y0 = head_h + r * (cell_h + label_h + pad)
        draw.text((x0 + 4, y0 + 4), title, fill=TEXT_DIM, font=f_lbl)
        with Image.open(RENDERS_DIR / fname) as im:
            resized = im.convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            board.paste(resized, (x0, y0 + label_h))

    draw.rectangle([pad, H - foot_h + 4, W - pad, H - 6], fill=(32, 46, 38), outline=GREEN, width=1)
    draw.text(
        (pad + 14, H - foot_h + 11),
        f"STATUT : {report['freeze_status']}   |   Mécanique silicone : NON CERTIFIÉ   |   LookDev / Étape 3 / Animation : NON EXÉCUTÉS",
        fill=GREEN, font=f_lbl,
    )
    out_path = RENDERS_DIR / "NOVA_ONE_v007_A2_Balanced_B_Final_Board.png"
    board.save(out_path)
    return out_path


def main() -> None:
    report = json.loads((REPORTS_DIR / "audit_v007_Balanced_B.json").read_text())
    p1 = generate_diag_v1(report)
    p2 = generate_diag_v2(report)
    p3 = generate_diag_v3(report)
    p4 = generate_final_16_board(report)
    for p in (p1, p2, p3, p4):
        print(f"Saved {p}")


if __name__ == "__main__":
    main()
