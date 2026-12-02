# Rapport d'Audit Géométrique et Cinématique — MISSION 05 : NOVA ONE A2 v2 (Option B / Canule B1)

- **Date :** 2026-12-01
- **Scène auditée :** [`NOVA_ONE_Greybox_v005_A2.blend`](../Blender/NOVA_ONE_Greybox_v005_A2.blend)
- **Données brutes complètes :** [`mission05_geometry_audit.json`](mission05_geometry_audit.json)
- **Journal d'exécution :** [`mission05_execution.log`](../Logs/mission05_execution.log)

---

## 1. Méthodologie, tolérances numériques et bornes d'erreur

- **Maillages audités :** maillages Blender évalués réels (`evaluated_get(depsgraph)`), transformés dans l'espace monde (unités `METRIC`, `scale_length = 1.0`, `1 BU = 1000 mm`, affichage `MILLIMETERS`).
- **Collisions & distances :**
  1. Test d'intersection `BVHTree.overlap` sur surfaces triangulées.
  2. Test d'inclusion (`CONTAINED`) par lancer de 3 rayons non colinéaires (vote majoritaire) pour tout maillage fermé manifold.
  3. Calcul de **distance euclidienne exacte triangle-à-triangle** (`closest_point_on_tri` + distance exacte segment-segment sur les 9 paires d'arêtes), avec élagage bilatéral exact par inégalité triangulaire sans seuil de distance maximal.
- **Tolérance numérique :** `1e-4 mm` (tolérance d'arrondi de maille / bord d'anneau de serrage `3,651 mm`).
- **Certification cinématique continue (`0° → -95°`) :** sur chaque intervalle `[a0, a1]`, on vérifie :
  $$d_{\text{eff}}(a_0) + d_{\text{eff}}(a_1) > 2\,R_{\text{axis}}\,\sin\!\left(\frac{|a_1 - a_0|}{2}\right), \quad d_{\text{eff}} = d_{\text{tri}} - \varepsilon_{\text{chord,tot}}$$
  avec bornes conservatives de discrétisation de corde : `0,0973 mm` (`Case_Base`, `Lid`, `Lid_Liner`), `0,0150 mm` (`Hinge_Base`, `Hinge_Lid`), `0,0300 mm` (`Body`), `0,0030 mm` (`Nozzle`), `0,0068 mm` (`Tip`).
- **Certification extraction verticale (`+Z`, `0 → 45 mm`) :** sur chaque intervalle `[z0, z1]`, on vérifie $d_{\text{tri}}(z_0) + d_{\text{tri}}(z_1) > |z_1 - z_0|$ puis le dégagement libre complet au-dessus de la coque base et devant le couvercle ouvert à `dz = 45,00 mm`.

---

## 2. Audit par objet (Dimensions, Transformations, Intégrité, Topologie)

### 2.1 Composants Écouteurs (`PRODUCT_EARBUDS`)

| Objet | Dimensions locales (mm) | Scale / Det | Sommets / Faces | Quads / Tris / Ngons | Non-Manifold / Auto-Int. / Dégén. | Îlots | Volume signé ($\text{mm}^3$) | Normales ext. |
|---|---|---|---|---|---|---|---|---|
| `NOVA_Earbud_R_Body` | `12,80 × 15,00 × 31,00` | `(1,1,1)` / `+1,0` | `3562 / 3560` | `3560 / 0 / 0` | `0 / 0 / 0` | `1` | `1987,8063` | OK |
| `NOVA_Earbud_R_Nozzle` | `4,90 × 4,90 × 4,60` | `(1,1,1)` / `+1,0` | `2114 / 2176` | `2048 / 128 / 0` | `0 / 0 / 0` | `1` | `57,8101` | OK |
| `NOVA_Earbud_R_Tip` | `11,20 × 11,20 × 7,30` | `(1,1,1)` / `+1,0` | `5248 / 5248` | `5248 / 0 / 0` | `0 / 0 / 0` | `1` | `241,5164` | OK |
| `NOVA_Earbud_L_Body` | `12,80 × 15,00 × 31,00` | `(1,1,1)` / `+1,0` | `3562 / 3560` | `3560 / 0 / 0` | `0 / 0 / 0` | `1` | `1987,8061` | OK |
| `NOVA_Earbud_L_Nozzle` | `4,90 × 4,90 × 4,60` | `(1,1,1)` / `+1,0` | `2114 / 2176` | `2048 / 128 / 0` | `0 / 0 / 0` | `1` | `57,8101` | OK |
| `NOVA_Earbud_L_Tip` | `11,20 × 11,20 × 7,30` | `(1,1,1)` / `+1,0` | `5248 / 5248` | `5248 / 0 / 0` | `0 / 0 / 0` | `1` | `241,5165` | OK |

- **Qualité des surfaces de réflexion :**
  - `Body` : `100 %` quads (`3560 / 3560`), `p95` dièdre = `18,83°` (`max = 129,78°` sur les arêtes d'entrée du micro-évent A1 en creux), zéro triangle ou n-gon sur les surfaces de réflexion.
  - `Tip` (`TIP_FREE`) : `100 %` quads (`5248 / 5248`), `0` pôle (`poles_val3 = 0`, `poles_val5plus = 0`), `p95` dièdre = `22,50°`.
  - `Nozzle` (B1) : `2048` quads sur toutes les surfaces extérieures et l'alésage acoustique ; `128` triangles exclusivement aux 2 pôles cachés (racine enfouie dans la tête à `s = -1,00 mm` et fond acoustique interne à `s = 0,80 mm`).

### 2.2 Métrologie directe B1 & `TIP_FREE` (sur sommets Blender)

- **Canule B1 (`R` & `L`) :**
  - Fût lisse mesuré (`s ∈ [0,00 ; 2,45] mm`) : **`Ø 4,5000 mm`** (`max_diameter_s_lt_245 = 4,5000 mm`, **épaulement arrière `Ø 5,30 mm` absent**).
  - Rampe arrière mesurée : **`44,988°`** (`45,00°` analytique).
  - Plateau nominal mesuré : **`Ø 4,9000 mm`** (sommets théoriques `s = 2,70 → 3,25 mm`, `0,55 mm` avec congés `R 0,08 mm`).
  - Rampe avant mesurée : **`30,003°`** (`30,00°` analytique), face frontale exacte à **`s = 3,6000 mm`**, racine enfouie à `s = -1,0000 mm`.
- **Embout `TIP_FREE` (`R` & `L`) :**
  - Intervalle axial : **`s ∈ [1,0000 ; 8,3000] mm`** (`L = 7,3000 mm`).
  - Enveloppe extérieure : **`Ø 11,2000 mm`**.
  - Alésage interne libre : **`Ø 4,1000 mm`**.
  - Fût silicone libre (`s ∈ [1,48 ; 3,60] mm`) : **`Ø 5,8000 mm`** (`paroi = 0,8500 mm`).
  - Nez acoustique (`s = 7,95 mm`, tore `R 0,35 mm`) : **`Ø 5,5000 mm`**.

### 2.3 Boîtier v004 Stage 1 (vérification de non-modification)

Les 5 pièces du boîtier (`NOVA_Case_Base`, `NOVA_Case_Lid`, `NOVA_Case_Lid_Liner`, `NOVA_Case_Hinge_Base`, `NOVA_Case_Hinge_Lid`) conservent exactement leurs dimensions (`64,0 × 27,6 × 47,0 mm` fermé), `non_manifold_edges = 0`, `scale = (1, 1, 1)` et `det = +1,0`.

---

## 3. Résultats des Audits Spécifiques A à F

### Audit A — `Body ↔ Head / Tip` et séparation `L ↔ R`

| Paire | Statut BVH | Distance exacte `d_tri` (mm) | Interprétation |
|---|---|---|---|
| `R_Body ↔ R_Tip` | `SEPARATED` | **`1,5112`** | Dégagement franc tête/tige ↔ embout (`0` collision) |
| `L_Body ↔ L_Tip` | `SEPARATED` | **`1,5112`** | Dégagement franc tête/tige ↔ embout (`0` collision) |
| `R_Tip ↔ L_Tip` | `SEPARATED` | **`4,2959`** | Séparation centrale inter-embouts (`X = ±2,148 mm`) |
| `R_Body ↔ L_Body` | `SEPARATED` | **`21,4000`** | Séparation des têtes acoustiques |
| `R_Nozzle ↔ L_Nozzle` | `SEPARATED` | **`13,4764`** | Séparation des canules |
| `R_Body ↔ R_Nozzle` / `L` | `OVERLAP` | `0,0000` | Contact d'ancrage racine intentionnel (`s ≤ 0,13 mm`) |

### Audit B — `Tip ↔ Nozzle` (différenciation stricte)

| Cas audité | Côté `R` | Côté `L` | Verdict |
|---|---|---|---|
| **1. Contact/interférence intentionnelle `Nozzle ↔ Tip_InnerBore`** | `OVERLAP` (`416` paires) | `OVERLAP` (`421` paires) | Confiné exclusivement à `inner_bore`, `s ∈ [1,40 ; 3,65] mm`, `r ∈ [2,05 ; 2,55] mm` |
| **2. Surface extérieure du fût silicone `Nozzle ↔ Tip_CoreExterior`** | `SEPARATED` (**`0,4495 mm`**) | `SEPARATED` (**`0,4495 mm`**) | `0` pénétration (marge nominale `+0,45 mm`) |
| **3. Cloche `Nozzle ↔ Tip_Bell`** | `SEPARATED` (**`2,2715 mm`**) | `SEPARATED` (**`2,2715 mm`**) | `0` pénétration |
| **4. Tête / Corps `Tip ↔ Body`** | `SEPARATED` (**`1,5112 mm`**) | `SEPARATED` (**`1,5112 mm`**) | `0` collision |
| **5. Boîtier `Tip ↔ Case`** | `SEPARATED` (**`≥ 4,3333 mm`** à `0°`, **`≥ 4,2042 mm`** à `-5°`) | `SEPARATED` (**`≥ 4,3333 mm`** / **`≥ 4,2042 mm`**) | `0` collision |
| **Confinement strict à la zone de serrage** | **`True`** | **`True`** | **VALIDÉ TECHNIQUEMENT (modèle rigide)** |

### Audit C — `Earbuds ↔ Case` (statique `0°`, fermé)

Distances exactes `d_tri` en mm (identiques pour `R` et `L`, `0` collision partout) :

| Composant | `NOVA_Case_Base` | `Base_HingeBoss` *(isolé)* | `NOVA_Case_Lid_Liner` | `NOVA_Case_Lid` | `NOVA_Case_Hinge_Base` | `NOVA_Case_Hinge_Lid` |
|---|---:|---:|---:|---:|---:|---:|
| **`Body`** | `3,5771` | `3,9834` | **`2,0329`** | `2,6962` | `5,5520` | `4,8049` |
| **`Nozzle` (B1)** | `8,6026` | `8,9165` | `7,4908` | `8,1414` | `10,4600` | `9,9415` |
| **`Tip` (`TIP_FREE`)** | `5,4372` | `5,9749` | `4,3333` | `4,9844` | `7,6114` | `7,2227` |

### Audit D — Cinématique continue (`0° → -95°`, 18 paires mobiles)

Toutes les paires (`NOVA_Case_Lid`, `NOVA_Case_Lid_Liner`, `NOVA_Case_Hinge_Lid` × `Body`, `Nozzle`, `Tip` côtés `R` et `L`) ont obtenu **`0` collision** et **`0` intervalle non certifié** (`19/19` intervalles certifiés après déduction de la borne de corde $\varepsilon_{\text{chord,tot}}$) :

| Paire mobile (`R` et `L` identiques) | `R_axis` (mm) | $\varepsilon_{\text{tot}}$ (mm) | `d_tri,min` (mm) | `d_eff,min` (mm) | Angle critique | Intervalles certifiés | Statut |
|---|---:|---:|---:|---:|---:|---:|---|
| `Lid_Liner ↔ Body` | `27,7150` | `0,1273` | **`2,0329`** | **`1,9056`** | `0,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Lid ↔ Body` | `29,7528` | `0,1273` | `2,6962` | `2,5689` | `0,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Hinge_Lid ↔ Body` | `2,6239` | `0,0450` | `4,8049` | `4,7599` | `0,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Lid_Liner ↔ Tip` | `27,7150` | `0,1041` | `4,2042` | `4,1001` | `-5,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Lid ↔ Tip` | `29,7528` | `0,1041` | `4,8766` | `4,7725` | `-5,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Hinge_Lid ↔ Tip` | `2,6239` | `0,0218` | `7,2227` | `7,2009` | `0,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Lid_Liner ↔ Nozzle` | `27,7150` | `0,1003` | `7,3607` | `7,2604` | `-5,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Lid ↔ Nozzle` | `29,7528` | `0,1003` | `8,0312` | `7,9309` | `-5,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |
| `Hinge_Lid ↔ Nozzle` | `2,6239` | `0,0180` | `9,9415` | `9,9235` | `0,0°` | `19 / 19` | `VALIDÉ TECHNIQUEMENT` |

### Audit E — Extraction verticale (`+Z`, couvercle ouvert à `-95°`, `dz ∈ [0 ; 45] mm`)

- **Positions / intervalles :** `24` positions testées, `23 / 23` intervalles certifiés par borne Lipschitz linéaire (`0` intervalle `NON CERTIFIÉ`).
- **Distance minimale sur la trajectoire :** **`3,5771 mm`** (à `dz = 0,0 mm`), **`0` collision**.
- **État final à `dz = +45,00 mm` :** `Z_min(Earbuds) = 54,50 mm > Z_max(Case_Base) = 30,30 mm`, et `Y_max(Earbuds) = 8,00 mm < Y_min(Lid/Liner/Hinge_Lid) = 12,3042 mm` → extraction verticale libre démontrée (`VALIDÉ TECHNIQUEMENT`).

### Audit F — Symétrie `L ↔ R`

| Paire | Erreur BBox miroir (mm) | Distance Hausdorff surface (mm) | Écart volume ($\text{mm}^3$) | Écart aire ($\text{mm}^2$) | Topologie & Scale/Det |
|---|---:|---:|---:|---:|---|
| `L_Body ↔ R_Body` | **`0,0000`** | **`0,0000`** | `0,0026` | `0,0001` | Identique, `(1,1,1)`, `+1,0` |
| `L_Nozzle ↔ R_Nozzle` | **`0,0000`** | **`0,0000`** | `0,0000` | `0,0000` | Identique, `(1,1,1)`, `+1,0` |
| `L_Tip ↔ R_Tip` | **`0,0000`** | **`0,0000`** | `0,0001` | `0,0000` | Identique, `(1,1,1)`, `+1,0` |
