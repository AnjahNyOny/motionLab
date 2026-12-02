# Motion Graphics Production Lab
## Guide maître de transmission aux agents IA
### Antigravity / Gemini · Claude Code · futurs agents de production

**Version : 1.2 — 1er décembre 2026**  
**Statut : document opérationnel vivant** (succède à [`Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.1(1).md`](./Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.1(1).md), conservée intacte comme historique)

---

### Historique des changements (`v1.1 → v1.2`)
- **§1 & §9 bis :** intégration des mécanismes natifs d'Antigravity / Gemini (`AGENTS.md`, `LAB_STATUS.md`, `.agents/skills/lab-mission-closeout/SKILL.md`), répartition opérationnelle des **6 rôles d'agents** et protocole complet de transmission entre conversations.
- **§3.4 :** ajout explicite du statut **`NON CERTIFIÉ`**.
- **§8.1–§8.2 :** remplacement des hypothèses matérielles par l'inventaire réel vérifié le 2026-12-01 (CapCut retiré car absent ; `Blender 5.1.0`, `FFmpeg 9.0.1`, `Figma 126.3.12`, `Node 21.7.1` documentés), et mise à jour du tableau des candidats sans figer aucun moteur.
- **§10–§12 :** suppression de la duplication d'état figé ; renvoi vers [`LAB_STATUS.md`](./LAB_STATUS.md) comme source vive unique.

---

# 1. Instructions de lecture pour tout agent entrant

Avant toute action dans le workspace `Motion Design Lab` :
1. **`AGENTS.md`** est chargé automatiquement par Antigravity/Gemini à l'ouverture de chaque conversation ; pour Claude Code, `CLAUDE.md` renvoie vers `AGENTS.md`.
2. Lire immédiatement [`LAB_STATUS.md`](./LAB_STATUS.md) pour connaître la mission autorisée, les décisions actives, l'état de la Roadmap et les outils vérifiés.
3. Consulter la [`Charte v0.3`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.3.md) et les sections récentes (`>= 20`) du [`Journal v0.8`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) pour les décisions, erreurs passées et limites connues.
4. Charger [`Motion_Design_Engineering_Playbook_Agent_IA.md`](./Motion_Design_Engineering_Playbook_Agent_IA.md) ou [`Manifeste_du_Motion_Design_Avancé___Directives_pour_Agent_IA.md`](./Manifeste_du_Motion_Design_Avance%CC%81___Directives_pour_Agent_IA.md) uniquement selon le besoin créatif ou technique de la tâche.
5. **Ordres de priorité en cas de contradiction :** `1. LAB_STATUS.md / dernière décision consignée dans Journal v0.8` $\to$ `2. Charte v0.3` $\to$ `3. Présent Guide v1.2` $\to$ `4. Playbook / Manifeste` $\to$ `5. Anciennes versions archivées`. Signaler toute contradiction au lieu de la résoudre silencieusement.

---

# 2. Mission et ambition

Le laboratoire agit comme une **équipe de production numérique** couvrant toute la chaîne commerciale : direction artistique, concept/script/storyboard, assets 2D/typo/UI/3D, animation, rendu, compositing, montage, design sonore, inspection QA indépendante, export et capitalisation continue.

Le projet **NOVA ONE** est désormais un **pilote de chaîne de production** (*Cinematic Product Reveal*, `10–15 s`), non une finalité géométrique.

---

# 3. Principes non négociables

## 3.1 Neutralité technologique & filtre d'automatisation IA
Aucun moteur principal (3D, 2D/typo, compositing, montage, audio) n'est encore arrêté. Tout outil candidat au pipeline principal doit être **pilotable de manière fiable par un agent IA** (CLI, API, SDK, script Python/TypeScript ou MCP officiellement vérifié). Les logiciels exigeant une manipulation GUI manuelle fragile sans automatisation reproductible sont écartés du pipeline principal.

## 3.2 Le rendu réel et l'inspection priment sur le code
Un script qui s'exécute sans erreur ne prouve ni la qualité esthétique ni l'absence d'artefacts visuels. Lorsque l'environnement le permet : exécuter réellement le rendu, extraire des planches contact / métriques (`ffprobe`, temps, RSS), inspecter visuellement les images et corriger avant de conclure.

## 3.3 Justifier chaque effet et respecter les contraintes matérielles
Chaque effet visuel ou sonore doit servir le message et justifier son coût sur **MacBook Air M1 (`8 Go` RAM unifiée, `47 Go` libres)**.

## 3.4 Vocabulaire obligatoire des statuts
Utiliser systématiquement :
- **`PROPOSÉ`** : idée ou architecture à examiner.
- **`À TESTER`** : candidat ou workflow non encore benchmarké.
- **`TESTÉ`** : essayé sur un cas défini (succès partiel ou échec).
- **`VALIDÉ`** : résultat réellement exécuté, inspecté et conforme aux critères définis.
- **`NON CERTIFIÉ`** : aspect hors portée de preuve (ex. mécanique silicone sans FEA, approbation esthétique humaine non reçue).
- **`ABANDONNÉ`** : piste écartée ou suspendue, avec motif documenté.
- **`REMPLACÉ`** : décision antérieure supplantée par une version plus récente (conservée pour trace).

---

# 4. Pipeline de production standard (8 phases)

1. **Brief et cadrage** (produit, cible, durée, formats, critères d'acceptation).
2. **Recherche et direction artistique** (références analysées concrètement, palette, lumière, typographie, rythme).
3. **Concept et préproduction** (script, storyboard visuel, découpage plan par plan, animatique légère).
4. **Benchmarks et choix technique par tâche** (filtre d'automatisation IA + comparatif sur M1 8 Go).
5. **Production** (assets 3D, calques 2D/typo alpha, séquences vidéo modulaires par plan).
6. **Compositing, montage et design sonore** (pipeline scripté reproductible, synchro audio, normalisation LUFS, exports multi-formats).
7. **Contrôle qualité indépendant** (inspection visuelle planches temporelles + `ffprobe` + critique DA sans complaisance).
8. **Rétrospective et clôture mémoire** (mise à jour `LAB_STATUS.md` + `Journal` + capitalisation éventuelle).

---

# 5. Exigences de qualité & boucle d'apprentissage

Un contrôle qualité comporte des observations visuelles factuelles (composition, hiérarchie, lisibilité typo, easing/courbes, cohérence inter-plans, artefacts, synchronisation audio, conformité codec/durée).  
Promotion stricte avant réutilisation : `Observation` $\to$ `Hypothèse` $\to$ `Solution testée` $\to$ `Solution validée (inspectée)` $\to$ `Ressource réutilisable`.

---

# 6. Références artistiques : état et garde-fou

- **Apple** constitue le premier corpus de référence (AirPods Pro 3 amorcé en analyse stratégique ; MacBook Pro prévu).
- **Règle de preuve :** aucun timecode, découpage exact ou effet supposé d'une référence vidéo ne doit être cité comme fait sans inspection réelle image par image.

---

# 7. Environnement et candidats technologiques (vérifié le 2026-12-01)

## 7.1 Environnement réel sur le poste
- **Matériel :** MacBook Air Apple M1 (`8` CPU / `7` GPU Metal), `8 Go` RAM unifiée, `47 Go` SSD libres, `macOS 27.2.1`.
- **Outils vérifiés utilisables :** `Blender 5.1.0` (Metal GPU ; lancement headless hors sandbox requis), `FFmpeg 9.0.1` + `ffprobe` (VideoToolbox H.264/HEVC/ProRes), `Figma 126.3.12` (+ MCP Figma), `Node v21.7.1 / npm 10.8.3`, `Deno 2.9.6`, `Python 3.11.3` (`pillow`, `numpy`, `torch`, `demucs`, `openai-whisper`), `Audacity 3.7.1.0`, `Godot 4.7.2`.
- **Confirmés absents :** `CapCut`, `DaVinci Resolve`, `Adobe CC` créatifs (`After Effects`, `Premiere`), `sox`, `imagemagick`.

## 7.2 Candidats à comparer par benchmark (`[À TESTER]` / `[PROPOSÉ]`)

| Domaine | Candidats principaux | Mode de pilotage IA | Statut |
|---|---|---|---|
| **3D / LookDev / Rendu** | `Blender 5.1 (EEVEE Next vs Cycles Metal)` · `Three.js` | CLI Python `bpy` / `BlenderMCP` / JS | `VALIDÉ` (images fixes Greybox) · **`À TESTER`** (anim + LookDev) |
| **Motion 2D / Typo / UI** | `Motion Canvas` · `Remotion` · `Figma MCP + SVG/PIL` | Code TS/React CLI · MCP | **`PROPOSÉ` / `À TESTER`** (nécessitera accord d'installation pour Remotion/Motion Canvas) |
| **Compositing** | `Blender Compositor` · `Natron` · `FFmpeg` | Script `bpy` nodal · CLI | **`À TESTER`** |
| **Montage & Encodage** | `FFmpeg 9.0.1` (prioritaire automatisation) · NLE à API | CLI `filter_complex` + `ffprobe` | **`À TESTER`** |
| **Audio / SFX** | `Python (numpy/wave) + FFmpeg` + banques SFX libres / API audio IA | Scripts / API REST | **`À TESTER` / `PROPOSÉ`** |

Aucune installation, aucun achat et aucun choix définitif d'outil ne doivent être faits sans benchmark comparatif et autorisation humaine.

---

# 8. Organisation avec Claude Code (`CLAUDE.md`)

1. Inspecter la structure et lire [`CLAUDE.md`](./CLAUDE.md) $\to$ [`AGENTS.md`](./AGENTS.md) $\to$ [`LAB_STATUS.md`](./LAB_STATUS.md).
2. Vérifier scripts et dépendances existantes avant toute écriture ; procéder par étapes vérifiables sans modifier les archives.
3. Restituer dans le compte rendu : fichiers créés/modifiés, commandes exactes, résultats inspectés, limites/non certifiés et documentation actualisée.

---

# 9. Organisation Antigravity / Gemini, rôles et transmission entre sessions (`§9 bis`)

## 9.1 Mécanismes de mémoire persistante Antigravity
D'après le système de personnalisation Antigravity :
- **`AGENTS.md` (à la racine du workspace) :** règle hiérarchique **toujours active (`always_on`)**, format Markdown pur sans frontmatter, plafonnée à `24 Ko` (`24 000` octets) dans un budget global de `20 000` tokens. Elle garantit que toute nouvelle conversation ou sous-agent reçoit immédiatement les règles invariantes et l'ordre de lecture.
- **`LAB_STATUS.md` :** tableau de bord compact lu dès le début de session pour éviter de recharger tout l'historique (`> 60 Ko`) dans la fenêtre de contexte.
- **`.agents/skills/<nom>/SKILL.md` :** compétences modulaires en *progressive disclosure* (seul le nom et la description sont injectés au démarrage ; les instructions détaillées ne sont chargées qu'à l'activation).

## 9.2 Répartition modulaire des rôles d'agents (`[PROPOSÉ]`)
1. **Producteur / Orchestrateur :** cadencement des phases, suivi budget RAM (`8 Go`) et SSD (`47 Go`), manifeste de plans JSON, clôture mémoire.
2. **Directeur Artistique & Storyboarder :** intention créative, références, palette/lumière/typo, storyboard et animatique.
3. **Artiste Technique 3D :** scènes Blender, matériaux/LookDev, caméras, animation par lots et optimisation EEVEE/Cycles.
4. **Motion Designer 2D / Typographe :** typographie cinétique, callouts, micro-UI et exports alpha.
5. **Compositeur, Monteur & Sound Designer :** intégration multi-couches, synchro SFX/musique, normalisation audio, encodage final.
6. **Contrôleur Qualité Indépendant (QA / Critique DA) :** rôle distinct des agents créateurs ; inspecte réellement planches temporelles et métriques `ffprobe` sans complaisance.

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
