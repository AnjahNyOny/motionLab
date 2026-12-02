# Diagnostic Technique Préalable — NOVA ONE A2 v2 (`Greybox_v005_A2`)

- **Date :** 2026-12-01
- **Objet :** Identification factuelle et mesurée des causes géométriques et topologiques des défauts relevés lors de l'évaluation indépendante de la Mission 05, avant toute reconstruction comparative dans `Greybox_v006_A2_Sculptural_Study/`.
- **Sources inspectées (lecture seule) :**
  - [`a2_v2_geometry.py`](../../Greybox_v005_A2/Scripts/a2_v2_geometry.py)
  - [`mission05_geometry_audit.json`](../../Greybox_v005_A2/Reports/mission05_geometry_audit.json)
  - [`NOVA_ONE_Greybox_v005_A2.blend`](../../Greybox_v005_A2/Blender/NOVA_ONE_Greybox_v005_A2.blend)

---

## 1. Cause démontrée de la bande horizontale parasite (`Z = 24,0–25,5 mm`)

Deux mécanismes combinés dans `a2_v2_geometry.py` produisent directement la cassure horizontale visible sur la face externe en `01a`, `01b`, `06` et `11` :

1. **Discontinuité de saut ($C^{-1}$) dans `x_out(z)` à `Z = 24,00 mm` :**
   - Dans `body_section_params(z)`, pour $z \le 24,00\text{ mm}$, `x_out = 0.00000 mm` (constant).
   - Pour $z > 24,00\text{ mm}$, la formule passe à `x_out = min(0.0, smin(0.0, x_out_raw, 0.35))`. Or à $z = 24,00^+$, `x_out_raw = 0.0`, et la fonction `smin(0.0, 0.0, 0.35)` vaut $-\frac{0,35}{4} = \mathbf{-0,08750\text{ mm}}$.
   - Ce saut brutal de `-0,0875 mm` à travers `Z = 24,00 mm` génère une dérivée seconde mesurée $\frac{d^2 x_{\text{out}}}{dz^2} = \mathbf{-34,928\text{ mm}^{-1}}$ et un angle dièdre horizontal parasite de **`8,96°–9,62°`** en pleine face externe `+X`.
2. **Concentration globale de 7 anneaux horizontaux serrés (`Z = 24,52 → 25,95 mm`) :**
   - Pour supporter le micro-évent arrière A1 (`Z_center = 25,20 ± 0,325 mm`), `_body_z_levels()` insère `7` anneaux espacés de `dz = 0,125–0,1625 mm` qui font le tour complet (`360°`) de la tête (contre `dz = 0,60–0,90 mm` ailleurs).
   - Cette bande d'anneaux étroits crée une rupture de densité de facettes visible sur toute la face externe (confirmée dans `11_wireframe_topology.png`).

---

## 2. Cause démontrée du pincement et de la transition anguleuse tête / tige (`Z = 17,0–18,8 mm`)

- **Mécanisme exact :** dans `body_section_params(z)`, la demi-largeur de tête `s_h = (1 - ((24 - z)/7)^2.15)^(1/2.15)` démarre en $z = 17,00\text{ mm}$ avec une pente verticale infinie ($\frac{ds_h}{dz}\to +\infty$).
- **Conséquence mesurée sur la courbe :**
  - Entre $z = 16,50$ et $18,80\text{ mm}$, la pente de la face interne `dx_in / dz` saute de **`-0,085`** à **`-2,643`** et la pente de demi-largeur `dry / dz` saute de **`+0,090`** à **`+1,384`** sur moins de `1,5 mm` de hauteur (`d2_xin = -3,900`, `d2_ry = +2,688` à `z = 17,50 mm`).
  - Sur le maillage Blender évalué (`NOVA_Earbud_R_Body`), l'angle dièdre interne maximal dans le cou (`X < -4,5 mm`) atteint **`40,88°`** à `z = 17,6 mm` (et `22,66°` à `z = 17,0 mm`), produisant exactement l'angle rentrant sec en `05_closeup_head_stem` et l'étranglement « sucette » en `03_ortho_profile`.

---

## 3. Cause démontrée de la faible lisibilité de la double facette externe A2

- Dans `eval_body_ring_point()`, la double facette utilise une pente de seulement `6,5°` combinée à un rayon d'arête large (`r_ridge = 0,55 → 1,00 mm`) et un fondu progressif `w_blend` sur `u_lat ∈ [0,84 ; 1,18]`.
- Sur la tête, l'angle dièdre maximal transversal sur le plateau externe reste dilué sans arête de lumière franche, ce qui rend la double facette quasi imperceptible sous éclairage neutre (`01a`, `03`, `06`).

---

## 4. Cause démontrée du raccord brutal nozzle ↔ coque et du micro-évent

- **Nozzle ↔ coque :** Le cylindre `Ø 4,50 mm` de la canule B1 coupe la surface de tête courbe (`p ≈ 2,2`) entre `s = -0,538 mm` et `s = +0,134 mm` sans aucun bossage ou congé organique sur la coque (`07_closeup_nozzle_flange_B1`).
- **Micro-évent A1 :** Centré à `X_loc = -6,40 mm` (`width = 3,20 mm`, `height = 0,65 mm`, `depth = 0,45 mm`), sa position arrière combinée au chanfrein de grille apparaît en très légère encoche sur la silhouette arrière supérieure de `03_ortho_profile.png` et impose la bande d'anneaux de §1.

---

## 5. Cause démontrée du décrochement au nez de `TIP_FREE` (`s = 7,95 mm`)

- **Mécanisme exact :** dans `tip_free_profile_mm()`, le tore de nez (`R = 0,35 mm`, centré en `(7,95 ; 2,40)`) se termine à `(s = 7,9500 ; r = 2,7500)` avec une tangente horizontale pure (`180°` géométrique ; dernier segment à **`171,00°`**).
- La courbe du dôme antérieur $R_{\text{ext}}(s) = 2,75 + 2,85(1 - u^{1,80})^{1/1,80}$ arrive en `(7,9500 ; 2,7500)` avec une pente verticale infinie ($\frac{dr}{ds} \to -\infty$, soit `90°` théorique ; premier segment `s = 7,95 → 7,82` à **`103,75°`**).
- **Discontinuité angulaire mesurée :** $171,00^\circ - 103,75^\circ = \mathbf{67,25^\circ}$ (théorique $90^\circ$) exactement au point `s = 7,95 mm`, expliquant directement la marche saillante observée en `08_closeup_tip_free` et `08b_section_nozzle_tip_B1`.

---

## 6. Enveloppes et distances de référence mesurées sur v005 (base à préserver / surpasser)

- **Dimensions locales `Body` :** `12,8000 × 15,0000 × 31,0000 mm` (`Origin_R_world = (+23,50 ; +0,50 ; +9,50) mm`).
- **Dimensions locales `Nozzle` B1 :** `4,9000 × 4,9000 × 4,6000 mm` (`s ∈ [-1,00 ; +3,60] mm`, fût `Ø 4,50 mm`, plateau `Ø 4,90 mm`, `44,988° / 30,003°`, sans épaulement `Ø 5,30 mm`).
- **Dimensions locales `Tip` (`TIP_FREE`) :** `11,2000 × 11,2000 × 7,3000 mm` (`s ∈ [1,00 ; 8,30] mm`, alésage `Ø 4,10 mm`, fût `Ø 5,80 mm`).
- **Distances exactes clés v005 :**
  - `R_Body ↔ R_Tip` : **`1,5112 mm`**
  - `R_Tip ↔ L_Tip` : **`4,2959 mm`**
  - `NOVA_Case_Lid_Liner ↔ R_Body` (min cinématique `0° → -95°`) : **`2,0329 mm`** (`d_eff = 1,9056 mm` à `0,0°`)
  - `NOVA_Case_Base ↔ R_Body` (`0°`) : **`3,5771 mm`** (`Base_HingeBoss` : **`3,9834 mm`**)
