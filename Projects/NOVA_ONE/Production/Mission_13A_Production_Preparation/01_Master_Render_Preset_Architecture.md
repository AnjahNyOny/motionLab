# 01 — Architecture du Preset Maître de Rendu NOVA ONE

**Date :** 2026-12-02  
**Mission :** 13A — Préparation du pipeline de production NOVA ONE  
**Statut technique :** **`VALIDÉ`** (architecture testée, auditée et reproduite sur `Blender 5.1.0`)  
**Statut artistique LookDev :** **`NON CERTIFIÉ`** (validation humaine requise)

---

## 1. Problème résolu (hérité de la Mission 12.2)

L'audit [`02_Render_Configuration_Audit.md`](../Mission_12_2_Final_Validation/02_Render_Configuration_Audit.md) avait montré que les fichiers `.blend` de la Mission 12 conservaient les paramètres hérités du modèle Greybox (`32 samples`, `use_denoising = False`, `look = "None"`, `film_transparent = False`, `is_shadow_catcher = False`), tandis que les paramètres réels (`48 samples`, `OPENIMAGEDENOISE`, `AgX - Medium High Contrast`, transparence, *Shadow Catcher*) étaient injectés séparément au runtime dans chaque script.

Pour éliminer cette dérive, la Mission 13A met en place une **source de vérité unique** associée à un **module Python partagé** et à des **scènes de production distinctes** (les scènes sources M12/M12.1/M12.2 et `NOVA_ONE_v006_Variant_B.blend` restent strictement intactes en lecture seule).

---

## 2. Structure retenue (2 composants centraux)

| Composant | Chemin | Rôle exact |
|---|---|---|
| **Configuration déclarative unique** | [`Config/master_render_preset.json`](./Config/master_render_preset.json) | Source de vérité JSON unique (`schema_version = "1.0.0"`, `blender_target_version = "5.1.0"`). Centralise tous les paramètres globaux, les 3 profils de rendu et les overrides par plan. |
| **Bibliothèque partagée** | [`Scripts/render_preset_lib.py`](./Scripts/render_preset_lib.py) | Module importé par **tous** les scripts de construction, d'audit, de rendu, de génération 2D, d'assemblage FFmpeg et de QA. |

### 2.1 Paramètres globaux centralisés (`global`)
- **Cadence & durée :** `24 fps` (`fps_base = 1.0`), `312` frames (`13,00 s`), `16:9`.
- **Colorimétrie :** `display_device = "sRGB"`, `view_transform = "AgX"`, `look = "AgX - Medium High Contrast"`, `exposure = 0.0`, `gamma = 1.0`.
- **Sortie image :** `PNG`, `color_depth = "8"`.
- **Cycles Metal :** `device = "GPU"`, `compute_device_type = "METAL"`, `samples = 48`, `use_adaptive_sampling = true`, `adaptive_threshold = 0.02`, `use_denoising = true`, `denoiser = "OPENIMAGEDENOISE"`, `max_bounces = 4`, `diffuse_bounces = 2`, `glossy_bounces = 2`.
- **EEVEE (préviz) :** détection dynamique `BLENDER_EEVEE_NEXT` / `BLENDER_EEVEE` (`BLENDER_EEVEE` sur `5.1.0`), `taa_render_samples = 32`, `use_raytracing = true`, `use_shadows = true`.
- **Compositing & Export :** `#16181C` (sombre), `#EAE4DC` (pierre claire), `#C98A54` (cuivre), `#C4BCB0` (onde pierre), `#1A1C20` (encre typo), `libx264 CRF 18 preset medium yuv420p`, `aac 192k 48000 Hz stéréo`, cible `-14,0 LUFS` (pic `<= -1,0 dBFS`), et état explicite du micro-grain anti-banding (`anti_banding_grain_cycles_1080p = false`, statut `NON CERTIFIÉ`).

### 2.2 Profils de rendu (`profiles`)

| Profil | Moteur | Résolution | Samples | Usage |
|---|---|---|---:|---|
| **`master_cycles_1080p`** *(écrit dans les `.blend`)* | `CYCLES` (`METAL`) | `1920×1080` (`100 %`) | `48` | Profil maître cible pour la production finale (`baked_default = true`). |
| **`preview_eevee_540p`** | `BLENDER_EEVEE` | `960×540` (`100 %`) | `32` | Prévisualisation complète des `312` frames. |
| **`legacy_cycles_720p`** | `CYCLES` (`METAL`) | `1280×720` (`100 %`) | `36` | Reproductibilité du pilote Mission 12. |

---

## 3. Séparation Globaux vs Spécifiques par plan & Correspondance temporelle

Chaque plan (`SHOT_01` à `SHOT_05`) conserve ses spécificités uniquement dans `shots.<SHOT_ID>` du JSON :
- **Correspondance explicite Local ↔ Global :** chaque scène `.blend` de production conserve une plage locale `0 .. frame_count - 1` (afin de ne pas décaler inutilement les courbes d'animation existantes), avec un `global_offset` explicite vers les indices éditoriaux du storyboard (`f000..f311`). Tous les fichiers PNG produits par les scripts de rendu et de 2D portent l'indice **global** (`<SHOT>_f<global:03d>.png`).
- **Transparence & *Shadow Catcher* par profil (`per_profile_overrides`) :**
  - `SHOT_01` (`f000–f059`, `local 0..59`) : `RGB` opaque (`film_transparent = False`) sur monde `#16181C`.
  - `SHOT_02` (`f060–f119`, `local 0..59`) : `RGB` opaque (`film_transparent = False`) sur monde `#16181C`.
  - `SHOT_03` (`f120–f191`, `local 0..71`) : `RGBA` transparent (`film_transparent = True`) en `CYCLES` **et** `EEVEE`, afin de placer les 3 ondes 2D et `Sound, sculpted.` derrière le duo sur fond exact `#EAE4DC`.
  - `SHOT_04B` (`f192–f251`, `local 0..59`) : `RGBA` transparent (`film_transparent = True`) en `CYCLES` **et** `EEVEE`.
  - `SHOT_05` (`f252–f311`, `local 0..59`) : `RGBA` transparent + `Shadow_Floor.is_shadow_catcher = True` en `CYCLES` ; `RGB` opaque + `Shadow_Floor.is_shadow_catcher = False` en `EEVEE` préviz (sol pierre visible pour juger l'ombre de contact).

---

## 4. Mécanisme de double verrouillage et détection d'écarts

1. **Verrou 1 (à l'enregistrement des `.blend`) :** [`Scripts/01_build_production_scenes.py`](./Scripts/01_build_production_scenes.py) applique `apply_preset_to_scene(scene, shot_id, "master_cycles_1080p")` puis exécute `verify_scene_against_preset(..., strict=True)` **avant** `save_as_mainfile`. Les 5 `.blend` de production contiennent donc nativement la configuration maître exacte.
2. **Verrou 2 (au runtime avant chaque rendu) :** [`Scripts/05_render_eevee_preview.py`](./Scripts/05_render_eevee_preview.py) applique le profil demandé et exécute `verify_scene_against_preset(..., strict=True)` **avant la frame 0**. Toute dérive (résolution, samples, OIDN, AgX, look, transparence, *Shadow Catcher*, matériaux, visibilité `L`/`R`) lève une `RuntimeError` bloquante.
