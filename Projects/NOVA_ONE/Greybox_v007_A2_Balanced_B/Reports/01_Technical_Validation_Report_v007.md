# Rapport Technique Détaillé — Mission 07 : NOVA ONE A2 Balanced B (Validation Finale & Geometry Freeze)

- **Date :** 2026-12-01
- **Direction esthétique retenue :** **Variante B — Balanced A2** (arbitrage humain issu de Mission 06)
- **Statut global :** **`GREYBOX A2 BALANCED B — TECHNICALLY VALIDATED, PENDING FINAL HUMAN APPROVAL`**
- **Environnement d'exécution :** Blender `5.1.0` / Python `3.13.9` / Cycles `METAL (Apple M1 (GPU - 7 cores))` / `METRIC`, `scale_length = 1.0`, `1 BU = 1000 mm`
- **Scène autonome figée :** [`NOVA_ONE_v007_A2_Balanced_B.blend`](../Blender/NOVA_ONE_v007_A2_Balanced_B.blend) (`is_autonomous = True`, `0` bibliothèque externe, `0` image externe)
- **Source JSON complète :** [`audit_v007_Balanced_B.json`](./audit_v007_Balanced_B.json)

---

## 1. Vérification 1 — Continuité du `TIP_FREE` (Clarification `G1` à `α = 30°` vs `9,454°`)

Visualisation associée : [`Diag_V1_TIP_FREE_Continuity.png`](../Renders/Diag_V1_TIP_FREE_Continuity.png) et [`12_section_tip_free.png`](../Renders/12_section_tip_free.png).

### 1.1 Identification exacte des deux surfaces raccordées et position

1. **Surface 1 (tore de nez acoustique) :** arc circulaire de rayon `R = 0,3500 mm`, centré en `(s_c = 7,9500 ; r_c = 2,4000) mm`, parcouru de `α = -90,0°` (raccord alésage en `(7,9500 ; 2,0500) mm`) à **`α = +30,0°`**.
2. **Surface 2 (dôme antérieur) :** courbe de Bézier cubique $C^\infty$ définie par les pôles :
   - $P_0 = (3,190000\text{ ; }5,600000)\text{ mm}$ (sommet `Ø 11,2000 mm`)
   - $P_1 = (4,990000\text{ ; }5,600000)\text{ mm}$
   - $P_2 = (7,053109\text{ ; }4,653461)\text{ mm}$
   - $P_3 = (8,253109\text{ ; }2,575000)\text{ mm}$
3. **Position exacte du raccord :** $P_{\text{join}} = \mathbf{(8,253109\text{ ; }2,575000)\text{ mm}}$.

### 1.2 Évaluation analytique des tangentes et distinction G0 / G1 / G2

En parcourant le profil méridien dans le sens croissant d'abscisse curviligne (alésage $\to$ tore $\to P_{\text{join}} \to$ dôme vers le sommet) :

| Propriété au point $P_{\text{join}}$ | Tore $R = 0,35\text{ mm}$ ($\alpha = +30,0^\circ$) | Dôme Bézier cubique ($t = 1$) | Verdict |
|---|---|---|---|
| **G0 — Position** | $(8,253109\text{ ; }2,575000)\text{ mm}$ | $(8,253109\text{ ; }2,575000)\text{ mm}$ | **EXACT (`0,000000 mm`)** |
| **G1 — Tangente unitaire** | $T_{\text{tor}} = (-\sin 30^\circ, \cos 30^\circ) = (-0,500000\text{ ; }+0,866025)$ (`120,0000°`) | $T_{\text{dome}} = (-0,500000\text{ ; }+0,866025)$ (`120,0000°`) | **EXACT (`écart = 0,000000°`)** |
| **G2 — Courbure signée $\kappa$** | $\kappa_{\text{tor}} = -1 / 0,35 = \mathbf{-2,8571\text{ mm}^{-1}}$ | $\kappa_{\text{dome}}(1) = \mathbf{-0,1520\text{ mm}^{-1}}$ (à $t=0$ : $-0,1948\text{ mm}^{-1}$) | **NON G2** (saut de courbure géométrique normal à un raccord congé/dôme) |

**Conclusion mathématique :** Les courbes analytiques sous-jacentes sont **réellement G1 exactes** (et **G0 exactes**, **non G2**).

### 1.3 Signification exacte de `9,454°` en v006 et raffinement appliqué en v007

- **Explication du `9,454°` (v006) :** Cette valeur ne provenait **pas** d'un défaut de tangence analytique, mais exclusivement de l'**erreur de discrétisation par cordes polygonales** du profil méridien v006 (`n_tor = 8`, soit un pas angulaire de `15,0°` sur le tore, produisant un angle de corde de $120^\circ - 112,50^\circ = \mathbf{7,500^\circ}$, additionné à un angle de corde de $121,9542^\circ - 120^\circ = \mathbf{1,9542^\circ}$ sur le premier segment du dôme à `n_dome = 16` ; somme = **`9,454°`**).
- **Correction appliquée en v007 (sans modifier aucune cote fonctionnelle ni courbe analytique) :** Raffinement d'échantillonnage méridien de `(n_tor = 8, n_dome = 16)` à **`(n_tor = 24, n_dome = 32)`** :
  - Angle discret au raccord sur le maillage réel : réduit de **`9,454°`** (v006) à **`3,474°`** (v007 : corde tore `117,5051°`, corde dôme `120,9791°`).
  - L'indice $k = 18$ de `n_tor = 24` tombe toujours exactement sur $\alpha = 0,0^\circ$, préservant strictement `s ∈ [1,0000 ; 8,3000] mm`, `L = 7,3000 mm`, `Ø_ext = 11,2000 mm`, `Ø_bore = 4,1000 mm`, `Ø_core_ext = 5,8000 mm`, et `8576` quads purs (`0` non-manifold, `0` auto-intersection).
  - Aucun faux modèle déformé `TIP_ASSEMBLED` n'a été généré.
  - **Statut V1 :** **`VALIDÉ`** (pour G0/G1 exacts et raffinement maillage) ; comportement mécanique silicone : **`NON CERTIFIÉ`**.

---

## 2. Vérification 2 — Double Facette Variante B (`8,5°` nominal vs `21,351°` mesuré)

Visualisation associée : [`Diag_V2_DoubleFacet_Section_Normals.png`](../Renders/Diag_V2_DoubleFacet_Section_Normals.png) et [`09_closeup_double_facet.png`](../Renders/09_closeup_double_facet.png).

### 2.1 Origine et décomposition des deux grandeurs mesurées

| Grandeur | Définition / Localisation sur `NOVA_Earbud_R_Body` | Normales / Méthode de calcul | Valeur mesurée |
|---|---|---|---|
| **Angle nominal `8,5°`** | Inclinaison de chaque demi-facette par rapport au plan `YZ` (`x_facet_plane = x_out - tan(8,5°)·(sqrt(y² + r²) - r)`) | Angle théorique entre plateaux `-Y` et `+Y` : $2 \times 8,5^\circ = \mathbf{17,0^\circ}$ | **`±8,270°`** au milieu des plateaux à `Z = 24 mm` (angle inter-plans **`16,539°`**) |
| **Crête centrale `Y = 0`** | Ligne médiane continue d'intersection adoucie des deux facettes (`r_ridge = 0,34 → 0,45 mm`) | `e.calc_face_angle()` entre les deux faces adjacentes de part et d'autre de `Y = 0` (`n0 = [0,9969 ; -0,0782 ; +0,0002]`, `n1 = [0,9969 ; +0,0782 ; +0,0002]`) | **`8,975°`** à `Z = 23,625 mm` (`5,321° → 8,982°` continu sur `Z ∈ [4 ; 28] mm`) |
| **Dièdre max `21,351°`** | **Arête latérale périphérique bouclier ↔ flanc** (`(X = -0,408 ; Y = ±2,703 ; Z = 16,125 mm)`) | Transition entre le bord du plateau facette (`n1 = [0,9673 ; ±0,2529 ; -0,0183]`) et le flanc courbe rentrant avec dépouille `shoulder_inset = 0,18 mm` (`n0 = [0,8095 ; ±0,5796 ; -0,0933]`) | **`21,351°`** (`18,769°` en coupe tête à `Z = 23,625 mm, Y = ±3,922 mm`) |

### 2.2 Top 6 des arêtes transversales mesurées et continuité de la crête centrale

1. `(X = -0,408 ; Y = ±2,703 ; Z = 16,125 mm)` : **`21,351°`** (bord latéral périphérique bouclier/flanc en transition cou/tête).
2. `(X = -0,727 ; Y = ±3,723 ; Z = 26,625 mm)` : **`20,158°`** (bord latéral périphérique bouclier/flanc en haut de tête).
3. `(X = -0,555 ; Y = ±3,773 ; Z = 22,125 mm)` : **`19,897°`** (bord latéral périphérique bouclier/flanc à mi-tête).

**Continuité de la crête centrale (`Y = 0`) :** vérifiée sur toute la hauteur `Z = 1,27 → 28,77 mm` sans rupture : elle monte progressivement de `4,599°` (`Z=1,27`) à `5,549°` (`Z=6,35`), `6,499°` (`Z=12,73`), `7,743°` (`Z=17,62`), atteint un maximum de **`8,982°`** sur le haut de tête (`Z=24,38`) puis s'amortit souplement vers le dôme sommital (`4,255°` à `Z=28,77`).

**Décision technique :** `8,5°` et `21,351°` mesurent deux entités géométriques distinctes (inclinaison du plateau vs transition latérale périphérique bouclier/flanc). L'angle nominal `8,5°` est strictement conservé. **Statut V2 :** **`VALIDÉ`**.

---

## 3. Vérification 3 — Collerette organique et canule B1 (Séparation des 3 zones)

Visualisation associée : [`Diag_V3_Nozzle_B1_Collar_Zones.png`](../Renders/Diag_V3_Nozzle_B1_Collar_Zones.png), [`11_closeup_nozzle_b1.png`](../Renders/11_closeup_nozzle_b1.png) et [`12_section_tip_free.png`](../Renders/12_section_tip_free.png).

| Zone | Bornes axiales / radiales mesurées sur maillages finaux | Constat technique exact |
|---|---|---|
| **Zone 1 — Transition esthétique organique (coque `Body`)** | `collar_radius = 4,40 mm`, `collar_lift = 0,38 mm` (`94` sommets déplacés) · près du fût (`ρ ≤ 2,45 mm`) : `s ∈ [-0,7327 ; +0,1200] mm` · `X_loc ≥ -12,8000 mm` préservé | N'empiète pas sur la zone fonctionnelle ni sur la collerette B1 ; laisse **`1,2800 mm`** de fût lisse libre avant la face arrière du noyau `TIP_FREE` (`s = 1,4000 mm`) et un jeu physique `Body ↔ Tip` de **`1,2800 mm`**. |
| **Zone 2 — Géométrie fonctionnelle B1 (`Nozzle`)** | Fût lisse `Ø 4,5000 mm` (`r = 2,2500 mm`, `s ∈ [-0,6000 ; 2,4669]`) · plateau collerette `Ø 4,9000 mm` (`r = 2,4500 mm`, `s ∈ [2,7331 ; 3,2286]`, longueur `0,4955 mm`) · rampe d'entrée mesurée **`45,000°`** · rampe de sortie mesurée **`30,009°`** · `L_exposée = 3,6000 mm` · `L_ancrage = 1,0000 mm` (`s_min = -1,0000 mm`) · `max_D = 4,9000 mm` | **Aucun épaulement `Ø 5,30 mm`** (`rear_shoulder_530_excluded = True`). Dimensions, point d'émergence et orientation (`az = 10°`, `el = -12°`) intégralement préservés. |
| **Zone 3 — Interférence intentionnelle (`Nozzle` ↔ `TIP_FREE`)** | Recouvrement mesuré **uniquement** sur `inner_bore` (`s ∈ [1,4000 ; 3,6500] mm`, `r ∈ [2,0500 ; 2,5500] mm`) · `core_exterior` séparé à **`0,4495 mm`** · `bell` séparée à **`2,2715 mm`** | **Zéro pénétration externe** du silicone ni sur l'enveloppe extérieure du noyau ni sur la cloche ni sur le corps. |

- **Statut géométrie B1 :** **`VALIDÉ`**
- **Propriétés mécaniques / rétention / déformation du silicone :** **`NON CERTIFIÉ`**

---

## 4. Audits complets sur la scène Blender finale (`NOVA_ONE_v007_A2_Balanced_B.blend`)

### 4.1 Audit A — Métrologie, topologie, intégrité et séparation intra-écouteur

| Objet (R et L identiques) | Boîte locale (mm) | Topologie (`v / f / q / t / ng`) | Non-manif / Dégén. / Auto-int / Îlots / Normales ext. | Échelle / `det` | Statut |
|---|---|---|---|---|---|
| `NOVA_Earbud_R_Body` / `L_Body` | `12,8000 × 15,0000 × 31,0000` | `3650 / 3648 / 3648 / 0 / 0` | `0 / 0 / 0 / 1 / True` (`vol = 2089,067 mm³`, `aire = 965,3986 mm²`) | `(1,1,1)` / `+1,0` | **`VALIDÉ`** |
| `NOVA_Earbud_R_Nozzle` / `L_Nozzle` | `4,9000 × 4,9000 × 4,6000` | `2114 / 2176 / 2048 / 128 / 0` | `0 / 0 / 0 / 1 / True` (`vol = 57,8101 mm³`) | `(1,1,1)` / `+1,0` | **`VALIDÉ`** |
| `NOVA_Earbud_R_Tip` / `L_Tip` | `11,2000 × 11,2000 × 7,3000` | `8576 / 8576 / 8576 / 0 / 0` | `0 / 0 / 0 / 1 / True` (`vol = 236,9832 mm³`, `aire = 651,8678 mm²`) | `(1,1,1)` / `+1,0` | **`VALIDÉ`** |

- Séparations intra-écouteur : `R_Body ↔ R_Tip = 1,2800 mm` (`L = 1,2800 mm`), `R_Tip ↔ L_Tip = 4,2953 mm`, `R_Body ↔ L_Body = 21,4000 mm`, `Assembly_R ↔ Assembly_L = 4,2953 mm` (`0` collision externe ; `Body ↔ Nozzle` ancrage racine intentionnel `s ∈ [-1,00 ; +0,12] mm`) → **`VALIDÉ`**.
- Continuité surfacique complémentaire : bande horizontale externe (`Z ∈ [22,0 ; 25,5]`) = **`1,988°`** (`< 3°`, `VALIDÉ`) ; cou pur tête-tige (`Z ∈ [13,0 ; 18,8]`) = **`9,432°`** à `[-6,768 ; 0,184 ; 15,75]` (`< 15°`, **`VALIDÉ`**) ; bordure locale collet (`Z = 20,171 mm`) = **`22,695°`** (transition géométrique locale du bossage autour de l'axe nozzle).

### 4.2 Audit B — Interface canule B1 et `TIP_FREE`

- `R` et `L` : `confined_strictly_to_intended_bore_clamp = True`, `overlap_triangle_zones = ["inner_bore"]`, `s ∈ [1,4000 ; 3,6500] mm`, `r ∈ [2,0500 ; 2,5500] mm`, `Nozzle ↔ CoreExterior = 0,4495 mm`, `Nozzle ↔ Bell = 2,2715 mm` → **`VALIDÉ`** (géométrique) ; rétention silicone : **`NON CERTIFIÉ`**.

### 4.3 Audit C — Intégration au boîtier fermé (`0°`)

| Cible boîtier (v004) | `R_Body` / `L_Body` (mm) | `R_Nozzle` / `L_Nozzle` (mm) | `R_Tip` / `L_Tip` (mm) | Statut |
|---|---:|---:|---:|---|
| `NOVA_Case_Base` | `3,6424` | `8,6026` | `5,4326` | **`VALIDÉ`** |
| `Base_HingeBoss` | `4,0572` | `8,9165` | `5,9749` | **`VALIDÉ`** |
| `NOVA_Case_Lid_Liner` | `1,9864` | `7,4908` | `4,3247` | **`VALIDÉ`** |
| `NOVA_Case_Lid` | `2,6471` | `8,1414` | `4,9756` | **`VALIDÉ`** |
| `NOVA_Case_Hinge_Base` | `5,5967` | `10,4600` | `7,6114` | **`VALIDÉ`** |
| `NOVA_Case_Hinge_Lid` | `4,8142` | `9,9415` | `7,2227` | **`VALIDÉ`** |

*(Note héritée de la géométrie v004 du boîtier : `NOVA_Case_Hinge_Base` et `NOVA_Case_Hinge_Lid` conservent leurs géométries multi-îlots de référence v004 non modifiées, sans aucune collision avec les écouteurs).*

### 4.4 Audit D — Balayage cinématique couvercle (`0° → -95°`)

Sur l'ensemble des `18` paires mobiles (`NOVA_Case_Lid`, `NOVA_Case_Lid_Liner`, `NOVA_Case_Hinge_Lid` × `R/L Body, Nozzle, Tip`), **`0` collision** et **`0` intervalle non certifié** (`VALIDÉ` sur les 18 paires) :
- Paire la plus critique : `NOVA_Case_Lid_Liner ↔ R/L_Body` (`24` angles / `23` intervalles, `r_axis = 27,715 mm`, `eps_chord_tot = 0,1223 mm`) → `d_min = 1,9864 mm` à `0,0°`, **`d_eff_min = 1,8641 mm`** → **`VALIDÉ`**.
- `NOVA_Case_Lid ↔ R/L_Body` → `d_min = 2,6471 mm` à `0,0°`, **`d_eff_min = 2,5248 mm`** → **`VALIDÉ`**.
- `NOVA_Case_Lid_Liner ↔ R/L_Tip` → `d_min = 4,1985 mm` à `-5,0°`, **`d_eff_min = 4,0972 mm`** → **`VALIDÉ`**.
- `NOVA_Case_Lid ↔ R/L_Tip` → `d_min = 4,8725 mm` à `-5,0°`, **`d_eff_min = 4,7712 mm`** → **`VALIDÉ`**.
- `NOVA_Case_Hinge_Lid ↔ R/L_Body` → `d_min = 4,8142 mm` à `0,0°`, **`d_eff_min = 4,7742 mm`** → **`VALIDÉ`**.

### 4.5 Audit E — Extraction verticale `+Z` (`0 → 45 mm`, couvercle à `-95°`)

- `24` positions testées (`23` intervalles certifiés), **`0` collision**, **`0` intervalle non certifié**, `min_dist = 3,6424 mm` à `dz = 0,0 mm`, dégagement complet au-dessus de `Base` et en avant de `Lid` à `dz = +45,0 mm` (`True`) → **`VALIDÉ`**.

### 4.6 Audit F — Symétrie gauche/droite réelle (`L ↔ R`)

- `L_Body ↔ R_Body` : erreur Hausdorff miroir = **`0,0 mm`**, erreur bbox = `0,0 mm`, écart volume = `0,0036 mm³`, mêmes comptages sommets/faces, échelles `(1,1,1)`, `det = +1,0` → **`VALIDÉ`**.
- `L_Nozzle ↔ R_Nozzle` et `L_Tip ↔ R_Tip` : Hausdorff = **`0,0 mm`**, bbox = `0,0 mm`, écart volume = `0,0 mm³`, échelles `(1,1,1)`, `det = +1,0` → **`VALIDÉ`**.

---

## 5. Tableau Comparatif Avant / Après (`v005 → v006 Var B → v007 Frozen Var B`)

| Indicateur mesuré | v005 (Mission 05) | v006 Variante B | v007 Frozen B | Évolution v006 → v007 / Verdict |
|---|---:|---:|---:|---|
| Dimensions `Body` (mm) | `12,80 × 15,00 × 31,00` | `12,80 × 15,00 × 31,00` | `12,80 × 15,00 × 31,00` | Identiques (`VALIDÉ`) |
| Bande horizontale `Z = 24 mm` | `8,96°–9,62°` | `1,988°` | `1,988°` | Éliminée (`VALIDÉ`) |
| Pincement cou tête-tige (`Z ≤ 18,8`) | `40,88°` | `9,432°` | `9,432°` | Identique (`VALIDÉ`) |
| Double facette `8,5°` / max bord latéral | `6,5°` dilué | `8,5°` / `21,351°` | `8,5°` / `21,351°` | Phénomènes distincts expliqués (`VALIDÉ`) |
| `TIP_FREE` tangence analytique nez | Discontinuité `90°` (`67,25°` discret) | `0,0000°` (G1) / `9,454°` discret | `0,0000°` (G1) / **`3,474°`** discret | Échantillonnage `n_tor=24, n_dome=32`, `8576` quads (`VALIDÉ`) |
| `TIP_FREE` cotes / `Ø_bore` / `Ø_ext` | `11,2 × 7,3 / 4,10` | `11,2 × 7,3 / 4,10` | `11,2 × 7,3 / 4,10` | Cotes nominales préservées (`VALIDÉ`) |
| `Lid_Liner ↔ Body` (`d_min / d_eff`) | `2,0329 / 1,9056 mm` | `1,9864 / 1,8641 mm` | `1,9864 / 1,8641 mm` | `0` collision, `0` incertain (`VALIDÉ`) |
| Extraction `+Z` (`0→45 mm`) / Hausdorff L↔R | `VALIDÉ` / `0,0 mm` | `3,6424 mm` / `0,0 mm` | `3,6424 mm` / `0,0 mm` | Identique (`VALIDÉ`) |
| Comportement mécanique silicone | `NON CERTIFIÉ` | `NON CERTIFIÉ` | **`NON CERTIFIÉ`** | Aucune simulation FEA |
