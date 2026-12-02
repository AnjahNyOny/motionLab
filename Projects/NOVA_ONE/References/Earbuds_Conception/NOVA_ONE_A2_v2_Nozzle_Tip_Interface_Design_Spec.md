# NOVA ONE — Spécification de Conception Interface Canule / Embout (A2 v2 — Option B)

- **Date :** 2026-12-01
- **Statut documentaire :** Spécification d'architecture géométrique nominale (**Option B — Interface circulaire retenue**).
- **Portée et avertissement :** La présente spécification formalise la géométrie nominale et la convention CAO de modélisation de l'interface canule / embout pour **NOVA ONE A2 v2**. Elle **ne constitue pas** une certification mécanique ou industrielle du produit.
- **Préservation :** Document autonome. Aucune étude précédente n'a été modifiée ; Blender, l'Étape 3 (logements moulés) et le LookDev n'ont pas été lancés.

---

## 1. Dimensions de référence (Architecture Option B nominale)

Toutes les dimensions extérieures de l'architecture **NOVA ONE A2 v2** (`Tête 12,80 × 15,00 × 14,00 mm`, `Tige 17,00 mm`, `H_total = 31,00 mm`, `Micro-évent A1`, `Enveloppe embout Ø 11,20 mm`, pose `Origin_R_world = (+23,50 ; +0,50 ; +9,50) mm`) sont **strictement conservées sans modification**.

### 1.1 Tableau maître des cotes nominales Option B

| Paramètre géométrique | Cote nominale | Localisation / Repère axial (`s` depuis `P_nozzle`) | Statut / Rôle |
| :--- | :---: | :--- | :--- |
| **Origine et axe de canule (`R`)** | `P_nozzle_loc = (-12,70 ; -0,70 ; +22,30) mm` ; `az = 10°` (`-Y`), `el = -12°` (`-Z`) | $\vec{u} = (-0,96329 ; -0,16985 ; -0,20791)$ | Conservé A2 v2 |
| **Longueur totale de canule (`L_nozzle`)** | **`3,60 mm`** | `s ∈ [0,00 ; 3,60] mm` | Longueur saillante nominale |
| **Diamètre cylindrique de canule (`D_shaft`)** | **`Ø 4,50 mm`** (`r = 2,25 mm`) | `s ∈ [0,00 ; 2,70] mm` *(zone utile avant/hors collerette)* | Fût cylindrique de référence |
| **Diamètre maximal de collerette (`D_flange`)** | **`Ø 4,90 mm`** (`r = 2,45 mm`, ressaut `+0,20 mm` radial) | `s ∈ [2,70 ; 3,30] mm` *(avant chanfrein d'entrée)* | Rétention axiale de l'embout |
| **Alésage interne silicone (`D_bore`, libre)** | **`Ø 4,10 mm`** (`r = 2,05 mm`) | `s ∈ [1,40 ; 7,95] mm` | Conduit interne & zone de serrage |
| **Diamètre extérieur libre du fût silicone (`D_core_ext`)** | **`Ø 5,80 mm`** (`r = 2,90 mm`) | `s ∈ [1,40 ; 3,60] mm`, cône doux `→ Ø 5,50 mm` sur `s ∈ [3,60 ; 6,00]` | Paroi portante libre (`+0,45 mm` radial au-delà de la collerette) |
| **Épaisseur nominale de paroi du fût (`e_0`)** | **`0,85 mm`** *(nez / cloche externe : `0,70 mm`)* | `s ∈ [1,40 ; 3,60] mm` (`0,85` → `0,70 mm` vers le nez `s = 6,00..8,30`) | `(5,80 - 4,10) / 2 = 0,85 mm` |
| **Enveloppe extérieure de l'embout (`D_tip_ext`)** | **`Ø 11,20 mm`** (`R_max = 5,60 mm`), `L_tip = 7,30 mm` | `s ∈ [1,00 ; 8,30] mm`, `t_peak = 0,30` (`s_peak = 3,19 mm`) | Strictement circulaire, inchangée A2 v2 |
| **Nez acoustique de l'embout (`TIP_FREE`)** | `Ø 5,50 mm` externe (`R_nose = 2,75 mm`), tore `R 0,35 mm` | `s ∈ [7,95 ; 8,30] mm`, lèvre arrière `R_lip = 5,10 mm` à `s = 1,00` | Enveloppe `X_loc ∈ [-21,34 ; -12,29] mm` |

### 1.2 Découpage longitudinal de référence (`s ∈ [0,00 ; 8,30] mm` — sans les détails facultatifs §2)
- **`s = 0,00 → 2,70 mm` :** Fût cylindrique `Ø 4,50 mm` (congé de racine `R 0,35–0,50 mm` au raccord avec la peau interne de la tête à `s = 0,00`). L'extrémité arrière de la jupe externe d'embout débute à `s = 1,00 mm` et le fût interne porte à partir de `s = 1,40 mm`.
- **`s = 2,70 → 3,30 mm` :** Collerette de rétention `Ø 4,90 mm`.
- **`s = 3,30 → 3,60 mm` :** Extrémité avant de canule `Ø 4,50 mm` avec chanfrein frontal d'engagement (`~0,20–0,30 mm`).
- **`s = 3,60 → 6,00 mm` :** Zone libre devant canule : raccord conique doux de l'extérieur du fût silicone de `Ø 5,80 mm` (`r = 2,90`) vers le nez `Ø 5,50 mm` (`r = 2,75 mm`, paroi `0,70 mm` autour de l'alésage `Ø 4,10 mm`), avec un jeu d'air radial **`≥ +1,64 mm`** vis-à-vis de la paroi interne de cloche (`R_bell_in ≥ 4,541 mm` à `s = 1,40`).

---

## 2. Étude complémentaire des détails de raccordement facultatifs *(à arbitrer séparément)*

Conformément aux règles de conception, **les deux géométries suivantes ne sont PAS intégrées automatiquement à la référence nominale §1**. Leurs cotes candidates, intérêts, limites et conséquences complètes sont exposés ci-dessous pour décision explicite.

### 2.1 Détail facultatif A — Épaulement d'arrêt arrière à `s = 1,40 mm`

- **Géométrie cotée proposée (si retenu) :**
  - Embase cylindrique coaxiale à la canule de **`Ø 5,30 mm`** (`r = 2,65 mm`, portée radiale **`+0,40 mm`** au-dessus du fût `Ø 4,50 mm`) s'étendant de **`s = 0,00`** à **`s = 1,40 mm`**.
  - **Congé de racine à la tête (`s = 0,00 mm`) :** `R 0,50 mm` sur la coque acoustique interne.
  - **Arête de butée à `s = 1,40 mm` :** face frontale plane perpendiculaire à $\vec{u}$ (ou léger cône `5°`), bord extérieur adouci par un rayon **`R 0,15 mm`** (`s = 1,25 → 1,40 mm`) pour éviter tout marquage/amorce de coupure contre la face arrière du fût d'embout (`s = 1,40 mm`).
- **Intérêt technique :**
  1. **Indexation axiale nette :** fixe physiquement la position longitudinale de l'embout à `s_0 = 1,00 mm` / `s_fût = 1,40 mm`, garantissant le maintien du jeu arrière **`Tip ↔ Head = 1,262 mm`** et prévenant tout sur-enfoncement vers la tête lors de l'insertion dans l'oreille.
  2. **Raideur mécanique accrue en base de canule :** augmente le moment d'inertie en flexion de racine par un facteur $(2,65 / 2,25)^4 = \mathbf{1,92\times}$.
  3. **Compatibilité totale avec la cloche et le boîtier (vérifiée en 3D exact) :** laisse **`+1,891 mm`** de jeu radial à `s = 1,40 mm` sous la cloche (`R_bell_in = 4,541` vs `2,65 mm`), et modifie de moins de `0,4 mm` les grandes marges canule/boîtier (reste à **`8,581 mm`** de `Base` / `HingeBoss` et **`7,488 mm`** de `Lid_Liner`).
- **Limites et conséquences (montage, retrait, fabrication) :**
  - **Montage :** fournit un repère tactile net (« butée de fin de course ») limitant l'écrasement de l'embout ; en contrepartie, réduit légèrement l'aire visible de la collerette d'entrée de jupe (`s = 1,00..1,40`).
  - **Retrait :** aucun impact négatif (n'accroche pas en traction `+s`).
  - **Fabrication :** neutre en tournage ou en injection (simple gradin coaxial sans contre-dépouille ; réduit légèrement la largeur de la rainure arrière à `2,70 - 1,40 = 1,30 mm`, suffisant pour le fût entre `s = 1,40` et `2,70`).
  - **Esthétique (hors embout monté) :** rend la base de canule légèrement plus massive (`Ø 5,30` vs `Ø 4,50`) lorsqu'on retire l'embout.

### 2.2 Détail facultatif B — Rampes d'entrée et de sortie de collerette entre `30°` et `45°`

Pour un saut radial de collerette $\Delta r = (4,90 - 4,50)/2 = \mathbf{0,200\text{ mm}}$, la longueur axiale $\Delta s = \Delta r / \tan\theta$ vaut exactement : `0,346 mm` à `30°`, `0,286 mm` à `35°` et `0,200 mm` à `45°`. Ces longueurs doivent impérativement tenir dans la zone `s ∈ [2,50 ; 3,60] mm` (pour ne pas amputer excessivement le fût cylindrique arrière `s ∈ [1,40 ; 2,50]` ni dépasser `L = 3,60 mm`).

- **Trois configurations géométriques cotées comparées (dans `L = 3,60 mm`) :**

| Configuration de rampes (sur $\Delta r = 0,20\text{ mm}$) | Rampe arrière (sortie / retrait) | Sommet collerette `Ø 4,90 mm` | Rampe avant (entrée / montage) | Longueur fût libre restant (`s = 1,40 → rampe`) | Équilibre mécanique & industriel |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **B1 — Asymétrique `30° entrée / 45° retrait`** | `s = 2,50 → 2,70` (`0,200 mm`, `45°`) | `s = 2,70 → 3,25` (`0,55 mm`, `R 0,08` aux bords) | `s = 3,25 → 3,60` (`0,346 mm`, `30°`) | `1,10 mm` (`s = 1,40 → 2,50`) | **Dissymétrie fonctionnelle** : engagement doux (`30°`), résistance au retrait plus ferme (`45°`) sans arête tranchante `90°`. |
| **B2 — Symétrique `45° / 45°`** | `s = 2,55 → 2,75` (`0,200 mm`, `45°`) | `s = 2,75 → 3,25` (`0,50 mm`, `R 0,08` aux bords) | `s = 3,25 → 3,45` (`0,200 mm`, `45°`) + bout `0,15` | `1,15 mm` (`s = 1,40 → 2,55`) | Plus compacte, effort symétrique montage/retrait ; entrée un peu plus ferme à l'engagement. |
| **B3 — Symétrique `30° / 30°`** | `s = 2,35 → 2,70` (`0,346 mm`, `30°`) | `s = 2,70 → 3,25` (`0,55 mm`) | `s = 3,25 → 3,60` (`0,346 mm`, `30°`) | `0,95 mm` *(plus court)* | Engagement et retrait les plus souples, mais réduit l'appui sur fût arrière et la retenue au retrait. |

- **Intérêt, limites et conséquences :**
  - **Intérêt :** Supprimer les angles vifs (`90°`) de la collerette est **indispensable industriellement** pour éviter le cisaillement/amorce de déchirure de l'alésage silicone au franchissement répété de `Ø 4,90 mm` et faciliter le centrage automatique au montage.
  - **Limites :** Une rampe trop douce (`30°`) en face arrière diminue l'effort de retenue au retrait (risque de déchaussement si le silicone est très souple) ; inversement, `45°` sans rayon de raccord (`R 0,08–0,10 mm`) concentre davantage le frottement.
  - **Fabrication :** En tournage ou en moule à tiroirs/bipartite, des cônes à `30°–45°` avec rayons `R 0,08–0,10 mm` sont parfaitement standards et améliorent le remplissage matière sans surcoût notable (attention uniquement au plan de joint axial si la canule est injectée en deux demi-coquilles, nécessitant un polissage léger).

---

## 3. Chaîne de tolérances détaillée (Canule rigide vs Silicone LSR)

Les procédés de fabrication étant distincts (usinage CNC ou injection polymère technique rigide pour la canule vs moulage élastomère LSR pour l'embout), **les tolérances de la canule et du silicone ne sont pas identiques**.

### 3.1 Vérification séparée des 5 grandeurs dimensionnelles

| Composant | Grandeur | Cote nominale | Tolérance industrielle réaliste retenue | Plage `[Min ; Max]` | Justificatif procédé |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Canule rigide** | **1. Diamètre de canule (`D_shaft`)** | `4,50 mm` | **`± 0,05 mm`** *(CNC métal possible `± 0,03 mm`)* | **`[4,45 ; 4,55] mm`** | Injection polymère chargé ou décolletage standard |
| **Canule rigide** | **2. Diamètre de collerette (`D_flange`)** | `4,90 mm` | **`± 0,05 mm`** *(CNC `± 0,03 mm`)* | **`[4,85 ; 4,95] mm`** | Même empreinte/passe que le fût (hauteur de marche `[0,15 ; 0,25]` si indépendant, plus serré si coaxial) |
| **Embout LSR** | **3. Diamètre d'alésage (`D_bore`)** | `4,10 mm` | **`± 0,08 mm`** | **`[4,02 ; 4,18] mm`** | Retrait LSR (`~2–3 %`) et élasticité au décarottage sur broche |
| **Embout LSR** | **4. Diamètre extérieur libre (`D_core_ext`)** | `5,80 mm` | **`± 0,10 mm`** *(LSR haute précision `± 0,08 mm`)* | **`[5,70 ; 5,90] mm`** | Tolérance d'empreinte externe + retrait thermique LSR |
| **Embout LSR** | **5. Épaisseur de paroi (`e_0`)** | `0,85 mm` | **Dérivée couplée + excentricité `± 0,05 mm`** | **Concentrique : `[0,760 ; 0,940] mm`**<br>**Avec excentr. `0,05` : `[0,710 ; 0,990] mm`** | $e_0 = (D_{\text{ext}} - D_{\text{bore}})/2 \pm \text{excentricité broche/cavité}$ *(sous `±0,08 / ±0,04` : `[0,730 ; 0,970] mm`)* |

### 3.2 Impact pire cas des tolérances (`±0,13 mm` diamétral cumulé canule + alésage)
- **Interférence sur fût (`D_shaft − D_bore`) :** nominale `+0,400 mm` (`+9,76 %`), plage pire cas **`[+0,270 ; +0,530] mm` diamétral** (`+0,135` à `+0,265 mm` radial, soit **`+6,46 %` à `+13,18 %`**). → *Serrage positif garanti même au pire cas mini.*
- **Interférence sur collerette (`D_flange − D_bore`) :** nominale `+0,800 mm` (`+19,51 %`), plage pire cas **`[+0,670 ; +0,930] mm` diamétral** (`+0,335` à `+0,465 mm` radial, soit **`+16,03 %` à `+23,13 %`**).
- **Marge rigide fût libre vs collerette (`D_core_ext,min − D_flange,max`) :** `5,70 - 4,95 =` **`+0,750 mm` diamétral (`+0,375 mm` radial)** → même au pire cas cumulé, la collerette reste strictement inscrite dans le diamètre extérieur libre du fût.
- **Estimation analytique pire cas de l'épaisseur de paroi au franchissement de collerette ($\lambda_z = 1$, calcul couplé `D_ext = 5,70`, `D_bore = 4,18`, `D_flange = 4,95`) :**
  - Déformation d'alésage associée : `(4,95 / 4,18 - 1) = +18,42 %` ;
  - Paroi analytique estimée **concentrique (`e_0 = 0,760 mm`) :** **`0,668 mm`** (`< 0,70 mm` de consigne initiale si l'excentricité atteint le pire cas) ;
  - Paroi analytique estimée **excentrée `-0,05 mm` (`e_0 = 0,710 mm`) :** **`0,623 mm`**.
  - *Conséquence :* bien que l'épaisseur nominale à la collerette soit **`0,745 mm`** ($\lambda_z = 1$), l'accumulation pire cas tolérances + excentricité impose soit un centrage broche/cavité `≤ ±0,03 mm` (et LSR `±0,08 mm`), soit une validation par essai matière dès le prototypage.

---

## 4. Représentations conceptuelles `TIP_FREE` et `TIP_ASSEMBLED` & limites CAO

En l'absence de propriétés mécaniques du silicone, **il est interdit d'inventer la géométrie déformée exacte de `TIP_ASSEMBLED`**. Les deux états restent conceptuellement séparés :

1. **`TIP_FREE` — Embout silicone non monté (Représentation CAO de référence pour Blender Greybox) :**
   - Modélisé exactement selon la §1 (`Ø 4,10 mm` alésage, `Ø 5,80 mm` fût, `0,85 mm` paroi de fût, cloche `Ø 11,20 mm`, `L = 7,30 mm`, `s ∈ [1,00 ; 8,30] mm`, nez `Ø 5,50 mm`).
   - Pièce *manifold* fermée indépendante (`NOVA_Earbud_R_Tip` / `L_Tip`).
   - **Limites explicites de la représentation CAO retenue pour la reconstruction Blender :**
     - Sur un modèle rigide sans solveur hyperélastique, superposer géométriquement `TIP_FREE` (`Ø 4,10 mm`) et `Nozzle` (`Ø 4,50 / Ø 4,90 mm`) génère une **interférence géométrique intentionnelle confinée uniquement à la zone de serrage `s ∈ [1,40 ; 3,60] mm`**, tout en conservant **`+0,450 mm` de marge radiale rigide** à l'extérieur du fût (`Ø 5,80 > Ø 4,90 mm`).
     - L'audit BVH automatisé devra donc : **(a)** certifier **`0` collision** pour `Tip (TIP_FREE) ↔ Boîtier v004` (`0° → -95°`), `Tip ↔ Body/Head` (`≥ 1,262 mm`), `Tip_L ↔ Tip_R` (`≥ 4,32 mm`) ; et **(b)** vérifier pour `Tip ↔ Nozzle` que tout recouvrement reste **strictement borné à l'alésage interne `s ∈ [1,40 ; 3,60] mm`** sans jamais atteindre la surface externe `Ø 5,80 mm` ni la cloche `Ø 11,20 mm`.
2. **`TIP_ASSEMBLED` — Embout installé sur la canule (État conceptuel futur — géométrie exacte NON modélisée) :**
   - Sous hypothèse analytique $\lambda_z = 1$, le fût interne gonfle à **`Ø 6,089 mm`** sur fût et **`Ø 6,391 mm`** sur collerette, en restant séparé de la paroi interne de cloche par **`≥ +1,497 mm` d'air libre**.
   - L'éventuelle déformation de la cloche externe `Ø 11,20 mm`, le raccourcissement axial de Poisson $\lambda_z$, le bombement de transition près du nez (`s = 3,60..6,00 mm`) et le tassement axial réel au montage ne sont **pas modélisables de manière fiable sans courbe hyperélastique LSR + FEA 3D**. Seule une **analyse paramétrique majorante** (`dR = +0,30 mm` → `Ø 11,80 mm`) a montré que le dégagement critique `Tip ↔ Lid_Liner (-7°)` resterait à `3,885 mm` et `L ↔ R` à `3,95 mm`.

---

## 5. Statut officiel des validations

| Domaine de validation | Statut officiel figé | Détail de portée |
| :--- | :--- | :--- |
| **Architecture géométrique B** | **Retenue** | Interface circulaire nominale (`Ø 4,50 / Ø 4,90 / L 3,60 / alésage Ø 4,10 / fût Ø 5,80 / paroi 0,85 / ext. Ø 11,20 mm`). |
| **Compatibilité nominale avec le boîtier v004** | **Vérifiée sur modèle paramétrique** | Calculs 3D exacts triangle-à-triangle sur `TIP_FREE` et canule B (`0°` et `0° → -95°`, `95/95` intervalles par inclusion 3D dans la canule v2 auditée ; `Lid_Liner ≥ 7,481 mm` canule / `≥ 4,183 mm` embout ; `L ↔ R = 4,32 mm` ; `Tip ↔ Head = 1,262 mm`). *À re-vérifier sur maillage Blender final réel.* |
| **Épaisseur de paroi** | **Estimation analytique, non certifiée** | Cylindre incompressible $\lambda_z = 1$ : `0,795 mm` (fût) et `0,745 mm` (collerette) en nominal ; `0,668` / `0,623 mm` en pire cas tolérances/excentricité. Aucun essai FEA ni prototype. |
| **Efforts de montage et de retrait** | **Non certifiés** | Impossible à calculer sans Shore A, module sécant/hyperélastique et $\mu_s, \mu_d$. |
| **Rétention mécanique** | **Non certifiée** | Maintien par friction + épaulement élastique `Ø 4,90 mm` non quantifié en Newtons ni testé en fatigue/fluage. |
| **Comportement réel du silicone** | **Non certifié** | Aucune donnée LSR (ASTM D624 déchirure, allongement à rupture, *Compression Set*, géométrie réelle `TIP_ASSEMBLED`) disponible. |

---

### Arrêt obligatoire — Points restant à confirmer avant toute reconstruction Blender

Avant toute autorisation d'ouvrir Blender pour reconstruire les écouteurs **A2 v2 (Option B)** :
1. **Détail facultatif A (épaulement d'arrêt arrière à `s = 1,40 mm`, `Ø 5,30 mm`) :** souhaitez-vous **l'ajouter** (recommandé pour verrouiller l'enfoncement axial vers la tête et rigidifier la racine `1,92×`) ou **conserver la canule lisse `Ø 4,50 mm` jusqu'à `s = 0`** ?
2. **Détail facultatif B (rampes de collerette `30°–45°`) :** souhaitez-vous retenir la **configuration B1 asymétrique (`30° entrée / 45° sortie`, plateau `0,55 mm`, `R 0,08 mm`)**, **B2 symétrique (`45° / 45°`)** ou **B3 (`30° / 30°`)** ?
3. Donnez-vous ensuite votre **autorisation explicite** pour lancer la reconstruction géométrique Greybox Blender d'A2 v2 + Option B (sans LookDev ni Étape 3) ?
