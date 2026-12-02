# 07 — Recommandation Finale de la Mission 13A

**Date :** 2026-12-02  
**Objet :** Bilan complet de préparation du pipeline NOVA ONE (`312 frames`, `13,00 s` @ `24 fps`) avant décision humaine de lancement du rendu final (`Mission 13B`).

---

## Décision recommandée : **`GO CONDITIONAL`**

Le pipeline technique de production bout-en-bout (`preset maître -> 5 scènes .blend -> 2D SVG/rsvg -> rendu par plan -> compositing FFmpeg -> QA automatisée`) est **`VALIDÉ`** techniquement sur les 5 plans et les `312` images en prévisualisation `EEVEE 540p`.

La recommandation reste **`GO CONDITIONAL`** (et non `GO` inconditionnel) pour une raison stricte de gouvernance du Lab : **la certification artistique humaine du LookDev (`NON CERTIFIÉ`), des textes provisoires et des dernières options visuelles demeure requise avant d'engager les ~95–101 minutes de rendu final `Cycles Metal 1080p` (`Mission 13B`).**

---

## 1. Travaux réalisés

1. **Centralisation du preset maître (Objectif A) :** création de [`Config/master_render_preset.json`](./Config/master_render_preset.json) (source de vérité unique) et du module partagé [`Scripts/render_preset_lib.py`](./Scripts/render_preset_lib.py), avec séparation nette des paramètres globaux et spécifiques, double vérification (native dans `.blend` + runtime avant rendu) et preuve de reproductibilité `Cycles 1080p` contre `M12.1` (`MAE = 0.0`, `PSNR = 97,81 dB`).
2. **Préparation de `SHOT_01` (Objectif B) :** création et validation technique de [`Scenes/NOVA_ONE_SHOT_01_prod.blend`](./Scenes/NOVA_ONE_SHOT_01_prod.blend) (`f000–f059`, `ORTHO` profil `+X`, hauteur mesurée `68,7 % H`, éveil lumineux `35 % → 100 %`, 2 fins anneaux 2D concentriques).
3. **Préparation de `SHOT_03` (Objectif C) :** création et validation technique de [`Scenes/NOVA_ONE_SHOT_03_prod.blend`](./Scenes/NOVA_ONE_SHOT_03_prod.blend) (`f120–f191`, `ORTHO` face, duo `v006 B` sans collision `7,372 mm → 26,772 mm`, `film_transparent = True` `RGBA`), avec vérification pixel par pixel du compositing `RGBA` en `Cycles 1080p` (`bg_max_err = 0`, `occluded_max_err = 0`, `dark_halo_pixels = 0`).
4. **Migration & Audit des 5 plans (Objectif D) :** création des 5 scènes autonomes `*_prod.blend`, audit natif + runtime (`0` écart sur les 3 profils), contrôle de continuité `312/312` frames et d'identité stricte des matériaux LookDev v2.
5. **Prévisualisation complète `312 frames` (Objectif E) :** génération de `432` calques 2D `SVG + rsvg-convert` (`540p RGBA`), rendu `EEVEE 540p` des `312` frames (`182,455 s` cumulées, `0` erreur) et assemblage FFmpeg vers [`Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4`](./Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4).
6. **Contrôle qualité complet (Objectif F) :** exécution de [`Scripts/07_qa_verify_sequence.py`](./Scripts/07_qa_verify_sequence.py) (`all_checks_passed = True`) et inspection visuelle de [`Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png`](./Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png) et [`Boards/Mission_13A_Global_Contact_Sheet_312f.png`](./Boards/Mission_13A_Global_Contact_Sheet_312f.png).

---

## 2. Scènes créées (toutes distinctes des archives M12 et de `v006 B`)

- [`Scenes/NOVA_ONE_SHOT_01_prod.blend`](./Scenes/NOVA_ONE_SHOT_01_prod.blend) (`368 678` octets, `local 0..59` $\leftrightarrow$ `global f000..f059`)
- [`Scenes/NOVA_ONE_SHOT_02_prod.blend`](./Scenes/NOVA_ONE_SHOT_02_prod.blend) (`369 987` octets, `local 0..59` $\leftrightarrow$ `global f060..f119`)
- [`Scenes/NOVA_ONE_SHOT_03_prod.blend`](./Scenes/NOVA_ONE_SHOT_03_prod.blend) (`368 515` octets, `local 0..71` $\leftrightarrow$ `global f120..f191`)
- [`Scenes/NOVA_ONE_SHOT_04B_prod.blend`](./Scenes/NOVA_ONE_SHOT_04B_prod.blend) (`368 185` octets, `local 0..59` $\leftrightarrow$ `global f192..f251`)
- [`Scenes/NOVA_ONE_SHOT_05_prod.blend`](./Scenes/NOVA_ONE_SHOT_05_prod.blend) (`369 309` octets, `local 0..59` $\leftrightarrow$ `global f252..f311`)

Toutes les archives historiques (`NOVA_ONE_v006_Variant_B.blend`, `Greybox_v004–v007`, `References`, `Mission_09` à `Mission_12.2`) ont été intégralement préservées sans modification.

---

## 3. Choix d'architecture retenus

- **Source de vérité JSON + module Python unique :** `master_render_preset.json` + `render_preset_lib.py` importé par tous les scripts.
- **Double verrouillage :** paramètres `master_cycles_1080p` enregistrés nativement dans les `.blend` **et** réappliqués/vérifiés au runtime avant tout rendu.
- **Indexation globale éditoriale :** les fichiers rendus (3D et 2D) utilisent directement `f000..f311`, tandis que chaque `.blend` conserve sa plage locale `0..(N-1)` liée par `global_offset`.
- **Compositing `RGBA` pour `SHOT_03` & `SHOT_04B` + *Shadow Catcher* `Cycles` pour `SHOT_05` :** garantit les ondes 2D derrière les écouteurs et la pureté `#EAE4DC` (`234, 228, 220`).

---

## 4. Problèmes rencontrés et résolus

1. **Arrondi YUV `±1` sur `#EAE4DC` en `FFmpeg` :** `lavfi color=c=0xEAE4DC` produisait un écart maximal de `1` sur le fond de `SHOT_03` $\to$ résolu en forçant `format=rgb24` et `overlay=...:format=rgb` (`bg_exact_EAE4DC_max_err = 0`).
2. **Détection du centre de tête `SHOT_01` sur fond sombre `AgX` :** l'écart entre `#16181C` et le rendu réel `AgX` biaisait le seuil initial $\to$ corrigé en prenant le pixel de fond réel `arr01[4, 4]` comme référence (`68,7 % H`, anneaux recentrés à `(0.504, 0.302)`).
3. **Normalisation `loudnorm` en une passe (`-13,3 LUFS`) :** hors tolérance QA `±0,5 LUFS` $\to$ passage en **`loudnorm` deux passes (`linear=true`)**, atteignant **`-14,0 LUFS`** (pic `-4,0 dBFS`).
4. **Contraste des libellés sur la planche de contact claire :** ajout d'un cartouche sombre sous les timestamps dans `07_qa_verify_sequence.py`.

---

## 5. Résultats QA (synthèse)

- **Audit preset (`02_audit_scenes_and_presets.py`) :** `5/5` scènes `PASS` sur les 3 profils (`0` écart), `312` frames continues, matériaux identiques, `SHOT_03` sans collision.
- **Contrôles intermédiaires (`03_verify_reproducibility_and_controls.py`) :** reproductibilité `SHOT_02 f009 1080p` à `PSNR = 97,81 dB` ; `SHOT_03` `Cycles 1080p RGBA` `f156` à `0` erreur de fond, `0` erreur d'occlusion, `0` halo sombre.
- **Prévisualisation complète `312 f` (`07_qa_verify_sequence.py`) :** `all_checks_passed = True`, `312/312` PNG 3D, `432/432` PNG 2D `RGBA`, `ffprobe` (`960×540`, `24/1 fps`, `312/312`, `13,0 s`, `h264/yuv420p`, `aac 48000 Hz`, `-14,0 LUFS`).

---

## 6. Limites restantes (`NON CERTIFIÉ`)

1. **Certification artistique humaine du LookDev :** les rendus `SHOT_01` et `SHOT_03` (comme ceux de `SHOT_02`, `SHOT_04B` et `SHOT_05`) restent **`NON CERTIFIÉ`** sur le plan esthétique tant que vous n'avez pas validé la préviz vidéo et les planches.
2. **Rendu `Cycles Metal 1080p` complet non encore lancé :** conformément aux consignes, seuls `1` frame de reproductibilité (`SHOT_02 f009`) et `1` frame de contrôle RGBA (`SHOT_03 f156`, `9,079 s`) ont été rendues en `Cycles 1080p`. Les `312` images finales relèvent de la Mission 13B (`~23` lots courts `12–15 f` avec pauses `60 s`, `~1 h 35 – 1 h 45` estimées).
3. **Micro-grain anti-banding `8-bit` (`anti_banding_grain_cycles_1080p`) :** actuellement `false` dans `master_render_preset.json` (comme en M12.1/M12.2) ; son activation uniforme ou non reste à trancher.
4. **Texte et audio provisoires :** l'accroche `Sound, sculpted.` (`SHOT_03`) et la piste musicale synthétique (`build_13s_audio`) restent des maquettes provisoires.

---

## 7. Décisions humaines attendues avant Mission 13B

1. **Validation de la prévisualisation complète :** visionner [`Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4`](./Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4) et [`Boards/Mission_13A_Global_Contact_Sheet_312f.png`](./Boards/Mission_13A_Global_Contact_Sheet_312f.png) et confirmer rythme, cadrages (`SHOT_01`, `SHOT_03`) et transitions (*Match Cut #1*, *Hard Masking #2*).
2. **Certification LookDev (`NON CERTIFIÉ` $\to$ `VALIDÉ`) :** approuver les rendus `1080p` (`M12.1`, `M12.2` + `SHOT_03_RGBA_Compositing_Control.png`).
3. **Arbitrage `anti_banding_grain_cycles_1080p` :** laisser `false` ou activer un léger grain temporel (`noise=alls=1:allf=t`) lors de l'assemblage `1080p`.
4. **Validation finale de l'accroche `Sound, sculpted.` et de la piste audio** (conserver la maquette ou fournir une piste finale), puis **autorisation explicite de lancer la Mission 13B** (production finale `Cycles Metal 1080p` par lots de `12–15` frames).
