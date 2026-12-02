# 07 — Raffinement, Consolidation et Validation du Storyboard (Mission 10.1)

**Projet :** NOVA ONE — *Cinematic Product Reveal* (`Threshold of Silence`)  
**Planche visuelle comparative associée :** [`Visuals/Refinement_Board_SHOT04_SHOT05.png`](./Visuals/Refinement_Board_SHOT04_SHOT05.png)  
**Documents consolidés (préservés intacts) :** [`01`](./01_Narrative_Concepts.md) à [`06`](./06_Independent_Critique.md), [`Storyboard_Board_16x9.png`](./Visuals/Storyboard_Board_16x9.png), [`Animatic_NOVA_ONE_v01_540p_24fps.mp4`](./Animatic/Animatic_NOVA_ONE_v01_540p_24fps.mp4).  
**Statut :** Référence de travail consolidée (`PROPOSÉ` — en attente de validation humaine finale avant Mission 11).

---

## 0. Décisions de travail actées comme référence provisoire

| Paramètre | Valeur de référence de travail | Statut |
|---|---|---|
| **Concept narratif** | Proposition 1 — *Threshold of Silence* (`5` plans) | `PROPOSÉ` (réf. travail) |
| **Durée totale** | **`13,00 s`** (`312 frames` exactes, `f000–f311`) | `PROPOSÉ` (réf. travail) |
| **Format maître** | **`16:9`** (`960×540` animatique / `1920×1080` pilote cible) | `PROPOSÉ` (réf. travail) |
| **Cadence** | **`24 fps`** | `PROPOSÉ` (réf. travail) |
| **Direction Artistique** | **C révisée — *« Sculpted Acoustic Studio »*** | **`VALIDÉ`** (Mission 09) |
| **`SHOT_04`** | Facultatif — **Variante 4A** (boîtier `v007`) ou **Variante 4B** (sans boîtier, duo `v006 B`) | `PROPOSÉ` (à arbitrer) |
| **Accroche `SHOT_03`** | `Sound, sculpted.` | **Provisoire** (`À VALIDER`) |
| **Sous-titre final `SHOT_05`** | Emplacement sous-titre *(actuellement `Sculpted Acoustic Studio` sur l'animatique `v01`)* | **Provisoire** (`À VALIDER`) |

---

## 1. Correction de `SHOT_05` — Étude de séparation visuelle sur fond pierre claire (`#EAE4DC`)

Lors de l'inspection de l'animatique `v01` (`f256`, `f296`), l'écouteur titane argent chaud de `v006 B` présentait un contraste trop faible contre le fond pierre claire `#EAE4DC`. Sans changer la palette validée ni inventer de matière ou de détail géométrique, trois solutions sont comparées ci-dessous (voir rangée 2 de [`Refinement_Board_SHOT04_SHOT05.png`](./Visuals/Refinement_Board_SHOT04_SHOT05.png)) :

| Solution | Principe optique / technique | Fidélité Bible DA | Avantages | Inconvénients / Risques | Coût M1 (8 Go) |
|---|---|---|---|---|---|
| **Sol. 1 — Éclairage latéral + *Negative Fill*** *(drapeaux noirs)* | Key light directionnelle à gauche/avant (`40°`) + absorbeur noir (*negative fill*) à droite/arrière pour créer un gradient tonal sombre interne sur le flanc du titane et de l'embout gris fumé | **100 %** (fond `#EAE4DC` pur préservé) | Détache immédiatement l'arête droite et la double facette par vrai modelé 3D métallique sans truquer le fond | Exige un réglage précis d'angle de drapeaux noirs pour ne pas salir le métal en gris terne | **Très faible** (géométrie simple de plans noirs invisibles caméra) |
| **Sol. 2 — Ombre de contact douce + séparation tonale** | Pose de l'écouteur (ou léger survol très proche) sur un sol `#EAE4DC` *Shadow Catcher* créant une ombre elliptique douce ancrée sous l'embout et la tige + séparation de valeur sur l'embout | **100 %** | Donne du poids physique immédiat au produit (évite l'effet « sticker flottant ») et ancre le bas de silhouette | L'ombre seule ne détache pas le haut de la tête acoustique si l'éclairage reste trop frontal | **Faible** (un plan *Shadow Catcher* simple) |
| **Sol. 3 — Variation légère de luminosité du fond (`-4 %` à `-5 %`)** | Doux vignettage/dégradé local du cyclorama passant de `#EAE4DC` (sous `NOVA ONE`) à `#DDD6CC` derrière l'écouteur à gauche | **95 %** (reste dans la teinte pierre chaude) | Améliore mécaniquement le contraste du bord gauche très clair sans toucher au shader métal | Risque léger de *color banding* en 8-bit H.264 dans les tons clairs très proches ; rend le fond légèrement moins plat/graphique | **Nul** (léger shader cyclo ou compositing 2D) |

**Recommandation DA (`[PROPOSÉ]`) :** combiner **Solution 1 (Éclairage latéral + *Negative Fill*) + Solution 2 (Ombre de contact douce)**. Ce duo résout à la fois le modelé sculptural haut/latéral et l'ancrage physique bas tout en gardant `#EAE4DC` pur. La **Solution 3** (`-4 %` max avec dithering léger) reste en réserve si le benchmark Blender de Mission 11 montre un manque de détachement sur le bord gauche éclairé.

---

## 2. Variantes de `SHOT_04` (`08,00–10,50 s` · `f192–f251` · `60 frames`)

Les deux variantes occupent exactement la même fenêtre temporelle (`f192–f251`, `2,50 s`), conservent la même entrée (cut propre après `SHOT_03`) et la même sortie (**amorce *Hard Masking #2* sur `f244–f251`**). Elles sont donc **100 % interchangeables sans casser l'animatique ni le mixage audio** (voir rangée 1 de [`Refinement_Board_SHOT04_SHOT05.png`](./Visuals/Refinement_Board_SHOT04_SHOT05.png)).

### Spécification comparative A vs B

| Élément | **Variante 4A — Avec boîtier `v007`** | **Variante 4B — Sans boîtier (Duo `v006 Variant B` en DoF)** |
|---|---|---|
| **Actif utilisé** | `NOVA_ONE_v007_A2_Balanced_B.blend` (non modifié) | `NOVA_ONE_v006_Variant_B.blend` (seul actif de référence validé pipeline) |
| **Composition & Caméra** | Plan moyen `50 mm` centré sur `#EAE4DC`, léger recul respirant (`1.05 → 1.00`) | Plan `85 mm` asymétrique en diagonale : écouteur 1 net au premier plan droite (`~76 % H`), écouteur 2 décalé à gauche en flou optique (`f/2.8`) + fine onde cuivre centrée |
| **Mouvement (`f198–f228`)** | Ouverture fluide du couvercle (`0° → -95°`, `ease-in-out cubic`), pause `f228–f243` | *Rack focus* progressif de l'écouteur arrière vers l'écouteur avant + micro-orbite caméra (`6°`), pause `f228–f243` |
| **Synchro sonore (`f198`)** | Transitoire doux #2 calé sur l'ouverture mécanique du couvercle | Transitoire doux #2 calé sur le verrouillage optique de mise au point (*focus lock*) |
| **Cohérence narrative** | **Élevée** : prouve explicitement l'objet complet *True Wireless* + écrin nomade | **Moyenne-Élevée** : maintient l'unité sculpturale des écouteurs seuls, mais le consommateur ne voit jamais l'écrin de recharge |
| **Intérêt visuel** | Moyen : dépend fortement de la qualité de lumière sur une coque `v007` lisse sans charnière ni LED | **Élevé** : profondeur de champ cinématographique valorisant la vraie courbure PCHIP et la double facette `v006 B` |
| **Risques techniques (`M1 8 Go`)** | **Risque esthétique `v007` (`NON CERTIFIÉ`)** + vérification mécanique d'ouverture sans collision | Faible : DoF légère Blender/compositing sur un actif déjà audité (`0` risque esthétique `v007`) |

**Recommandation (`[PROPOSÉ]`) :** retenir **4A en intention principale**, mais décider objectivement en **Mission 11** via un test court (`10 frames` sur `v007` en lumière douce) : si `v007` convainc visuellement, on garde `4A` ; sinon on bascule immédiatement sur `4B` sans retarder la production.

---

## 3. Consolidation des spécifications & corrections d'incohérences documentaires

### 3.1 Audit et table maître consolidée (`312 frames` exactes à `24 fps`)

| Plan | Plage frames | Compte | Timecode SMPTE (`24 fps`) | Secondes | Mouvements / Transitions / Pauses | Repère audio |
|---|---|---:|---|---|---|---|
| **SHOT_01** | `f000–f059` | `60 f` | `00:00:00:00 → 00:00:02:11` | `0,00–2,50 s` (`2,50 s`) | Éveil `f000–f015`, expansion onde + échelle `f000–f042`, **micro-stabilisation `f042–f059` (`0,75 s`)** | `f000` : fade-in nappe grave (`0,35 s`) |
| **SHOT_02** | `f060–f119` | `60 f` | `00:00:02:12 → 00:00:04:23` | `2,50–5,00 s` (`2,50 s`) | Push-in `+6 %` + *Light Sweep* `f060–f119`, **amorce *Match Cut #1* `f116–f119` (`4 f`)** | Montée harmonique subtile |
| **SHOT_03** | `f120–f191` | `72 f` | `00:00:05:00 → 00:00:07:23` | `5,00–8,00 s` (`3,00 s`) | ***Match Cut #1* à `f120`**, écartement stéréo `f120–f156`, texte `f134–f154`, **respiration majeure #1 `f156–f191` (`36 f` = `1,50 s`)** | **`f120` (`5,00 s`) : Transitoire sec #1** + accord stéréo chaud |
| **SHOT_04** *(4A ou 4B)* | `f192–f251` | `60 f` | `00:00:08:00 → 00:00:10:11` | `8,00–10,50 s` (`2,50 s`) | Cut entrée `f192`, action `f198–f228` (ouverture `4A` ou *rack focus* `4B`), micro-stabilisation `f228–f243` (`0,67 s`), **amorce *Hard Masking #2* (`f244–f251`, `8 f`, fermeture rideau `0→100 %`)** | **`f198` (`8,25 s`) : Transitoire doux #2** |
| **SHOT_05** *(Sol. 1+2)* | `f252–f311` | `60 f` | `00:00:10:12 → 00:00:12:23` | `10,50–13,00 s` (`2,50 s`) | **Suite *Hard Masking #2* (`f252–f259`, `8 f`, ouverture rideau `0→100 %`)**, stabilisation `f252–f272`, **respiration majeure #2 `f272–f311` (`40 f` = `1,67 s`)** | **`f252` (`10,50 s`) : Transitoire sec #3**, fade-out `12,15–13,00 s` |
| **TOTAL** | **`f000–f311`** | **`312 f`** | **`00:00:00:00 → 00:00:12:23`** | **`13,00 s`** | **2 transitions majeures · 2 grandes respirations + 2 micro-stabilisations (`110 f` calmes)** | **3 transitoires exacts** |

### 3.2 Incohérences documentaires détectées en Mission 10 et corrigées ici

1. **Notation horaire ambiguë sur les en-têtes de `Storyboard_Board_16x9.png` :** `02:50` et `10:50` pouvaient être lus comme `2 s 50` (centièmes) vs SMPTE `00:02:12` (`24 fps`). **Corrigé :** la table maître ci-dessus fait foi avec double notation décimale et SMPTE exact (`24 fps`).
2. **Comptage divergent des *hang times* (`2` vs `3` vs `4`) :** `01_Narrative_Concepts.md` et la planche mentionnaient `2 hang times`, puis `3 respirations` dans le bloc synthèse, tandis que `04_Animatic_Specification.md` listait 4 plages d'immobilité (`SHOT_01`, `SHOT_03`, `SHOT_04`, `SHOT_05`). **Corrigé :** terminologie unifiée en **2 grandes respirations narratives** (`SHOT_03` `1,50 s` et `SHOT_05` `1,67 s`) et **2 micro-stabilisations de plan** (`SHOT_01` `0,75 s` et `SHOT_04` `0,67 s`).
3. **Frontière exacte du *Hard Masking #2* :** `03_Shot_Breakdown.md` attribuait `f244–f259` au champ Transition de `SHOT_04` alors que `f252–f259` appartient à `SHOT_05`. **Corrigé :** découpé explicitement en fermeture rideau `f244–f251` (`SHOT_04`) + pivot à `f252` + ouverture rideau `f252–f259` (`SHOT_05`).
4. **Spécification incomplète de l'alternative sans boîtier :** `03_Shot_Breakdown.md` et `05_Technical_Requirements` mentionnaient l'option sans boîtier sans son découpage frame par frame. **Corrigé :** **Variante 4B** entièrement alignée sur `f192–f251` et `f198`.
5. **Sous-titre final sur l'animatique `v01` :** l'animatique affiche *« Sculpted Acoustic Studio »* (le nom interne de la DA) sous `NOVA ONE`. **Corrigé :** requalifié en **emplacement provisoire uniquement**, à remplacer ou supprimer avant production.

### 3.3 Décision sur l'animatique `v01`
**L'animatique [`Animatic_NOVA_ONE_v01_540p_24fps.mp4`](./Animatic/Animatic_NOVA_ONE_v01_540p_24fps.mp4) n'est pas recréée à ce stade.** Comme les 312 frames, les points de coupe (`f060`, `f120`, `f192`, `f252`), les deux transitions et les trois transitoires audio (`5,00 s`, `8,25 s`, `10,50 s`) restent strictement identiques, la vidéo existante demeure la référence rythmique exacte jusqu'à ce que vous tranchiez les questions ci-dessous (notamment `4A` vs `4B` et les textes).

---

## 4. Décisions encore ouvertes (Validation humaine requise avant Mission 11)

1. **`SHOT_04` (4A vs 4B) :** souhaitez-vous tester **4A** (boîtier `v007`) en début de Mission 11 avec **4B** en repli immédiat, ou valider directement **4B** (100 % `v006 Variant B`, sans boîtier) ?
2. **`SHOT_05` :** validez-vous la combinaison **Solution 1 (Éclairage latéral + *Negative Fill*) + Solution 2 (Ombre de contact douce)** ?
3. **Textes provisoires :**
   - Gardez-vous **`Sound, sculpted.`** en anglais sur `SHOT_03`, ou préférez-vous une version française (ex. *« Le son, sculpté. »*) ?
   - Souhaitez-vous **supprimer le sous-titre sous `NOVA ONE`** sur `SHOT_05` (plus pur/luxe) ou le remplacer par une signature commerciale dédiée ?
4. **Validation maître & feu vert Mission 11 :** validez-vous ce storyboard consolidé (`13,00 s`, `16:9`, `24 fps`) et autorisez-vous le lancement des **benchmarks techniques ciblés (Mission 11)** ?

---

## 5. Critique indépendante de la version consolidée (v1.1)

### Ce que cette consolidation améliore réellement
- **Le risque bloquant du film est désamorcé :** en donnant à `SHOT_04` une alternative `4B` (100 % `v006 B`, visuellement très séduisante en DoF) et à `SHOT_05` une stratégie lumière physique claire (`Sol. 1 + Sol. 2` sans tricher sur la palette), le projet ne dépend plus d'un pari esthétique incertain sur `v007` ni d'un détourage douteux sur fond clair.
- **Zéro ambiguïté de montage :** les 312 frames, SMPTE `24 fps`, demi-phases du *Hard Masking* et repères audio sont désormais alignés sans contradiction.

### Ce qui reste vulnérable ou `NON CERTIFIÉ`
- **L'ouverture sombre (`SHOT_01–02`, `5,0 s`) reste la partie la moins originale** du film : son efficacité reposera entièrement sur la finesse du *Light Sweep* 3D réel sur la double facette continue `v006 B` (non encore testé sous Cycles/EEVEE).
- **Preuve 2D vs preuve 3D :** la simulation `SOL. 1` sur [`Refinement_Board_SHOT04_SHOT05.png`](./Visuals/Refinement_Board_SHOT04_SHOT05.png) montre l'intention tonale, mais un vrai shader titane argent satiné sous Blender 5.1 Metal réagit à un environnement HDRI/panneaux qui n'a pas encore été benchmarké (**`NON CERTIFIÉ`**).
- **L'outil 2D/typo cinétique reste inconnu** jusqu'aux benchmarks de Mission 11 (`NON CERTIFIÉ`).

### Notation indépendante révisée : **`86 / 100`** *(vs `82 / 100` en Mission 10)*

| Critère | Note v1.0 | Note v1.1 | Justification honnête du delta |
|---|---:|---:|---|
| Originalité narrative | 11 / 15 | **11 / 15** | Inchangé : le socle narratif sombre → clair reste identique (`SHOT_01–02` sages). |
| Clarté en 10–15 s | 14 / 15 | **14 / 15** | Inchangé : lecture limpide et respirante. |
| Respect de la Bible DA (*C révisée*) | 14 / 15 | **14 / 15** | Inchangé : 100 % fidèle sans ajout géométrique. |
| Rythme, pauses & synchro audio | 12 / 15 | **13 / 15** | **+1** : frontières *Hard Masking* (`f244–f259`) et table SMPTE/respirations entièrement nettoyées. |
| Mise en valeur `v006 B` / gestion `v007` | 11 / 15 | **13 / 15** | **+2** : création de la variante `4B` (100 % `v006 B`) supprimant le risque bloquant de `v007`. |
| Qualité visuelle des maquettes | 7 / 10 | **8 / 10** | **+1** : planche `Refinement_Board` claire et lisible sur `4B` et `SHOT_05` (`Sol. 1+2`), animatique `v01` inchangée. |
| Faisabilité M1 8 Go & préparation Mission 11 | 13 / 15 | **13 / 15** | Inchangé : déjà bien bornée, prête pour benchmarks (plafonnée avant exécution réelle). |
| **TOTAL** | **82 / 100** | **86 / 100** | **Verdict :** Storyboard consolidé mûr pour validation humaine et passage aux benchmarks Mission 11 (aucun point supplémentaire possible sans vrais rendus 3D/2D). |
