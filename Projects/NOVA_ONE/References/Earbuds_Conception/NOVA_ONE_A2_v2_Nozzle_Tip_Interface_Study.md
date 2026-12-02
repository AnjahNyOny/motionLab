# NOVA ONE — Étude d'Arbitrage Mécanique : Interface Canule / Embout Silicone (A2 v2)

- **Date :** 2026-12-01
- **Objet :** Résolution du blocage mécanique et géométrique CAO identifié lors de l'audit [`NOVA_ONE_A2_v2_Final_Consistency_Audit.md`](NOVA_ONE_A2_v2_Final_Consistency_Audit.md) entre la canule et l'embout silicone de NOVA ONE A2 v2 (`Ø 11,20 mm`).
- **Périmètre et préservation :** Étude analytique et vérifications 3D exactes triangle-à-triangle en Python/NumPy face aux surfaces exactes du boîtier v004 Étape 1 ([`nova_one_greybox_v004_step1.py`](../../Greybox_v004/Scripts/nova_one_greybox_v004_step1.py) et [`step1_geometry_audit.json`](../../Greybox_v004/Reports/step1_geometry_audit.json)). Aucun fichier existant modifié, aucune modélisation Blender, aucun logement moulé (Étape 3) ni LookDev démarré.

> [!IMPORTANT]
> **Règle d'honnêteté matériau (Silicone) :** La dureté Shore A, la courbe contrainte-déformation hyperélastique, la limite élastique, la résistance à la déchirure et le coefficient de frottement du silicone ne sont **pas** encore spécifiés pour NOVA ONE. Aucune propriété matériau n'a été inventée : toutes les valeurs de déformation $\varepsilon$, d'amincissement géométrique (approximation à volume constant $\nu \approx 0,5$) et de maintien présentées ici sont des **estimations purement géométriques** destinées à comparer les architectures, et **non une validation mécanique définitive**.

---

## 1. Données de référence conservées (A2 v2) et données matériaux manquantes

### 1.1 Socle géométrique A2 v2 inchangé
- **Tête acoustique (`p = 2,0` à `2,4`) :** `12,80 (X) × 15,00 (Y) × 14,00 (Z) mm`, `X_loc ∈ [-12,80 ; 0,00]`, `Y_loc ∈ [-7,50 ; +7,50]`, `Z_loc ∈ [17,00 ; 31,00]`.
- **Pose dans le boîtier :** `Origin_R_world = (+23,50 ; +0,50 ; +9,50) mm`, symétrie miroir `X → -X` pour `L`.
- **Émergence & axe de canule :** `P_nozzle_loc = (-12,70 ; -0,70 ; +22,30) mm`, `az = 10°` (`-Y`), `el = -12°` (`-Z`), $\vec{u} = (-0,96329 ; -0,16985 ; -0,20791)$, longueur saillante `L_nozzle = 3,60 mm` (`s ∈ [0,00 ; 3,60] mm`).
- **Enveloppe extérieure de l'embout silicone (`Ø 11,20 mm`) :** profil circulaire strict `R_max = 5,60 mm`, `L_tip = 7,30 mm`, `s ∈ [1,00 ; 8,30] mm` (`t_peak = 0,30` nominal et `0,35` en sensibilité), congé torique de nez `r = 0,35 mm` (`s ∈ [7,95 ; 8,30]`), `R_nose = 2,75 mm` (`Ø_nez_ext = 5,50 mm`).

### 1.2 Données matériaux silicone nécessaires avant outillage réel
Pour transformer les estimations géométriques suivantes en validation mécanique industrielle (calcul éléments finis / prototypage), il manquera impérativement :
1. **Dureté et grade exact** (ex. LSR médical/alimentaire Shore 35A, 40A ou 50A).
2. **Courbe contrainte-déformation uniaxiale/biaxiale** (module sécant à `10 %`, `25 %`, `50 %`) pour convertir l'interférence géométrique en force réelle de rétention et d'insertion/extraction (effort cible usuel de montage/démontage).
3. **Allongement à la rupture (`%`) et résistance à la déchirure (`N/mm`, norme ASTM D624 Die B/C)** pour certifier l'absence d'amorce de déchirure au franchissement de la collerette et en fond de gorge.
4. **Rémanence à la compression / relaxation de contrainte (*Compression Set* à 24–72 h, 23 °C et 40 °C)** pour évaluer la perte de serrage permanent après montage prolongé.
5. **État de surface et coefficient de frottement** (`canule polymère/métal ↔ LSR sec vs humide/sébum`), déterminant pour le couple anti-rotation et le risque de déchaussement dans le conduit auditif.

---

## 2. Étude mécanique détaillée des trois solutions

### 2.1 Option A — Interface ovale (`5,40 × 4,50 mm` ↔ alésage `4,80 × 3,90 mm`)

- **Définition dimensionnelle :**
  - **Canule (`L = 3,60 mm`) :** fût ovale `5,40 (W_V ≈ Z) × 4,50 (V_H ≈ Y) mm` (périmètre Ramanujan `P = 15,583 mm`). Deux géométries de rétention ont été calculées :
    - *Variante A (collerette saillante standard `+0,25 mm` radial sur `s ∈ [2,70 ; 3,30]`) :* `5,90 × 5,00 mm` (`P = 17,151 mm`).
    - *Variante A-bis (gorge usinée + collerette adoucie, pour éviter la surcontrainte) :* gorge `-0,15 mm` radial (`5,10 × 4,20 mm`, `P = 14,643 mm` sur `s ∈ [1,85 ; 2,70]`), collerette `+0,15 mm` radial sur fût (`5,70 × 4,80 mm`, `P = 16,524 mm` sur `s ∈ [2,75 ; 3,25]`).
  - **Embout (état libre) :** alésage ovale **`4,80 × 3,90 mm`** (`P = 13,703 mm`), paroi nominale du fût **`0,85 mm`** → fût extérieur libre **`6,50 × 5,60 mm`** sur `s ∈ [1,40 ; 3,60] mm`, puis raccord progressif vers le nez circulaire `Ø 5,50 mm` (`alésage 4,10 → 4,80 × 3,90 mm`) entre `s = 3,60` et `s = 6,00 mm`.

- **Résultats des calculs géométriques (Option A) :**
  - **Sur le fût (`5,40 × 4,50` vs `4,80 × 3,90`) :** interférence **`+0,600 mm` diamétral / `+0,300 mm` radial** sur les deux axes (`+12,50 %` grand axe, `+15,38 %` petit axe), déformation circonférentielle moyenne $\varepsilon_P = +13,72\,\%$. Épaisseur de paroi géométrique estimée ($\nu \approx 0,5$) : **`0,747 mm`** en moyenne (**`0,737 mm`** au petit axe).
  - **Sur la collerette variante A (`5,90 × 5,00`) :** interférence **`+1,100 mm` diamétral / `+0,550 mm` radial** (`+22,92 %` grand axe, `+28,21 %` petit axe), **$\varepsilon_P = +25,17\,\%$**. Paroi géométrique estimée : **`0,679 mm`** en moyenne (**`0,663 mm`** en crête — descend juste sous `0,70 mm`). Le fût externe libre `6,50 × 5,60 mm` garde **`+0,300 mm` de marge radiale rigide** autour de la collerette (pas de traversée hors paroi).
  - **Sur la variante A-bis (gorge `5,10 × 4,20` + collerette `5,70 × 4,80`) :** en position verrouillée en gorge, l'interférence tombe à **`+0,300 mm` diamétral / `+0,150 mm` radial** ($\varepsilon_P = +6,86\,\%$, paroi estimée **`0,795 mm`**) ; au passage de collerette, $\varepsilon_P = +20,59\,\%$ (paroi estimée `0,705 mm` moy. / `0,691 mm` crête), avec `+0,400 mm` de marge radiale rigide.
  - **Risques & tolérances (`±0,05 mm` canule, `±0,08 mm` silicone → `±0,13 mm` diamétral) :**
    - *Maintien & anti-rotation :* excellent blocage géométrique en rotation (`Δ_axes = 0,90 mm`), impossibilité de rotation dans l'usage normal.
    - *Déchirure / amincissement :* **modéré à élevé** sur la variante A sans gorge (`+28,2 %` au petit axe, paroi `0,663 mm`) ; nettement réduit avec la variante A-bis à gorge.
    - *Montage / démontage :* **plus ferme** (périmètre élevé, forte raideur de l'alésage serré de `+1,10 mm` sur collerette A) ; l'utilisateur doit réaligner manuellement le grand axe de l'embout ovale avec celui de la canule au remontage.
    - *Encombrement interne dans la cloche :* le fût externe `6,50 × 5,60 mm` laisse encore **`+1,291 mm` de jeu radial minimal** face à la paroi interne de cloche à `s = 1,40 mm`, mais impose une convergence de `-0,50 mm` radial sur le grand axe (de `3,25` à `2,75 mm`) entre `s = 3,80` et `6,00 mm` vers le nez `Ø 5,50 mm`.
    - *Chaîne de tolérances :* interférence fût dans `[+0,470 ; +0,730] mm` ; gorge A-bis dans `[+0,170 ; +0,430] mm` (toujours serrée) ; collerette dans `[+0,970 ; +1,230] mm` (A) ou `[+0,770 ; +1,030] mm` (A-bis).

---

### 2.2 Option B — Interface circulaire (`Ø 4,50 mm` ↔ alésage `Ø 4,10 mm`)

- **Définition dimensionnelle :**
  - **Canule (`L = 3,60 mm`) :** cylindre circulaire **`Ø 4,50 mm`** (`P = 14,137 mm`), collerette **`Ø 4,90 mm`** (`+0,20 mm` radial sur `s ∈ [2,70 ; 3,30]`, `P = 15,394 mm`), chanfrein d'entrée frontal sur `s ∈ [3,35 ; 3,60] mm`.
  - **Embout (état libre) :** alésage circulaire **`Ø 4,10 mm`** (`P = 12,881 mm`), paroi nominale du fût **`0,85 mm`** → fût extérieur libre **`Ø 5,80 mm`** (`r = 2,90 mm`) sur `s ∈ [1,40 ; 3,60] mm`, raccordé par un cône très doux (`-0,15 mm` radial sur `s ∈ [3,80 ; 6,00] mm`) au nez circulaire `Ø 5,50 mm` (`e = 0,70 mm`).

- **Résultats des calculs géométriques (Option B) :**
  - **Sur le fût (`Ø 4,50` vs `Ø 4,10`) :** interférence parfaitement isotrope **`+0,400 mm` diamétral / `+0,200 mm` radial** (**`+9,76 %`** circonférentiel et radial). Paroi géométrique estimée : **`0,774 mm`** uniforme sur 360°.
  - **Sur la collerette (`Ø 4,90` vs `Ø 4,10`) :** interférence isotrope **`+0,800 mm` diamétral / `+0,400 mm` radial** (**`+19,51 %`**). Paroi géométrique estimée : **`0,711 mm`** uniforme (reste **`> 0,70 mm`** même au pic de passage !). Marge fût externe libre vs collerette : **`+0,450 mm` radial** (`4,90 < 5,80 mm`), zéro traversée rigide.
  - **Risques & tolérances (`±0,13 mm` diamétral cumulé) :**
    - *Maintien axial :* sain sur collerette (`+0,40 mm` radial), plage d'interférence garantie `[+0,270 ; +0,530] mm` sur le fût et `[+0,670 ; +0,930] mm` sur la collerette.
    - *Risque de rotation :* **ÉLEVÉ (aucun verrou mécanique anti-rotation)** — l'interface étant de révolution pure, tout couple de frottement fait tourner l'embout sur la canule. Toutefois, comme l'embout A2 v2 retenu est **strictement circulaire (`Ø 11,20 mm`)**, une rotation autour de l'axe de canule **ne modifie ni le confort d'oreille ni l'enveloppe 3D dans le boîtier**, mais **interdirait** toute évolution future vers un embout ovale indexé sans refaire la canule.
    - *Glissement / déchaussement :* modéré (dépendant du coefficient de frottement à l'état humide sans gorge arrière creusée, bien retenu par la collerette `Ø 4,90 mm`).
    - *Montage / démontage :* **très facile et intuitif** (aucun alignement angulaire requis).
    - *Encombrement dans la cloche :* **`+1,641 mm`** de jeu radial à `s = 1,40 mm` (le meilleur des 3 options), aucune concentration de contraintes en pointe d'ovale.

---

### 2.3 Option C — Troisième voie intermédiaire : « Ovale compact indexé à gorge positive & interférence réduite »

- **Objectif de conception :** cumuler l'**anti-rotation géométrique** d'une canule ovale, la **faible déformation et l'aisance de montage** de l'Option B, et un **verrouillage axial par gorge positive** sans amincir la paroi silicone ni modifier d'un seul micromètre la silhouette extérieure `Ø 11,20 mm`.
- **Définition dimensionnelle :**
  - **Canule (`L = 3,60 mm`) :** ovale compact **`4,90 (W_V ≈ Z) × 4,20 (V_H ≈ Y) mm`** (`P = 14,315 mm`, rapport d'aspect `1,17`, écart `0,70 mm` entre axes suffisant pour interdire la rotation), structurée axialement en quatre zones :
    1. *Épaulement de butée arrière (`s ∈ [0,00 ; 1,40] mm`) :* fût ovale plein `4,90 × 4,20 mm` servant d'arrêt net de l'embout à `s = 1,40 mm`.
    2. *Fût d'appui (`s ∈ [1,40 ; 1,85] mm`) :* `4,90 × 4,20 mm`.
    3. *Gorge de rétention positive (`s ∈ [1,90 ; 2,65] mm`) :* retrait doux `-0,15 mm` radial → **`4,60 × 3,90 mm`** (`P = 13,374 mm`) ; *variante durcie tolérance à `-0,10 mm` radial : **`4,70 × 4,00 mm`** (`P = 13,689 mm`)*.
    4. *Collerette adoucie + chanfrein d'engagement (`s ∈ [2,75 ; 3,60] mm`) :* collerette **`5,20 × 4,50 mm`** (`+0,15 mm` radial au-dessus du fût, soit `+0,30 mm` au-dessus du fond de gorge, `P = 15,257 mm`) suivie d'un chanfrein conique à `30°` ramenant le bout de canule (`s = 3,60 mm`) à `4,60 × 3,90 mm` pour un engagement sans effort.
  - **Embout (état libre) :** alésage ovale continu **`4,45 × 3,75 mm`** (`P = 12,904 mm`), sans gorge interne entaillant la paroi, paroi constante **`0,85 mm`** sur la zone de serrage → fût extérieur libre **`6,15 × 5,45 mm`** sur `s ∈ [1,40 ; 3,60] mm`, puis transition douce vers le nez circulaire `Ø 5,50 mm` (`r_nose = 2,75 mm`, alésage `Ø 4,10 mm`, paroi `0,70 mm`) entre `s = 3,60` et `6,00 mm`.

- **Résultats des calculs géométriques (Option C) :**
  - **Au franchissement de la collerette (`5,20 × 4,50` — pic transitoire au montage/démontage) :** interférence `+0,750 mm` diamétral / `+0,375 mm` radial (`+16,85 %` grand axe, `+20,00 %` petit axe), **$\varepsilon_P = +18,23\,\%$** — soit la **déformation de pic la plus basse des trois solutions** (inférieure même aux `+19,51 %` d'Option B et très loin des `+25,17 %` d'Option A !). Paroi géométrique estimée au pic : **`0,719 mm`** moy. / **`0,708 mm`** crête (`> 0,70 mm`). Marge fût-externe libre vs collerette : **`+0,475 mm` radial** (`5,20 < 6,15` et `4,50 < 5,45 mm`), zéro traversée rigide.
  - **Sur le fût d'appui (`4,90 × 4,20`) :** interférence `+0,450 mm` diamétral / `+0,225 mm` radial (`+10,11 %` / `+12,00 %`, $\varepsilon_P = +10,94\,\%$), paroi estimée **`0,766 mm`**.
  - **En position verrouillée dans la gorge (`4,60 × 3,90` ou variante `4,70 × 4,00`) :**
    - Gorge `4,60 × 3,90 mm` : interférence permanente réduite à `+0,150 mm` diamétral / `+0,075 mm` radial ($\varepsilon_P = +3,65\,\%$, paroi estimée **`0,820 mm`**). *Attention tolérances (`±0,13 mm` cumulé) :* au pire cas mini, l'interférence en fond de gorge descend à **`+0,020 mm` diamétral** (`[+0,020 ; +0,280] mm`), ce qui garantit l'absence de jeu négatif mais frôle la limite de jeu nul en fond de gorge.
    - **Ajustement tolérance recommandé (`4,70 × 4,00 mm` en fond de gorge) :** interférence nominale `+0,250 mm` diamétral (`+0,125 mm` radial), **$\varepsilon_P = +6,08\,\%$**, paroi estimée **`0,801 mm`**, plage pire cas **`[+0,120 ; +0,380] mm`** (serrage positif garanti même au pire cas `±0,13 mm`), tout en gardant un ressaut mécanique de `+0,25 mm` radial sous la collerette `5,20 × 4,50` !
  - **Maintien & anti-rotation :** l'embout vient se loger entre le fût arrière (`4,90 × 4,20`) et la collerette avant (`5,20 × 4,50`) avec un **verrouillage axial géométrique par ressaut** en plus de la friction, et un **blocage mécanique franc contre toute rotation** (`4,90 × 4,20` dans `4,45 × 3,75`).

---

## 3. Tableau comparatif des trois solutions (Mission 4)

| Critère | Option A — Ovale (`5,40 × 4,50` / `4,80 × 3,90`) | Option B — Circulaire (`Ø 4,50` / `Ø 4,10`) | Option C — Ovale compact à gorge (`4,90 × 4,20` / `4,45 × 3,75`) |
| :--- | :--- | :--- | :--- |
| **Complexité de conception CAO** | Moyenne (raccord ovale `6,50×5,60` → nez `Ø 5,50` plus marqué ; collerette `5,90` haute). | **Très faible** (révolution pure, raccord `Ø 5,80 → Ø 5,50` trivial). | Modérée (gorge + chanfrein `30°` sur canule ovale, loft doux `6,15×5,45 → Ø 5,50`). |
| **Facilité de fabrication (moules)** | Moyenne à délicate (démoulage d'un alésage ovale serré, broche ovale + éventuelle gorge interne). | **Maximale** (usinage broche/canule par tournage simple, démoulage isotrope). | Bonne (gorge externe usinable/moulable à `±0,05 mm` sur la canule rigide, broche silicone **lisse sans contre-dépouille**). |
| **Robustesse géométrique (paroi & clash rigide)** | Moyenne sans gorge (paroi estimée `0,663 mm` crête) ; bonne en variante A-bis (`0,691–0,795 mm`). | **Très bonne** (paroi uniforme `≥ 0,711 mm` au pic, marge rigide `+0,45 mm`). | **Excellente** (paroi `≥ 0,708 mm` au pic, **`0,801–0,820 mm`** en gorge, marge rigide `+0,475 mm`). |
| **Déformation nécessaire (pic collerette / permanent)** | `+25,17 %` pic / `+13,72 %` permanent (A-bis : `+20,59 %` / `+6,86 %`). | `+19,51 %` pic / `+9,76 %` permanent. | **`+18,23 %` pic / `+3,65 %` à `+6,08 %` permanent** *(la plus faible)*. |
| **Maintien axial & anti-rotation** | **Très fort** (friction élevée + anti-rotation forte `Δ = 0,90 mm`). | Bon axialement (collerette `Ø 4,90`), **nul en rotation** (embout libre de tourner). | **Optimal** (double épaulement de gorge + anti-rotation `Δ = 0,70 mm` + très faible relaxation). |
| **Facilité d'assemblage / démontage** | Ferme (`+1,10 mm` à franchir), exige indexation angulaire. | **La plus simple** (360° sans indexation). | Très bonne (chanfrein `30°`, ressaut `0,75 mm` seulement, guidage ovale naturel au clic de gorge). |
| **Conséquences géométrie extérieure (`Ø 11,20`)** | **Aucune (`0,00 mm`)** en cotes libres ; léger risque d'ovalisation externe au montage sous `+15/+28 %`. | **Aucune (`0,00 mm`)** (symétrie isotrope parfaite). | **Aucune (`0,00 mm`)** (et quasi-zéro contrainte résiduelle en gorge, risque d'ovalisation minimal). |

---

## 4. Vérifications géométriques 3D (Mission 5)

### 4.1 Enveloppes 3D recalculées (maillages triangulés exacts)

Pour les trois options, la surface externe du fût reste distante d'au moins **`+1,291 mm`** (A), **`+1,641 mm`** (B) et **`+1,466 mm`** (C) à l'intérieur de la paroi interne de cloche sur `s ∈ [1,40 ; 3,80] mm`, et rejoint le nez `Ø 5,50 mm` avant `s = 6,00 mm`. **En conséquence, l'enveloppe 3D extérieure de l'embout `Ø 11,20 mm` est rigoureusement identique pour A, B et C :**
- **Embout (`t_peak = 0,30`, nominal) :** `X_loc ∈ [-21,34 ; -12,29]`, `Y_loc ∈ [-6,84 ; +4,33]`, `Z_loc ∈ [16,02 ; 27,20] mm` (en monde `R` : `X ∈ [+2,16 ; +11,21]`, `Y ∈ [-6,34 ; +4,83]`, `Z ∈ [+25,52 ; +36,70] mm`).
- **Embout (`t_peak = 0,35`, sensibilité) :** `X_loc ∈ [-21,34 ; -12,29]`, `Y_loc ∈ [-6,89 ; +4,29]`, `Z_loc ∈ [15,97 ; 27,16] mm`.
- **Canules recalculées :**

| Composant canule (`L = 3,60 mm`) | `X_loc` (mm) | `Y_loc` (mm) | `Z_loc` (mm) | `X_monde,min` (`R`) | Jeu `L ↔ R` (canules) | Inclusion 3D stricte dans la canule v2 auditée |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Option A (`5,90 × 5,00` max)** | `[-16,84 ; -12,02]` | `[-3,72 ; +1,52]` | `[18,73 ; 24,94]` | `+6,66 mm` | `13,31 mm` | Référence auditée |
| **Option B (`Ø 4,90` max)** | `[-16,77 ; -12,10]` | `[-3,67 ; +1,52]` | `[19,22 ; 24,50]` | `+6,73 mm` | `13,46 mm` | **100 % incluse** (`2,45 ≤ 2,50` & `2,95`) |
| **Option C (`5,20 × 4,50` max)** | `[-16,75 ; -12,08]` | `[-3,47 ; +1,37]` | `[19,08 ; 24,70]` | `+6,75 mm` | `13,50 mm` | **100 % incluse** (`2,60 ≤ 2,95`, `2,25 ≤ 2,50`) |

- **Jeu `L ↔ R` de l'assemblage complet :** **`4,32 mm`** (`X_world,min = +2,16 mm` sur l'embout) — **inchangé** pour A, B et C.
- **Distance `Embout ↔ Tête (p = 2,4)` :** **`1,262 mm`** — **inchangée** pour A, B et C (zéro interférence externe non intentionnelle).
- **Absence d'interférence rigide interne non intentionnelle :** La marge radiale entre l'extérieur libre du fût de l'embout et la collerette de canule est désormais positive partout (**`+0,300 mm`** en A, **`+0,400 mm`** en A-bis, **`+0,450 mm`** en B, **`+0,475 mm`** en C), supprimant le blocage `+0,40 mm` hors paroi détecté dans l'audit précédent. *(Rappel CAO : dans Blender, pour le contrôle rigide d'assemblage `Tip ↔ Nozzle`, le maillage rigide de l'embout doit soit représenter l'état **monté** épousant la canule sans auto-intersection, soit limiter le test BVH d'état libre à `Tip ↔ Case` & `Tip ↔ Head` tout en vérifiant séparément la marge `core_ext_free - flange > 0`.)*

### 4.2 Impact vérifié sur les dégagements boîtier v004 Étape 1 (statiques & cinématiques)

| Cible boîtier v004 Étape 1 | Canule Option A (`0°`) *(déjà auditée)* | **Canule Option B (`0°`)** *(recalculée 3D)* | **Canule Option C (`0°`)** *(recalculée 3D)* | Embout `Ø 11,20` A/B/C (`0°` / cinématique `-7°`) |
| :--- | :---: | :---: | :---: | :---: |
| **`NOVA_Case_Base`** | `8,544 mm` | **`8,595 mm`** | **`8,798 mm`** | `5,375 mm` (`t = 0,35`) |
| **`NOVA_Case_Base_HingeBoss`** | `8,927 mm` | **`8,978 mm`** | **`9,087 mm`** | `5,975 mm` (`t = 0,30`) |
| **`NOVA_Case_Lid_Liner`** | `7,431 mm` | **`7,481 mm`** | **`7,686 mm`** | `4,273 mm` (`0°`) / **`4,022 mm`** (`d_eff` à `-7°`, `95/95`) |
| **`NOVA_Case_Lid`** | `8,082 mm` | **`8,132 mm`** | **`8,337 mm`** | `4,924 mm` (`0°`) / **`4,710 mm`** (`d_eff` à `-5°`, `95/95`) |
| **`NOVA_Case_Hinge_Base`** | `10,511 mm` | **`10,535 mm`** | **`10,665 mm`** | `7,609 mm` (`t = 0,30`) |
| **`NOVA_Case_Hinge_Lid`** | `10,041 mm` | **`10,043 mm`** | **`10,189 mm`** | `7,095 mm` (`d_eff` à `0°`, `95/95`) |

- **Validité cinématique `0° → -95°` :**
  - Les enveloppes externes de l'embout (`Ø 11,20 mm`), de la tête, de la facette A2 et de la tige étant **strictement invariantes** sous A, B et C, toutes les marges critiques (`1,148 mm` sur `OuterFacet ↔ Lid_Liner` à `-22°`, `4,022 mm` sur `Tip ↔ Lid_Liner` à `-7°`, `95/95` intervalles certifiés) restent **rigoureusement valides**.
  - Les canules **B** et **C** étant **mathématiquement incluses en 3D** dans la canule A déjà certifiée `95/95` (`≥ 7,168 mm` effectifs contre `Lid_Liner`, `≥ 7,855 mm` contre `Lid`, `≥ 9,937 mm` contre `Hinge_Lid`), leurs dégagements cinématiques sont nécessairement **supérieurs ou égaux** à ceux déjà certifiés (`95/95`), ce qu'il faudra simplement re-confirmer dans l'audit Blender automatique final sur le maillage réel construit.
- **Calculs à refaire uniquement lors de la reconstruction Blender réelle :** vérification BVH sur le maillage réel final du **congé de raccord tête/canule** et de l'éventuel **état monté** de l'embout si un renflement local de `+0,15` à `+0,30 mm` au droit de la collerette externe était modélisé (impact négligeable face à une marge minimale `Tip ↔ Liner` de `4,022 mm`, mais à vérifier formellement).

---

## 5. Recommandation argumentée

### Solution recommandée : **Option C — Interface intermédiaire ovale compacte à gorge positive** *(avec fond de gorge ajusté à `4,70 × 4,00 mm` pour sécurité tolérances)*

**Pourquoi l'Option C offre le meilleur arbitrage technique et industriel :**
1. **Résout simultanément les deux défauts des options A et B :** elle élimine le blocage en rotation pure d'Option B (`Δ_axes = 0,70 mm` sur `4,90 × 4,20 mm`, permettant de maintenir l'orientation de l'embout et de préserver une compatibilité future avec d'éventuels embouts anatomiques ovales) tout en réduisant le pic de déformation au montage en dessous même d'Option B (**`+18,23 %`** vs `+19,51 %` en B et `+25,17 %` en A).
2. **Stabilité mécanique et durabilité supérieures :** le verrouillage par gorge positive de canule laisse le silicone au repos presque relâché une fois en place (**`+6,08 %`** en gorge `4,70 × 4,00 mm`, ou `+3,65 %` en `4,60 × 3,90 mm`, paroi `≥ 0,80 mm`), minimisant la relaxation de contrainte à long terme et l'ovalisation parasite du dôme `Ø 11,20 mm`, tout en gardant un **alésage interne lisse et simple à démouler** côté silicone.
3. **Zéro impact sur la silhouette extérieure et gain de marge sur le boîtier :** l'enveloppe de l'embout `Ø 11,20 mm` est inchangée (`4,32 mm` entre `L` et `R`) et la canule plus compacte augmente encore les dégagements boîtier (`+0,25 mm` vs Option A).

### Alternative si la simplicité maximale prime : **Option B — Interface circulaire (`Ø 4,50` / `Ø 4,10 mm`)**
Si le cahier des charges accepte explicitement qu'un embout **strictement circulaire (`Ø 11,20 mm`)** puisse tourner librement autour de son axe de canule sans inconvénient ergonomique ou esthétique, **Option B** constitue l'alternative la plus simple et la moins coûteuse à usiner et mouler (usinage de révolution pur, montage sans indexation, déformation isotrope `9,76 %` / `19,51 %`).

### Compromis et incertitudes résiduelles à valider avant Blender
1. **Choix industriel sur la gorge C :** retenir `4,70 × 4,00 mm` (garantit un serrage positif `[+0,120 ; +0,380] mm` sous `±0,13 mm` de chaîne de tolérances) plutôt que `4,60 × 3,90 mm` (frôle `+0,020 mm` au pire cas mini).
2. **Convention de représentation CAO Blender :** valider que l'embout sera modélisé **à l'état libre** avec vérification de non-intersection externe (`Body/Head ↔ Tip ↔ Case`), ou **à l'état monté** épousant la canule pour un contrôle BVH global à `0` intersection de l'ensemble `Nozzle ↔ Tip`.
3. **Essai physique ultérieur obligatoire :** dès la phase de prototypage, valider les cotes exactes de rétention (force d'arrachement / montage) en fonction du grade LSR Shore A retenu (données §1.2 actuellement absentes).

---

### Arrêt obligatoire — En attente de votre validation

Quelle interface retenez-vous pour débloquer la spécification **A2 v2** et préparer l'autorisation de reconstruction Blender :
- **Option C** (recommandée — ovale compact `4,90 × 4,20 mm` avec gorge `4,70 × 4,00` / collerette `5,20 × 4,50` et alésage `4,45 × 3,75`, paroi `0,85 mm`) ;
- **Option B** (alternative la plus simple — circulaire `Ø 4,50` / collerette `Ø 4,90` et alésage `Ø 4,10`, paroi `0,85 mm`) ;
- ou **Option A** (ovale large `5,40 × 4,50` / alésage `4,80 × 3,90`, idéalement en variante A-bis à gorge `5,10 × 4,20`) ?
