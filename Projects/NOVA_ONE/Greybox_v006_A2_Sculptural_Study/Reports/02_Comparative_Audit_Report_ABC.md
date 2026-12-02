# Rapport Comparatif d'Audit Technique — Mission 06 (Variantes A, B, C)

- **Date :** 2026-12-01
- **Projet :** `Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/`
- **Environnement d'exécution :** Blender `5.1.0` / Python `3.13.9` / Cycles `METAL (Apple M1 (GPU - 7 cores))` / `METRIC`, `scale_length = 1.0`, `1 BU = 1000 mm`
- **Sources JSON auditées :**
  - [`audit_Variant_A.json`](./audit_Variant_A.json)
  - [`audit_Variant_B.json`](./audit_Variant_B.json)
  - [`audit_Variant_C.json`](./audit_Variant_C.json)
- **Références préservées en lecture seule :** `Greybox_v004`, `Greybox_v005_A2`, `References` (strictement non modifiées)

---

## 1. Paramètres sculpturaux distinctifs des trois variantes

| Paramètre sculptural (`VARIANT_SPECS`) | Variante A — Organic Flow | Variante B — Balanced A2 | Variante C — Architectural A2 |
|---|---:|---:|---:|
| Angle de double facette externe (`facet_angle_deg`) | `4,5°` | `8,5°` | `12,5°` |
| Rayon d'arête centrale tête / tige (`ridge_radius_head / stem`) | `1,35 / 0,90 mm` | `0,45 / 0,34 mm` | `0,22 / 0,18 mm` |
| Dépouille latérale d'épaulement (`shoulder_inset_mm`) | `0,04 mm` | `0,18 mm` | `0,32 mm` |
| Largeur plateau facette tête (`facet_w_head_mm` / ratio tige) | `4,40 mm` (`0,70`) | `4,70 mm` (`0,75`) | `5,10 mm` (`0,80`) |
| Exposant super-ellipse tige / tête (`p_stem / p_head`) | `2,35 / 2,05` | `2,75 / 2,45` | `3,25 / 2,85` |
| Galbe externe pied de tige (`camber_bottom_x_mm`) | `-0,35 mm` | `-0,22 mm` | `-0,12 mm` |
| Retrait arrière conque (`rear_shoulder_tuck_mm`) | `0,35 mm` | `0,45 mm` | `0,55 mm` |
| Collerette organique racine nozzle (`collar_radius / lift`) | `4,80 / 0,42 mm` (`93` verts) | `4,40 / 0,38 mm` (`94` verts) | `4,00 / 0,34 mm` (`87` verts) |

---

## 2. Métrologie dimensionnelle, topologie et intégrité des maillages

Toutes les échelles objet (locales et monde) valent strictement `(1.0, 1.0, 1.0)` avec déterminant `det = +1.0` et symétrie L/R obtenue par miroir géométrique réel (`ngons = 0` sur tous les écouteurs).

| Objet (R et L identiques en cotes locales) | Variante A | Variante B | Variante C |
|---|---|---|---|
| `Body` — Boîte englobante locale `[X, Y, Z]` (mm) | `12,80 × 15,00 × 31,00` | `12,80 × 15,00 × 31,00` | `12,80 × 15,00 × 31,00` |
| `Body` — Volume signé R / Surface R | `2043,1592 mm³` / `944,6276 mm²` | `2089,0670 mm³` / `965,3986 mm²` | `2089,3934 mm³` / `977,5488 mm²` |
| `Body` — Topologie (`verts / faces / quads / tris / ngons`) | `3650 / 3648 / 3648 / 0 / 0` | `3650 / 3648 / 3648 / 0 / 0` | `3650 / 3648 / 3648 / 0 / 0` |
| `Body` — Intégrité (`non_manif / self_int / islands / normals_ok`) | `0 / 0 / 1 / True` | `0 / 0 / 1 / True` | `0 / 0 / 1 / True` |
| `Nozzle` B1 — Boîte locale / Vol / Surf (`tris=128`, caps radiaux) | `4,90 × 4,90 × 4,60 mm` · `57,8101 mm³` · `121,9835 mm²` | Idem | Idem |
| `Nozzle` B1 — Topologie / Intégrité | `2114 v / 2176 f (2048 q, 128 t) · 0 / 0 / 1 / True` | Idem | Idem |
| `Tip` (`TIP_FREE` G1) — Boîte locale / Vol / Surf | `11,20 × 11,20 × 7,30 mm` · `238,4420 mm³` · `648,1393 mm²` | Idem | Idem |
| `Tip` (`TIP_FREE` G1) — Topologie / Intégrité | `5696 v / 5696 q (0 t, 0 ngons) · 0 / 0 / 1 / True` | Idem | Idem |

### Micro-évent horizontal A1 (isolé localement sans perturbation globale des anneaux de tête)

| Mesure réelle du micro-évent A1 | Variante A | Variante B | Variante C |
|---|---|---|---|
| Largeur X × Hauteur Z mesurée (`7` faces en retrait) | `2,8867 × 0,4183 mm` | `2,8919 × 0,4179 mm` | `2,8952 × 0,4174 mm` |
| Centre XZ / Plage Y du fond / Profondeur nominale | `(-6,0989 ; 25,1565)` · `[6,5742 ; 6,9942]` · `0,45 mm` | `(-6,0972 ; 25,1565)` · `[6,7342 ; 6,9942]` · `0,45 mm` | `(-6,0965 ; 25,1571)` · `[6,8212 ; 7,0008]` · `0,45 mm` |

---

## 3. Résolution des défauts géométriques de v005 (Continuité & `TIP_FREE` G1)

| Indicateur géométrique / topologique | v005 (Référence) | Variante A | Variante B | Variante C |
|---|---:|---:|---:|---:|
| Bande horizontale externe `max dièdre` (`Z ∈ [22,0 ; 25,5]`, seuil `< 3°`) | `8,96°–9,62°` (saillante) | **`2,295°`** (`PASS`) | **`1,988°`** (`PASS`) | **`1,796°`** (`PASS`) |
| Dièdre transversal max double facette externe (`X > -1,8`, `Z ∈ [16 ; 28]`) | Quasi imperceptible (`6,5°` dilué) | **`7,741°`** | **`21,351°`** | **`18,107°`** |
| **Zone globale cou+racine collet** `inner_head_stem_neck_max_dihedral_deg` (`X < -4,5`, `Z ∈ [13 ; 20,5]`, seuil `< 15°`) | `40,88°` (`Z=17,6`) | `23,718°` (`False` à `Z=20,163`) | `22,695°` (`False` à `Z=20,171`) | `21,706°` (`False` à `Z=20,180`) |
| ↳ **Décomposition exacte — Courbure pure du cou tête-tige** (`Z ∈ [13,0 ; 18,8]`, hors périmètre collet) | `40,88°` (`Z=17,6`) | **`6,601°`** (`Z=15,75`) | **`9,432°`** (`Z=15,75`) | **`14,547°`** (`Z=16,50`) |
| ↳ **Décomposition exacte — Crête locale du collet organique** (`Z = 20,16–20,18 mm`) | Aucun collet (intersection brute) | `23,718°` (`X=-11,55, Y=-0,914`) | `22,695°` (`X=-11,574, Y=-0,912`) | `21,706°` (`X=-11,499, Y=-0,338`) |
| Canule B1 — Point d'émergence collet (`max_s_near_shaft_mm`) & exclusion `Ø 5,30 mm` | Brut (`+0,134 mm`) / Exclu | `0,12 mm` / Exclu (`True`) | `0,12 mm` / Exclu (`True`) | `0,12 mm` / Exclu (`True`) |
| `TIP_FREE` — Jonction G1 dôme/tore (`nose_join_alpha = 30,0°`, discrétisation `n_tor = 8`) | `67,25°` (`s=7,95 mm`) | **`9,454°`** | **`9,454°`** | **`9,454°`** |

> **Précision transparente sur `neck_kink_reduced_vs_v005_40_88deg = False` :**  
> Dans `audit_Variant_{A,B,C}.json`, le test automatique `inner_head_stem_neck_max_dihedral_deg < 15.0°` s'évalue sur la boîte `X < -4,5, Z ∈ [13,0 ; 20,5]`, qui recouvre à la fois le cou tête-tige (`Z = 13,0–18,8 mm`) et le bord inférieur du bossage organique du collet nozzle (`Z ≈ 20,16–20,18 mm, X ≈ -11,5 mm`). L'inspection directe dans Blender confirme que sur la jonction tête-tige pure (`Z ∈ [13,0 ; 18,8]`), le pincement maximal de `40,88°` en v005 tombe à **`6,601°`** (A), **`9,432°`** (B) et **`14,547°`** (C), tous strictement sous `15°`, tandis que la valeur `21,7°–23,7°` provient exclusivement de la bordure haute du collet nozzle à `Z = 20,16–20,18 mm`.

---

## 4. Synthèse complète des Audits A à F (A, B, C)

### Audits A (intra-écouteur), B (`TIP_FREE` ↔ `Nozzle` B1), E (extraction `+Z`), F (symétrie)

| Audit / Métrique exacte | Variante A | Variante B | Variante C |
|---|---|---|---|
| **Audit A** — `R_Body ↔ R_Tip` (mm) | `1,2804` (`SEPARATED`) | `1,2800` (`SEPARATED`) | `1,2800` (`SEPARATED`) |
| **Audit A** — `R_Tip ↔ L_Tip` / `R_Body ↔ L_Body` (mm) | `4,2953` / `21,4000` | `4,2953` / `21,4000` | `4,2953` / `21,4000` |
| **Audit A** — `Body ↔ Nozzle` (ancrage racine intentionnel) | `OVERLAP` (`R=169 / L=170`) | `OVERLAP` (`R=169 / L=170`) | `OVERLAP` (`R=169 / L=170`) |
| **Audit B** — Zone recouvrement `TIP_FREE ↔ Nozzle` (R & L) | `inner_bore` uniquement (`True`) | `inner_bore` uniquement (`True`) | `inner_bore` uniquement (`True`) |
| **Audit B** — Jeu `Nozzle ↔ Tip_CoreExterior` / `Tip_Bell` (mm) | `0,4495` / `2,2715` | `0,4495` / `2,2715` | `0,4495` / `2,2715` |
| **Audit E** — Extraction `+Z` (`0 → 45 mm`, couvercle `-95°`) | `3,7624 mm` (`0` col, `0` incert) | `3,6424 mm` (`0` col, `0` incert) | `3,5741 mm` (`0` col, `0` incert) |
| **Audit E** — Statut / Dégagement à `+45 mm` | `VALIDÉ TECHNIQUEMENT` (`True`) | `VALIDÉ TECHNIQUEMENT` (`True`) | `VALIDÉ TECHNIQUEMENT` (`True`) |
| **Audit F** — Erreur Hausdorff miroir `Body / Nozzle / Tip` (mm) | `0,0 / 0,0 / 0,0` | `0,0 / 0,0 / 0,0` | `0,0 / 0,0 / 0,0` |
| **Audit F** — Écart volume `L ↔ R` (`Body / Nozzle / Tip`, mm³) | `0,0015 / 0,0 / 0,0` | `0,0036 / 0,0 / 0,0` | `0,0075 / 0,0 / 0,0` |

### Audit C — Jeu statique boîtier fermé (`0°`, en mm)

| Paire mesurée (`R_*`, `L_*` symétrique) | Variante A | Variante B | Variante C |
|---|---:|---:|---:|
| `NOVA_Case_Base ↔ R_Body` | `3,7624` | `3,6424` | `3,5741` |
| `Base_HingeBoss ↔ R_Body` | `4,1358` | `4,0572` | `4,0030` |
| `NOVA_Case_Lid_Liner ↔ R_Body` | `2,0622` | `1,9864` | `1,9147` |
| `NOVA_Case_Lid ↔ R_Body` | `2,7251` | `2,6471` | `2,5721` |
| `NOVA_Case_Hinge_Base ↔ R_Body` | `5,8247` | `5,5967` | `5,4884` |
| `NOVA_Case_Hinge_Lid ↔ R_Body` | `5,0290` | `4,8142` | `4,7056` |
| `R_Nozzle` (toutes pièces boîtier, A/B/C identiques) | min `7,4908` (`Lid_Liner`) · `8,6026` (`Base`) | Idem | Idem |
| `R_Tip` (toutes pièces boîtier, A/B/C identiques) | min `4,3260` (`Lid_Liner`) · `5,4342` (`Base`) | Idem | Idem |

### Audit D — Balayage cinématique couvercle (`0° → -95°`, `0` collision, `0` intervalle incertain)

Toutes les `18` paires mobiles passent `VALIDÉ TECHNIQUEMENT` pour les 3 variantes. Distances minimales critiques (`d_min` / `d_eff = d_min - eps_chord_tot`) :

| Paire critique (`R` et `L` identiques) | Variante A (`d_min / d_eff`) | Variante B (`d_min / d_eff`) | Variante C (`d_min / d_eff`) | Angle crit. |
|---|---:|---:|---:|---:|
| `NOVA_Case_Lid_Liner ↔ Body` (`eps=0,1223`) | `2,0622 / 1,9399 mm` | `1,9864 / 1,8641 mm` | `1,9147 / 1,7924 mm` | `0,0°` |
| `NOVA_Case_Lid ↔ Body` (`eps=0,1223`) | `2,7251 / 2,6028 mm` | `2,6471 / 2,5248 mm` | `2,5721 / 2,4498 mm` | `0,0°` |
| `NOVA_Case_Hinge_Lid ↔ Body` (`eps=0,0400`) | `5,0290 / 4,9890 mm` | `4,8142 / 4,7742 mm` | `4,7056 / 4,6656 mm` | `0,0°` |
| `NOVA_Case_Lid_Liner ↔ Tip` (`eps=0,1041`) | `4,1985 / 4,0944 mm` | `4,1985 / 4,0944 mm` | `4,1985 / 4,0944 mm` | `-5,0°` |
| `NOVA_Case_Lid ↔ Tip` (`eps=0,1041`) | `4,8725 / 4,7684 mm` | `4,8725 / 4,7684 mm` | `4,8725 / 4,7684 mm` | `-5,0°` |
| `NOVA_Case_Lid_Liner ↔ Nozzle` (`eps=0,1003`) | `7,3607 / 7,2604 mm` | `7,3607 / 7,2604 mm` | `7,3607 / 7,2604 mm` | `-5,0°` |

---

## 5. Performances d'exécution mesurées (`Logs/v006_Variant_*.log`)

| Métrique d'exécution | Variante A | Variante B | Variante C |
|---|---:|---:|---:|
| Durée totale (`build / audit / render / total`) | `0,058 / 76,418 / 19,808 / 96,332 s` | `0,053 / 78,486 / 16,917 / 95,491 s` | `0,053 / 80,153 / 16,677 / 96,917 s` |
| Pic mémoire (`Peak RSS`) | `589,36 MB` | `663,22 MB` | `652,45 MB` |
