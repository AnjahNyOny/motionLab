# Motion Graphics Production Lab
## Guide maître de transmission aux agents IA
### Antigravity / Gemini · Claude Code · futurs agents de production

**Version : 1.3 — 2 décembre 2026**  
**Statut : document opérationnel vivant** (succède à [`Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.2.md`](./Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.2.md) et [`v1.1(1)`](./Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.1(1).md), toutes deux conservées intactes comme archives historiques)

---

### Historique des changements (`v1.2 → v1.3`)
- **§1 & §9 :** mise à jour des renvois vers [`Charte v0.4`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md) et présent `Guide Maître v1.3`.
- **§3.5 (Nouvelle section — Gouvernance anti-dérive & comportement obligatoire des agents) :** intégration des règles obligatoires `A` à `E` (cycles limités `R1–R4`, interdiction de `R5+` automatique, 6 critères de fin de production, filtre 4 questions avant toute amélioration, priorité stratégique au laboratoire polyvalent, distinction *Améliorer une production* vs *Améliorer le laboratoire* et *bloquant / important / préférence esthétique*, discipline stricte d'autorisation — incluant la règle permanente qu'une suggestion, recommandation ou interprétation d'un agent ne constitue jamais une autorisation humaine — et clôture officielle de NOVA ONE en `§2`).
- **§7.1–§7.2 (Harmonisation état technique) :** alignement de l'espace disque (`~44 Go` libres / `LAB_STATUS.md`) et levée de la contradiction avec `LAB_STATUS.md` : le pipeline hybride `Blender EEVEE/Cycles Metal + SVG/rsvg + FFmpeg` est inscrit comme **`VALIDÉ` (référence de travail pilote NOVA ONE)** tout en maintenant les moteurs 2D/UI, compositing nodal et audio avancés en **`À TESTER`** pour la polyvalence du Lab.

---

# 1. Instructions de lecture pour tout agent entrant

Avant toute action dans le workspace `Motion Design Lab` :
1. **`AGENTS.md`** est chargé automatiquement par Antigravity/Gemini à l'ouverture de chaque conversation ; pour Claude Code, `CLAUDE.md` renvoie vers `AGENTS.md`.
2. Lire immédiatement [`LAB_STATUS.md`](./LAB_STATUS.md) pour connaître la mission autorisée, les décisions actives, l'état de la Roadmap et les outils vérifiés.
3. Consulter la [`Charte v0.4`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md) et les sections récentes (`>= 20`) du [`Journal v0.8`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) pour les décisions, erreurs passées et limites connues.
4. Charger [`Motion_Design_Engineering_Playbook_Agent_IA.md`](./Motion_Design_Engineering_Playbook_Agent_IA.md) ou [`Manifeste_du_Motion_Design_Avancé___Directives_pour_Agent_IA.md`](./Manifeste_du_Motion_Design_Avance%CC%81___Directives_pour_Agent_IA.md) uniquement selon le besoin créatif ou technique de la tâche.
5. **Ordres de priorité en cas de contradiction :** `1. LAB_STATUS.md / dernière décision consignée dans Journal v0.8` $\to$ `2. Charte v0.4` $\to$ `3. Présent Guide v1.3` $\to$ `4. Playbook / Manifeste` $\to$ `5. Anciennes versions archivées`. Signaler toute contradiction au lieu de la résoudre silencieusement.

---

# 2. Mission et ambition

Le laboratoire agit comme une **équipe de production numérique polyvalente** couvrant toute la chaîne commerciale : brief, direction artistique, concept/script/storyboard, assets 2D/typo/UI/3D, animation, rendu, compositing, montage, design sonore, inspection QA indépendante, export et capitalisation continue en ressources réutilisables.

Les projets pilotes (dont **NOVA ONE**, premier pilote *Cinematic Product Reveal* officiellement clôturé le `2026-12-02` et archivé comme base capitalisée) servent à démontrer et améliorer le laboratoire ; ils ne doivent jamais monopoliser indéfiniment ses ressources au détriment de sa polyvalence.

---

# 3. Principes non négociables

## 3.1 Neutralité technologique & filtre d'automatisation IA
Aucun moteur définitif du laboratoire global n'est figé pour toutes les catégories de production. Tout outil candidat au pipeline principal doit être **pilotable de manière fiable par un agent IA** (CLI, API, SDK, script Python/TypeScript ou MCP officiellement vérifié). Les logiciels exigeant une manipulation GUI manuelle fragile sans automatisation reproductible sont écartés du pipeline principal.

## 3.2 Le rendu réel et l'inspection priment sur le code
Un script qui s'exécute sans erreur ne prouve ni la qualité esthétique ni l'absence d'artefacts visuels. Lorsque l'environnement le permet : exécuter réellement le rendu, extraire des planches contact / métriques (`ffprobe`, temps, RSS), inspecter visuellement les images et corriger avant de conclure.

## 3.3 Justifier chaque effet et respecter les contraintes matérielles
Chaque effet visuel ou sonore doit servir le message et justifier son coût sur **MacBook Air M1 (`8 Go` RAM unifiée)**.

## 3.4 Vocabulaire obligatoire des statuts
Utiliser systématiquement :
- **`PROPOSÉ`** : idée ou architecture à examiner.
- **`À TESTER`** : candidat ou workflow non encore benchmarké.
- **`TESTÉ`** : essayé sur un cas défini (succès partiel ou échec).
- **`VALIDÉ`** : résultat réellement exécuté, inspecté et conforme aux critères définis.
- **`NON CERTIFIÉ`** : aspect hors portée de preuve ou approbation esthétique humaine non reçue.
- **`ABANDONNÉ`** : piste écartée ou suspendue, avec motif documenté.
- **`REMPLACÉ`** : décision antérieure supplantée par une version plus récente (conservée pour trace).

## 3.5 Gouvernance anti-dérive, cycles `R1–R4` et comportement obligatoire des agents

### A. Limitation des cycles de révision (`R1–R4`)
- Cycle de référence d'une production ou intégration : **`R1`** (première version exploitable) $\to$ **`R2`** (correction des défauts importants) $\to$ **`R3`** (stabilisation et validation) $\to$ **`R4`** (intégration finale contrôlée, uniquement si nécessaire).
- **Aucune série automatique `R5`, `R6`, `R7`, etc.**
- Une révision supplémentaire n'est envisageable qu'en présence d'un **défaut bloquant**, d'une **non-conformité importante** ou d'un **problème démontré compromettant le résultat**, avec **autorisation humaine distincte** et fiche comportant obligatoirement :
  1. Problème précisément identifié.
  2. Justification.
  3. Périmètre limité.
  4. Critères d'acceptation.
  5. Critère explicite de clôture.

### B. Définition de la fin d'une production (6 critères)
Une production peut être déclarée terminée dès que :
1. Le brief initial est satisfait.
2. Les défauts bloquants sont corrigés.
3. La qualité est acceptable pour le support visé.
4. Les contrôles techniques sont réussis.
5. Les livrables sont exportés et documentés.
6. Les enseignements réutilisables sont capitalisés.

*La perfection absolue n'est pas un critère de clôture.*

### C. Filtre obligatoire en 4 questions avant toute proposition d'amélioration
Avant de proposer une modification, tout agent doit répondre explicitement :
1. Quel défaut concret cette modification corrige-t-elle ?
2. Quel bénéfice mesurable apporte-t-elle ?
3. Ce bénéfice justifie-t-il le temps, le coût et le risque de régression ?
4. Est-elle nécessaire pour atteindre l'objectif initial ?

À défaut de besoin démontré, la proposition est **reportée ou abandonnée**.

### D–E. Priorité stratégique du Lab & distinction des objectifs
- **Distinguer systématiquement :**
  - **Améliorer une production** (qualité d'un livrable particulier) ;
  - **Améliorer le laboratoire** (méthodes, outils, scripts, presets, templates, procédures QA, skills réutilisables).
- En cas de concurrence entre les deux, **la priorité stratégique revient au développement du laboratoire**, sous réserve de livrer une production pilote conforme à son objectif.

### Règles de comportement opérationnel des agents
Tout agent intervenant dans le Lab doit impérativement :
1. **Signaler explicitement** lorsqu'une demande ou une proposition risque de prolonger inutilement une production.
2. **Rappeler l'objectif initial** avant de proposer toute nouvelle révision.
3. **Refuser de présenter une amélioration facultative comme une nécessité.**
4. **Distinguer explicitement** : *défaut bloquant* / *amélioration importante* / *préférence esthétique*.
5. **Proposer la clôture** dès que les 6 critères d'acceptation sont satisfaits.
6. **Ne jamais interpréter une autorisation précédente comme une autorisation générale** pour les missions suivantes.
7. **Ne jamais déclarer une validation artistique humaine à la place de l'utilisateur.**
8. **Règle permanente de non-autorisation implicite :** **une suggestion, une recommandation ou une interprétation d'un agent ne constitue jamais une autorisation humaine.** Toute modification dépassant le périmètre explicitement approuvé doit être suspendue jusqu'à une nouvelle autorisation.

---

# 4. Pipeline de production standard (8 phases)

1. **Brief et cadrage** (produit, cible, durée, formats, critères d'acceptation et critère de clôture).
2. **Recherche et direction artistique** (références analysées concrètement, palette, lumière, typographie, rythme).
3. **Concept et préproduction** (script, storyboard visuel, découpage plan par plan, animatique légère).
4. **Benchmarks et choix technique par tâche** (filtre d'automatisation IA + comparatif sur M1 8 Go).
5. **Production** (assets 3D, calques 2D/typo alpha, séquences vidéo modulaires par plan, dans la limite `R1–R4`).
6. **Compositing, montage et design sonore** (pipeline scripté reproductible, synchro audio `-14 LUFS`, exports multi-formats).
7. **Contrôle qualité indépendant** (inspection visuelle planches temporelles + `ffprobe` + distinction bloquant vs facultatif).
8. **Rétrospective, capitalisation Lab et clôture mémoire** (extraction de ressources réutilisables + mise à jour `LAB_STATUS.md` et `Journal`).

---

# 5. Exigences de qualité & boucle d'apprentissage

Un contrôle qualité comporte des observations visuelles factuelles (composition, hiérarchie, lisibilité typo, easing/courbes, cohérence inter-plans, artefacts, synchronisation audio, conformité codec/durée) et classe chaque constat en **bloquant**, **amélioration importante** ou **préférence esthétique**.  
Promotion stricte avant réutilisation Lab : `Observation` $\to$ `Hypothèse` $\to$ `Solution testée` $\to$ `Solution validée (inspectée)` $\to$ `Ressource réutilisable`.

---

# 6. Références artistiques : état et garde-fou

- **Apple** constitue le premier corpus de référence (AirPods Pro 3 amorcé en analyse stratégique ; MacBook Pro prévu).
- **Règle de preuve :** aucun timecode, découpage exact ou effet supposé d'une référence vidéo ne doit être cité comme fait sans inspection réelle image par image.

---

# 7. Environnement et candidats technologiques

## 7.1 Environnement réel vérifié sur le poste
- **Matériel :** MacBook Air Apple M1 (`8` CPU / `7` GPU Metal), `8 Go` RAM unifiée, **`~44 Go` SSD libres** (`2026-12-02`, voir [`LAB_STATUS.md`](./LAB_STATUS.md) pour l'état courant), `macOS 27.2.1`.
- **Outils vérifiés utilisables :** `Blender 5.1.0` (Metal GPU ; lancement headless hors sandbox requis), `FFmpeg 9.0.1` + `ffprobe` (VideoToolbox H.264/HEVC/ProRes, `libx264`), `rsvg-convert`, `Figma 126.3.12` (+ MCP Figma), `Node v21.7.1 / npm 10.8.3`, `Deno 2.9.6`, `Python 3.11.3` (`pillow`, `numpy`, `torch`, `demucs`, `openai-whisper`), `Audacity 3.7.1.0`, `Godot 4.7.2`.
- **Confirmés absents :** `CapCut`, `DaVinci Resolve`, `Adobe CC` créatifs (`After Effects`, `Premiere`), `sox`, `imagemagick`, `playwright`.

## 7.2 État des briques technologiques (`VALIDÉ` pilote vs `À TESTER` Lab)

| Domaine | Outils / Candidats | Mode de pilotage IA | Statut |
|---|---|---|---|
| **3D / LookDev / Rendu** | `Blender 5.1.0` (`EEVEE` préviz + `Cycles Metal` lots) · `Three.js` | CLI Python `bpy` · JS/WebGL | `Blender` **`VALIDÉ`** *(réf. pilote NOVA ONE)* · `Three.js` **`PROPOSÉ` / `À TESTER`** |
| **Motion 2D / Typo / UI** | `SVG + rsvg-convert` · `Motion Canvas` · `Remotion` · `Figma MCP` | Python/SVG CLI · Code TS/React · MCP | `SVG+rsvg` **`VALIDÉ`** *(réf. pilote)* · `Motion Canvas / Remotion / Figma MCP` **`À TESTER`** |
| **Compositing & Montage** | `FFmpeg 9.0.1` + `ffprobe` · `Blender Compositor` · `Natron` | CLI `filter_complex` + `ffprobe` · `bpy` | `FFmpeg` **`VALIDÉ`** *(réf. pilote)* · `Blender Compositor / Natron` **`À TESTER`** |
| **Audio / SFX** | `Python (numpy/wave) + FFmpeg loudnorm` · banques libres / API audio IA | Scripts Python / CLI / API REST | `Python+FFmpeg -14 LUFS` **`TESTÉ`** *(maquette pilote)* · pipeline final **`À TESTER`** |

Aucune installation, aucun achat et aucun choix définitif d'outil global ne doivent être faits sans benchmark comparatif et autorisation humaine.

---

# 8. Organisation avec Claude Code (`CLAUDE.md`)

1. Inspecter la structure et lire [`CLAUDE.md`](./CLAUDE.md) $\to$ [`AGENTS.md`](./AGENTS.md) $\to$ [`LAB_STATUS.md`](./LAB_STATUS.md).
2. Vérifier scripts et dépendances existantes avant toute écriture ; procéder par étapes vérifiables sans modifier les archives.
3. Restituer dans le compte rendu : fichiers créés/modifiés, commandes exactes, résultats inspectés, limites/`NON CERTIFIÉ`, distinction bloquant vs facultatif et documentation actualisée.

---

# 9. Organisation Antigravity / Gemini, rôles et transmission entre sessions (`§9 bis`)

## 9.1 Mécanismes de mémoire persistante Antigravity
- **`AGENTS.md` (racine du workspace) :** règle hiérarchique **toujours active (`always_on`)**, Markdown pur sans frontmatter YAML, strictement `< 6 Ko` (plafond Antigravity `24 Ko`). Injecte les règles invariantes, la gouvernance anti-dérive `R1–R4` et l'ordre de lecture dès l'ouverture.
- **`LAB_STATUS.md` :** tableau de bord compact lu dès le début de session pour éviter de recharger tout l'historique dans la fenêtre de contexte.
- **`.agents/skills/<nom>/SKILL.md` :** compétences modulaires en *progressive disclosure*.

## 9.2 Répartition modulaire des rôles d'agents (`[PROPOSÉ]`)
1. **Producteur / Orchestrateur :** cadencement, garde-fou `R1–R4`, filtre 4 questions, suivi budget RAM (`8 Go`) et SSD, manifeste de plans JSON, clôture mémoire.
2. **Directeur Artistique & Storyboarder :** intention créative, références, palette/lumière/typo, storyboard et animatique.
3. **Artiste Technique 3D :** scènes Blender, matériaux/LookDev, caméras, animation par lots et optimisation EEVEE/Cycles.
4. **Motion Designer 2D / Typographe :** typographie cinétique, callouts, micro-UI et exports alpha.
5. **Compositeur, Monteur & Sound Designer :** intégration multi-couches, synchro SFX/musique, normalisation audio, encodage final.
6. **Contrôleur Qualité Indépendant (QA / Critique DA) :** rôle distinct des agents créateurs ; inspecte réellement planches temporelles et métriques `ffprobe`, classe les constats en *bloquant / important / esthétique* sans pousser à la surenchère.

## 9.3 Procédure de transmission et de reprise entre conversations
- **Lors d'une reprise (nouvel agent / nouvelle conversation) :**
  1. Antigravity injecte `AGENTS.md` automatiquement.
  2. L'agent lit [`LAB_STATUS.md`](./LAB_STATUS.md) en entier (mission active, décisions figées, outils vérifiés, Roadmap).
  3. L'agent consulte [`Journal v0.8`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) (sections récentes `>= 20`) pour les retours d'expérience pertinents, puis seulement les références utiles à la mission demandée.
- **En fin de toute mission importante :** exécuter la skill [`.agents/skills/lab-mission-closeout/SKILL.md`](./.agents/skills/lab-mission-closeout/SKILL.md) :
  1. Actualiser [`LAB_STATUS.md`](./LAB_STATUS.md).
  2. Ajouter une entrée datée dans [`Journal v0.8`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) (distinguant faits observés, hypothèses et `NON CERTIFIÉ`).
  3. Ne promouvoir un script/outil en skill ou dans le Playbook qu'après test et inspection validés.
  4. Conserver `AGENTS.md` sous `6 Ko` et ne modifier `Charte` / `Guide Maître` qu'en cas de changement durable.

---

# 10. État actif et prochaine étape

L'état opérationnel vivant, la Roadmap détaillée et la prochaine mission en attente d'autorisation humaine sont maintenus exclusivement dans **[`LAB_STATUS.md`](./LAB_STATUS.md)** afin d'éviter toute désynchronisation documentaire.
