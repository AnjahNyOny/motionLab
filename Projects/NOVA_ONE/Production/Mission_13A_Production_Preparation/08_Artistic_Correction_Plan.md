# 08 — Audit des Retours Artistiques et Plan de Correction (`Mission 13A-R`)

**Date :** 2026-12-02  
**Périmètre :** Audit technique et artistique de la prévisualisation complète `312 frames` (`NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4`) et des références LookDev `Cycles 1080p` (`M12.1`, `M12.2`, contrôles `M13A`), suivi d'un plan de correction priorisé.  
**Statut de cette mission :** Analyse & préparation uniquement (`PROPOSÉ` — aucune scène `.blend`, aucun matériau, aucun preset et aucun document mémoire modifié ; aucun rendu Cycles final lancé).  
**Références préservées :** [`06_Validated_Art_Direction_C_Revised.md`](../../Preproduction/Mission_09_Art_Direction/06_Validated_Art_Direction_C_Revised.md) (`VALIDÉ`), [`07_Storyboard_Refinement_and_Validation.md`](../../Preproduction/Mission_10_Storyboard/07_Storyboard_Refinement_and_Validation.md) (`VALIDÉ` réf. travail), [`NOVA_ONE_v006_Variant_B.blend`](../../Greybox_v006_A2_Sculptural_Study/Blender/NOVA_ONE_v006_Variant_B.blend) (lecture seule stricte).

---

## 1. Résumé exécutif

L'audit croisé des retours indépendants (Claude et Gemini) confrontés image par image aux fichiers réels de la Mission 13A (`MP4 EEVEE 540p`, `312` PNG 3D, `432` PNG 2D) et aux références `Cycles 1080p` (`M12.1`, `M12.2`, `M13A`) confirme la majorité des défauts signalés tout en apportant une distinction critique entre **artefacts propres à la prévisualisation `EEVEE 540p`** et **défauts structurels réels présents jusque dans le master `Cycles 1080p`** :

1. **Défauts structurels bloquants (`P0`) confirmés même pour le master `1080p` :**
   - **Rupture sombre sur `SHOT_04B → SHOT_05` (`f250–f252`) :** trois images consécutives quasi pleines ou pleines `#16181C` (`98,5 %` à `f250`, `99,6 %` à `f251` et `f252`, `std = 6,1`), provoquées par la désynchronisation des courbes d'easing entre le rideau de fermeture `svg_shot04b_mask` (`ease_in_out_cubic`) et le rideau d'ouverture `svg_shot05_mask` (`ease_out_cubic`).
   - **Profondeur de champ excessive sur `SHOT_04B` (`f192–f251`) :** à `85 mm` et distance `154,5 mm` (`m = 1,22×`), l'ouverture `f/2.8` réduit la zone de netteté totale à **`0,25 mm`** alors que l'écouteur avant mesure **`7,6 mm`** d'épaisseur (`R_tip = 158,2 mm` à `R_outer = 150,6 mm`). Confirmé visuellement sur `LookDev_Final_SHOT_04B_Board.png` et `SHOT_04B_1080p_Continuity_Board.png` (`f014` `Cycles 1080p`) : la tête acoustique et la double facette de l'écouteur net restent floues.
   - **Occlusion incohérente des ondes 2D & artefacts trompeurs `EEVEE` sur `SHOT_05` :** sur `SHOT_01` (`301–350 px`), `SHOT_02` (`f116–f119`) et `SHOT_05 EEVEE` (`1 185 px`), les ondes 2D s'affichent **devant** l'écouteur au lieu de passer **derrière** comme sur `SHOT_03`, `SHOT_04B` et `SHOT_05 Cycles`. De plus, en `EEVEE 540p`, le plan `Shadow_Floor` opaque crée une ligne d'horizon nette à `y = 48 px` (`8,9 % H`) totalement absente en `Cycles 1080p` (`max_alpha = 3 / 255` en haut à droite).

2. **Faiblesses artistiques majeures (`P1`) confirmées :**
   - **Choc lumineux et rupture géométrique `SHOT_02 → SHOT_03` (`f119 → f120`) :** saut de luminance moyenne de **`13,8` à `224,3`** (`+210,5` en `1` frame), passage d'un écouteur 3/4 oblique à deux écouteurs de face orthographiques, et désaccord de rayon entre le cercle d'amorce `f119` (`r = 97,5 px` devant le produit) et les ondes `f120` (`r_ext = 115,5 px` derrière le produit).
   - **Révélation initiale `SHOT_01` (`f000–f015`) trop déjà-là :** à `f000`, l'énergie initiale de `35 %` illumine déjà toute la silhouette (`max_lum = 219,9`, `product_mean_lum = 69,9`), annulant l'effet de naissance progressive depuis le silence.
   - **Modélisation spéculaire du titane sur plans clairs (`SHOT_03`, `SHOT_04B`, `SHOT_05`) :** les nœuds matériaux sont rigoureusement identiques entre les 5 scènes, mais l'environnement uniforme `#EAE4DC` (`strength = 0,88`) manque de reflets directionnels structurés (particulièrement visible en `EEVEE`, et déjà notable en `Cycles 1080p` où `NegFill_Right` découpe une tache sombre localisée sur la tête de `SHOT_05` tandis que le bas de tige se fond sur `#EAE4DC`).
   - **Animation rigide des ondes 2D :** expansion simultanée sans déphasage ni respiration d'opacité, rendant le graphisme trop mécanique.

**Recommandation :** **`GO pour le prototypage des corrections`** (sur copies de travail dédiées avant toute décision de rendu final `Mission 13B`).

---

## 2. Résultats de vérification des retours (Preuves chiffrées & images)

| Point audité | Verdict | Preuves mesurées (`frames`, métriques, fichiers) | Distinction `EEVEE 540p` vs `Cycles 1080p` |
|---|---|---|---|
| **1. Révélation initiale `SHOT_01` (`f000–f059`)** | **`Confirmée`** | Sur [`SHOT_01_f000.png`](./Renders/Preview_EEVEE_540p/SHOT_01/SHOT_01_f000.png) : `max_lum = 219,9`, `product_mean_lum = 69,9` dès `f000` (`35 %` d'énergie sur les 3 lampes simultanément) puis `131,1` à `f015`. Sur [`SHOT_01_2d_f008..f059.png`](./SVG_2D/540p/SHOT_01/SHOT_01_2d_f042.png) : `350 px` (`f008`) à `301 px` (`f042–f059`) des anneaux se superposent **sur** le produit car `SHOT_01` est en `RGB` opaque. | Structurel (`RGB` opaque + rampe linéaire identique en `Cycles`). |
| **2. Raccord `SHOT_02 → SHOT_03` (`f119–f121`)** | **`Confirmée`** | Mesures MP4 : `f119` (`4,96 s`) `mean_lum = 13,8` (`88,6 %` pixels `< 35`, `0,6 %` `> 210`) $\to$ **`f120` (`5,00 s`) `mean_lum = 224,3` (`0,0 %` `< 35`, `92,8 %` `> 210`)**, soit **`+210,5`** en `41,7 ms`. Cercle cuivre [`SHOT_02_2d_f119.png`](./SVG_2D/540p/SHOT_02/SHOT_02_2d_f119.png) (`r = 97,5 px`, au premier plan) vs [`SHOT_03_2d_f120.png`](./SVG_2D/540p/SHOT_03/SHOT_03_2d_f120.png) (`r_ext = 115,5 px`, arrière-plan). | Structurel (indépendant du moteur de rendu). |
| **3. Passage `SHOT_04B → SHOT_05` (`f240–f260`) & aplat sombre / images vides** | **`Confirmée`** *(défaut de masque 2D, aucune image PNG corrompue)* | Mesures MP4 : `f244` (`212,6`, `0 %` rideau), `f247` (`151,8`, `31,3 %`), `f249` (`42,1`, `90,4 %`), **`f250` (`10,42 s`) = `98,5 %` `#16181C` (`mean_lum = 25,3`)**, **`f251` (`10,46 s`) = `99,6 %` `#16181C` (`mean_lum = 23,2`, `std = 6,1`)**, **`f252` (`10,50 s`) = `99,6 %` `#16181C` (`mean_lum = 23,2`, `std = 6,1`)**, `f253` (`82,4`, `64,8 %`), `f259` (`196,7`, `0 %`). Preuve visuelle sur [`Transitions_MatchCut_f120_HardMask_f252_Board.png`](./Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png). Aucune image 3D/2D n'est vide (`qa_full_312f_report.json` = `0` erreur) ; le bloc noir vient de [`04_generate_2d_layers.py`](./Scripts/04_generate_2d_layers.py) (`ease_in_out_cubic` à `100 %` dès `f250–f251`, suivi de `ease_out_cubic(0)` = `0 %` ouvert à `f252`). | Structurel 2D (affectera à l'identique le master `Cycles 1080p`). |
| **4. Cohérence des matériaux & valorisation métallique** | **`Partiellement confirmée`** | **Non confirmée sur la définition shader :** [`five_shots_audit.json`](./Metrics/five_shots_audit.json) prouve des nœuds `DA_Warm_Satin_Titanium_v2` et `DA_Smoked_Silicone_v2` `100 %` identiques sur les `5` `.blend` (`materials_identical_across_5_shots = True`). **Confirmée sur le rendu visuel :** (a) en `EEVEE 540p`, la réflexion du monde `#EAE4DC` uniforme donne un aspect beige/plastique mat sur `SHOT_03`/`04B`/`05` ; (b) même en `Cycles 1080p` ([`LookDev_Final_SHOT_02_Board.png`](../Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_02_Board.png), [`LookDev_Final_SHOT_05_Board.png`](../Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_05_Board.png)), le monde uni (`strength = 0,88`) manque de reflets anisotropes structurés, `NegFill_Right` crée une bande sombre localisée sur `SHOT_05`, et le silicone de `SHOT_02` paraît très clair sous `L_Strip_Sweep`. | Aspect plastique surtout dû à `EEVEE`, mais contraste spéculaire perfectible en `Cycles 1080p`. |
| **5. Position, netteté et animation des ondes** | **`Confirmée`** | Occlusion incohérente : ondes **devant** sur `SHOT_01` (`301–350 px`), `SHOT_02` (`f116–f119`), `SHOT_05 EEVEE` (`1 185 px`) vs **derrière** sur `SHOT_03`/`04B`/`05 Cycles`. Animation simultanée sans déphasage entre anneaux dans `04_generate_2d_layers.py`. Traits secondaires `#C4BCB0` (`~1,2 px` en `540p`) doux après compression `yuv420p`. | Occlusion `SHOT_05` = artefact `EEVEE` ; occlusion `SHOT_01/02` + animation rigide = structurels. |
| **6. Profondeur de champ `SHOT_04B` (`f192–f251`)** | **`Confirmée`** | Calcul optique (`85 mm`, `d_front = 154,5 mm`, `m = 1,22×`, `CoC = 0,030 mm`) : à `f/2.8`, **DoF totale = `0,25 mm`** pour un écouteur profond de **`7,6 mm`**. Confirmé sur [`SHOT_04B_1080p_Continuity_Board.png`](../Mission_12_2_Final_Validation/Boards/SHOT_04B_1080p_Continuity_Board.png) (`Cycles 1080p f014`) et [`LookDev_Final_SHOT_04B_Board.png`](../Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_04B_Board.png) : même après verrouillage avant, la coque titane et la double facette restent floues. En `EEVEE 540p`, le ratio Laplacien `R/L` n'évolue que de `0,60` (`f192`) à `1,20` (`f228`). | **Confirmé en `Cycles 1080p`** (encore plus visible sur le zoom 1080p qu'en EEVEE). |
| **7. Ligne d'horizon et ombre de contact `SHOT_05`** | **`Partiellement confirmée`** | En `EEVEE 540p` (`SHOT_05_f285.png`), saut d'horizon net à `y = 48 px` (`8,9 % H`, luminance `192,0 → 179,6`) dû à `Shadow_Floor` opaque (`is_shadow_catcher = False`). En **`Cycles 1080p`** ([`SHOT_05_f014.png`](../Mission_12_1_Resolution_and_LookDev/Renders/Cycles_1080p/SHOT_05/SHOT_05_f014.png)), le haut-droite a `max_alpha = 3 / 255` (**zéro ligne d'horizon**), mais l'ombre du *Shadow Catcher* s'étend largement sous `NOVA ONE.` (`y = 750..1080, x = 1400..1900` : `mean_alpha = 37,45`, `max_alpha = 63` sur fond blanc), dégradant la zone bas-droite. | Ligne d'horizon = **100 % artefact `EEVEE`** ; étalement d'ombre sous le logo = réel en `Cycles 1080p`. |

---

## 3. Plan de correction détaillé par plan

### 3.1 `SHOT_01` (`f000–f059`, `2,50 s` — Ouverture profil `#16181C`)
- **Problème observé :** à `f000`, les 3 lampes démarrant à `35 %` révèlent déjà la silhouette entière (`max_lum = 219,9`, `product_mean_lum = 69,9`), puis `L_Profile_Key` aplatit le modelé de profil à `f015` ; les 2 anneaux 2D passent devant la tige (`301 px` de recouvrement).
- **Impact visuel :** manque de mystère à l'ouverture (*Threshold of Silence*), sensation de découpe graphique plaquée devant le produit.
- **Correction recommandée :**
  1. **Éveil lumineux asymétrique en 2 temps :** démarrer `L_Profile_Rim` à `12 %` (`f000`) $\to$ `100 %` (`f018`) pour dessiner d'abord un pur liseré cuivre sur l'arête dans le noir, et démarrer `L_Profile_Key` / `L_Profile_Fill` à `0 %` (`f000`) $\to$ `100 %` (`f006–f024`) pour révéler le volume titane satiné progressivement. Réduire `L_Profile_Key` de `0,19 W` à `~0,14 W` avec angle plus rasant pour creuser le gradient sur le cylindre.
  2. **Passer `SHOT_01` en `RGBA` (`film_transparent = True`)** avec compositing `#16181C` (`format=rgb24`) $\to$ `2D` $\to$ `3D`, afin que les deux anneaux naissent derrière l'écouteur.
- **Paramètres Blender concernés :** `L_Profile_Rim.energy` (`0.034 -> 0.28 W`), `L_Profile_Key.energy` (`0.0 -> 0.14 W`), `L_Profile_Fill.energy` (`0.0 -> 0.045 W`), `scene.render.film_transparent = True`, `color_mode = "RGBA"`.
- **Fichiers concernés (futur prototypage) :** copie de `Config/master_render_preset.json`, `01_build_production_scenes.py` (`prepare_shot_01`), `04_generate_2d_layers.py`, `06_assemble_and_qa_312f.py`.
- **Risque technique :** très faible (aucune géométrie touchée ; légère hausse temps rendu négligeable en `RGBA`, mais attention au banding `#16181C` si fond `#16181C` est injecté en `rgb24` puis encodé `yuv420p` $\to$ tranché par le test grain P2).
- **Méthode de validation :** vérifier sur `f000`, `f006`, `f015`, `f042` que `product_mean_lum(f000) < 25`, `ring_over_product_px == 0`, et inspecter la planche `SHOT_01` en `Cycles 1080p` (`1` image `f042`) + séquence `EEVEE`.

### 3.2 `SHOT_02` (`f060–f119`, `2,50 s` — *Light Sweep* 3/4 `#16181C`)
- **Problème observé :** en `Cycles 1080p` (`LookDev_Final_SHOT_02_Board.png`), le balayage `L_Strip_Sweep` et le silicone gris fumé ressortent très clairs/presque blancs sur l'embout, tandis que l'anneau d'amorce `f116–f119` (`r = 97,5 px`) flotte devant le produit sans raccord optique exact avec `SHOT_03`.
- **Impact visuel :** rupture entre la sobriété de l'objet sculptural et le flash brutal de `f120`.
- **Correction recommandée :**
  1. Passer `SHOT_02` en `RGBA` (`film_transparent = True`) pour placer l'amorce `Match Cut #1` **derrière** l'écouteur (zéro ligne coupant la tige).
  2. Ajuster légèrement `L_Soft_Fill` (`0,06 → 0,045 W`) ou l'angle de `L_Strip_Sweep` pour préserver le contraste sombre du silicone fumé sans altérer `DA_Smoked_Silicone_v2`.
  3. Synchroniser les 4 dernières frames (`f116–f119`) sur le protocole *Acoustic Aperture Reveal* (§4.A).
- **Paramètres Blender concernés :** `film_transparent = True`, `color_mode = "RGBA"`, `L_Soft_Fill.energy` (optionnel `0.045 W`).
- **Fichiers concernés :** copie preset + `01_build_production_scenes.py` (`prepare_shot_02`), `04_generate_2d_layers.py` (`svg_shot02`).
- **Risque technique :** très faible (reproductibilité avec `M12.1` restera vérifiable en comparant l'écouteur opaque sur `#16181C`).
- **Méthode de validation :** contrôle `1` image `Cycles 1080p` (`f090`) + séquence transition `f115–f123` (`EEVEE` + `1` test `Cycles` `f119`/`f120`).

### 3.3 `SHOT_03` (`f120–f191`, `3,00 s` — Duo stéréo `#EAE4DC`)
- **Problème observé :** en `EEVEE 540p`, les deux écouteurs manquent de contraste métallique sur `#EAE4DC` (aspect beige mat). En `Cycles 1080p` (`SHOT_03_RGBA_Compositing_Control.png`), le rendu est déjà nettement plus métallique, mais l'éclairage reste un peu uniforme sous un ciel `#EAE4DC` à `strength = 0,88`, et les 3 ondes démarrent sans progression échelonnée ni raccord exact avec `f119`.
- **Impact visuel :** entrée trop abrupte à `f120` et lecture du titane moins sculpturale que sur `SHOT_02`.
- **Correction recommandée :**
  1. Baisser légèrement l'ambiance omnidirectionnelle (`world_strength : 0,88 → 0,58`) tout en compensant par une `L_Key_Stereo` plus large (`0,42 W`) et un strip spéculaire latéral doux hors champ (`L_Spec_Strip`, `0,14 W`, large panneau doux) + `NegFill_Left/Right` élargis et reculés pour créer un vrai gradient métal de studio au lieu de petites taches noires.
  2. Remplacer l'animation synchrone des 3 ondes par une propagation acoustique échelonnée (§5).
- **Paramètres Blender concernés :** `world.Background.Strength` (`0.58`), `L_Key_Stereo.energy` (`0.42 W`), ajout d'un `AREA` `L_Spec_Strip`, écartement/agrandissement `NegFill_Left/Right`.
- **Fichiers concernés :** copie preset + `01_build_production_scenes.py` (`prepare_shot_03`), `04_generate_2d_layers.py` (`svg_shot03`).
- **Risque technique :** faible (`+1` lampe `AREA` + réglage `NegFill` ajoute `< 0,2 s/f` en Cycles).
- **Méthode de validation :** contrôle `1` image `Cycles 1080p` (`f156`) vérifiant `bg_exact_EAE4DC_max_err = 0`, `dark_halo_pixels = 0` et richesse du modelé métallique sur la double facette.

### 3.4 `SHOT_04B` (`f192–f251`, `2,50 s` — Duo *Rack Focus* `#EAE4DC`)
- **Problème observé :**
  1. **`P0` optique :** `f/2.8` à `154,5 mm` donne une DoF réelle de **`0,25 mm`**. Sur [`LookDev_Final_SHOT_04B_Board.png`](../Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_04B_Board.png) et [`SHOT_04B_1080p_Continuity_Board.png`](../Mission_12_2_Final_Validation/Boards/SHOT_04B_1080p_Continuity_Board.png) (`f014`), même l'écouteur avant supposé net a toute sa coque et sa tige dans le flou, ne laissant qu'une tranche mince sur la jonction collet/embout.
  2. **`P0` masque :** `svg_shot04b_mask` ferme le rideau noir à `100 %` dès `f250–f251`, créant un écran noir bloqué avant `SHOT_05`.
  3. **`P1` lumière :** même besoin de structure spéculaire que `SHOT_03` (`world_strength = 0,88` trop plat en EEVEE).
- **Impact visuel :** le spectateur cherche la zone nette sur l'écouteur avant sans jamais la trouver pleinement, puis subit un écran noir de `125 ms`.
- **Correction recommandée :**
  1. Ouvrir la plage de netteté en passant **`aperture_fstop` de `2.8` à `9.0`** (plage de test recommandée `f/8.0–f/11.0`, donnant ~`0,7–1,0 mm` au Cercle de Confusion strict `0,03 mm`, et un flou de transition beaucoup plus doux permettant de lire nettement toute la tête acoustique et la double facette de l'écouteur ciblé tout en conservant un vrai bokeh cinématographique sur l'écouteur arrière distant de `~18 mm`!).
  2. Ajuster `focus_distance` avant/arrière sur le **centre de la tête acoustique / double facette** (`x = ±16,5 mm, y = -2,0 mm, z = 28,0 mm`) plutôt que `z = 25,0 mm` dans le vide entre tête et tige.
  3. Remplacer le rideau bloquant par le ***Direct Split-Wipe*** (§4.B).
- **Paramètres Blender concernés :** `cam.data.dof.aperture_fstop = 9.0` (prototypage comparatif `f/6.3` vs `f/9.0`), `d_back` et `d_front` recalculés sur les têtes acoustiques, `world.Background.Strength` (`0.60`), `L_Key` / `L_Rim` ajustés.
- **Fichiers concernés :** copie preset + `01_build_production_scenes.py` (`prepare_shot_04b`), `04_generate_2d_layers.py` (`svg_shot04b_mask`).
- **Risque technique :** très faible (réduire l'ouverture réduit même légèrement le bruit de *bokeh* sous Cycles `48 spp` !).
- **Méthode de validation :** vérifier sur `1` image `Cycles 1080p` (`f198` focus arrière et `f228` focus avant) avec zoom `2×` sur la tête + double facette avant ET arrière, et mesurer le ratio Laplacien `R/L` sur `f192..f240`.

### 3.5 `SHOT_05` (`f252–f311`, `2,50 s` — Packshot final `NOVA ONE.`)
- **Problème observé :**
  1. **Artefacts `EEVEE` trompeurs :** ligne d'horizon nette (`y = 48 px`, `8,9 % H`) et cercle cuivre passant par-dessus l'écouteur (`1 185 px`).
  2. **Défauts réels `Cycles 1080p` ([`LookDev_Final_SHOT_05_Board.png`](../Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_05_Board.png)) :**
     - Le *Shadow Catcher* `Shadow_Floor` capte une ombre large et diffuse qui assombrit le bas-droite sous `NOVA ONE.` (`alpha` jusqu'à `63/255` en `x=1400..1900, y=750..1080`) au lieu d'une ombre de contact resserrée sous l'écouteur.
     - `NegFill_Right` (`62, -10, 28`, taille `110×110`) projette une tache sombre très marquée au milieu du dôme de la tête, tandis que le bas de la tige se confond presque avec `#EAE4DC`.
  3. **Masque `f252` :** démarre à `100 %` noir, prolongeant l'écran noir de `SHOT_04B`.
- **Impact visuel :** la prévisualisation `EEVEE` donne une fausse impression de défaut grave, et le packshot `Cycles` perd en pureté typographique sous `NOVA ONE.`.
- **Correction recommandée :**
  1. **En préviz `EEVEE` :** supprimer la ligne d'horizon en remplaçant `Shadow_Floor` par un cyclorama courbe ou, plus simplement et fidèlement à `Cycles`, rendre `SHOT_05` en **`RGBA` sans sol en `EEVEE`** (ou avec ombre de contact 2D douce synthétisée en compositing préviz uniquement) afin que la préviz `EEVEE` montre l'ordre exact `fond #EAE4DC → onde 2D → écouteur 3D` sans ligne d'horizon ni cercle coupant le produit !
  2. **En `Cycles` (`SHOT_05_prod.blend`) :** resserrer la taille/hauteur de `Shadow_Floor` (`380 × 380 mm` centré sous l'écouteur au lieu de `1200 × 1200 mm`, avec *soft edge* / étendue limitée à `x < +140 mm`) pour que l'ombre de contact ancre physiquement la base de tige tout en laissant la zone droite sous `NOVA ONE.` à `alpha = 0` (`#EAE4DC` pur).
  3. **Modelé `NegFill_Right` :** agrandir et éloigner légèrement `NegFill_Right` (ex. `x = 85 mm`, taille `180 × 180 mm`) + baisser `world_strength` à `0,62` afin de transformer la tache sombre localisée en un dégradé sculptural continu le long du flanc droit jusqu'au pied de la tige.
- **Paramètres Blender concernés :** `Shadow_Floor.scale`, `NegFill_Right.location` & `scale`, `world.Background.Strength`, `L_Key_Lateral.spread` (`70° → 58°`), override `EEVEE` dans preset.
- **Fichiers concernés :** copie preset + `01_build_production_scenes.py` (`prepare_shot_05`), `04_generate_2d_layers.py` (`svg_shot05_mask`), `06_assemble_and_qa_312f.py`.
- **Risque technique :** faible ; il faut uniquement vérifier en `1` frame `Cycles 1080p` que le bord du `Shadow_Floor` réduit à `380 × 380 mm` a bien `alpha == 0` avant d'atteindre le cadre ou `NOVA ONE.` (zéro coupure d'ombre rectangulaire).
- **Méthode de validation :** contrôle `1` image `Cycles 1080p` (`f285`) vérifiant `alpha == 0` sous `NOVA ONE.`, bord d'ombre doux sans arête de plan, et séparation tonale nette de la tige.

---

## 4. Étude approfondie des deux transitions majeures

### A. Transition `SHOT_02 → SHOT_03` (`f116–f122` · *Match Cut #1* à `f120 = 5,00 s`)
- **Constat :** la coupe actuelle passe en `1` frame d'une moyenne de luminance `13,8` (`88,6 %` sombre) à `224,3` (`92,8 %` clair), tout en sautant d'un écouteur 3/4 asymétrique à deux écouteurs orthographiques de face, avec un cercle cuivre `f119` (`r = 97,5 px` devant le produit) déconnecté des ondes `f120` (`r_ext = 115,5 px` derrière le produit).
- **Solution retenue (`PROPOSÉ`, 100 % fidèle à DA C révisée, sans effet spectaculaire excessif) — *« Acoustic Aperture Reveal »* :**
  1. **Ancrage géométrique exact (`f116–f119`) :** l'anneau cuivre 2D de `SHOT_02` (placé **derrière** l'écouteur 3D en `RGBA`) contracte son rayon de `0,32 H` (`f116`) jusqu'à **`0,165 H` exact** (`89,1 px` en `540p`, `178,2 px` en `1080p`) à `f119`, aligné sur le centre `(0,50 W, 0,44 H)`.
  2. **Continuité exacte à `f120` :** à `f120` (*Transitoire sec #1*), l'onde cuivre principale de `SHOT_03` démarre **au même rayon exact `0,165 H`** puis se propage vers l'extérieur (`0,165 H → 0,21 H`), tandis qu'un **diaphragme lumineux circulaire `#EAE4DC` doux** (disque `#EAE4DC` à bord légèrement adouci `4–6 px` en alpha dans le flux 2D) s'ouvre depuis le rayon de l'anneau cuivre sur **`3–4` frames (`f120–f123`)** (`0,165 H → 1,20 H`), remplissant l'écran en `125 ms` (un battement musical précis).
  3. **Bénéfice artistique :** l'œil suit un seul motif géométrique — l'onde cuivre — qui déclenche littéralement l'onde de clarté `#EAE4DC` au moment du transitoire sonore #1, supprimant le flash stroboscopique brutal tout en restant une coupe *Match Cut* franche, nette et graphique.

### B. Transition `SHOT_04B → SHOT_05` (`f240–f260` · *Hard Masking #2* à `f252 = 10,50 s`)
- **Cause exacte de la rupture sombre (confirmée mathématiquement) :**
  - Dans [`04_generate_2d_layers.py`](./Scripts/04_generate_2d_layers.py), `svg_shot04b_mask` couvre `f244–f251` avec `mp = ease_in_out_cubic((gf - 244) / 7.0)`. À `f250`, `(6/7) = 0,857` donne `mp = 0,988` (`98,5 %` d'écran noir) ; à `f251`, `mp = 1,000` (`99,6 %` d'écran noir).
  - Puis `svg_shot05_mask` couvre `f252–f259` avec `mp = ease_out_cubic((gf - 252) / 7.5)`. À `f252`, `mp = 0,000` (`99,6 %` d'écran noir).
  - Résultat : **`f250`, `f251` et `f252` forment un palier noir `#16181C` plein de `3` frames (`125 ms`)**, perçu comme un trou noir de montage.
- **Solution recommandée (`P0` / `PROPOSÉ`) :**
  - **Option A (Recommandée — *Direct Split-Wipe*, zéro image noire) :** au lieu de fermer complètement `SHOT_04B` au noir puis d'ouvrir `SHOT_05`, effectuer un **balayage continu gauche $\to$ droite sur `10` frames (`f247–f256`)** où une **lame graphique étroite (`22–28 px` en `1080p`, soit `~1,3 % W`) couleur `#16181C` bordée de `#C98A54`** traverse l'écran à vitesse constante/douce (`f247` à `10 % W` $\to$ `f252` exactement à `50 % W` sur le transitoire #3 $\to$ `f257` sortie `100 % W`). À gauche de la lame apparaît directement `SHOT_05` ; à droite reste `SHOT_04B`. **Zéro frame noire, continuité cinétique parfaite, aucune rupture de rythme.**
  - **Implémentation FFmpeg pure sans recalcul 3D :** utiliser une fenêtre de recouvrement éditorial (`SHOT_04B` prolongé ou figé sur `f252–f256` — rappel : `SHOT_04B` est déjà en pause calme dès `f228` ! — et `SHOT_05` pré-ouvert sur `f247–f251`, ou simple masque alpha appliqué entre les deux flux dans `FFmpeg`). *Important :* comme `SHOT_04B` est immobile après `f228` et `SHOT_05` peut garder `shift_x` actif dès `f252`, aucun recalcul lourd n'est requis ; seulement `5` frames calmes de `SHOT_04B` (`f252–f256`) ou duplication contrôlée de `f251` sous le volet sortant.
  - **Option B (Repli sans chevauchement si séparation stricte `f251`/`f252` exigée) :** utiliser une **courbe linéaire ou `ease-in` / `ease-out` à vélocité maximale au point de coupe (`f251 → f252`)** et réduire le rideau à un temps de fermeture/ouverture de `5 + 5` frames (`f247–f251` fermeture `0 → 92 %`, coupe exacte `f252` à `92 % → 80 %` en mouvement, `f252–f256` ouverture) — éliminant totalement toute frame à `100 %` noir. Toutefois l'**Option A (*Direct Split-Wipe*)** est nettement supérieure visuellement.

---

## 5. Conception d'animation des ondes graphiques (2D vectoriel)

Conformément à [`06_Validated_Art_Direction_C_Revised.md`](../../Preproduction/Mission_09_Art_Direction/06_Validated_Art_Direction_C_Revised.md) (*fines lignes d'ondes géométriques 2D en alpha*, zéro anneau en verre 3D) :
1. **Règle d'occlusion unique (`5/5` plans) :** sur tous les plans (`SHOT_01` à `SHOT_05`), les rendus 3D doivent être exportés en `RGBA` transparent et composités **au-dessus** des ondes 2D (`bg → 2D → 3D`). Zéro trait 2D ne doit couper la silhouette physique du produit.
2. **Propagation acoustique déphasée (*Staggered Ripple*) :**
   - Au lieu d'agrandir les `2` ou `3` cercles avec la même courbe `u`, appliquer un décalage de phase de **`5` frames** par anneau (`t_i = (gf - g0 - 5*i) / duration`) : l'onde intérieure cuivre `#C98A54` pulse en premier, suivie des ondes harmoniques externes.
   - Utiliser une **enveloppe d'opacité en cloche douce** (montée en `8` frames, tenue respirante pendant les *hang times*, léger relâchement de `15–20 %` en fin de propagation) plutôt qu'une apparition statique linéaire.
3. **Calibrage épaisseur & contraste `540p`/`1080p` :**
   - En `540p` H.264 `yuv420p`, les traits `< 1,5 px` s'estompent. Relever les traits secondaires de `#C4BCB0` vers `#B5ABA0` (sur `#EAE4DC`) et `#7A726A` (sur `#16181C`) avec une épaisseur minimale de `1,35 px` (`540p`) / `2,4 px` (`1080p`) pour l'onde cuivre principale et `0,95 px` (`540p`) / `1,7 px` (`1080p`) pour les ondes secondaires.

---

## 6. Tableau des corrections priorisées

| ID | Priorité | Caractère | Plan / Zone | Correction proposée | Gain attendu |
|---|---|---|---|---|---|
| **`P0-1`** | **`P0`** | **Indispensable** | `SHOT_04B → SHOT_05` (`f247–f256`) | Remplacer le rideau plein noir (`f250–f252`) par le ***Direct Split-Wipe*** (lame `#16181C` + `#C98A54` balayant directement `SHOT_04B → SHOT_05`). | Suppression totale des `3` images noires (`125 ms`). |
| **`P0-2`** | **`P0`** | **Indispensable** | `SHOT_04B` (`f192–f251`) | Ajuster l'ouverture DoF de **`f/2.8` (`0,25 mm`) à `f/9.0`** (test `f/8.0–f/11.0`) + recalage `focus_distance` sur la tête acoustique / double facette. | Écouteur avant entièrement net et sculptural tout en gardant le bokeh arrière. |
| **`P0-3`** | **`P0`** | **Indispensable** | `SHOT_01`, `SHOT_02`, `SHOT_05 EEVEE` | Passer `SHOT_01` & `SHOT_02` en `RGBA` sur `#16181C` + retirer le sol opaque `EEVEE` sur `SHOT_05` pour garantir les ondes 2D **derrière** le produit sur les `5` plans et zéro ligne d'horizon en préviz. | Cohérence spatiale `100 %` et préviz fidèle au master `Cycles`. |
| **`P1-1`** | **`P1`** | **Majeur (recommandé)** | `SHOT_02 → SHOT_03` (`f116–f123`) | *Acoustic Aperture Reveal* : rayon exact `0,165 H` raccordé `f119`/`f120` + ouverture radiale `#EAE4DC` sur `f120–f123`. | Suppression du flash brutal `+210,5` et vrai *Match Cut* optique. |
| **`P1-2`** | **`P1`** | **Majeur (recommandé)** | `SHOT_01` (`f000–f024`) | Éveil lumineux en 2 temps (*rim* `12 %→100 %` puis *key* `0 %→100 %`) + angle *key* plus rasant (`0,14 W`). | Naissance cinématographique du profil depuis le noir profond. |
| **`P1-3`** | **`P1`** | **Majeur (recommandé)** | `SHOT_03`, `04B`, `05` (+ `02`) | Réduire `world_strength` clair (`0,88 → 0,58–0,62`), adoucir/élargir *Negative Fill* + ajouter strip directionnel doux hors champ ; calibrer `L_Soft_Fill` `SHOT_02`. | Vrai rendu titane satiné sur fond `#EAE4DC`, fin de la tache sombre sur `SHOT_05`. |
| **`P1-4`** | **`P1`** | **Majeur (recommandé)** | Ondes 2D (`5` plans) | Propagation acoustique déphasée (`+5 f` par anneau) et rehaussement contraste `#B5ABA0` / `#7A726A`. | Ondes vivantes, organiques et nettes sans surcharge. |
| **`P1-5`** | **`P1`** | **Majeur (recommandé)** | `SHOT_05` (`Cycles`) | Rétrécir `Shadow_Floor` (`380 × 380 mm` sous l'écouteur) pour garder `alpha == 0` sous `NOVA ONE.`. | Fond `#EAE4DC` pur sous le logotype et ombre ancrée propre. |
| **`P2-1`** | **`P2`** | **Facultatif** | `SHOT_03` & `SHOT_05` typo | Micro-calage optique de `Sound, sculpted.` et `NOVA ONE.` (taille/alignement) après ajustement ondes. | Équilibre typographique final. |
| **`P2-2`** | **`P2`** | **Facultatif** | `SHOT_01`, `02`, `05` (`1080p`) | Benchmark comparatif `1` lot avec/sans grain `noise=alls=1:allf=t` contre le banding `8-bit`. | Sécurisation des dégradés `#16181C` et `#EAE4DC`. |

---

## 7. Fichiers concernés lors du futur prototypage (aucun modifié aujourd'hui)

*(Toutes les modifications devront être prototypées dans un dossier ou version dédiée, ex. `Mission_13A_R_Prototype/` ou copies `*_v2`, sans toucher aux archives `M12*` ni à `v006 B`.)*

- Configuration : copie révisée de [`Config/master_render_preset.json`](./Config/master_render_preset.json) (`SHOT_01`/`02` en `RGBA`, `SHOT_04B` `dof_aperture_fstop: 9.0`, `world_strength` clair).
- Bibliothèque : copie de [`Scripts/render_preset_lib.py`](./Scripts/render_preset_lib.py).
- Générateur scènes : copie de [`Scripts/01_build_production_scenes.py`](./Scripts/01_build_production_scenes.py) (lumières `SHOT_01`/`02`/`03`/`04B`/`05`, `Shadow_Floor`, `NegFill`, `focus_distance` et `f/9.0` `SHOT_04B`).
- Générateur 2D : copie de [`Scripts/04_generate_2d_layers.py`](./Scripts/04_generate_2d_layers.py) (ondes déphasées, *Acoustic Aperture Reveal* `f116–f123`, *Direct Split-Wipe* `f247–f256`).
- Assemblage & QA : copies de [`Scripts/06_assemble_and_qa_312f.py`](./Scripts/06_assemble_and_qa_312f.py) (mode `RGBA` unifié sur les 5 plans + *Split-Wipe* `SHOT_04B/05`) et [`Scripts/07_qa_verify_sequence.py`](./Scripts/07_qa_verify_sequence.py) (contrôle absence d'image pleine sombre `f244–f259`).

---

## 8. Estimation de complexité et impact ressources (`MacBook Air M1 8 Go`)

| Lot de corrections | Temps d'ingénierie estimé | Coût de prototypage (test ciblé) | Impact RAM M1 `8 Go` | Impact sur rendu final `Mission 13B` (`312 f` `1080p`) |
|---|---|---|---|---|
| **P0 (`P0-1`, `P0-2`, `P0-3`)** | Court (`~30–45 min`) | `2` frames `Cycles 1080p` (`~25 s`) + clips `EEVEE` (`~45 s`) | Nul (`RSS <= 2,9 Go`, inchangé) | **`~0 %` à `+3 %`** (`SHOT_01`/`02` en `RGBA` n'ajoute pas de *Shadow Catcher* ; `f/9.0` réduit même légèrement le bruit DoF sur `SHOT_04B` ; `SHOT_05` inchangé). |
| **P1 (`P1-1` à `P1-5`)** | Moyen (`~45–60 min`) | `3` frames `Cycles 1080p` (`~40 s`) + préviz `EEVEE 312 f` (`~3 min`) | Nul (`+1` lampe `AREA` et ajustements `SVG` négligeables) | **`~0 %` à `-2 %`** (`Shadow_Floor` plus petit sur `SHOT_05` peut même légèrement accélérer les rayons *Shadow Catcher*). |
| **P2 (`P2-1`, `P2-2`)** | Très court (`~15 min`) | `1` test `FFmpeg` + inspection `1080p` | Nul | **`0 %`** (`FFmpeg` post-rendu). |

---

## 9. Plan de prototypage recommandé (4 étapes légères, sans rendu massif)

1. **Étape 1 — Prototype 2D & Transitions (`540p`, `< 1 min`) :** tester isolément *Acoustic Aperture Reveal* (`f115–f124`) et *Direct Split-Wipe* (`f244–f259`) avec l'animation déphasée des ondes 2D sur les rendus existants + contrôle visuel de planches frame-par-frame.
2. **Étape 2 — Prototype Scènes & Optique (`1` image `Cycles 1080p` par plan clé, `~50 s`) :**
   - `SHOT_01` (`f000`, `f006`, `f042`) : valider la courbe d'éveil dans le noir et l'occlusion `RGBA`.
   - `SHOT_04B` (`f228`) : comparer `f/6.3` vs `f/9.0` en `Cycles 1080p` (zoom `2×` sur tête avant + bokeh arrière).
   - `SHOT_03` (`f156`) & `SHOT_05` (`f285`) : valider le nouveau rig spéculaire sur `#EAE4DC` et le `Shadow_Floor` resserré (`alpha == 0` sous `NOVA ONE.`).
3. **Étape 3 — Préviz complète `EEVEE 540p` (`312 f`, `~3 min`) :** re-générer la prévisualisation complète corrigée (sans ligne d'horizon `SHOT_05`, sans trou noir `f250–f252`, avec ondes déphasées derrière le produit).
4. **Étape 4 — Revue humaine & Go/No-Go final :** présentation des nouvelles planches `Cycles 1080p` + vidéo `540p` pour obtenir la certification artistique **`VALIDÉ`** avant de lancer les `23` lots de la `Mission 13B`.

---

## 10. Critères d'acceptation artistique et technique

| Critère | Seuil technique mesurable | Validation artistique humaine requise |
|---|---|---|
| **Zéro image noire/bloquée (`SHOT_04B → SHOT_05`)** | Sur `f244–f259`, aucune frame avec `dark_curtain_pct >= 90 %` ni `std_lum < 15` | Fluidité perçue du *Split-Wipe* synchronisé à `f252`. |
| **Netteté `SHOT_04B`** | Tête acoustique + double facette avant lisibles en zoom `2×` `1080p`, tout en gardant le bokeh sur l'écouteur arrière | Équilibre esthétique netteté / séparation des plans. |
| **Occlusion 2D unifiée (`5/5` plans)** | `0 px` d'onde 2D superposé sur les pixels opaques du produit sur `SHOT_01..05` | Intégration naturelle des ondes en arrière-plan. |
| **Raccord `SHOT_02 → SHOT_03`** | Rayon cuivre `f119 == f120` (`±1 px`), ouverture graduelle `#EAE4DC` sur `f120–f123` | Transition perçue comme fluide et premium (sans flash agressif). |
| **Révélation `SHOT_01`** | `product_mean_lum(f000) < 25` (éveil depuis le contour rim) | Lisibilité progressive élégante sur `#16181C`. |
| **Packshot `SHOT_05` (`Cycles 1080p`)** | Haut-droite `max_alpha <= 5` (zéro horizon), zone `NOVA ONE.` `alpha == 0`, `#EAE4DC` exact (`max_err == 0`) | Modelé titane sculptural et ombre de contact discrète. |

---

## 11. Conclusion et recommandation

### Recommandation : **`GO pour le prototypage des corrections`**

Les retours de Claude et Gemini ont permis d'isoler **3 défauts P0 réellement bloquants** (`f250–f252` plein noir, DoF `f/2.8` trop mince sur `SHOT_04B`, occlusion 2D incohérente + préviz `SHOT_05`) ainsi que **5 leviers P1** à fort impact qualitatif sans alourdir le budget mémoire du MacBook Air M1.

**Il est impératif de ne pas lancer la Mission 13B en l'état.** Je recommande votre feu vert pour exécuter le **prototypage ciblé des corrections P0 + P1** selon le protocole en 4 étapes (§9), avant toute décision finale de production `1080p`.
