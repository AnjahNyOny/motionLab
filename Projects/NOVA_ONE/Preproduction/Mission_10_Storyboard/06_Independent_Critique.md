# 06 — Critique indépendante du Storyboard & de l'Animatique

**Rôle :** Directeur Artistique & Réalisateur critique (évaluation interne sans complaisance)  
**Objet :** Évaluation du storyboard *« Threshold of Silence »* (`13,00 s`, 5 plans) et de l'animatique `Animatic_NOVA_ONE_v01_540p_24fps.mp4`.  
**Statut :** Critique interne (`NON CERTIFIÉ` tant que les rendus 3D et le choix humain ne sont pas actés).

---

## 1. Réponses directes aux 7 questions critiques

1. **Est-il suffisamment original ?**
   - *Verdict nuancé :* la structure **Sombre (`0–5 s`) → Clair (`5–13 s`)** par *Match Cut* est efficace et beaucoup plus distinctive qu'un film tout noir ou tout beige, mais **l'ouverture sombre sur profil ortho (`SHOT_01`) + *Light Sweep* (`SHOT_02`)** reste assez classique dans les premières secondes. C'est réellement à `t = 5,00 s` (`SHOT_03`, bascule claire + stéréo + ondes) que le film prend sa vraie personnalité.

2. **Est-il compréhensible en 10 à 15 secondes ?**
   - **Oui.** L'arc en 5 temps (*objet unique → qualité de sculpture → paire stéréo/son → boîtier nomade → nom de marque*) est lisible dès le premier visionnage, même sans le son, et les trois temps de respiration (`0,75 s`, `1,50 s`, `1,67 s`) empêchent la saturation cognitive.

3. **Le produit reste-t-il le sujet principal ?**
   - **Oui, à 100 %.** Même dans `SHOT_03` et `SHOT_05`, les ondes 2D restent de fins filets encadrant les écouteurs, et la typographie occupe une zone dédiée sans jamais recouvrir la géométrie.

4. **Le rythme est-il équilibré ?**
   - **Oui sur le papier et à l'animatique (`2,5 s / 2,5 s / 3,0 s / 2,5 s / 2,5 s`)**, avec une vraie respiration centrale (`1,50 s` sur `SHOT_03`) et finale (`1,67 s` sur `SHOT_05`). *Point de vigilance :* en `SHOT_01` + `SHOT_02` (`5,0 s` au total en dark-key), il faudra veiller lors de l'animation 3D réelle à ce que `SHOT_01` (`2,5 s`) ne paraisse pas trop figé avant le mouvement lumineux de `SHOT_02`.

5. **Existe-t-il des plans inutiles ?**
   - **Aucun plan gratuit, mais `SHOT_04` (boîtier `v007`) est le maillon fragile.** Si `SHOT_04` est maintenu, il prouve que c'est un produit *True Wireless* avec boîtier ; mais si le boîtier lisse `v007` (sans charnière détaillée ni LED) ne tient pas la comparaison esthétique avec `v006 B` lors du LookDev, `SHOT_04` deviendra le seul plan qui tire la qualité perçue vers le bas. Il est donc justement classé *Facultatif / Ajustable*.

6. **La fin est-elle mémorable ?**
   - **Propre et élégante, mais perfectible en contraste.** Sur l'animatique réelle (`Animatic_Contact_Sheet_24fps.png`, `f296`), la composition asymétrique (`NOVA ONE .` à droite) fonctionne très bien, **mais** le contraste entre l'écouteur clair et le fond `#EAE4DC` est trop faible dans la maquette 2D. En 3D réelle, il faudra sculpter des ombres/reflets nets sur le titane argent chaud pour que le packshot claque immédiatement. De plus, la pertinence linguistique de l'accroche anglaise *« Sound, sculpted. »* (`SHOT_03`) et du sous-titre *« Sculpted Acoustic Studio »* (`SHOT_05`) mérite validation humaine (ou suppression du sous-titre de `SHOT_05` pour plus de pureté).

7. **Le résultat peut-il réellement être produit sur notre matériel (`MacBook Air M1 8 Go`) ?**
   - **Oui, de manière réaliste**, à condition de respecter le découpage en **5 lots séparés (`60–72 frames` par lot)**, d'éviter toute simulation lourde et de valider la chaîne 2D/compositing en Mission 11.

---

## 2. Notation critique sur 100

| Critère | Barème | Note | Justification sans complaisance |
|---|---:|---:|---|
| **Originalité narrative** | /15 | **11** | Bascule sombre → clair motivée par le son très efficace, mais les 5 premières secondes restent assez sages. |
| **Clarté en 10–15 s** | /15 | **14** | Arc limpide en 5 plans, zéro confusion, excellente durée (`13,00 s`). |
| **Respect de la Bible DA (*C révisée*)** | /15 | **14** | Fidèle à 100 % à la palette `#16181C`/`#EAE4DC`/`#C98A54`, aux 2 transitions max et à l'absence de faux détails. |
| **Rythme, pauses & synchro audio** | /15 | **12** | Vrais *hang times* (`0,75 s`, `1,50 s`, `1,67 s`) et 3 transitoires bien placés ; reste à prouver en 3D réelle sur `SHOT_01–02`. |
| **Mise en valeur géométrie `v006 B` / gestion `v007`** | /15 | **11** | `v006 B` est parfaitement exploitée (`SHOT_01/02/03/05`), mais `SHOT_04` dépend encore du rendu réel d'un boîtier `v007` lisse et `NON CERTIFIÉ`. |
| **Qualité visuelle de l'animatique produite** | /10 | **7** | Timing, `24 fps`, `Match Cut` et `Hard Masking` vérifiés par `ffprobe` et planche QA ; mais contraste trop faible sur `SHOT_05` et halo d'horizon encore visible sur `SHOT_02`. |
| **Faisabilité sur M1 8 Go & préparation Mission 11** | /15 | **13** | Lots courts `60–72 frames`, zéro SSS/verre inutile, besoins techniques exactement bornés. |
| **TOTAL** | **/100** | **82 / 100** | **Verdict :** Base solide et réaliste pour lancer les benchmarks Mission 11, sous réserve de trancher la question du boîtier `SHOT_04`, le contraste `SHOT_05` en LookDev et le texte typographique. |

---

## 3. Auto-contrôle : Faits observés vs `NON CERTIFIÉ`

- **Observé directement (`VALIDÉ`) :**
  - Extraction réelle des 5 vues Greybox `v006 B` et `v007` dans `Storyboard_Board_16x9.png` et `Animatic_NOVA_ONE_v01_540p_24fps.mp4`.
  - Correction vérifiée sur planche QA de la collision initiale de `SHOT_03` (`f122`), du sens du *Hard Masking* (`f246` → `f256`) et de l'étiquetage timeline.
  - Faiblesse observée sur la maquette 2D : contraste doux/faible de `SHOT_05` sur `#EAE4DC` et halo résiduel autour du sol sur `SHOT_02`.
  - Conformité `ffprobe` du MP4 (`960×540`, `24 fps`, `312 frames`, `13,00 s`, H.264 + AAC stéréo `48 kHz`).
- **Reste `NON CERTIFIÉ` :**
  - Rendu réel Cycles/EEVEE de la double facette continue `v006 B` (`SHOT_02`), de l'animation d'ouverture de `v007` (`SHOT_04`), du détachement métal satiné sur `#EAE4DC` (`SHOT_05`), choix des moteurs (Blender EEVEE/Cycles, outil 2D/typo), et approbation humaine finale du storyboard.
