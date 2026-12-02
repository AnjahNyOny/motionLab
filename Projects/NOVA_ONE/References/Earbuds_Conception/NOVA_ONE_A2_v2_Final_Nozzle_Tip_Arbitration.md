# NOVA ONE — Arbitrage Final de l'Interface Canule / Embout Silicone (Option B vs Option C — A2 v2)

- **Date :** 2026-12-01
- **Objet :** Arbitrage analytique rigoureux entre l'**Option B (circulaire)** et l'**Option C (ovale compacte à gorge)** avant toute autorisation de reconstruction Blender, corrigeant les biais méthodologiques de l'étude précédente [`NOVA_ONE_A2_v2_Nozzle_Tip_Interface_Study.md`](NOVA_ONE_A2_v2_Nozzle_Tip_Interface_Study.md).
- **Préservation et interdictions :** Aucun fichier existant modifié, aucun lancement de Blender, aucune modification des dimensions extérieures A2 v2 (`Ø 11,20 mm`), aucun début d'Étape 3 ni LookDev. Aucune propriété mécanique du silicone n'a été inventée.

> [!IMPORTANT]
> **Statut des grandeurs rapportées :** En l'absence de spécification du grade silicone (dureté Shore A, courbe hyperélastique, module sécant, résistance à la déchirure, coefficient de frottement), **aucune valeur d'effort (en Newton) ni aucune épaisseur locale déformée sur l'Option C ovale étagée ne peut être calculée de façon fiable**. Toutes les valeurs cinématiques/géométriques issues de la déformation sont identifiées comme **estimations géométriques** (et non comme validation mécanique).

---

## 1. Correction de la comparaison des déformations (Option B vs Option C)

L'étude précédente comparait la **déformation moyenne circonférentielle** de l'Option C (`+18,23 %` sur la collerette) à la **déformation uniforme** de l'Option B (`+19,51 %`), ce qui masquait un fait mathématique essentiel : sur une interface ovale, la déformation directionnelle sur le petit axe dépasse la moyenne périmétrique. **En réalité, la déformation maximale sur axe principal de l'Option C (`+20,00 %`) est légèrement SUPÉRIEURE à celle de l'Option B (`+19,51 %`).**

### 1.1 Tableau comparatif corrigé (déformations et épaisseurs estimées)

| Grandeur analytique | **Option B — Fût (`Ø 4,50` / `Ø 4,10`)** | **Option B — Collerette (`Ø 4,90` / `Ø 4,10`)** | **Option C — Gorge (`4,70×4,00` / `4,45×3,75`)** | **Option C — Fût (`4,90×4,20` / `4,45×3,75`)** | **Option C — Collerette (`5,20×4,50` / `4,45×3,75`)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Périmètre alésage → canule** (mm) | `12,881 → 14,137` | `12,881 → 15,394` | `12,904 → 13,689` | `12,904 → 14,315` | `12,904 → 15,257` |
| **Déformation moyenne circonférentielle $\varepsilon_P$** | `+9,76 %` *(uniforme)* | `+19,51 %` *(uniforme)* | `+6,08 %` | `+10,94 %` | `+18,23 %` |
| **Déformation maximale — Grand axe ($\varepsilon_{\text{maj}}$)** | `+9,76 %` | `+19,51 %` | `+5,62 %` | `+10,11 %` | `+16,85 %` |
| **Déformation maximale — Petit axe ($\varepsilon_{\text{min}}$)** | `+9,76 %` | **`+19,51 %`** | `+6,67 %` | **`+12,00 %`** | **`+20,00 %`** *(> B !)* |
| **Déformation locale réelle (alésage vs extérieur)** | Alésage `+9,76 %` ; Mi-paroi `+6,96 %` ; Ext. **`+4,99 %`** *(exact, $\lambda_z=1$)* | Alésage `+19,51 %` ; Mi-paroi `+14,05 %` ; Ext. **`+10,18 %`** *(exact, $\lambda_z=1$)* | **Inconnue sans FEA** *(flexion d'ellipse + effets de bord de gorge)* | **Inconnue sans FEA** *(anisotropie de courbure)* | **Inconnue sans FEA** *(concentration locale)* |
| **Épaisseur moyenne estimée** | **`0,795 mm`** *(exact $\lambda_z=1$)* / `0,774 mm` *(membrane)* | **`0,745 mm`** *(exact $\lambda_z=1$)* / `0,711 mm` *(membrane)* | `0,815 mm` *(aire)* / `0,801 mm` *(membrane)* | `0,788 mm` *(aire)* / `0,766 mm` *(membrane)* | `0,751 mm` *(aire)* / `0,719 mm` *(membrane)* |
| **Épaisseur minimale locale estimée** | **`0,795 mm`** *(exact sous $\lambda_z=1$)* | **`0,745 mm`** *(exact sous $\lambda_z=1$)* | `≤ 0,797 mm` *(non certifiée sans FEA)* | `≤ 0,759 mm` *(non certifiée sans FEA)* | `≤ 0,708 mm` *(non certifiée sans FEA)* |

### 1.2 Limites explicites du modèle à volume constant et incertitude sur l'épaisseur locale
1. **Pourquoi l'approximation membrane mince $e_0 / (1 + \varepsilon)$ est biaisée en paroi épaisse :**
   - Dans l'Option B, le rapport épaisseur/rayon vaut $e_0 / r_i = 0,85 / 2,05 = 0,415$ (et $0,85 / 1,875 = 0,453$ sur le petit axe d'Option C) : on est en régime de **cylindre à paroi épaisse**, pas de membrane mince.
   - Pour un cylindre circulaire incompressible en déformation plane ($\lambda_z = 1$), la conservation exacte de la section droite donne $\pi(R_o^2 - R_i^2) = \pi(r_o^2 - r_i^2)$, soit $R_o = \sqrt{R_i^2 + r_o^2 - r_i^2}$. La déformation circonférentielle diminue fortement vers l'extérieur (`+19,51 %` à l'alésage vs `+10,18 %` à l'extérieur), si bien que l'épaisseur réelle à $\lambda_z = 1$ vaut **`0,745 mm`** à la collerette (et non `0,711 mm` en modèle membrane mince). S'il existe un raccourcissement axial libre ($\lambda_z < 1$, effet de Poisson en bout), la paroi serait même légèrement plus épaisse ; si la collerette étire axialement la paroi au franchissement ($\lambda_z > 1$), l'épaisseur chute localement d'un facteur $\sim 1/\sqrt{\lambda_z}$.
2. **Pourquoi l'épaisseur locale sur l'Option C ne peut pas être calculée de façon fiable sans FEA 3D :**
   - L'alésage ovale (`4,45 × 3,75 mm`) présente une forte variation de courbure locale : au sommet du grand axe, le rayon de courbure vaut $\rho_{\text{maj}} = b^2/a = 1,580\text{ mm}$ contre $\rho_{\text{min}} = a^2/b = 2,640\text{ mm}$ sur les flancs (rapport `1,67`).
   - Au montage sur une canule `5,20 × 4,50 mm` (à interférence radiale identique `+0,375 mm` mais courbures différentes), l'ellipse **fléchit** (aplatissement des flancs, sur-compression/étirement aux pôles de forte courbure) et subit un **cisaillement axial brutal** aux deux marches de la gorge. **Aucune formule analytique fermée ne permet de certifier l'épaisseur minimale locale de l'Option C : seule une simulation par éléments finis hyperélastique (FEA 3D) ou une mesure par coupe sur prototype peut la déterminer.**

---

## 2. Fonctionnement mécanique réel de la gorge de l'Option C

Dimensions figées analysées : Canule `4,90 × 4,20 mm`, Gorge `4,70 × 4,00 mm`, Collerette `5,20 × 4,50 mm`, Alésage silicone lisse `4,45 × 3,75 mm`, Paroi libre `0,85 mm` (Fût externe `6,15 × 5,45 mm`).

### 2.1 Coupes cotées de référence (coordonnées axiales `s` depuis l'émergence `s = 0`)

- **Coupe longitudinale de la canule (`s ∈ [0,00 ; 3,60] mm`, longueur utile d'emmanchement `s ∈ [1,40 ; 3,60]` soit `2,20 mm`) :**
  - `s = 0,00 → 1,40 mm` (`L = 1,40 mm`) : fût arrière plein `4,90 × 4,20 mm` (dégagement devant la tête ; l'embout s'arrête en `s = 1,40` pour son fût, la jupe arrière démarrant à `s = 1,00`). **Note critique :** si le fût garde la cote constante `4,90 × 4,20 mm` jusqu'en `s = 0`, il n'existe **aucune butée arrière géométrique** à `s = 1,40 mm` contre un sur-enfoncement vers la tête !
  - `s = 1,40 → 1,85 mm` (`L = 0,45 mm`) : zone d'appui arrière sur fût `4,90 × 4,20 mm`.
  - `s = 1,85 → 1,90 mm` (`L = 0,05 mm`) : épaulement arrière de gorge (`-0,10 mm` radial sur `0,05 mm` axial).
  - `s = 1,90 → 2,65 mm` (`L = 0,75 mm`) : fond de gorge `4,70 × 4,00 mm` (**largeur `0,75 mm` < épaisseur de paroi `0,85 mm`**, ratio `W / e_0 = 0,88`).
  - `s = 2,65 → 2,75 mm` (`L = 0,10 mm`) : rampe arrière de collerette (`+0,25 mm` radial sur `0,10 mm` axial → angle abrupt **`68,2°`**).
  - `s = 2,75 → 3,25 mm` (`L = 0,50 mm`) : sommet de collerette `5,20 × 4,50 mm`.
  - `s = 3,25 → 3,40 mm` (`L = 0,15 mm`) : rampe avant de collerette (`-0,15 mm` radial vers fût).
  - `s = 3,40 → 3,60 mm` (`L = 0,20 mm`) : chanfrein d'entrée `~37°` ramenant le bout de canule à `4,60 × 3,90 mm`.

- **Coupes transversales types (état libre vs interférence imposée à l'alésage `4,45 × 3,75 mm`) :**
  1. `s = 1,60 mm` (fût d'appui) : `4,90 × 4,20 mm` → interférence `+0,225 mm` radial (`+10,11 %` maj / `+12,00 %` min).
  2. `s = 2,25 mm` (centre gorge) : `4,70 × 4,00 mm` → interférence nominale réduite à `+0,125 mm` radial (`+5,62 %` maj / `+6,67 %` min).
  3. `s = 3,00 mm` (collerette) : `5,20 × 4,50 mm` → interférence de pic `+0,375 mm` radial (`+16,85 %` maj / `+20,00 %` min).
  4. `s = 3,60 mm` (bout de canule) : `4,60 × 3,90 mm` → interférence `+0,075 mm` radial (engagement doux).

### 2.2 Analyse des 6 phases mécaniques réelles à l'état monté
1. **Passage de la collerette :** L'alésage s'engage sur le chanfrein `37°` puis s'étire de `+16,85 % / +20,00 %` en franchissant le plateau `5,20 × 4,50 mm` (`0,50 mm` de long), générant un pic de pression radiale et de frottement sec.
2. **Positionnement dans la gorge :** Une fois la face arrière du fût interne arrivée vers `s ≈ 2,65 mm`, l'embout poursuit son glissement sur la zone arrière (`s = 1,90 → 1,40 mm`), qui reste **plus serrée** (`4,90 × 4,20`, `+0,225 mm` radial) que le fond de gorge (`4,70 × 4,00`, `+0,125 mm` radial). Le tronçon situé au droit de `s ∈ [1,90 ; 2,65]` tend élastiquement à se détendre dans la gorge.
3. **Déformation réelle du silicone dans la gorge (phénomène de pontage) :** Comme l'alésage silicone est **lisse et continu** et que sa paroi mesure **`0,85 mm` d'épaisseur** pour une gorge de seulement **`0,75 mm` de large** (`W / e_0 = 0,88 < 1`) et une profondeur limitée (`0,10 mm` sous le fût arrière, `0,25 mm` sous la collerette), **le silicone fait partiellement pont d'une rive à l'autre par raideur de flexion et de cisaillement**. La face interne se bombe légèrement vers le fond `4,70 × 4,00`, mais n'épouse ni les angles vifs à `s = 1,90` et `2,65` ni l'intégralité du fond de gorge sans pression externe ; de plus, la majeure partie de l'alésage (`s = 1,40..1,85` et `s = 2,75..3,60` si le fût couvre la collerette) reste portée par les sommets de fût et de collerette.
4. **Contact avec le fût arrière (`s = 1,40 → 1,85 mm`) :** Il assure une zone de serrage cylindrique/ovale sur `0,45 mm` de long (`+0,225 mm` radial), mais sans épaulement mécanique supérieur à `4,90 × 4,20 mm`, il n'offre aucune butée franche vers l'arrière (`-s`).
5. **Résistance au déplacement axial dans les deux directions :**
   - *Vers le retrait (`+s`, risque de rester dans le conduit auditif) :* la résistance provient d'abord du **frottement** sur le fût arrière (`0,45 mm`) et la gorge (`0,75 mm`), puis d'une **retenue par épaulement élastique** lorsque la portion détendue en gorge bute contre la rampe `68,2°` de la collerette (`+0,25 mm` radial de ressaut).
   - *Vers l'enfoncement (`-s`) :* résistance principalement par **friction** sur le fût/gorge (l'épaulement arrière de gorge ne fait que `+0,10 mm`), limitée géométriquement seulement lorsque le fût silicone vient au voisinage de la tête acoustique.
6. **Retrait volontaire de l'embout :** En tirant manuellement (`+s`), la raideur radiale de la bague d'alésage s'écarte élastiquement pour franchir la rampe `68,2°` de la collerette — un angle de `68°` (quasi un mur de `0,10 mm` axial) peut provoquer un effort sec brutal et concentrer le cisaillement sur le bord d'alésage à moins d'être adouci vers `35°–45°`.

### 2.3 Verdict : s'agit-il d'un « verrouillage géométrique positif » ?
**NON.** L'expression « verrouillage géométrique positif » est **impropre et abandonnée** pour l'Option C à alésage lisse :
- Un véritable verrouillage géométrique positif exigerait une géométrie mâle/femelle complémentaire rigide ou un bourrelet interne dédié s'encliquetant à contrainte quasi nulle dans une gorge profonde (`W ≥ 1,5 × e` ou nervure interne dédiée) avec butée avant ET arrière.
- Ici, avec un alésage droit `4,45 × 3,75 mm` et une paroi `0,85 mm > W_gorge (0,75 mm)`, le système constitue un **maintien principalement par friction combiné à une retenue par épaulement élastique** (assurée par la collerette avant).

### 2.4 Faut-il ajouter une gorge/nervure interne complémentaire dans l'embout ?
- **Contre-indication nette sur A2 v2 :**
  - Si on creusait une gorge interne de `0,25 mm` face à la collerette, l'épaisseur minimale tomberait à `0,85 - 0,25 = 0,60 mm` (`< 0,70 mm` requis), obligeant à augmenter le fût externe vers `6,65 × 5,95 mm`.
  - Inversement, mouler une nervure interne saillante dans un alésage **ovale** crée une contre-dépouille qui complique fortement le décarottage industriel de la broche silicone sans gain démontré face à un simple alésage droit correctement dimensionné sur une canule **circulaire** à collerette.
- **Conclusion :** Un **alésage constant** est suffisant et préférable ; la gorge `0,75 mm` de C apporte une retenue élastique additionnelle modérée sans justifier de mouler une contre-dépouille interne dans le silicone.

---

## 3. Relations des efforts de montage, de retrait et données matériaux manquantes

Sans dureté Shore A ni loi hyperélastique, **aucune force en Newton ne peut être chiffrée**. Les grandeurs physiques dépendent des relations mécaniques suivantes :

| Grandeur recherchée | Relation mécanique directrice | Paramètres géométriques connus | **Données matériaux manquantes indispensables** |
| :--- | :--- | :--- | :--- |
| **Pression de contact radiale $p(\theta, s)$** | $p \approx \frac{E_{\text{sec}}(\varepsilon_\theta)\,e_0}{r_i}\,\Phi(\varepsilon_\theta, \text{géom})$ *(en linéaire épais : solution de Lamé modifiée avec $E_{\text{sec}}$ / modèle hyperélastique Neo-Hookean $C_{10}$ ou Ogden)* | $r_i, r_o, e_0$, interférence $\delta(s,\theta)$, angle de courbure $\rho(\theta)$ | Dureté Shore A, module sécant $E_{\text{sec}}(\varepsilon)$ ou constantes hyperélastiques ($C_{10}, C_{01}, \mu_i, \alpha_i$), coefficient de relaxation temporelle |
| **Force de frottement pur $F_{\text{frict}}$** | $F_{\text{frict}} = \iint_{A_{\text{contact}}} \mu\, p(\theta, s)\, dA$ | Aire d'appui $A_{\text{contact}}$ (`~32,2 mm²` en B, `~30,8 mm²` en C sur zone `2,20 mm`) | Coefficient de frottement statique $\mu_s$ et dynamique $\mu_d$ (`canule polymère/métal ↔ LSR sec vs lubrifié/sébum`) |
| **Effort de franchissement / montage $F_{\text{montage}}$** | $F_{\text{montage}} = \iint_{\text{rampe}} p(\theta, s)\,(\sin\alpha + \mu_d \cos\alpha)\, dA_{\text{rampe}} + F_{\text{frict, fût}}$ | Angle chanfrein entrée $\alpha$ (ex. `30°–37°`), hauteur de collerette | Courbe contrainte-déformation à $\varepsilon \in [10\,\%, 25\,\%]$, $\mu_d$, rigidité en flexion locale de la lèvre avant du fût |
| **Force de maintien axial / retrait $F_{\text{retrait}}$** | $F_{\text{retrait}} = \iint_{\text{épaulement}} p(\theta, s)\,(\sin\beta + \mu_s \cos\beta)\, dA_{\text{ép.}} + F_{\text{frict, repos}}$ | Angle rampe arrière de collerette $\beta$ (ex. `45°` ou `68°`), aire d'épaulement | $\mu_s$ (notamment après vieillissement/relaxation thermique à `37–40 °C`), *Compression Set* (`%`) |
| **Critère de risque de déchirure** | Facteur de sécurité $T_{\text{crit}} / T_{\text{local}}(\varepsilon_{\max}, \sigma_1, R_{\text{congé}}) > S$ | Déformation de pic géométrique ($\varepsilon_{\max} = 19,51\,\%$ en B vs `20,00 %` en C), rayons de congé de collerette | Résistance à la déchirure `ASTM D624 Die B/C` (`N/mm`), allongement à rupture $\varepsilon_{\text{rupt}}$ (`%`), résistance à l'entaillage |

---

## 4. Vérification de l'enveloppe extérieure à l'état monté (`TIP_FREE` vs `TIP_ASSEMBLED`)

### 4.1 Comparaison géométrique `TIP_FREE` vs `TIP_ASSEMBLED`
- **`TIP_FREE` (embout non monté) :** enveloppe extérieure exacte `Ø 11,20 mm` auditée en A2 v2 (`X_loc ∈ [-21,34 ; -12,29]`, `Y_loc ∈ [-6,89 ; +4,33]`, `Z_loc ∈ [15,97 ; 27,20] mm`, nez circulaire `r_nose = 2,75 mm`).
- **Comportement du fût interne à l'état monté (clairement dissocié de la cloche externe) :**
  - Sous **Option B** (exact à $\lambda_z = 1$) : le fût externe gonfle de `Ø 5,80 mm` (`R_o = 2,90 mm`) à **`Ø 6,089 mm` (`R_o = 3,045 mm`, `+0,145 mm` radial)** sur le fût et **`Ø 6,391 mm` (`R_o = 3,195 mm`, `+0,295 mm` radial)** au droit de la collerette. **Marge d'air résiduelle avec la paroi interne de la cloche (`R_bell_in = 4,541` à `4,899 mm`) :** **`+1,497 à +1,838 mm` radial sur toute la longueur `s ∈ [1,40 ; 3,60]`** → le gonflement du fût interne reste intégralement contenu dans la cavité vide sous la cloche !
  - Sous **Option C** (estimation par conservation d'aire $\lambda_z = 1$) : le demi-grand axe externe du fût passe de `3,075 mm` à `~3,165 mm` en gorge, `~3,238 mm` sur fût et `~3,351 mm` au droit de la collerette, conservant une **marge d'air estimée `≥ +1,303 mm`** dans la cloche.
- **Ce qui peut malgré tout modifier l'enveloppe extérieure de `TIP_ASSEMBLED` (`Ø 11,20 mm`) :**
  1. **Zone du nez (`s ∈ [3,60 ; 8,30] mm`) :** Sur `s ∈ [3,60 ; 6,00]`, le fût rejoint le nez (`r_nose = 2,75 mm`, `r_bore = 2,05 mm`). Comme la canule s'arrête en `s = 3,60 mm`, le gonflement radial `+0,145` à `+0,295 mm` en `s = 3,00..3,60` s'amortit sur une distance caractéristique de décroissance de l'ordre de `~1,5 à 2,5 mm` le long du cône, mais peut transmettre un **léger gonflement/bombement résiduel au raccord du nez (`s ≈ 5,5..6,5 mm`)** et un léger raccourcissement axial de Poisson.
  2. **Transmission ovale (spécifique Option C) :** L'expansion anisotrope de l'alésage ovale peut induire une légère **ovalisation élastique** du cône antérieur et du nez circulaire (`Ø 5,50 mm`), impossible à chiffrer sans FEA.
  3. **Glissement axial éventuel en `s` (`Δs`) :** Un mauvais positionnement axial au montage (`±0,30 mm`) décale toute l'enveloppe de `Tip` le long de $\vec{u}$.

### 4.2 Analyse paramétrique de sensibilité sur les marges A2 v2 (`Ø 11,20` → `+0,15 / +0,30 mm` radial hypothétique)
Les simulations exactes triangle-à-triangle suivantes testent l'impact **paramétrique hypothétique** d'un gonflement radial uniforme de toute l'enveloppe extérieure de `dR = +0,15 mm` (`Ø 11,50`) et `dR = +0,30 mm` (`Ø 11,80`) (représentant une borne majorante sévère, car la jupe de cloche `Ø 11,20` est mécaniquement découplée du fût par `≥ 1,30 mm` d'air) :

| Scénario paramétrique (`t_peak = 0,30`) | `X_monde,min` / Jeu `L ↔ R` | `Y_loc` / `Z_loc,min` (mm) | `Tip ↔ Head(p=2,4)` *(maillage complet)* | `Tip ↔ Lid_Liner (0°)` | `Tip ↔ Lid_Liner (-7°)` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`TIP_FREE` (`dR = 0,00`, `Ø 11,20`)** | `+2,16` / **`4,32 mm`** | `[-6,84 ; +4,33]` / `16,02` | `1,262 mm` | `4,318 mm` | `4,183 mm` |
| **Sensibilité `dR = +0,15` (`Ø 11,50`)** | `+2,07` / **`4,13 mm`** | `[-6,99 ; +4,48]` / `15,88` | `1,271 mm` *(expansion latérale à `s = 1`)* | `4,170 mm` | `4,034 mm` |
| **Sensibilité `dR = +0,30` (`Ø 11,80`)** | `+1,97` / **`3,95 mm`** | `[-7,14 ; +4,63]` / `15,73` | `1,271 mm` | `4,022 mm` | **`3,885 mm`** |

- **Incidence sur `Tip ↔ Head` :** Un gonflement radial pur de la jupe externe n'abaisse pas la garde (`1,262 → 1,271 mm`) car le bord arrière s'écarte latéralement autour du nez de tête ; en revanche, un **sur-enfoncement axial de `-0,30 mm`** réduit directement `Tip ↔ Head` de `~0,28–0,30 mm` (jusqu'à `~0,96 mm`), ce qui renforce l'intérêt d'une butée arrière nette sur la canule en `s = 1,40 mm`.
- **Incidence boîtier & futurs logements Étape 3 :** Même avec `+0,30 mm` radial complet (`Ø 11,80 mm`), le jeu `Tip ↔ Lid_Liner` reste à **`3,885 mm` (`95/95` certifiable)** et le jeu `L ↔ R` à **`3,95 mm`**. Pour la future **Étape 3 (logements moulés)**, la cavité de l'embout devra intégrer une marge de jeu nominale `≥ 0,50 mm` autour de `Ø 11,20 mm` (et autoriser l'éventuelle taille L ou déformation de montage).
- **Ce qui reste explicitement NON CERTIFIÉ sur `TIP_ASSEMBLED` :** la géométrie exacte déformée du cône antérieur, le raccourcissement axial $\lambda_z$, l'ovalisation résiduelle éventuelle (sous C) et l'effort exact de retenue sur les deux options — tout cela nécessitant une loi matériau silicone et une FEA ou un essai physique.

---

## 5. Comparaison finale Option B vs Option C (11 critères — Réels vs Hypothétiques)

Dans le cadre réel actuel de **NOVA ONE A2 v2**, l'embout retenu est **strictement circulaire (`Ø 11,20 mm`)**. Le tableau ci-dessous sépare strictement les **avantages avérés pour A2 v2** des **avantages purement hypothétiques liés à un futur embout ovale**.

| Critère imposé | Option B — Circulaire (`Ø 4,50 / Ø 4,90 / Ø 4,10 / Ø 5,80`) | Option C — Ovale compacte à gorge (`4,90×4,20 / 4,70×4,00 / 5,20×4,50 / 4,45×3,75`) |
| :--- | :--- | :--- |
| **1. Simplicité géométrique** | **Nettement supérieure** : révolution pure, raccord cône `Ø 5,80 → Ø 5,50` continu et isotrope. | Plus complexe : 2 ellipses coaxiales, 2 transitions de gorge + rampe `68°` + chanfrein `37°`, loft ovale → cercle `6,15×5,45 → Ø 5,50`. |
| **2. Déformation maximale (axe critique)** | **`+19,51 %` uniforme** à la collerette (`+9,76 %` fût) — **inférieure à C**. | **`+20,00 %` sur petit axe** à la collerette (`+12,00 %` fût ; moyenne `18,23 %`). |
| **3. Épaisseur minimale estimée** | **`0,745 mm`** calculée exactement à $\lambda_z = 1$ (collerette), `0,795 mm` (fût). | **Non calculable de manière fiable sans FEA** (estimée `~0,708–0,751 mm` crête collerette, `~0,801 mm` gorge). |
| **4. Maintien axial** | Retenue homogène à 360° par collerette `+0,40 mm` radiale + friction fût (`+0,20 mm`). *(Possibilité d'ajouter facilement une gorge de révolution si souhaité.)* | Friction sur fût court (`0,45 mm`) + retenue élastique par épaulement avant `5,20×4,50` (`+0,25 mm` sur gorge). Pas de verrouillage géométrique positif prouvé. |
| **5. Résistance à la rotation** | **Nulle** (libre de tourner). **Impact réel sur A2 v2 (`Ø 11,20` circulaire) : nul fonctionnellement et cinématiquement.** | **Forte** (`Δ_axes = 0,70 mm`). **Pour A2 v2 circulaire : bénéfice purement cosmétique/tactile** ; *bénéfice fonctionnel réel uniquement si une future v3 passait à un embout externe ovale asymétrique (hypothétique)*. |
| **6. Facilité de montage et de retrait** | **Supérieure** : aucune indexation angulaire, effort isotrope, chanfrein progressif symétrique. | Exige d'aligner l'ovale au remontage ; rampe arrière de gorge à `68°` pouvant donner un retrait plus sec si non adoucie (`35–45°`). |
| **7. Fabricabilité** | **Maximale** : tournage de précision canule (`±0,02–0,03 mm` facile), broche silicone cylindrique simple. | Usinage/moulage 3D ovale plus coûteux sur la canule (gorge de `0,75 mm` à tolérance serrée) et broche de démoulage ovale. |
| **8. Tolérances** | Chaîne simple `±0,13 mm` diamétral (`+0,27..+0,53` fût, `+0,67..+0,93` collerette), symétrique sur 360°. | Sensible en fond de gorge (`+0,12..+0,38 mm` sous `±0,13 mm`) et sur la concentricité/orientation des 2 axes ovales. |
| **9. Risque de déformation extérieure (`TIP_ASSEMBLED`)** | Risque **faible et purement axisymétrique** (conserve la symétrie circulaire `Ø 11,20 mm`). | Risque **anisotrope** (légère ovalisation possible du nez/cône par couplage du fût `4,90×4,20`). |
| **10. Besoin de données matériau supplémentaires** | Modéré (validation standard LSR + essai traction). | **Élevé** (nécessite courbe hyperélastique complète + FEA 3D pour prévoir le pontage de gorge et l'ovalisation). |
| **11. Complexité de validation (Blender + mécanique)** | **Minimale** : profil analytique exact à $\lambda_z = 1$, modélisation Blender propre, zéro risque de distorsion ovale. | **Élevée** : raccord ovale-cercle non analytique, pontage de gorge incertain, nécessite FEA + outillage dédié. |

---

## 6. Conclusion et recommandation finale

### Rectification objective de l'arbitrage précédent
L'avantage précédemment attribué à l'Option C ne résiste pas à l'analyse stricte des maxima directionnels et de la mécanique des gorges :
1. Sur la déformation maximale critique, l'Option C atteint **`+20,00 %`** sur son petit axe (contre **`+19,51 %`** uniforme sur l'Option B).
2. Avec un alésage droit `0,85 mm` face à une gorge de `0,75 mm`, l'Option C ne réalise **pas** un verrouillage géométrique positif mais une **friction + retenue par épaulement élastique**, tandis que sa résistance à la rotation n'apporte **aucun gain fonctionnel sur l'embout circulaire `Ø 11,20 mm` d'A2 v2** (son seul intérêt réel concernerait l'hypothèse d'un futur embout externe ovale non retenu dans le cahier des charges A2 v2).
3. En contrepartie, C impose un surcoût de modélisation CAO, de tolérancement, d'usinage ovale, d'incertitude sur l'épaisseur locale et d'anisotropie de déformation extérieure.

### Synthèse finale obligatoire

#### 1. Résultats démontrés
- Sous paramètres exacts A2 v2, la **déformation maximale directionnelle au passage de collerette** est plus faible en Option B (`+19,51 %`) qu'en Option C (`+20,00 %` sur petit axe, `18,23 %` en moyenne).
- En déformation plane incompressible ($\lambda_z = 1$), l'Option B conserve une paroi exacte de **`0,795 mm`** sur fût (`R_o = 3,045 mm`) et **`0,745 mm`** sur collerette (`R_o = 3,195 mm`), avec **`+1,497 mm` minimum de jeu d'air interne** sous la cloche.
- La canule Option B (`Ø 4,50 / Ø 4,90 mm`) est **100 % incluse en 3D** dans l'enveloppe déjà certifiée en A2 v2 et améliore légèrement les dégagements statiques à `0°` (`≥ 7,481 mm` vs `NOVA_Case_Lid_Liner`), tout en maintenant inchangée l'enveloppe `TIP_FREE` `Ø 11,20 mm` (`L ↔ R = 4,32 mm`, `Tip ↔ Head = 1,262 mm`, `Tip ↔ Lid_Liner = 4,183 mm` à `-7°`).
- Sur Option C, le rapport `largeur gorge / épaisseur paroi = 0,75 / 0,85 = 0,88` avec alésage lisse ne produit **pas** un verrouillage positif mais un pontage partiel à retenue par friction et épaulement élastique.

#### 2. Estimations
- Estimations géométriques de paroi sur Option C (`~0,708–0,751 mm` à la collerette, `~0,801–0,815 mm` en gorge à `λ_z = 1` uniforme), non fiables localement sans FEA.
- Sensibilité paramétrique de l'enveloppe extérieure `TIP_ASSEMBLED` : même sous un gonflement radial majorant hypothétique de `+0,30 mm` (`Ø 11,80 mm`), `Tip ↔ Lid_Liner` resterait à `3,885 mm` et `L ↔ R` à `3,95 mm`.

#### 3. Points non certifiés
- **Efforts réels de montage, de franchissement de collerette, de retrait et tenue à la déchirure** (pour B comme pour C).
- **Épaisseur minimale locale réelle et géométrie déformée exacte `TIP_ASSEMBLED`** (notamment cisaillement de gorge et ovalisation possible sous C ; léger bombement près du nez sous B).
- **Maillage Blender réel final d'A2 v2** (raccord tête/canule, facette externe, micro-évent A1) et futurs logements moulés Étape 3.

#### 4. Données encore nécessaires
- Spécification du grade LSR (dureté **Shore A**), loi contrainte-déformation hyperélastique, allongement à rupture (`%`), résistance à la déchirure (**ASTM D624**), *Compression Set* (`%`) et coefficients de frottement sec/humide ($\mu_s, \mu_d$).
- Décision humaine sur l'ajout éventuel d'une butée arrière franche sur la canule en `s = 1,40 mm` (pour prévenir tout sur-enfoncement axial de `Tip` vers `Head`).

#### 5. Décision recommandée
- **Retenir l'Option B — Interface circulaire (`Canule Ø 4,50 mm`, `Collerette Ø 4,90 mm`, `Alésage Ø 4,10 mm`, `Fût Ø 5,80 mm`, `Paroi 0,85 mm`)** comme architecture rationnelle de référence pour **NOVA ONE A2 v2 (`Ø 11,20 mm` circulaire)**.
- **Prix et compromis :** acceptation assumée d'une rotation libre possible de l'embout autour de l'axe de canule (sans conséquence sur la silhouette circulaire `Ø 11,20 mm`, mais imposant de modifier la canule si une génération ultérieure passait à des embouts ovales orientés).
- *(Amélioration CAO facultative parfaitement compatible avec B : ajouter une petite collerette/épaulement d'arrêt arrière en `s = 1,40 mm` et adoucir les rampes de la collerette `Ø 4,90 mm` à `30°–45°`, sans remettre en cause l'enveloppe `Ø 4,90` / `Ø 5,80 mm`.)*

#### 6. Conditions nécessaires à un futur Design Freeze (pré-Blender & pré-outillage)
1. **Validation humaine explicite de l'Option B** (ou arbitrage contraire assumé pour C malgré son surcoût/complexité) + choix du traitement de l'arrêt axial arrière (`s = 1,40 mm`).
2. **Gel de la convention CAO Blender :** modélisation explicite de `TIP_FREE` (`Ø 4,10` / `Ø 5,80` / `Ø 11,20 mm`) en pièce séparée *manifold*, avec audit BVH séparé vérifiant `0` collision pour `Body/Head/Nozzle/Tip ↔ Boîtier` et `Tip ↔ Head`, tout en documentant la zone d'interférence intentionnelle de serrage `Nozzle ↔ Tip`.
3. **Pour le futur Design Freeze industriel (post-Greybox) :** fourniture des données LSR (§4 ci-dessus) et validation par FEA ou prototypes physiques des forces de montage/arrachement et de l'enveloppe `TIP_ASSEMBLED`.

---

### Arrêt obligatoire — En attente de votre validation

Souhaitez-vous valider l'**Option B (interface circulaire `Ø 4,50 / Ø 4,90 / Ø 4,10 / Ø 5,80 mm`)** — éventuellement avec épaulement arrière d'arrêt en `s = 1,40 mm` — afin de consolider le Design Freeze A2 v2 avant toute autorisation de reconstruction Blender ?
