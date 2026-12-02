# Rapport d'Intégration Contrôlée — Mission 13A-R4

**Date :** 2026-12-02  
**Périmètre autorisé :** Intégration isolée des 8 arbitrages artistiques (`D1`–`D8`) et des 2 arbitrages éditoriaux validés par l'utilisateur, 2 micro-contrôles `Cycles Metal 1080p` (`SHOT_02` et `SHOT_05`), prévisualisation complète `312 frames` (`13,00 s` @ `24 fps`) en `EEVEE 540p`, assemblage `FFmpeg` et contrôle qualité complet.  
**Statut technique :** **`VALIDÉ`** (tous les contrôles automatisés et inspections visuelles passés, `all_checks_passed = true`).  
**Statut artistique / LookDev :** **`NON CERTIFIÉ`** *(en attente de revue humaine de la vidéo et des planches R4)*.  
**Intégrité des livrables protégés :** **`13/13` fichiers protégés vérifiés intacts par SHA-256** ([`Metrics/protected_files_integrity_verified.json`](./Metrics/protected_files_integrity_verified.json)) — aucune scène `*_prod.blend`, aucun matériau LookDev v2 partagé, aucun preset maître original, aucune archive (`v004–v007`, `M12*`, `M13A_R2`) ni aucun document persistant (`LAB_STATUS.md`, `AGENTS.md`, `Charte v0.3`, `Guide Maître v1.2`, `Journal v0.8`) n'a été modifié. Aucun rendu `Cycles 1080p` des `312` images et aucune `Mission 13B` n'ont été lancés.

---

## 1. Fichiers créés et emplacement

Répertoire isolé unique : [`Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/`](./)

- **Configuration isolée :**
  - [`Config/master_render_preset_r4.json`](./Config/master_render_preset_r4.json) (`schema_version = 2.0.0-r4`)
- **Scripts :**
  - [`Scripts/render_preset_lib_r4.py`](./Scripts/render_preset_lib_r4.py)
  - [`Scripts/01_build_r4_scenes.py`](./Scripts/01_build_r4_scenes.py)
  - [`Scripts/02_micro_controls_cycles_1080p.py`](./Scripts/02_micro_controls_cycles_1080p.py)
  - [`Scripts/02b_evaluate_micro_controls.py`](./Scripts/02b_evaluate_micro_controls.py)
  - [`Scripts/03_audit_r4_scenes.py`](./Scripts/03_audit_r4_scenes.py)
  - [`Scripts/04_generate_2d_layers_r4.py`](./Scripts/04_generate_2d_layers_r4.py)
  - [`Scripts/05_render_eevee_preview_r4.py`](./Scripts/05_render_eevee_preview_r4.py)
  - [`Scripts/06_assemble_r4_312f.py`](./Scripts/06_assemble_r4_312f.py)
  - [`Scripts/07_qa_and_boards_r4.py`](./Scripts/07_qa_and_boards_r4.py)
- **Scènes Blender isolées (`5` scènes `*_r4.blend`, profil `master_cycles_1080p` écrit nativement) :**
  - [`Scenes/NOVA_ONE_SHOT_01_r4.blend`](./Scenes/NOVA_ONE_SHOT_01_r4.blend) (`local 0..59` $\leftrightarrow$ `global f000..f059`)
  - [`Scenes/NOVA_ONE_SHOT_02_r4.blend`](./Scenes/NOVA_ONE_SHOT_02_r4.blend) (`local 0..59` $\leftrightarrow$ `global f060..f119`)
  - [`Scenes/NOVA_ONE_SHOT_03_r4.blend`](./Scenes/NOVA_ONE_SHOT_03_r4.blend) (`local 0..71` $\leftrightarrow$ `global f120..f191`)
  - [`Scenes/NOVA_ONE_SHOT_04B_r4.blend`](./Scenes/NOVA_ONE_SHOT_04B_r4.blend) (`local 0..59` $\leftrightarrow$ `global f192..f251`)
  - [`Scenes/NOVA_ONE_SHOT_05_r4.blend`](./Scenes/NOVA_ONE_SHOT_05_r4.blend) (`local 0..59` $\leftrightarrow$ `global f252..f311`)
- **Rendus, calques 2D et vidéo :**
  - `Renders/Micro_Controls_Cycles_1080p/` (`SHOT_02_r4_cycles_1080p_f090.png`, `SHOT_05_r4_cycles_1080p_f285.png`, `SHOT_05_r4_cycles_1080p_f285_faded.png`, masques binaires de contrôle)
  - `Renders/Preview_EEVEE_540p/SHOT_{01,02,03,04B,05}/` (`312` PNG `960×540 RGBA`)
  - `SVG_2D/540p/` (`404` PNG : `312` overlays `2D` + `72` frames `SHOT_03_aperture` + `20` masques/lames `Transition_A1`)
  - [`Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4`](./Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4)
- **Planches de revue humaine (`5` planches PNG) :**
  - [`Boards/Board_R4_01_MicroControl_SHOT02_Silicone_1080p.png`](./Boards/Board_R4_01_MicroControl_SHOT02_Silicone_1080p.png)
  - [`Boards/Board_R4_02_MicroControl_SHOT05_ShadowFloor_1080p.png`](./Boards/Board_R4_02_MicroControl_SHOT05_ShadowFloor_1080p.png)
  - [`Boards/Board_R4_03_Transitions_A2_A1_FromMP4.png`](./Boards/Board_R4_03_Transitions_A2_A1_FromMP4.png)
  - [`Boards/Board_R4_04_Global_Contact_Sheet_312f.png`](./Boards/Board_R4_04_Global_Contact_Sheet_312f.png)
  - [`Boards/Board_R4_05_BeforeAfter_M13A_vs_R4.png`](./Boards/Board_R4_05_BeforeAfter_M13A_vs_R4.png)
- **Métriques & Audits JSON :**
  - `Metrics/{protected_files_sha256_before,protected_files_integrity_verified,r4_scenes_audit,micro_controls_render_metrics,micro_controls_evaluation,svg_2d_540p_r4_metrics,render_preview_eevee_540p_SHOT_*,assembly_preview_eevee_540p_r4_metrics,qa_full_312f_r4_report}.json`

---

## 2. Modifications intégrées (dans des copies isolées uniquement)

| Arbitrage | Intégration exacte dans R4 | Où |
|---|---|---|
| **D1** | *Direct Split-Wipe* continu `f247–f256` (`ease_in_out_cubic`, lame `#16181C` `14 px` + filet `#C98A54` `2 px` @ `540p`, maintien `SHOT_04B f251` / `SHOT_05 f252` sous le volet) | `04_generate_2d_layers_r4.py`, `06_assemble_r4_312f.py` |
| **D2** | *Acoustic Aperture Reveal* : contraction anneau `SHOT_02` `0,320 H → 0,165 H` (`f116–f119`), ouverture radiale douce `#0B0C0F → #EAE4DC` `0,165 H → 1,250 H` (`f120–f123`) raccordée à l'onde `0,165 H` de `SHOT_03` | `04_generate_2d_layers_r4.py`, `06_assemble_r4_312f.py` |
| **D3** | `SHOT_01` & `SHOT_02` en `film_transparent = True`, `RGBA` (`CYCLES` et `EEVEE`), monde Blender conservé à `#16181C` (`0,55`), compositing FFmpeg sur `#0B0C0F` `(11, 12, 15)` en `rgb24` | `master_render_preset_r4.json`, `06_assemble_r4_312f.py` |
| **D4** | `SHOT_04B` DoF à **`f/9.0`**, cibles `focus_distance` recalées sur les têtes acoustiques (`[-16.5, -2.0, 28.0]` et `[16.5, -2.0, 28.0]` mm) | `master_render_preset_r4.json`, `01_build_r4_scenes.py` |
| **D5** | `world_strength = 0,62` homogène sur `SHOT_03`, `SHOT_04B` et `SHOT_05` (`L_Spec_Strip` + `NegFill ±95 mm` sur `03`, `NegFill_Right 160 mm` sur `04B`, `NegFill_Right 180 mm` + `L_Key_Lateral 0,42 W` `58°` sur `05`) | `master_render_preset_r4.json`, `01_build_r4_scenes.py` |
| **D6** | Palette **`D1_sober`** (`#C98A54` + `#B5ABA0` / `#7A726A`), déphasage `+5 f`, enveloppe douce en cloche, `RGBA` plaçant `100 %` des ondes **derrière** le produit sur `5/5` plans | `04_generate_2d_layers_r4.py`, `06_assemble_r4_312f.py` |
| **D7** | Correction lumière locale sur `SHOT_02` uniquement (`L_Strip_Sweep 0,17 W` `28°` visant `(22, -1, 23.5)` mm, `L_Soft_Fill 0,015 W`, `L_Rim_Copper 0,16 W`, gobo doux `Flag_Tip_Shield` `48×56 mm` sans rayon caméra/glossy). **`DA_Smoked_Silicone_v2` 100 % inchangé.** | `01_build_r4_scenes.py` |
| **D8** | `Shadow_Floor` restauré à `1200×1200 mm` ; en `EEVEE` `hide_render = True` (zéro horizon) ; en `Cycles` `is_shadow_catcher = True` + fondu cosinus alpha `FFmpeg` `0,445 W → 0,500 W` (`854,4 → 960 px`) | `01_build_r4_scenes.py`, `02b_evaluate_micro_controls.py`, `06_assemble_r4_312f.py` |
| **C1** | `SHOT_01` éveil 2 temps validé R2 (`L_Profile_Rim 0,042 → 0,28 W` `f00–f18`, `L_Profile_Key 0,008 → 0,145 W` `f00–f26`, `L_Profile_Fill 0 → 0,040 W` `f00–f26`) | `01_build_r4_scenes.py` |
| **Éditorial** | `Sound, sculpted.` conservé sur `SHOT_03` (`f134–f154`), `NOVA ONE.` sans sous-titre sur `SHOT_05`, `anti_banding_grain_cycles_1080p = false` (reporté) | `master_render_preset_r4.json`, `04_generate_2d_layers_r4.py` |

L'audit croisé ([`Metrics/r4_scenes_audit.json`](./Metrics/r4_scenes_audit.json)) confirme **`all_passed = true`**, **`materials_identical_to_m13a = true`** (vérification nœud par nœud contre `SHOT_02_prod.blend`) et `312` frames continues.

---

## 3. Résultats des deux micro-contrôles `Cycles Metal 1080p`

1. **Micro-contrôle #1 (`SHOT_02 f090` — `D7` + `D3`, [`Board_R4_01`](./Boards/Board_R4_01_MicroControl_SHOT02_Silicone_1080p.png)) :**
   - *Passe de calibrage :* la première tentative (`Flag_Tip_Shield` `18×22 mm` trop proche de l'embout) ne réduisait la luminance moyenne de l'embout que de `195,41` (R2) à `187,75` ; après ajustement unique du gobo doux à mi-chemin (`48×56 mm`) et recalage `L_Strip_Sweep` (`0,17 W`, `28°` vers le corps titane) + `L_Soft_Fill` (`0,015 W`), le rendu `Cycles 1080p` (`9,929 s`, `RSS 2 246,11 Mo`, `thermalState = 0 nominal`) atteint :
   - **Embout silicone (`63 519 px` exacts) :** `mean = 170,13` (contre `190,81` M13A Ref et `195,41` R2), `median = 189,33` (vs `220,11` R2), `p90 = 216,11` (vs `237,0` R2), sans aucune ombre dure ni bord artificiel.
   - **Corps titane (`184 954 px`) :** `mean = 140,03` (vs `132,40` Ref), `p90 = 207,63`, reflet satiné et micro-grain préservés.
   - **Fond `#0B0C0F` :** `bg_0B0C0F_max_err = 0`. Verdict : **`D7_pass = true`** (`VALIDÉ` techniquement).
2. **Micro-contrôle #2 (`SHOT_05 f285` — `D8`, [`Board_R4_02`](./Boards/Board_R4_02_MicroControl_SHOT05_ShadowFloor_1080p.png)) :**
   - Rendu `Cycles 1080p` `Shadow_Floor 1200×1200 mm` `RGBA` en `31,933 s` (`RSS 2 246,11 Mo`, `thermalState = 0 nominal`).
   - **Zéro rognage produit :** bord droit de l'écouteur à `x_max = 837 px` (`43,59 % W`), début du fondu cosinus à `x0 = 854,4 px` (`44,5 % W`) $\to$ **`earbud_clipped_px = 0`**.
   - **Zone `NOVA ONE.` (`x >= 960 px`) :** `max_alpha` réduit de `115` (brut `1200 mm`) à **`0`** après fondu `FFmpeg`, `bg_pure_EAE4DC_max_err = 0`, zéro coupure rectangulaire.
   - **Ombre de contact sous tige (`x < 854 px`) :** intégralement préservée (`contact_shadow_max_alpha = 255` produit / ombre douce sous l'embout et la tige). Verdict : **`D8_pass = true`** (`VALIDÉ` techniquement).

---

## 4. Résultat de la prévisualisation complète (`312 frames` `EEVEE 540p`)

- **Rendus Blender `EEVEE 540p` (`32` samples, `RGBA`, 5 lancements isolés séquentiels, `0` erreur) :**
  - `SHOT_01` (`60 f`) : `28,088 s` (`0,468 s/f`), `RSS = 357,38 Mo`, `thermalState = nominal`
  - `SHOT_02` (`60 f`) : `28,662 s` (`0,478 s/f`), `RSS = 360,30 Mo`, `thermalState = nominal`
  - `SHOT_03` (`72 f`) : `33,261 s` (`0,462 s/f`), `RSS = 373,44 Mo`, `thermalState = nominal`
  - `SHOT_04B` (`60 f`) : `43,417 s` (`0,724 s/f`), `RSS = 369,64 Mo`, `thermalState = nominal`
  - `SHOT_05` (`60 f`) : `29,343 s` (`0,489 s/f`), `RSS = 357,17 Mo`, `thermalState = nominal`
  - **Total :** `162,771 s` de rendu pur (`163,273 s` murales), **`RSS max = 373,44 Mo`**, `thermalState = 0 (nominal)` constant.
- **Assemblage `FFmpeg` (`1,093 s`) & `ffprobe` ([`NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4`](./Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4)) :**
  - `658 905` octets, `960×540`, `24/1 fps`, `312/312` frames exactes (`13,000000 s`), `h264 / yuv420p`, `aac 48000 Hz` stéréo.
  - **Audio provisoire (normalisation `loudnorm` 2 passes) :** **`-14,0 LUFS`**, pic **`-4,0 dBFS`**, transitoires à `5,00 s`, `8,25 s`, `10,50 s`.

---

## 5. Résultats des contrôles qualité (`07_qa_and_boards_r4.py`)

Extrait de [`Metrics/qa_full_312f_r4_report.json`](./Metrics/qa_full_312f_r4_report.json) : **`all_checks_passed = true`**

- **Intégrité PNG 3D & 2D :** `312/312` PNG 3D `RGBA` `960×540` (`0` manquant, `0` corrompu, `0` image vide), `404/404` PNG 2D conformes, `continuity_anomalies = []` sur `5/5` plans.
- **`A1` (*Direct Split-Wipe*, `f240–f260` sur MP4) :** `max_dark_curtain_pct = 1,4 %` (`0` image noire, vs `99,58 %` en M13A).
- **`A2` (*Acoustic Aperture Reveal*, `f120–f123` sur MP4) :** `f120` coin `lum = 11,63` (`#0B0C0F`), centre `lum = 221,25` (`#EAE4DC`), plein écran `f123` coin `lum = 229,0`.
- **`D3` (Fond `#0B0C0F` sur MP4) :** `max_err = 1` sur `SHOT_01 f000` et `SHOT_02 f090` (tolérance `yuv420p` respectée).
- **`D6` (Occlusion des ondes `2D`) :** `0 px` visible devant le produit sur les `5` plans (`f042, f119, f156, f228, f285`).
- **`SHOT_05` (`EEVEE` préviz) :** `zero_horizon_std = 0,0` (`bg_err = 1`), `f285_logo_min_rgb = 18` (`NOVA ONE.` plein noir `#1A1C20`), `motion_f252_f285_mae = 16,817` (glissement caméra actif).
- **Intégrité fichiers protégés (`SHA-256`) :** `13/13` intacts.

---

## 6. Problèmes détectés, résolus et limites restantes

- **Problème détecté & résolu durant R4 :**
  1. *Calibrage du gobo `SHOT_02` (`D7`)* : le premier gobo `18×22 mm` placé à `-18 mm` laissait l'embout à `mean = 187,75` ; l'ajustement à `48×56 mm` à mi-chemin + recentrage de `L_Strip_Sweep` (`0,17 W`, `28°`) a ramené l'embout à `170,13` sans durcir les ombres.
  2. *Paramètre `tpad` dans `06_assemble_r4_312f.py` (`SHOT_05`)* : la première passe utilisait `start_duration=5` (secondes, soit `120` frames) au lieu de `start=5` (frames), figeant `SHOT_05` sur `f252` (détecté à l'inspection visuelle de `Board_R4_05` via le logo `NOVA ONE.` resté gris clair). Corrigé par `start=5` / `stop=5` et vérifié par QA (`s05_logo_min_rgb = 18`, `motion_mae = 16,817`) + ré-inspection des 3 planches.
- **Limites restantes (`NON CERTIFIÉ`) :**
  1. **Validation artistique humaine :** les rendus R4 (`MP4 540p` et `5` planches) restent **`NON CERTIFIÉ`** tant que vous ne les avez pas visionnés et approuvés.
  2. **Rendu final `Cycles Metal 1080p` (`312 frames`) non exécuté :** seuls les 2 micro-contrôles ponctuels `1080p` (`SHOT_02 f090` et `SHOT_05 f285`) ont été rendus en Cycles `1080p` conformément au périmètre R4. En `EEVEE 540p`, les réflexions spéculaires sur `#EAE4DC` restent légèrement plus mates que dans les rendus `Cycles 1080p` (`Board_R4_01`, `Board_R4_02`, `Board_B` R2).
  3. **Éléments reportés avant éventuelle `Mission 13B` :** micro-grain anti-banding `8-bit` (`anti_banding_grain_cycles_1080p = false`) et piste audio définitive (maquette synthétique provisoire `-14,0 LUFS` utilisée en R4).

---

## 7. Recommandation argumentée sur la suite

1. **Revue humaine immédiate (seule étape requise maintenant) :** visionner [`NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4`](./Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4) et les 5 planches (`Board_R4_01` à `Board_R4_05`).
2. **Décision de gouvernance après votre revue :**
   - **Si le résultat R4 est jugé artistiquement acceptable :** **clôturer la phase de préparation/correction artistique du pilote NOVA ONE**, et choisir entre :
     - **(Option A — Recommandée pour verrouiller le livrable pilote)** autoriser explicitement **Mission 13B** (rendu final `Cycles Metal 1080p` des `312` frames en `23` lots courts depuis les scènes `*_r4.blend` et le pipeline `06_assemble_r4_312f.py` déjà compatibles `master_cycles_1080p`, en tranchant au préalable le micro-grain anti-banding `8-bit` et l'audio final), puis capitaliser immédiatement les ressources réutilisables du Lab ; **ou**
     - **(Option B — Priorité stricte capitalisation Lab)** clôturer NOVA ONE sur cette prévisualisation R4 + micro-contrôles `1080p` validés sans engager les `~95–100 min` de calcul `1080p`, puis passer directement à la transformation des scripts/presets/QA en ressources réutilisables du laboratoire et aux tests de polyvalence sur d'autres types de productions.
   - **Mise à jour mémoire persistante (avec votre autorisation distincte) :** actualiser [`LAB_STATUS.md`](../../../../LAB_STATUS.md), [`Journal v0.8`](../../../../Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) (et inscrire la Directive Stratégique durable dans [`AGENTS.md`](../../../../AGENTS.md) / [`Charte v0.3`](../../../../Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.3.md)).
