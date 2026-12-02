# NOVA ONE — Audit de Cohérence Final A2 v2 (`NOVA_ONE_A2_v2_Final_Consistency_Audit`)

- **Date :** 2026-12-01
- **Objet :** Vérification mathématique, dimensionnelle, statique et cinématique intégrale de la spécification **Design Freeze A2 v2** (avec micro-évent horizontal A1) avant toute autorisation de reconstruction Blender.
- **Périmètre strict :** Audit purement mathématique et géométrique sur substituts triangulés 3D en Python/NumPy face aux surfaces exactes du boîtier v004 Étape 1 ([`nova_one_greybox_v004_step1.py`](../../Greybox_v004/Scripts/nova_one_greybox_v004_step1.py) et [`step1_geometry_audit.json`](../../Greybox_v004/Reports/step1_geometry_audit.json)). Aucun fichier `.blend`, aucun logement moulé (Étape 3), aucun LookDev ni document existant n'a été créé ou modifié.
- **Règle de traçabilité :** Toutes les valeurs `Ø 11,40 mm` de l'ancienne spécification sont intégralement écartées des résultats v2.

---

## 1. Jeu de paramètres définitif (A2 v2 réconcilié)

| Paramètre | Valeur retenue v2 | Statut | Source / Observation |
| :--- | :--- | :--- | :--- |
| **Boîtier référence v004 Étape 1** | `64,00 × 27,60 × 47,00 mm`, superellipse `p = 3,4`, `Z_SPLIT = 29,00 mm` | `VÉRIFIÉ (Étape 1)` | `nova_one_greybox_v004_step1.py` |
| **Pivot & axe couvercle/liner** | `P_world = (0,00 ; +13,40 ; +29,10) mm`, axe `+X`, course `0° → -95°` | `VÉRIFIÉ (Étape 1)` | `step1_geometry_audit.json` |
| **`R_axis` couvercle / liner / charnière** | `29,7528` / `27,7150` / `2,6239 mm` | `VÉRIFIÉ (Étape 1)` | `step1_geometry_audit.json` |
| **Origine locale écouteur Droit (`R`)** | `Origin_R_world = (+23,50 ; +0,50 ; +9,50) mm`, symétrie `X → -X` pour `L` | `PARAMÈTRE v2` | Pose verticale dans le boîtier |
| **Tête acoustique (`D × W × H`)** | `12,80 (X) × 15,00 (Y) × 14,00 (Z) mm`, centre `(-6,40 ; 0,00 ; +24,00) mm` | `PARAMÈTRE v2` | `X_loc ∈ [-12,80 ; 0,00]`, `Y_loc ∈ [-7,50 ; +7,50]`, `Z_loc ∈ [17,00 ; 31,00]` |
| **Facette externe A2 (signature)** | Double pan très ouvert (~`7°` par versant), largeur `6,20 → 10,20 mm`, chanfrein `X ∈ [-1,80 ; 0,00]` | `PARAMÈTRE v2` | `Y_loc ∈ [-6,86 ; +6,86]`, `Z_loc ∈ [17,00 ; 31,00]` |
| **Tige tangente évolutive** | `Z_loc ∈ [0,00 ; 17,00] mm`, `dx : 5,60 → 4,90 → 4,30 mm`, `dy : 7,40 → 6,00 → 5,00 mm` | `PARAMÈTRE v2` | Dôme inférieur `Z_loc < 1,40 mm`, section superellipse `p = 2,6` |
| **Micro-évent horizontal (A1)** | `3,20 × 0,65 × 0,45 mm` en creux arrière (`+Y`), `Z_loc ≈ 25,2 mm` | `PARAMÈTRE v2` | En retrait interne : n'augmente pas l'enveloppe convexe |
| **Émergence & axe de canule** | `P_nozzle_loc = (-12,70 ; -0,70 ; +22,30) mm`, `az = 10°` (`-Y`), `el = -12°` (`-Z`) | `PARAMÈTRE v2` | $\vec{u} = (-0,96329 ; -0,16985 ; -0,20791)$ |
| **Canule ovale** | `5,40 (axe W_V ≈ Z) × 4,50 (axe V_H ≈ Y) mm`, `L = 3,60 mm` (`s ∈ [0 ; 3,60]`) | `PARAMÈTRE v2` *(à arbitrer §3.3)* | Collerette `+0,25 mm` radial sur `s ∈ [2,70 ; 3,30]` (`5,90 × 5,00 mm`) |
| **Embout silicone extérieur (`Ø 11,20`)** | Circulaire `Ø_max = 11,20 mm` (`R_max = 5,60`), `L = 7,30 mm`, `s ∈ [1,00 ; 8,30] mm` | `PARAMÈTRE v2` | Nominal `t_peak = 0,30` (`s_peak = 3,19`), sensibilité `t_peak = 0,35` (`s_peak = 3,555`) |
| **Embout silicone intérieur** | Alésage circulaire `Ø 4,10 mm` (`r_bore = 2,05`), paroi `e = 0,70 mm` (`r_nose = 2,75`) | **BLOQUANT §3.3** | Incompatibilité géométrique prouvée avec la canule ovale `5,40 × 4,50 mm` |

---

## 2. Enveloppes 3D recalculées (A2 v2 — 100 % `Ø 11,20 mm`)

### 2.1 Réconciliation explicite des cotes (Mission 5)
1. **Élimination totale de l'ancien embout `Ø 11,40 mm` :** Toutes les enveloppes et distances ci-dessous utilisent exclusivement le profil circulaire **`Ø 11,20 mm`** (`L = 7,30 mm`, `s ∈ [1,00 ; 8,30] mm`, nez torique `R = 0,35 mm` sur `s ∈ [7,95 ; 8,30] mm`).
2. **Réconciliation `Z_loc,min = 16,02 mm` vs `15,97 mm` :**
   - À **`t_peak = 0,30`** (nominal, pic à `s_peak = 3,19 mm`), le point bas de la jupe d'embout vaut **`Z_loc,min = 16,02 mm`** (`Z_world,min = 25,52 mm`).
   - À **`t_peak = 0,35`** (sensibilité, pic décalé à `s_peak = 3,555 mm`, soit `Δs = +0,365 mm`), l'axe descendant selon $u_z = -0,20791$ abaisse le point bas de `0,365 × 0,20791 ≈ 0,076 mm` (corrigé de la courbure locale → **`-0,05 mm`**), donnant **`Z_loc,min = 15,97 mm`** (`Z_world,min = 25,47 mm`) et `Y_loc,min = -6,89 mm` (vs `-6,84 mm`).
3. **Réconciliation `X_loc,min = -21,45 mm` vs `-21,34 mm` :**
   - L'approximation préliminaire sans tore d'extrémité (cylindre droit jusqu'à `s = 8,30 mm`, `r_nose = 2,75 mm`) donnait `-21,45 mm`. Avec le **congé torique réel du nez (`r = 0,35 mm` entre `r_bore = 2,05` et `r_nose = 2,75 mm`)** intégré au maillage fermé de l'embout, la projection extrême en `-X` est **`X_loc,min = -21,34 mm`** (`X_world,min = +2,16 mm`), soit un jeu `L ↔ R` de **`4,32 mm`** (identique pour `t_peak = 0,30` et `0,35`).

### 2.2 Tableau complet des enveloppes 3D recalculées (maillages triangulés exacts)

| Composant (substitut A2 v2) | `X_loc` (mm) | `Y_loc` (mm) | `Z_loc` (mm) | `X_monde` (`R`) (mm) | `Y_monde` (`R`) (mm) | `Z_monde` (`R`) (mm) | Conformité bornes `[-21,5 ; 0] × [-7,5 ; 7,5] × [0 ; 31]` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Tête (`p = 2,0` et `p = 2,4`)** | `[-12,80 ; 0,00]` | `[-7,50 ; +7,50]` | `[17,00 ; 31,00]` | `[+10,70 ; +23,50]` | `[-7,00 ; +8,00]` | `[+26,50 ; +40,50]` | **Conforme** (`0,00 mm` de dépassement) |
| **Facette externe A2 (proxy)** | `[-1,80 ; 0,00]` | `[-6,86 ; +6,86]` | `[17,00 ; 31,00]` | `[+21,70 ; +23,50]` | `[-6,36 ; +7,36]` | `[+26,50 ; +40,50]` | **Conforme** |
| **Tige évolutive (`p = 2,6`)** | `[-5,60 ; 0,00]` | `[-3,70 ; +3,70]` | `[0,00 ; 17,00]` | `[+17,90 ; +23,50]` | `[-3,20 ; +4,20]` | `[+9,50 ; +26,50]` | **Conforme** |
| **Canule (`5,40 × 4,50 × 3,60`)** | `[-16,84 ; -12,02]` | `[-3,72 ; +1,52]` | `[18,73 ; 24,94]` | `[+6,66 ; +11,48]` | `[-3,22 ; +2,02]` | `[+28,23 ; +34,44]` | **Conforme** |
| **Embout `Ø 11,20` (`t_peak = 0,30`)** | `[-21,34 ; -12,29]` | `[-6,84 ; +4,33]` | `[16,02 ; 27,20]` | `[+2,16 ; +11,21]` | `[-6,34 ; +4,83]` | `[+25,52 ; +36,70]` | **Conforme** (`+0,16` en X, `+0,66` en Y) |
| **Embout `Ø 11,20` (`t_peak = 0,35`)** | `[-21,34 ; -12,29]` | `[-6,89 ; +4,29]` | `[15,97 ; 27,16]` | `[+2,16 ; +11,21]` | `[-6,39 ; +4,79]` | `[+25,47 ; +36,66]` | **Conforme** (`+0,16` en X, `+0,61` en Y) |
| **Assemblage complet A2 v2 (`t = 0,30`)** | **`[-21,34 ; 0,00]`** | **`[-7,50 ; +7,50]`** | **`[0,00 ; 31,00]`** | **`[+2,16 ; +23,50]`** | **`[-7,00 ; +8,00]`** | **`[+9,50 ; +40,50]`** | **100 % Conforme** (marge Y de l'embout : `+0,66 mm`) |
| **Assemblage complet A2 v2 (`t = 0,35`)** | **`[-21,34 ; 0,00]`** | **`[-7,50 ; +7,50]`** | **`[0,00 ; 31,00]`** | **`[+2,16 ; +23,50]`** | **`[-7,00 ; +8,00]`** | **`[+9,50 ; +40,50]`** | **100 % Conforme** (marge Y de l'embout : `+0,61 mm`) |

- **Distance exacte `Embout ↔ Tête (p = 2,4)` :** **`1,262 mm`** (entre `[-12,68 ; -4,98 ; 20,87]` sur l'embout et `[-11,62 ; -4,38 ; 21,22]` sur la tête), identique pour `t_peak = 0,30` et `0,35` → **zéro collision**.
- **Écart minimal entre écouteur Gauche (`L`) et Droit (`R`) :** **`4,32 mm`** entre embouts (`X_world = ±2,16 mm`), `13,31 mm` entre canules, `21,40 mm` entre têtes, `35,80 mm` entre tiges.

---

## 3. Profil extérieur et intérieur complet de l'embout (Mission 2)

Dans le repère axial de canule $(P_{\text{noz}}, \vec{u}, \vec{v}_H, \vec{w}_V)$, pour $s \in [s_0, s_1] = [1,00 ; 8,30]\text{ mm}$ ($L = 7,30\text{ mm}$, $t = (s - s_0)/L$) :

### 3.1 Profil extérieur $R_{\text{ext}}(s)$
- **Zone arrière ($s \in [1,00 ; s_{\text{peak}}]$, $t \le t_{\text{peak}}$) :**
  $$R_{\text{ext}}(t) = R_{\text{lip}} + (R_{\max} - R_{\text{lip}})\sin\!\left(\frac{\pi}{2}\frac{t}{t_{\text{peak}}}\right), \quad R_{\text{lip}} = 5,10\text{ mm},\; R_{\max} = 5,60\text{ mm}$$
- **Dôme antérieur ($s \in [s_{\text{peak}} ; 7,95]$, $u = (t - t_{\text{peak}})/(1 - t_{\text{peak}})$) :**
  $$R_{\text{ext}}(t) = R_{\text{nose}} + (R_{\max} - R_{\text{nose}})\left(1 - u^{1,80}\right)^{1/1,80}, \quad R_{\text{nose}} = 2,75\text{ mm}$$
- **Congé torique du nez ($s \in [7,95 ; 8,30]\text{ mm}$) :** arc semi-circulaire de rayon $r_{\text{tor}} = 0,35\text{ mm}$ centré en $(s = 7,95 ; r = 2,40\text{ mm})$, assurant une continuité $G^1$ (tangence verticale/horizontale) entre le bord externe ($r = 2,75\text{ mm}$) et l'alésage central ($r = 2,05\text{ mm}$).

### 3.2 Géométrie intérieure complète (cloche, fût central et transition)
1. **Fût central de fixation :**
   - **Alésage interne (`s ∈ [1,40 ; 7,95] mm`) :** cylindre circulaire de rayon $R_{\text{bore}} = 2,05\text{ mm}$ (`Ø 4,10 mm`). *(Option industrielle courante : gorge interne élargie de `Ø 4,10` à `Ø ~4,40 mm` entre `s = 2,65` et `3,35 mm` pour recevoir la collerette de canule ; non définie dans la v2 actuelle.)*
   - **Paroi externe du fût (`s ∈ [1,40 ; 6,00] mm`) :** cylindre coaxial de rayon $R_{\text{core,out}} = R_{\text{bore}} + e = 2,75\text{ mm}$ (`Ø 5,50 mm`), garantissant une épaisseur nominale de `0,70 mm` à l'état libre. Base arrière du fût raccordée à la lèvre arrière par un chanfrein/congé de `0,35 mm` (`s = 1,40`).
2. **Surface intérieure de la cloche (`s ∈ [1,00 ; 6,00] mm`) :**
   - Décalage normal/radial constant par épaisseur de jupe $e = 0,70\text{ mm}$ :
     $$R_{\text{cloche,int}}(s) = \max\!\left(R_{\text{core,out}} + r_{\text{congé}},\; R_{\text{ext}}(s) - 0,70\right)$$
   - Pour $s = 1,00\text{ mm}$ (lèvre arrière), fermeture ourlée par bourrelet de rayon `0,35 mm` (`r ∈ [4,40 ; 5,10] mm`).
3. **Transition fût ↔ cloche (`s ∈ [5,30 ; 6,00] mm`) & épaisseurs minimales :**
   - La surface interne de cloche vient tangenter le fût externe ($R_{\text{core,out}} = 2,75\text{ mm}$) à $s_{\text{join}} \approx 6,00\text{ mm}$ via un congé concave de rayon `0,60 mm`.
   - **Épaisseurs minimales à l'état libre :** strictement **`≥ 0,70 mm`** partout (jupe, dôme, fût, bourrelet de nez `0,70 mm` de diamètre torique `2 × 0,35`).

### 3.3 Audit critique de l'incompatibilité `Alésage Ø 4,10 mm` ↔ `Canule ovale 5,40 × 4,50 mm` (BLOQUANT CAO)
Le calcul démontre une **incohérence géométrique majeure** entre les cotes libres annoncées de l'alésage (`Ø 4,10 mm`, paroi `0,70 mm`) et de la canule (`5,40 × 4,50 mm`, collerette `5,90 × 5,00 mm`) :

| Grandeur mesurée | Alésage libre (`Ø 4,10`) | Fût canule (`5,40 × 4,50`) | Collerette canule (`5,90 × 5,00`) | Verdict mécanique / CAO |
| :--- | :--- | :--- | :--- | :--- |
| **Périmètre** (Ramanujan) | `12,881 mm` | `15,583 mm` (`Ø_eq = 4,960`) | `17,151 mm` (`Ø_eq = 5,459`) | — |
| **Déformation circonférentielle** | Référence `0 %` | **`+20,98 %`** | **`+33,15 %`** | Extension importante mais physiquement possible pour LSR (`ε_rupture > 200 %`) |
| **Interférence radiale grand axe (`W_V`)** | `r = 2,05 mm` | `2,70 mm` (**`+0,65 mm` / `+31,7 %`**) | `2,95 mm` (**`+0,90 mm` / `+43,9 %`**) | Pression de serrage fortement anisotrope sur les deux sommets |
| **Interférence radiale petit axe (`V_H`)** | `r = 2,05 mm` | `2,25 mm` (**`+0,20 mm` / `+9,8 %`**) | `2,50 mm` (**`+0,45 mm` / `+22,0 %`**) | Déficit relatif : risque de fuite/bascule ou ovalisation du dôme externe |
| **Diamètre externe du fût (`5,50 mm`) vs canule** | `Ø_core_out = 5,50 mm` | `5,40 mm` (`0,05 mm` de paroi restante en rigide !) | **`5,90 mm` (`+0,40 mm` HORS FÛT !)** | **COLLISION TRAVERSANTE INADMISSIBLE EN CAO RIGIDE** |
| **Épaisseur résiduelle estimée ($\nu \approx 0,5$, si déformée)** | `0,70 mm` libre | `~0,579 mm` moyen | `~0,526 mm` moyen (**`~0,486 mm`** au sommet du grand axe) | Fragilisation / blanchiment potentiel au montage et déformation du profil externe |

**Analyse d'ingénierie :**
- En **réalité élastomère** (silicone LSR Shore 35–45A, $\nu \approx 0,49$), un alésage circulaire `Ø 4,10 mm` *peut* s'étirer de `+33 %` pour s'ovaliser sur `5,90 × 5,00 mm`, mais :
  1. Il ne respecte pas la paroi minimale `0,70 mm` une fois monté (chute estimée à `~0,49 mm`), et le dôme extérieur circulaire `Ø 11,20 mm` risque de s'ovaliser de `~+0,4 à +0,7 mm` en `Z` par transmission mécanique ;
  2. Dans une **reconstruction Blender rigide** (sans simulation FEM hyperélastique), modéliser simultanément la canule `5,90 × 5,00 mm` et l'embout libre `Ø 4,10 mm / Ø_core 5,50 mm` produit une **auto-intersection traversante de `+0,20 mm` de part en part du fût interne**, ce qui fera **échouer** tout audit BVH rigide `Tip ↔ Nozzle`.
- **Hypothèses nécessaires si l'on souhaitait malgré tout conserver ce couple :** (1) distinguer deux maillages d'embout : *état libre* vs *état monté déformé* sur canule `5,40 × 4,50`, (2) accepter un amincissement local à `0,49 mm` et une légère ovalisation du dôme externe, et (3) ajouter une gorge interne de réception dans le fût de l'embout.
- **Recommandation de correction propre avant Blender (2 options claires) :**
  - **Option 1 (conserver la canule ovale `5,40 × 4,50 mm`) :** adopter un alésage libre **ovale assorti `4,80 × 3,90 mm`** (serrage homogène `+0,30 mm` radial partout, soit `+12,5 %` à `+15,4 %`, collerette `5,70 × 4,80 mm` reçue dans une gorge interne du fût) et une paroi de fût portée à **`0,85 mm`** (`6,50 × 5,60 mm` externe libre), puis modéliser l'embout dans son état monté fonctionnel en CAO rigide (ou avec collet interne ajusté).
  - **Option 2 (conserver l'alésage circulaire `Ø 4,10 mm`) :** passer à une canule **circulaire `Ø 4,50 mm`** avec collerette **`Ø 4,90 mm`** (`+0,20` à `+0,40 mm` radial, déformation `+9,8 %` à `+19,5 %`) et porter le fût externe de l'embout à **`Ø 5,80 mm`** (`paroi = 0,85 mm`) → `4,90 < 5,80 mm`, compatibilité géométrique propre sans traversée de paroi. *(Note : un rétrécissement de la canule de `5,40 × 4,50` à `Ø 4,50` augmente encore légèrement les dégagements boîtier.)*

---

## 4. Audit statique 3D corrigé à `0°` (Mission 3)

Toutes les valeurs ci-dessous sont des **distances euclidiennes exactes triangle-à-triangle (`d_tri`)** calculées sur les maillages triangulés A2 v2 (`Ø 11,20 mm`, **aucune donnée `Ø 11,40 mm`**) face aux maillages triangulés exacts du boîtier v004 Étape 1.

### Tableau unique des dégagements statiques 3D à `0°` (fermé)

| Composant A2 v2 | `Case_Base` (tout) | **Bossage charnière Base** *(séparé)* | `Case_Lid_Liner` | `Case_Lid` | `Hinge_Base` | `Hinge_Lid` | Jeu `L ↔ R` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Head (p = 2,0)`** | `3,729 mm` | `4,282 mm` | `2,071 mm` | `2,728 mm` | `5,661 mm` | `4,924 mm` | `21,40 mm` |
| **`Head (p = 2,4)`** | **`3,484 mm`** | **`3,941 mm`** | **`2,002 mm`** | **`2,662 mm`** | **`5,305 mm`** | **`4,661 mm`** | `21,40 mm` |
| **`OuterFacet`** | `4,085 mm` | `7,257 mm` | **`1,872 mm`** | `2,543 mm` | `10,222 mm` | `9,913 mm` | `43,40 mm` |
| **`Stem`** | `4,700 mm` *(pied→plancher)* | `7,731 mm` | `5,932 mm` | `6,987 mm` | `9,848 mm` | `10,737 mm` | `35,80 mm` |
| **`Nozzle`** | `8,544 mm` | `8,927 mm` | `7,431 mm` | `8,082 mm` | `10,511 mm` | `10,041 mm` | `13,31 mm` |
| **`Tip (Ø 11,20, t = 0,30)`** | `5,423 mm` | `5,975 mm` | `4,318 mm` | `4,969 mm` | `7,609 mm` | `7,219 mm` | **`4,32 mm`** |
| **`Tip (Ø 11,20, t = 0,35)`** | `5,375 mm` | `6,009 mm` | `4,273 mm` | `4,924 mm` | `7,646 mm` | `7,259 mm` | **`4,32 mm`** |

### Coordonnées des points critiques de proximité à `0°` (référence `Head p=2,4`, `OuterFacet`, `Stem`, `Tip t=0,35`)
- **Minimum global statique à `0°` (`OuterFacet ↔ NOVA_Case_Lid_Liner`) :** **`1,872 mm`** entre `(21,70 ; +7,36 ; +37,00)` (chanfrein arrière de la facette) et `(22,19 ; +9,17 ; +37,00)` (paroi arrière du liner).
- **`Head (p=2,4) ↔ NOVA_Case_Lid_Liner` :** **`2,002 mm`** entre `(18,93 ; +7,84 ; +33,50)` et `(19,25 ; +9,82 ; +33,50)`.
- **Bossage arrière de charnière (`NOVA_Case_Base_HingeBoss`) — composant critique :** **`3,941 mm`** avec `Head (p=2,4)` entre `(15,42 ; +7,23 ; +30,01)` (épaule arrière-interne de tête) et `(14,86 ; +10,83 ; +28,50)` (raccord cosinus du bossage). Avec l'embout `t = 0,30` : `5,975 mm` entre `(7,51 ; +4,66 ; +29,71)` et `(7,51 ; +10,50 ; +28,45)`.
- **`Stem ↔ NOVA_Case_Base` (plancher interne) :** **`4,700 mm`** exact entre `(23,18 ; +0,50 ; +9,50)` et `(23,18 ; +0,50 ; +4,80)`.
- **`Head (p=2,4) ↔ NOVA_Case_Hinge_Lid` :** **`4,661 mm`** entre `(14,72 ; +7,60 ; +31,98)` et `(13,50 ; +12,05 ; +31,35)`.
- **`Head (p=2,4) ↔ NOVA_Case_Hinge_Base` :** **`5,305 mm`** entre `(14,95 ; +7,39 ; +30,72)` et `(13,60 ; +12,32 ; +29,31)`.

---

## 5. Audit cinématique exact `0° → -95°` (Mission 4)

### 5.1 Nature exacte du calcul et erreur de discrétisation géométrique
- **Méthode employée :** Il ne s'agit **pas** d'une approximation par nuage de points, mais d'une **distance euclidienne exacte entre surfaces triangulées 3D** (*exact triangle-to-triangle distance* : tests d'intersection segment/face + 6 tests point-triangle d'Ericson + 9 tests arête-arête d'Ericson avec élagage AABB exact) évaluée dans le repère rigide de chaque pièce mobile du couvercle sur **96 positions** (`0°, -1°, ..., -95°`, pas $\Delta\theta = 1,0° = 0,017453\text{ rad}$).
- **Erreur de corde (facettisation vs surface lisse théorique) :** Puisque chaque surface courbe est approchée par une triangulation inscrite, on majore l'écart corde-courbe $\varepsilon_{\text{chord}} \le R(1 - \cos(\Delta\alpha/2))$ :
  - Boîtier (`80` segments superellipse + `10` étapes voûte) : $\varepsilon_{\text{case}} \le \mathbf{0,0973\text{ mm}}$.
  - Tête (`28 × 56`) : $\varepsilon_{\text{head}} \le 0,0590\text{ mm}$ ; Facette externe : $\varepsilon_{\text{facet}} \le 0,0500\text{ mm}$ ; Tige : $\varepsilon_{\text{stem}} \le 0,0314\text{ mm}$ ; Canule : $\varepsilon_{\text{noz}} \le 0,0063\text{ mm}$ ; Embout (`44 × 64`) : $\varepsilon_{\text{tip}} \le 0,0267\text{ mm}$.
  - **Marge conservatrice intégrée :** Pour chaque paire, on soustrait l'erreur totale $\varepsilon_{\text{tot}} = \varepsilon_{\text{case}} + \varepsilon_{\text{comp}}$ :
    $$d_{\text{eff}}(\theta_k) = d_{\text{tri}}(\theta_k) - \varepsilon_{\text{tot}}$$
  - **Critère de certification continue sur $[\theta_k, \theta_{k+1}]$ :** $d_{\text{eff}}(\theta_k) + d_{\text{eff}}(\theta_{k+1}) > R_{\text{axis}} \cdot \Delta\theta$ (borne de déplacement maximal exacte de la pièce mobile autour de `P_world`).

### 5.2 Tableau complet des 18 paires mobiles évaluées (`0° → -95°`)

| Paire mobile (`A2 v2 ↔ Boîtier`) | Pos. / Pas | `d_tri,min` (mm) | Angle critique | `R_axis` (mm) | Seuil Lipschitz $R_{\text{axis}}\Delta\theta$ | $\varepsilon_{\text{tot}}$ (mm) | `d_eff,min` (mm) | Intervalles certifiés | Points de proximité (repère `0°` pièce mobile) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`Head(p=2,4) ↔ Lid_Liner`** | `96 / 1,0°` | `2,002` | `0°` | `27,7150` | `0,4837` | `0,1562` | **`1,846`** | **`95 / 95`** | `(18,93 ; 7,84 ; 33,50)` ↔ `(19,25 ; 9,82 ; 33,50)` |
| **`Head(p=2,4) ↔ Lid`** | `96 / 1,0°` | `2,662` | `0°` | `29,7528` | `0,5193` | `0,1562` | **`2,506`** | **`95 / 95`** | `(18,93 ; 7,84 ; 33,50)` ↔ `(19,37 ; 10,47 ; 33,50)` |
| **`Head(p=2,4) ↔ Hinge_Lid`** | `96 / 1,0°` | `4,661` | `0°` | `2,6239` | `0,0458` | `0,1562` | **`4,505`** | **`95 / 95`** | `(14,72 ; 7,60 ; 31,98)` ↔ `(13,50 ; 12,05 ; 31,35)` |
| **`OuterFacet ↔ Lid_Liner`** | `96 / 1,0°` | **`1,295`** | **`-22°`** | `27,7150` | `0,4837` | `0,1473` | **`1,148`** | **`95 / 95`** | `(21,70 ; -7,96 ; 29,94)` ↔ `(22,04 ; -9,21 ; 29,94)` |
| **`OuterFacet ↔ Lid`** | `96 / 1,0°` | `2,006` | `-21°` | `29,7528` | `0,5193` | `0,1473` | **`1,859`** | **`95 / 95`** | `(21,70 ; -7,94 ; 30,31)` ↔ `(22,23 ; -9,85 ; 30,60)` |
| **`OuterFacet ↔ Hinge_Lid`** | `96 / 1,0°` | `9,913` | `0°` | `2,6239` | `0,0458` | `0,1473` | **`9,765`** | **`95 / 95`** | `(21,70 ; 6,59 ; 32,44)` ↔ `(13,50 ; 12,05 ; 31,35)` |
| **`Stem ↔ Lid_Liner`** | `96 / 1,0°` | `5,932` | `0°` | `27,7150` | `0,4837` | `0,1287` | **`5,804`** | **`95 / 95`** | `(22,04 ; 3,98 ; 26,50)` ↔ `(24,03 ; 8,55 ; 29,71)` |
| **`Stem ↔ Lid`** | `96 / 1,0°` | `6,987` | `0°` | `29,7528` | `0,5193` | `0,1287` | **`6,858`** | **`95 / 95`** | `(22,04 ; 3,98 ; 26,50)` ↔ `(24,37 ; 9,14 ; 30,60)` |
| **`Stem ↔ Hinge_Lid`** | `96 / 1,0°` | `10,737` | `0°` | `2,6239` | `0,0458` | `0,1287` | **`10,608`** | **`95 / 95`** | `(18,93 ; 3,72 ; 26,50)` ↔ `(13,50 ; 12,05 ; 30,55)` |
| **`Nozzle ↔ Lid_Liner`** | `96 / 1,0°` | `7,272` | `-8°` | `27,7150` | `0,4837` | `0,1036` | **`7,168`** | **`95 / 95`** | `(7,88 ; -3,39 ; 29,53)` ↔ `(8,03 ; -10,66 ; 29,75)` |
| **`Nozzle ↔ Lid`** | `96 / 1,0°` | `7,959` | `-6°` | `29,7528` | `0,5193` | `0,1036` | **`7,855`** | **`95 / 95`** | `(7,88 ; -3,36 ; 30,11)` ↔ `(8,04 ; -11,31 ; 30,60)` |
| **`Nozzle ↔ Hinge_Lid`** | `96 / 1,0°` | `10,041` | `0°` | `2,6239` | `0,0458` | `0,1036` | **`9,937`** | **`95 / 95`** | `(10,47 ; 2,01 ; 31,53)` ↔ `(10,47 ; 12,05 ; 31,35)` |
| **`Tip(t=0,30) ↔ Lid_Liner`** | `96 / 1,0°` | `4,183` | `-7°` | `27,7150` | `0,4837` | `0,1240` | **`4,059`** | **`95 / 95`** | `(7,76 ; -6,48 ; 29,63)` ↔ `(7,84 ; -10,66 ; 29,75)` |
| **`Tip(t=0,30) ↔ Lid`** | `96 / 1,0°` | `4,870` | `-5°` | `29,7528` | `0,5193` | `0,1240` | **`4,746`** | **`95 / 95`** | `(7,76 ; -6,45 ; 30,32)` ↔ `(7,86 ; -11,31 ; 30,60)` |
| **`Tip(t=0,30) ↔ Hinge_Lid`** | `96 / 1,0°` | `7,219` | `0°` | `2,6239` | `0,0458` | `0,1240` | **`7,095`** | **`95 / 95`** | `(7,47 ; 4,83 ; 31,29)` ↔ `(7,47 ; 12,05 ; 31,29)` |
| **`Tip(t=0,35) ↔ Lid_Liner`** | `96 / 1,0°` | `4,146` | `-7°` | `27,7150` | `0,4837` | `0,1240` | **`4,022`** | **`95 / 95`** | `(7,53 ; -6,52 ; 29,57)` ↔ `(7,61 ; -10,66 ; 29,75)` |
| **`Tip(t=0,35) ↔ Lid`** | `96 / 1,0°` | `4,834` | `-5°` | `29,7528` | `0,5193` | `0,1240` | **`4,710`** | **`95 / 95`** | `(7,45 ; -6,50 ; 30,25)` ↔ `(7,54 ; -11,32 ; 30,60)` |
| **`Tip(t=0,35) ↔ Hinge_Lid`** | `96 / 1,0°` | `7,259` | `0°` | `2,6239` | `0,0458` | `0,1240` | **`7,135`** | **`95 / 95`** | `(7,32 ; 4,79 ; 31,26)` ↔ `(7,32 ; 12,05 ; 31,26)` |

**Constat clé révélé par l'audit cinématique 3D complet :**
Le point le plus critique de toute la cinématique n'est **pas** la tête arrondie à `0°` (`2,002 mm`), mais bien le **chanfrein avant de `OuterFacet` à `-22°`**, avec **`d_tri = 1,295 mm` (`d_eff = 1,148 mm` après déduction de la borne de corde `0,1473 mm`)** face à la joue inférieure avant du liner (`(22,04 ; -9,21 ; 29,94)` dans le repère liner `0°`). Cette marge reste largement supérieure au seuil Lipschitz (`0,4837 mm`), permettant une certification `95/95` sur le **substitut paramétrique** — à condition expresse que le biseau avant de la double facette réelle Blender ne déborde pas au-delà de `Y_loc = -6,86 mm` (`Y_world = -6,36 mm`) sur la tranche `X_world ∈ [21,7 ; 23,5] mm`.

---

## 6. Limites et hypothèses restantes

1. **Substitut paramétrique vs futur maillage Sub-D réel :** La géométrie réelle de la transition cascade (*waterfall*), du chanfrein exact de double facette, du raccord de canule et du micro-évent A1 n'est pas encore modélisée dans Blender. Toute variation locale de ces surfaces lors de la sculpture Sub-D imposera un ré-audit BVH dans Blender (notamment sur la marge de `1,148 mm` de `OuterFacet ↔ Lid_Liner` à `-22°`).
2. **Incohérence interne `Alésage Ø 4,10 mm` vs `Canule 5,40 × 4,50 mm` :** Non résolue sans arbitrage (§3.3).
3. **Pose verticale figée à `(23,50 ; 0,50 ; 9,50) mm`, rotation `(0°, 0°, 0°)` :** Toute inclinaison ultérieure de rangement nécessitera une nouvelle passe cinématique.
4. **Embouts alternatifs (tailles S / L) et logements moulés Étape 3 :** Hors périmètre de la présente validation (taille M `Ø 11,20 mm` uniquement ; cavité ouverte Étape 1 uniquement).

---

## 7. Synthèse : Éléments certifiés vs éléments non certifiés

### Éléments certifiés (portée strictement limitée au substitut triangulé A2 v2 face au boîtier Étape 1)
- Conformité exacte des enveloppes 3D A2 v2 (`Ø 11,20 mm`, `t_peak = 0,30` et `0,35`) dans `[-21,50 ; 0,00] × [-7,50 ; +7,50] × [0,00 ; 31,00] mm` et jeu `L ↔ R = 4,32 mm`.
- Non-collision `Embout (t = 0,30 et 0,35) ↔ Tête (p = 2,4)` (`d_tri = 1,262 mm`).
- Dégagements statiques 3D à `0°` strictement positifs sur les 5 composants du boîtier + bossage charnière (`≥ 1,872 mm` global ; `≥ 3,941 mm` au bossage ; `≥ 4,700 mm` au plancher).
- Certification cinématique continue `95/95` intervalles (`0° → -95°`, `Δθ = 1,0°`) pour l'ensemble des **18 paires mobiles du substitut A2 v2**, y compris après déduction de la borne conservatrice d'erreur de corde $\varepsilon_{\text{tot}}$ (`d_eff,min = 1,148 mm` à `-22°` sur `OuterFacet ↔ Lid_Liner`).

### Éléments NON certifiés
- **Interface mécanique & CAO `Canule ↔ Embout` :** **ÉCHEC / NON CERTIFIÉE** en géométrie rigide à l'état libre (`collerette 5,90 mm > fût externe 5,50 mm`, interférence radiale asymétrique `+0,90 mm / +0,45 mm`).
- **Maillage Blender Sub-D définitif A2** (non existant : transition tête/tige, chanfrein réel A2, congé de canule, micro-évent A1).
- **Compatibilité avec embouts taille L et futurs logements moulés Étape 3.**

---

## 8. Conclusion explicite

### Verdict : **ENCORE BLOQUÉ** (blocage unique identifié avant autorisation Blender)

L'**architecture globale A2 v2 et sa compatibilité statique et cinématique avec le boîtier v004 Étape 1** sont désormais mathématiquement cohérentes, réconciliées et validées sur substitut 3D (`0` erreur d'enveloppe, `95/95` intervalles certifiés sur les 18 paires mobiles, marge effective minimale `1,148 mm`).

En revanche, **le passage en reconstruction Blender reste BLOQUÉ par un seul défaut géométrique démontré (§3.3) :** l'incompatibilité entre l'**alésage circulaire libre `Ø 4,10 mm` (`paroi 0,70 mm` → `Ø_fût_ext = 5,50 mm`)** et la **canule ovale `5,40 × 4,50 mm` (collerette `5,90 × 5,00 mm`)**, qui provoque un dépassement physique hors paroi de `+0,40 mm` en CAO rigide et une déformation de `+33,15 %` avec amincissement estimé à `~0,49 mm`.

**Décision humaine requise pour débloquer la reconstruction Blender :**
1. **Option A :** Conserver la canule ovale `5,40 × 4,50 mm`, mais corriger l'embout en **alésage libre ovale assorti `4,80 × 3,90 mm`** avec **paroi de fût portée à `0,85 mm`** (`6,50 × 5,60 mm` externe libre) et gorge interne de collerette, en modélisant l'embout dans son état monté fonctionnel pour le contrôle BVH.
2. **Option B :** Conserver l'alésage circulaire `Ø 4,10 mm`, passer la canule en **circulaire `Ø 4,50 mm` (collerette `Ø 4,90 mm`)** et porter la paroi de fût de l'embout à **`0,85 mm`** (`Ø_fût_ext = 5,80 mm > 4,90 mm`), supprimant toute traversée géométrique sans même changer l'aspect extérieur `Ø 11,20 mm`.
