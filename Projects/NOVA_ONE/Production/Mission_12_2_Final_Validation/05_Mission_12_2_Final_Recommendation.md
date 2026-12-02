# 05 — Recommandation Finale de la Mission 12.2

**Date :** 2026-12-02  
**Objet :** Décision technique finale avant lancement éventuel de la production complète `NOVA ONE` (`312 frames` / `13 s` @ `24 fps`).

---

## 1. Statut de recommandation : **`GO CONDITIONAL`**

Le test continu de **`SHOT_04B` (`12 images` `1080p`, `f03..f14`)** a comblé la dernière lacune technique identifiée après la Mission 12.1 :
- **Couverture `1080p` continue désormais complète sur les 3 plans pilotes :** `SHOT_02` (`6 f`, `9,872 s/f`), `SHOT_04B` (`12 f`, `12,752 s/f`), `SHOT_05` (`12 f`, `27,061 s/f`) — tous exécutés sous `Blender 5.1.0 Cycles Metal` (`48 samples`, OIDN, `AgX - Medium High Contrast`) avec **`0` erreur**, `thermalState = 0 (nominal)` constant et validation QA automatisée à `100 %`.
- **Pourquoi `GO CONDITIONAL` et non `GO` sans réserve :**
  1. **Prérequis technique d'ingénierie avant Mission 13 :** l'audit `.blend` (`02_Render_Configuration_Audit.md`) a révélé que les configurations de production (`48 spp`, OIDN, `AgX - Medium High Contrast`, `film_transparent`, `is_shadow_catcher`) sont injectées au runtime et absentes des `.blend` natifs, et les scènes `SHOT_01` et `SHOT_03` ne sont pas encore préparées.
  2. **Contrainte matérielle M1 (`8 Go` RAM) prouvée :** sur `SHOT_04B` `1080p`, le RSS atteint `2,73 Go` (`2,89 Go` sur `SHOT_05`) et le swap système atteint ponctuellement `4,45 Go` (`f11`), provoquant un micro-pic à `17,5 s/f` (`f10`). La production complète est donc fiable **uniquement sous discipline stricte de lots courts (`12–15 frames`) avec redémarrage Blender et pause de `60 s`**.
  3. **Séparation stricte Technique vs Artistique :** la validation **technique** (`VALIDÉ`) ne préjuge pas de l'approbation **artistique** du LookDev, qui demeure **`NON CERTIFIÉ`** tant que vous ne l'avez pas validée.

---

## 2. Conditions impératives pour passer en `GO` et lancer la Mission 13 (`312 frames`)

### Conditions techniques (à exécuter au tout début de Mission 13)
1. **Centraliser un preset unique de rendu** (`render_preset`) appliqué uniformément aux `5` plans (`SHOT_01..SHOT_05`) pour supprimer toute dérive entre `.blend` et scripts, et trancher l'usage uniforme du léger grain anti-banding (`8-bit` vs `16-bit`).
2. **Préparer et auditer `SHOT_01` et `SHOT_03`** en amont, puis valider **d'abord l'intégralité des `312 frames` en prévisualisation `EEVEE 540p`** (`~3–4 min`) pour vérifier transitions (*Match Cut #1*, *Hard Masking #2*), cadrages et rythme avant tout rendu Cycles.
3. **Exécuter Cycles `1080p` par lots courts séquentiels (`12–15 frames` max)** avec redémarrage du processus Blender entre chaque lot, **pause de `60 s`**, contrôle `03_qa_verify_batch.py` après chaque lot, et fermeture des applications tierces lourdes pendant la session (`~1 h 35 – 1 h 45` estimées).

### Conditions de décision humaine (bloquantes avant démarrage)
1. **Validation artistique du LookDev (`NON CERTIFIÉ` $\to$ `VALIDÉ`)** sur la base des planches Mission 12.1 (`LookDev_Final_SHOT_{02,04B,05}_Board.png`), de [`SHOT_04B_1080p_Continuity_Board.png`](./Boards/SHOT_04B_1080p_Continuity_Board.png) et de l'extrait animé `LookDev_Final_Review_Animated_1080p.mp4`.
2. **Confirmation de la résolution Master** : **`1080p`** intégral (~`1 h 35 – 1 h 45` murales) vs **`720p`** (~`30–35 min` murales).
3. **Confirmation de l'accroche (`Sound, sculpted.`) et des pistes sonores provisoires** pour l'assemblage des `13 s` complètes (mixage final non figé avant montage complet).
