# 00 — Protocole de production pilote : Mission 12 (LookDev Final & Pilote)

**Projet :** NOVA ONE (`Threshold of Silence`, DA *Sculpted Acoustic Studio* `VALIDÉ`)  
**Architecture de référence :** Hybride (`Blender EEVEE` préviz → `Blender Cycles Metal` master par lots → `SVG + rsvg-convert` → `FFmpeg` compositing / audio `-14 LUFS` / `libx264 CRF 18` → `ffprobe` + QA visuelle).  
**Matériel cible :** MacBook Air `Apple M1` (`8 Go` RAM unifiée, fanless).

---

## 1. Périmètre strict du pilote (non-production complète)

- **Plans pilotes testés (`18 frames` = `0,75 s` chacun @ `24 fps`, soit `54 frames` = `2,25 s` au total) :**
  - **`SHOT_02` (`18 f`) :** Titane argent chaud satiné, lecture de la double facette continue `v006 B`, *Light Sweep* calibré sous `AgX`, arc caméra `8°` + push-in `+6 %` sur fond `#16181C`.
  - **`SHOT_04B` (`18 f`) :** Duo `v006 Variant B` (sans boîtier), *DoF `f/2.8`* et *rack focus* animé arrière → avant, export RGBA pour compositing `#EAE4DC` + fines ondes SVG.
  - **`SHOT_05` (`18 f`) :** Stratégie `Sol. 1 + Sol. 2` (*Negative Fill* + éclairage latéral + `Shadow Catcher` Cycles) compositée sur `#EAE4DC` avec *Hard Masking*, onde cuivre recalée autour de la tête acoustique et `NOVA ONE.` (sans sous-titre).
- **Résolutions testées :**
  - Préviz `EEVEE` : `960 × 540` (`32` samples).
  - Master pilote `Cycles Metal` : `1280 × 720` (`36` samples adaptatifs + OIDN) **+ 1 image héroïque `1920 × 1080` (`48` samples) par plan** (`3` images `1080p`).
  - **Interdit :** aucun rendu des `312` frames complètes en `1080p`.

---

## 2. Conventions de nommage et d'exécution

- **Scènes autonomes (`Scenes/`) :** `NOVA_ONE_SHOT_02.blend`, `NOVA_ONE_SHOT_04B.blend`, `NOVA_ONE_SHOT_05.blend` (dérivées en lecture seule de `NOVA_ONE_v006_Variant_B.blend`).
- **Rendus séquentiels :** `SHOT_XX_f000.png` .. `SHOT_XX_f017.png` (`%03d`, base `0`).
- **Exécution séquentielle stricte (contrainte M1 fanless 8 Go) :**
  1. Un seul processus Blender à la fois (`BypassSandbox: true` uniquement pour `Blender -b`).
  2. Prévisualisation `EEVEE 540p` d'abord, puis **porte de validation visuelle** avant de lancer les 3 lots `Cycles 720p`.
  3. Aucune suppression de fichiers intermédiaires avant vérification complète des exports finaux et des planches QA.

---

## 3. Chaîne en 9 étapes

1. `01_prepare_scenes.py` $\to$ génération des 3 `.blend` animés LookDev.
2. `02_render_shot.py --engine EEVEE --res 540p` $\to$ préviz rapide + métriques.
3. Inspection visuelle EEVEE (cadrages, *rack focus*, exposition `AgX`).
4. `02_render_shot.py --engine CYCLES --res 720p --hero1080` (3 lots séparés).
5. `03_generate_svg_2d.py` $\to$ ondes 2D & typo `NOVA ONE.` RGBA via `rsvg-convert`.
6. `04_compose_export_qa.py` $\to$ compositing `FFmpeg filter_complex` sur `#EAE4DC` / `#16181C`.
7. Mixage piste audio `48 kHz` (`loudnorm -14 LUFS`, `TP <= -1,5 dBTP`).
8. Export `libx264 CRF 18` (`Pilot_EEVEE_Preview_540p_24fps.mp4`, `Pilot_Cycles_Master_720p_24fps.mp4`, `Comparison_EEVEE_vs_Cycles_720p_24fps.mp4`).
9. Contrôle `ffprobe` + 3 planches QA visuelles inspectées avant rapport Go/No-Go.
