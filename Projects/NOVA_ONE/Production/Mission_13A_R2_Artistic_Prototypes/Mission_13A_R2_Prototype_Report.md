# Rapport de Prototypage des Corrections Artistiques — Mission 13A-R2

**Date :** 2026-12-02  
**Périmètre :** Évaluation comparative isolée des 4 familles de corrections issues de [`08_Artistic_Correction_Plan.md`](../Mission_13A_Production_Preparation/08_Artistic_Correction_Plan.md) sous `Blender 5.1.0` (`Cycles Metal 1080p` ponctuels & clips `EEVEE 540p` courts), `SVG + rsvg-convert` et `FFmpeg`.  
**Règles de protection respectées :** aucune scène de production de la Mission 13A (`*_prod.blend`), aucun preset maître, aucun matériau LookDev v2, aucune archive `v006 B` / `M12*`, ni `LAB_STATUS.md` / `Journal v0.8` n'a été modifié. Aucun rendu complet des `312` frames n'a été lancé.

---

## 1. Synthèse des verdicts par correction

| Correction prototypée | Verdict principal | Synthèse décisionnelle |
|---|---|---|
| **A1 — `SHOT_04B → SHOT_05` : *Direct Split-Wipe*** | **`Correction réussie`** | Supprime `100 %` du palier noir `f250–f252` (`dark_curtain_pct` passe de `99,58 %` à `1,44 %` max), zéro rupture de composition, zéro horizon `EEVEE`. |
| **A2 — `SHOT_02 → SHOT_03` : *Acoustic Aperture Reveal*** | **`Correction partiellement réussie`** + **`Correction nécessitant un arbitrage humain`** | Réduit le choc `f119→f120` (`+210,51` → `+160,73`), raccorde l'anneau cuivre derrière l'écouteur, mais le passage en `RGBA` sur `#16181C` (`(22,24,28)`) éclaire le fond sombre (`lum = 31,72` vs `13,75` en `RGB AgX`), point à trancher humainement. |
| **B — `SHOT_04B` : Profondeur de champ (`f/2.8` vs `f/6.3` vs `f/9.0`)** | **`Correction réussie`** + **`Correction nécessitant un arbitrage humain`** | Recalage sur tête + fermeture résout le flou `P0` de la tête avant (`Lap` tête passe de `12,74` à `18,90` en `f/6.3` et `23,97` en `f/9.0`) tout en conservant le bokeh arrière ; choix esthétique à arbitrer entre `f/6.3` et `f/9.0`. |
| **C1 — `SHOT_01` : Éveil lumineux 2 temps (`Rim → Key`)** | **`Correction réussie`** | En `Cycles 1080p` (`f000`), la rim dessine la silhouette dans le noir (`lum = 25,17`) sans surexposition à `f042` ; en `EEVEE f000`, la rim reste légèrement plus discrète qu'en `Cycles`. |
| **C2 — `SHOT_02` : Sweep directionnel `34°` + `SoftFill 0,038 W`** | **`Correction partiellement réussie`** | Préserve le satiné sur la double facette sans effet chrome/plastique, mais `L_Strip_Sweep` laisse l'embout silicone très clair en `Cycles 1080p` et le passage `RGBA` éclaircit le fond `#16181C` (`lum = 39,41` vs `20,83`). |
| **C3a — `SHOT_03` : `world_strength` (`0,62` vs `0,52`) + `L_Spec_Strip` + `NegFill` élargi** | **`Correction réussie`** + **`Correction nécessitant un arbitrage humain`** | Modèle plus riche en `Cycles 1080p` sans aplatir les volumes ; choix final entre `w = 0,62` et `w = 0,52` à arbitrer. |
| **C3b — `SHOT_05` : `NegFill_Right` adouci (`180×180 mm`)** | **`Correction réussie`** | Adoucit efficacement la tache sombre localisée sur la tête titane en `Cycles 1080p`. |
| **C3c — `SHOT_05` : Rétrécissement `Shadow_Floor` (`380×380 mm`)** | **`Correction rejetée`** | **Régression visuelle détectée :** la bordure rectangulaire du plan `380 mm` coupe visiblement l'image à travers `NOVA ONE.` et augmente `logo_zone_max_alpha` (`72` → `89`). À remplacer par un `Shadow_Floor` large + dégradé alpha radial en compositing. |
| **D — Ondes 2D : Occlusion `RGBA` derrière produit + déphasage + palettes `D1`/`D2`** | **`Correction réussie`** + **`Correction nécessitant un arbitrage humain`** | `0 px` devant le produit sur `5/5` plans, `0` horizon `EEVEE` sur `SHOT_05`, propagation échelonnée lisible (`bg_max_err = 0`) ; choix palette `D1_sober` vs `D2_warm` à arbitrer. |

---

## 2. Évaluation détaillée par famille

### Famille A — Transitions (`EEVEE 540p`, `24 fps`)

#### A1. `SHOT_04B → SHOT_05` : *Direct Split-Wipe* (`f240–f260`)
- **Paramètres :** [`Config/prototype_params.json`](./Config/prototype_params.json) (`wipe_start = 247`, `wipe_end = 256`, lame `#16181C` `14 px` + filet `#C98A54` `2 px` en `540p`, balayage `ease_in_out_cubic`, `SHOT_05_proto` sans `Shadow_Floor` en `EEVEE RGBA`).
- **Preuves visuelles & vidéo :** [`Boards/Board_A1_Transition_SHOT04B_to_SHOT05.png`](./Boards/Board_A1_Transition_SHOT04B_to_SHOT05.png) et [`Videos/Proto_A1_SplitWipe_BeforeAfter_540p.mp4`](./Videos/Proto_A1_SplitWipe_BeforeAfter_540p.mp4) (`ffprobe` : `1920×540`, `24/1 fps`, `21/21` frames, `0,875 s`, `88 590` octets).
- **Métriques comparatives ([`Metrics/prototype_analysis.json`](./Metrics/prototype_analysis.json)) :**

| Frame | Luminance moy. AVANT | Noir `#16181C` AVANT (%) | Luminance moy. APRÈS | Noir `#16181C` APRÈS (%) |
|---|---:|---:|---:|---:|
| `f247` (`10,29 s`) | `151,76` | `31,27 %` | `210,51` | `0,97 %` |
| `f249` (`10,38 s`) | `42,14` | `90,42 %` | `209,66` | `1,39 %` |
| **`f250` (`10,42 s`)** | `25,34` | **`98,54 %`** | `207,46` | **`1,41 %`** |
| **`f251` (`10,46 s`)** | `23,19` | **`99,58 %`** | `206,79` | **`1,44 %`** |
| **`f252` (`10,50 s`)** | `23,19` | **`99,58 %`** | `211,63` | **`1,41 %`** |
| `f253` (`10,54 s`) | `82,37` | `64,83 %` | `215,35` | `1,41 %` |
| `f257` (`10,71 s`) | `190,69` | `3,37 %` | `217,38` | `0,05 %` |

- **Régressions techniques :** aucune (`0` image noire, `0` saut de composition, temps de rendu `SHOT_05_proto` `EEVEE` `0,49 s/f`, RSS `357,88 Mo`, `thermalState = 0`).
- **Verdict & Recommandation :** **`Correction réussie`** — Recommander l'adoption du *Direct Split-Wipe* (`f247–f256`) en production.

#### A2. `SHOT_02 → SHOT_03` : *Acoustic Aperture Reveal* (`f115–f124`)
- **Paramètres :** anneau cuivre 2D derrière l'écouteur (`SHOT_02_proto` `RGBA`), contraction de `0,320 H` (`f116`) à **`0,165 H`** (`f119`) centrée sur `(0,50 W, 0,44 H)`, puis ouverture circulaire douce `#EAE4DC` (`0,165 H → 1,250 H` sur `f120–f123`) synchronisée avec le départ à `0,165 H` de l'onde cuivre `SHOT_03`.
- **Preuves visuelles & vidéo :** [`Boards/Board_A2_Transition_SHOT02_to_SHOT03.png`](./Boards/Board_A2_Transition_SHOT02_to_SHOT03.png) et [`Videos/Proto_A2_ApertureReveal_BeforeAfter_540p.mp4`](./Videos/Proto_A2_ApertureReveal_BeforeAfter_540p.mp4) (`ffprobe` : `1920×540`, `24/1 fps`, `10/10` frames, `0,416667 s`, `64 855` octets).
- **Métriques :** saut `f119 → f120` réduit de `13,75 → 224,26` (**`+210,51`**) à `31,72 → 192,45` (**`+160,73`**) puis `224,21` (`f121`) ; l'inspection visuelle confirme que la couronne extérieure reste sombre à `f120` pendant que le cercle central révèle le duo stéréo.
- **Limites observées :** le passage de `SHOT_02` en `RGBA` sur `#16181C` (`(22, 24, 28)`) donne un fond anthracite nettement moins noir (`mean_lum = 31,72`) que le rendu `RGB AgX` de M13A (`mean_lum = 13,75`).
- **Verdict & Recommandation :** **`Correction partiellement réussie`** / **`Correction nécessitant un arbitrage humain`** — Valider si vous préférez l'ouverture circulaire `Acoustic Aperture Reveal` (plus douce) ou un cut franc classique, et si le fond de `SHOT_01`/`SHOT_02` doit rester au `#16181C` exact (`(22, 24, 28)`) ou au noir profond `AgX` (`~13` de luminance, en injectant `(10, 11, 13)` comme fond de compositing pour préserver l'occlusion `RGBA` derrière le produit).

---

### Famille B — Profondeur de champ `SHOT_04B` (`Cycles Metal 1080p`, `f228` / `local 36`)

- **Paramètres :** caméra `85 mm`, pose `pos1 = (94, -132, 41,5)` mm et éclairage strictement identiques à `NOVA_ONE_SHOT_04B_prod.blend` ; cible `focus_distance` recalée sur la tête acoustique avant `(16,5, -2,0, 28,0)` mm pour `Proto_f2.8`, `Proto_f6.3` et `Proto_f9.0`.
- **Preuve visuelle :** [`Boards/Board_B_SHOT04B_DoF_Comparison_1080p.png`](./Boards/Board_B_SHOT04B_DoF_Comparison_1080p.png).
- **Métriques (`4` rendus `Cycles 1080p` en `47,07 s`, RSS max `2 478,88 Mo`, `thermalState = 0`) :**

| Variante (`1920×1080`, `48 spp` + OIDN) | Temps rendu (s) | Taille PNG (Ko) | Netteté Tête Avant (`Lap`) | Netteté Embout Avant (`Lap`) | Flou Arrière (`Lap`) | Observation visuelle (`Board_B`) |
|---|---:|---:|---:|---:|---:|---|
| **`REF M13A f/2.8`** *(focus tige)* | `12,278` | `1 501,98` | `15,21` | `15,09` | `30,58` | Tête & double facette avant floues ; bruit bokeh visible sur l'embout arrière. |
| **`PROTO f/2.8`** *(focus tête)* | `11,713` | `1 531,66` | `12,74` | `27,31` | `40,34` | Seule la tranche embout/collet est nette ; la tête titane reste floue (`0,25 mm` DoF). |
| **`PROTO f/6.3`** *(focus tête)* | `11,316` | `1 316,42` | **`18,90`** | **`33,04`** | **`17,29`** | Double facette & tête avant lisibles avec transition bokeh très douce à l'arrière. |
| **`PROTO f/9.0`** *(focus tête)* | `11,710` | `1 266,09` | **`23,97`** | **`37,53`** | **`13,80`** | Toute la tête avant et le micro-grain titane sont nets ; l'écouteur arrière reste nettement séparé en bokeh doux. |

*(Note sur `Lap` arrière : la variance Laplacienne élevée sur `f/2.8` vient du grain de bokeh résiduel à `48 spp` visible dans les zooms du bas de `Board_B` ; à `f/6.3` et `f/9.0`, ce bruit disparaît au profit d'un bokeh plus lisse et plus propre.)*

- **Régressions techniques :** aucune — les temps de rendu sont même légèrement plus courts (`11,32–11,71 s` vs `12,28 s`) et les fichiers `PNG` plus légers.
- **Verdict & Recommandation :** **`Correction réussie`** (technique) + **`Correction nécessitant un arbitrage humain`** (`f/6.3` pour un flou arrière plus prononcé vs `f/9.0` pour une netteté maximale sur la double facette avant ; notre recommandation technique penche vers **`f/9.0`** ou `f/8.0`).

---

### Famille C — Éclairage et Matériaux

#### C1. `SHOT_01` : Révélation progressive (`Rim → Key`) & `RGBA`
- **Paramètres :** `L_Profile_Rim` (`0,042 → 0,28 W` `f00–f18`), `L_Profile_Key` rasant (`0,008 → 0,145 W` `f00–f26`), `L_Profile_Fill` (`0 → 0,040 W` `f00–f26`), `film_transparent = True`.
- **Preuve visuelle :** [`Boards/Board_C1_SHOT01_Awakening_Comparison.png`](./Boards/Board_C1_SHOT01_Awakening_Comparison.png).
- **Métriques :** en `Cycles 1080p`, `AVANT f000` montrait un corps déjà très lumineux (`mean_lum = 12,92`) et une tête surexposée à `f042` (`0,19 W`) ; `APRÈS Cycles f000` (`9,193 s`) dessine une pure silhouette au liseré cuivre dans le noir (`mean_lum = 25,17` sur `#16181C`), puis révèle un modelé satiné équilibré à `f042` (`8,924 s`, `mean_lum = 35,61`). Les `311` pixels d'intersection anneau/produit sont tous masqués derrière l'écouteur (`overlap visible = 0 px`).
- **Limite observée :** en `EEVEE 540p f000`, la rim à `0,042 W` paraît très discrète comparée à `Cycles 1080p f000` (qui reste parfaitement lisible).
- **Verdict :** **`Correction réussie`** (en `Cycles 1080p`, avec possibilité d'augmenter `rim_energy_start` de `0,042` à `0,065 W` si une lisibilité plus forte dès `f000` est souhaitée en `EEVEE`).

#### C2. `SHOT_02` : Sweep directionnel `34°` & `SoftFill 0,038 W`
- **Paramètres :** `L_Strip_Sweep` resserré (`18×135 mm`, `spread = 34°`, `0,27 W`), `L_Soft_Fill` réduit (`0,06 → 0,038 W`), `RGBA`.
- **Preuve visuelle :** [`Boards/Board_C2_SHOT02_MetallicSweep_Comparison.png`](./Boards/Board_C2_SHOT02_MetallicSweep_Comparison.png).
- **Résultats (`Cycles 1080p f090` : `8,915 s` vs `9,367 s`) :** le reflet sur la double facette reste satiné sans aspect chromé ni plastique, et les ombres portées internes gagnent en contraste ; cependant, l'embout silicone reste très clair (`~220`) face à `L_Strip_Sweep`, et l'effet du fond `#16181C` (`(22,24,28)`) vs `AgX` sombre (`(10,11,13)`) nécessite le même choix que A2.
- **Verdict :** **`Correction partiellement réussie`**.

#### C3. `SHOT_03` & `SHOT_05` : `World Strength`, `Negative Fill` & `Shadow_Floor` (`Cycles 1080p`)
- **Preuve visuelle :** [`Boards/Board_C3_SHOT03_SHOT05_Lighting_Comparison_1080p.png`](./Boards/Board_C3_SHOT03_SHOT05_Lighting_Comparison_1080p.png).
- **Observations mesurées :**
  1. **`SHOT_03` (`w = 0,62` en `8,863 s` vs `w = 0,52` en `8,767 s` + `L_Spec_Strip 0,14 W` + `NegFill ±95 mm`) :** **`Correction réussie`** (enrichit le modelé métallique sur `#EAE4DC` sans salir les ombres ; arbitrage humain ouvert entre `0,62` plus lumineux et `0,52` plus contrasté).
  2. **`SHOT_05` `NegFill_Right` adouci (`180×180 mm` à `x = 86 mm`) :** **`Correction réussie`** (transforme la tache sombre localisée sur la tête en un dégradé satiné plus naturel, visible sur la rangée de zooms de `Board_C3`).
  3. **`SHOT_05` `Shadow_Floor` réduit à `380×380 mm` :** **`Correction rejetée`** — L'inspection visuelle de `Board_C3` révèle sans ambiguïté **l'arête rectiligne du bord droit du `Shadow_Floor` (`380 mm`) coupant diagonalement l'image à travers `NOVA ONE.`**, et les métriques montrent que `logo_zone_max_alpha` a augmenté de `72` (`M12.1`) à `89` (`Proto`) ! *Cause :* le plan `380 mm` est trop petit et son bord projeté reste ombré par la source latérale. *Correction alternative recommandée :* conserver un `Shadow_Floor` large (`1200×1200 mm`) pour n'avoir aucun bord géométrique dans le cadre, et appliquer un **masque de fondu alpha doux en compositing FFmpeg** à droite de `x = 46 % W` afin que la zone sous `NOVA ONE.` retrouve un `#EAE4DC` pur (`alpha = 0`).

---

### Famille D — Système graphique des ondes 2D (`SVG + rsvg-convert`)

- **Paramètres :** compositing `RGBA` derrière le produit sur tous les plans (`SHOT_01` à `SHOT_05`), propagation déphasée de `+5` frames par anneau avec enveloppe d'opacité en cloche, comparaison `D1_sober` (`#C98A54` + `#B5ABA0` / `#7A726A`) vs `D2_warm` (`#C98A54` + `#C4A488` / `#8F7660`).
- **Preuve visuelle :** [`Boards/Board_D_Waves_System_EEVEE_vs_Cycles.png`](./Boards/Board_D_Waves_System_EEVEE_vs_Cycles.png).
- **Métriques :** `overlap_px = 0` sur l'ensemble des plans, `cycles_1080p_bg_max_err = 0` (pureté exacte `#EAE4DC` / `#16181C`), suppression complète de la ligne d'horizon `EEVEE` sur `SHOT_05`, comportement visuel cohérent entre `EEVEE 540p` et `Cycles 1080p`.
- **Verdict :** **`Correction réussie`** (occlusion + déphasage + suppression artefacts `EEVEE`) + **`Correction nécessitant un arbitrage humain`** (`D1_sober` vs `D2_warm`).

---

## 3. Décisions humaines attendues avant toute modification des scènes de production

1. **Transition `SHOT_04B → SHOT_05` (`A1`) :** valider le *Direct Split-Wipe* (`f247–f256`, zéro frame noire).
2. **Transition `SHOT_02 → SHOT_03` (`A2`) & fond sombre `SHOT_01`/`02` :**
   - Choisir entre l'ouverture circulaire *Acoustic Aperture Reveal* (`f120–f123`) ou un cut franc avec raccord d'anneau cuivre derrière le produit.
   - Choisir pour le fond sombre des plans `SHOT_01`/`02` en mode `RGBA` entre `#16181C` (`lum ~31`, fidèle au hex de la Bible DA) ou le noir profond `AgX` (`lum ~13`).
3. **Profondeur de champ `SHOT_04B` (`B`) :** trancher entre **`f/6.3`** (bokeh arrière plus doux) et **`f/9.0`** (tête avant + double facette intégralement nettes, recommandé techniquement).
4. **Éclairage plans clairs (`C3`) & Ondes (`D`) :**
   - Choisir `world_strength` sur `SHOT_03` (`0,62` vs `0,52`) et `SHOT_05` (`0,62` vs `0,72`), et valider le maintien du `Shadow_Floor` `1200 mm` avec masque de fondu alpha côté `NOVA ONE.` (suite au rejet du `Shadow_Floor 380 mm`).
   - Choisir la palette des ondes secondaires : **`D1_sober`** (`#B5ABA0`) ou **`D2_warm`** (`#C4A488`).

**Prochaine étape proposée (`[PROPOSÉ]`) :** une fois vos arbitrages rendus, appliquer uniquement les choix retenus dans une version v2 propre du pipeline `Mission 13A` et produire une nouvelle prévisualisation `EEVEE 540p` (`312 f`) + QA complète avant d'autoriser la `Mission 13B`.
