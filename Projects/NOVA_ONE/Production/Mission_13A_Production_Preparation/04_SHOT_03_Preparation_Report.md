# 04 — Rapport de Préparation de `SHOT_03` & Validation Compositing `RGBA`

**Date :** 2026-12-02  
**Scène produite :** [`Scenes/NOVA_ONE_SHOT_03_prod.blend`](./Scenes/NOVA_ONE_SHOT_03_prod.blend)  
**Planche de contrôle RGBA :** [`Boards/SHOT_03_RGBA_Compositing_Control.png`](./Boards/SHOT_03_RGBA_Compositing_Control.png)  
**Statut technique :** **`VALIDÉ`** (`72/72` frames `EEVEE 540p` + 1 frame diagnostic `Cycles 1080p RGBA`, `0` erreur, compositing vérifié)  
**Statut artistique LookDev :** **`NON CERTIFIÉ`** (accroche `Sound, sculpted.` provisoire à valider)

---

## 1. Spécification storyboard respectée (`Threshold of Silence`)

- **Plage temporelle :** `f120–f191` (`72` frames, `3,00 s` @ `24 fps`), correspondance locale `0..71` (`global_offset = 120`).
- **Transition d'entrée :** ***Match Cut #1* à `f120`** depuis la fin de `SHOT_02` (`f119`), aligné sur le centre des ondes `(0.50, 0.44)`.
- **Actif géométrique :** duo complet `NOVA_Earbud_L_*` et `NOVA_Earbud_R_*` de `v006 Variant B` (lecture seule, aucune nouvelle géométrie produit).

---

## 2. Configuration scène, animation stéréo et non-collision

- **Caméra :** `Camera_Main_3Q` en mode **`ORTHO` face**, `ortho_scale = 118,0 mm`, position `(0.0, -180.0, 21.0)` mm visant `(0.0, 0.0, 21.0)` mm.
  - Emprise verticale mesurée en `1080p` : **`20,65 % → 67,22 % H`**, soit un centre vertical à **`43,94 % H`** (cible storyboard `44 % H`), dégageant un large espace propre à `80–83,5 % H` pour `Sound, sculpted.`.
- **Écartement stéréo sans modification des maillages :** deux *Empties* parents (`Rig_Earbud_L`, `Rig_Earbud_R`) animent la séparation symétrique en `X` :
  - `f120` (`local 0`) : décalage `±3,0 mm` $\to$ écart intérieur entre embouts = **`7,372 mm`** (`collision_free = True`), entraxe `±12,8 % W`.
  - `f156` (`local 36`) à `f191` (`local 71`) : décalage `±12,7 mm` $\to$ écart intérieur entre embouts = **`26,772 mm`** (`collision_free = True`), entraxe `±21,0 % W`, **immobilité totale sur `36` frames (`1,50 s`)** pour la grande respiration centrale (`hold_mae_max = 0.0`).
- **Éclairage studio clair :** `L_Key_Stereo` (`0.31 W`), `L_Rim_Stereo` (`0.19 W`) et deux drapeaux `NegFill_Left` / `NegFill_Right` (`visible_camera = False`) assurant le détachement tonal du titane satiné et du silicone fumé sur `#EAE4DC`.

---

## 3. Contrôle strict du compositing `RGBA` (Exigence utilisateur)

Afin que les 3 fines ondes 2D et la typographie restent **derrière** les écouteurs sur un fond `#EAE4DC` exact sans anneaux 3D en verre ni surcharge décorative, le preset impose `film_transparent = True` et `color_mode = "RGBA"` en `CYCLES` comme en `EEVEE`.

### Empilement FFmpeg vérifié
`color=c=0xEAE4DC,format=rgb24` $\to$ `overlay(SHOT_03_2d, format=rgb)` $\to$ `overlay(SHOT_03_3d_RGBA, format=rgb)`.

*(Le passage explicite en `format=rgb24` sur le générateur `lavfi color` et `format=rgb` sur `overlay` corrige l'arrondi `±1` initial constaté lors du premier passage en `yuv420p` par défaut.)*

### Mesures programmatiques & visuelles sur `f156` (`Cycles 1080p` + `EEVEE 540p`)
D'après [`Metrics/shot01_shot03_controls.json`](./Metrics/shot01_shot03_controls.json) et l'inspection visuelle de [`Boards/SHOT_03_RGBA_Compositing_Control.png`](./Boards/SHOT_03_RGBA_Compositing_Control.png) (zooms `4×`) :
1. **Fidélité exacte du fond `#EAE4DC` :** sur `1 882 730` pixels de fond pur (`Cycles 1080p`), écart maximal RGB par rapport à `(234, 228, 220)` = **`0`**.
2. **Ondes strictement derrière les écouteurs :** sur `1 829` pixels d'intersection (`alpha_3d == 255` et `alpha_2d > 0`), erreur maximale entre le composite final et le rendu 3D brut = **`0`** (zéro transparence parasite).
3. **Absence de frange ou contamination alpha :** sur `6 221` pixels de bordure semi-transparente (`0 < alpha_3d < 255`), luminance minimale mesurée = **`96,97`**, luminance moyenne = **`216,9`**, pixels de halo sombre (`lum < 25`) = **`0`**. Les zooms `4×` sur le titane et le silicone fumé montrent une transition nette et propre vers `#EAE4DC`.

---

## 4. Métriques de rendu relevées
- **Diagnostic `Cycles Metal 1080p` (`f156`, 1 image) :** `9,079 s`.
- **Prévisualisation `EEVEE 540p` (`72` images) :** `32,340 s` (`0,449 s/f`), pic RSS `365,62 Mo`, `thermalState = 0`, `0` erreur.
