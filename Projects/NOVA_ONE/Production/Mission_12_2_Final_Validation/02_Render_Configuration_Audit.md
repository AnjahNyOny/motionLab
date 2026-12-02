# 02 — Audit de Cohérence des Configurations de Rendu (`SHOT_02`, `SHOT_04B`, `SHOT_05`)

**Date :** 2026-12-02  
**Méthode :** Inspection en lecture seule des fichiers `.blend` natifs via [`Scripts/02_audit_blend_configs.py`](./Scripts/02_audit_blend_configs.py) $\to$ [`Metrics/render_config_audit.json`](./Metrics/render_config_audit.json), confrontée aux paramètres réellement appliqués au runtime dans les scripts des Missions 12, 12.1 et 12.2.  
**Principe :** aucune scène `.blend` n'a été modifiée.

---

## 1. Tableau comparatif : paramètres stockés dans les `.blend` vs runtime effectif (`1080p`)

| Paramètre | Stocké dans `SHOT_02.blend`, `SHOT_04B.blend` et `SHOT_05.blend` *(audit natif)* | Appliqué au runtime `1080p` (`M12.1` & `M12.2`) | État de cohérence |
|---|---|---|---|
| **Résolution** | `1920x1080` (`100 %`) dans les 3 `.blend` | `1920x1080` (`100 %`) | **Cohérent** *(sur `M12` préviz/pilote, forcé à `960x540` / `1280x720`)* |
| **Cadence / Plage pilote** | `24 fps`, frames `0..17` dans les 3 `.blend` | `24 fps`, plages partielles (`f06..11`, `f03..14`, `f06..17`) | **Cohérent** *(plage 312 f à injecter en production)* |
| **Moteur & Device** | `CYCLES`, `GPU` dans les 3 `.blend` | `CYCLES`, `GPU` (`METAL` forcé explicitement) | **Cohérent** |
| **Samples & Adaptive** | `32` samples, `adaptive_threshold = 0.01` dans les 3 `.blend` | **`48` samples, `adaptive_threshold = 0.02`** (`36` sur `720p` M12) | **INCOHÉRENCE NATIF / RUNTIME** *(dépend du script)* |
| **Débruitage (OIDN)** | **`use_denoising = False`** (`denoiser = OPENIMAGEDENOISE`) dans les 3 `.blend` | **`use_denoising = True` (`OPENIMAGEDENOISE`)** | **INCOHÉRENCE NATIF / RUNTIME** *(crée du bruit si rendu sans script)* |
| **Bounces rayons** | `max=4`, `diffuse=2`, `glossy=2` dans les 3 `.blend` | `max=4`, `diffuse=2`, `glossy=2` | **Cohérent** |
| **Format & Profondeur** | `PNG`, `color_depth = 8`, `color_mode = RGBA` dans les 3 `.blend` | `PNG`, `8-bit` ; `RGB` pour `SHOT_02`, `RGBA` pour `SHOT_04B`/`SHOT_05` | **Cohérent au runtime**, écart mineur `RGB`/`RGBA` vs `.blend` sur `SHOT_02` |
| **`film_transparent`** | **`False`** dans les 3 `.blend` | **`False`** (`SHOT_02`), **`True`** (`SHOT_04B` & `SHOT_05`) | **INCOHÉRENCE NATIF / RUNTIME** sur `SHOT_04B` & `SHOT_05` |
| **Colorimétrie (`AgX`)** | `sRGB`, `AgX`, **`look = "None"`**, `exposure = 0.0`, `gamma = 1.0` | `sRGB`, `AgX`, **`look = "AgX - Medium High Contrast"`**, `exposure = 0.0` | **INCOHÉRENCE NATIF / RUNTIME** *(contraste manquant si rendu manuel)* |
| **EEVEE (prévis)** | `taa_render_samples = 64`, `use_raytracing = False`, `use_shadows = True` | Forcé en M12 à `32` samples, `use_raytracing = True` | **INCOHÉRENCE NATIF / RUNTIME** |

---

## 2. Paramètres spécifiques par scène (conformité DA *Sculpted Acoustic Studio*)

| Scène | Monde (`World` lin. / Strength) | Caméra & Optique | Lumières & Objets spécifiques | Objets `NOVA_Earbud_*` visibles |
|---|---|---|---|---|
| **`SHOT_02`** | `#16181C` (`0.008, 0.0091, 0.0116`), `0.55` | `85 mm`, `shift_x=0`, DoF OFF, anim loc+rot | `L_Rim_Copper` (`0.24 W`), `L_Soft_Fill` (`0.06 W`), `L_Strip_Sweep` (`0.25 W`, animée) | `R_{Body,Nozzle,Tip}` uniquement |
| **`SHOT_04B`** | `#EAE4DC` (`0.8228, 0.7758, 0.7157`), `0.88` | `85 mm`, `shift_x=0`, **DoF ON (`f/2.8`)**, anim loc+rot + `focus_distance` | `L_Key` (`0.30 W`), `L_Rim` (`0.18 W`), `NegFill_Right` (`visible_camera=False`) | `L` et `R` (`Body,Nozzle,Tip`) = duo complet |
| **`SHOT_05`** | `#EAE4DC` (`0.8228, 0.7758, 0.7157`), `0.88` | `85 mm`, **`shift_x=0.239 -> 0.21` animé**, DoF OFF | `L_Key_Lateral` (`0.33 W`), `L_Rim_Subtle` (`0.15 W`), `NegFill_Right`, **`Shadow_Floor` (`is_shadow_catcher=False` natif, forcé `True` en Cycles runtime)** | `R_{Body,Nozzle,Tip}` uniquement |

Tous les écouteurs visibles partagent strictement les deux mêmes matériaux LookDev (`DA_Warm_Satin_Titanium_v2` et `DA_Smoked_Silicone_v2`).

---

## 3. Incohérences et écarts signalés (sans modification silencieuse)

1. **Configuration maître absente des `.blend` (risque critique d'erreur humaine ou de script tiers) :** les 3 `.blend` conservent les réglages d'origine du fichier greybox (`32 samples`, `use_denoising = False`, `look = "None"`, `film_transparent = False`, `Shadow_Floor.is_shadow_catcher = False`). Seuls les scripts Python injectent `48 samples`, `OPENIMAGEDENOISE`, `AgX - Medium High Contrast`, la transparence et le *Shadow Catcher*. **Action recommandée avant Mission 13 :** créer un module unique de configuration (ex. `render_preset.json` / helper partagé) utilisé par tous les plans, et/ou enregistrer proprement ces paramètres dans les scènes de production dédiées.
2. **Écart d'échantillonnage et de seuil adaptatif entre `720p` et `1080p` :** `720p` (M12) a utilisé `36 samples`, tandis que `1080p` (M12.1 et M12.2) utilise `48 samples` (et `0.02` au lieu de `0.01` natif). La cohérence est totale entre `SHOT_02`, `SHOT_04B` et `SHOT_05` en `1080p` (`48 samples`, `0.02`, `OIDN`, `AgX - Medium High Contrast`).
3. **Écart `PNG 8-bit` vs dithering/grain anti-banding :** en Mission 12 (`FFmpeg`), un léger grain temporel (`noise=alls=1:allf=t`) était appliqué au compositing final pour prévenir le *color banding* `8-bit` sur les dégradés clairs `#EAE4DC` et sombres `#16181C` ; en Mission 12.1 et 12.2, les extraits `1080p` ont été vérifiés sans ce filtre `noise`. **Action recommandée avant Mission 13 :** trancher explicitement l'activation uniforme du micro-grain anti-banding en `8-bit` (ou tester `PNG 16-bit` si nécessaire sur les dégradés).
4. **Scènes `SHOT_01` et `SHOT_03` inexistantes à ce stade :** seuls `SHOT_02`, `SHOT_04B` et `SHOT_05` disposent aujourd'hui de scènes Blender préparées et auditées.
5. **Différence d'emplacement de `02_generate_2d_1080p.py` vs `03_qa_verify_batch.py` :** `03_qa_verify_batch.py` a vérifié les 12 PNG `SHOT_04B` avec les calques `SVG_2D_1080p` issus de `Mission 12.1` (cohérence `1920x1080 RGBA` préservée).
