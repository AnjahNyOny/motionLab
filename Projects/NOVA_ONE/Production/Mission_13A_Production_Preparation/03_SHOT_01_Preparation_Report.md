# 03 — Rapport de Préparation de `SHOT_01`

**Date :** 2026-12-02  
**Scène produite :** [`Scenes/NOVA_ONE_SHOT_01_prod.blend`](./Scenes/NOVA_ONE_SHOT_01_prod.blend)  
**Planche de contrôle :** [`Boards/SHOT_01_Control_Board.png`](./Boards/SHOT_01_Control_Board.png)  
**Statut technique :** **`VALIDÉ`** (`60/60` frames `EEVEE 540p`, `0` erreur, preset `master_cycles_1080p` natif)  
**Statut artistique LookDev :** **`NON CERTIFIÉ`** (validation humaine requise)

---

## 1. Spécification storyboard respectée (`Threshold of Silence`)

- **Plage temporelle :** `f000–f059` (`60` frames, `0,00–2,50 s` @ `24 fps`), correspondance locale `0..59` (`global_offset = 0`).
- **Actif géométrique :** [`NOVA_ONE_v006_Variant_B.blend`](../../Greybox_v006_A2_Sculptural_Study/Blender/NOVA_ONE_v006_Variant_B.blend) en lecture seule ; écouteur droit uniquement (`NOVA_Earbud_R_{Body,Nozzle,Tip}`), zéro modification de maillage.
- **Matériaux LookDev v2 :** `DA_Warm_Satin_Titanium_v2` et `DA_Smoked_Silicone_v2` (identiques aux autres plans).

---

## 2. Configuration caméra, éclairage et animation

| Élément | Paramétrage implémenté | Fidélité DA C / Storyboard |
|---|---|---|
| **Monde** | `#16181C`, `strength = 0.55` | Fond anthracite profond conforme. |
| **Caméra** | `Camera_Main_3Q` en mode **`ORTHO` profil pur (`+X`)**, cible `(14.5, 0.0, 25.0)` mm, distance `160 mm` | Vue orthographique profil pur `03_ortho_profile`. |
| **Mouvement (`f000–f042`)** | `ortho_scale` de `85,1 mm` à `80,0 mm` (`0,94 → 1,00`), micro-rotation d'entrée `2°` (`azimut -2° → 0°`) en `BEZIER AUTO_CLAMPED` | Échelle `0.94 → 1.00`, léger mouvement d'entrée sans toucher au produit. |
| **Respiration (`f042–f059`)** | Caméra et lumières totalement figées sur `18` frames (`0,75 s`) | Micro-stabilisation conforme (`hold_mae_max = 0.0` mesuré). |
| **Éveil lumineux (`f000–f015`)** | 3 sources `AREA` (`L_Profile_Rim` `0.28 W` chaud cuivre, `L_Profile_Key` `0.19 W`, `L_Profile_Fill` `0.055 W`) animées de `35 %` à `100 %` d'énergie | Éveil doux depuis `#16181C` découpant la silhouette satinée. |
| **Graphisme 2D alpha** | 2 fins anneaux concentriques (`#C98A54` + `#8C8379`) centrés sur la tête (`0.504, 0.302`), expansion `f004–f042`, stables `f042–f059` | Sobriété vecteur 2D pure, sans surcharge. |

---

## 3. Résultats des contrôles intermédiaires et prévisualisation

- **Mesure sur [`Boards/SHOT_01_Control_Board.png`](./Boards/SHOT_01_Control_Board.png) (`f042`) :**
  - Boîte englobante produit (`960×540`) : `X = [396..576]`, `Y = [84..454]`.
  - Hauteur relative mesurée : **`68,7 % H`** (cible storyboard `~68 % H`).
  - Centre mesuré de la tête acoustique : `(0.5058, 0.287)` ; calage final des anneaux 2D à `(0.504, 0.302)` pour entourer concentriquement la sphère supérieure sans couper la silhouette.
- **Rendu préviz `EEVEE 540p` (`60` frames) :** `28,606 s` au total (`0,477 s/f`), pic RSS `355,8 Mo`, `thermalState = 0 (nominal)`, `0` erreur.
- **Compatibilité `Cycles Metal 1080p` :** scène enregistrée et auditée nativement avec `master_cycles_1080p` (`RGB`, `48 spp`, `OIDN`, `AgX - Medium High Contrast`, `0` écart).
