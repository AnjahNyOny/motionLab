# Motion Graphics Production Lab
## Charte du projet et architecture de référence

**Version : 0.3 — 1er décembre 2026**  
**Statut : document de cadrage vivant** (succède à [`Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.2(3).md`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.2(3).md), conservée intacte comme historique)

---

### Historique des changements (`v0.2 → v0.3`)
- **§3.1 (Inventaire réel vérifié le 2026-12-01) :** correction de l'inventaire logiciel — **CapCut retiré** (confirmé non installé sur le poste) ; ajout des outils vérifiés (`Blender 5.1.0`, `FFmpeg 9.0.1`, `Figma 126.3.12`, `Node v21.7.1`, `Deno 2.9.6`, `Python 3.11.3`), et ajout de la limite disque mesurée (`47 Go` libres sur `228 Go`).
- **§8 (Architecture documentaire locale) :** connexion de la doctrine à la mémoire persistante Antigravity/Gemini (`AGENTS.md`, `LAB_STATUS.md`, `.agents/skills/lab-mission-closeout/SKILL.md`, `CLAUDE.md`) tout en distinguant l'ancienne contrainte ChatGPT à 5 fichiers.
- **§11–§12 (Positionnement pilote NOVA ONE) :** inscription explicite de la suspension géométrique sur NOVA ONE et de son rôle de production pilote (`10–15 s`) pour éprouver la chaîne vidéo complète ; ajout explicite de **`NON CERTIFIÉ`** au vocabulaire de statut (§9).

---

## 1. Mission

Construire un environnement de production assisté par agents IA capable de concevoir, produire, inspecter, améliorer et exporter des motion graphics, des vidéos hybrides et des visuels statiques de qualité professionnelle.

Le système doit guider les agents IA (Antigravity / Gemini, Claude Code et futurs agents) afin qu'ils agissent comme une équipe de production : direction artistique, conception, animation, développement, rendu, compositing, sound design, contrôle qualité et documentation.

L'objectif n'est pas simplement de générer du code ni des modèles 3D isolés. L'objectif est d'obtenir un résultat audiovisuel commercial convaincant, techniquement fiable, reproductible et améliorable d'une production à l'autre.

## 2. Productions visées

### A. Priorité principale : contenus commerciaux et de marque

Productions destinées notamment aux sites web, applications, boutiques en ligne, produits, services et marques de l'utilisateur :

- présentations cinématiques de produits ;
- démonstrations d'applications et d'interfaces ;
- explications animées de fonctionnalités ;
- animations de logo et identités visuelles ;
- vidéos de lancement et publicités courtes ;
- animations Hero pour sites web ;
- publications et visuels animés pour réseaux sociaux ;
- visuels statiques de campagne et de présentation.

### B. Pipeline complémentaire : vidéo réaliste avec personnes `[À TESTER]`

Les plans réalistes mettant en scène des personnes pourront être générés séparément avec des outils vidéo IA (notamment Google Flow / modèles Veo disponibles au moment du projet), puis intégrés à des compositions contenant motion graphics, typographie, effets, transitions, éléments 3D et compositing. Aucun outil vidéo IA n'est garanti comme choix permanent.

### C. Ambition à long terme : publicité premium et niveau AAA

Le laboratoire doit pouvoir évoluer progressivement vers des publicités produit haut de gamme, environnements 3D complexes, simulations, matériaux/éclairages photoréalistes, compositing avancé et pipelines hybrides. Cette ambition est une direction de progression, pas une promesse automatique.

## 3. Principe fondamental : neutralité technologique

Le projet est indépendant des préférences technologiques personnelles. Chaque technologie est sélectionnée selon son adéquation créative, la qualité visuelle atteignable, la fiabilité du rendu, la compatibilité avec l'automatisation par agents, les possibilités d'inspection et de correction, les performances, le coût et la maintenabilité.

**Condition d'admissibilité :** un outil qui ne peut pas être piloté de manière exploitable par un agent IA ne peut pas intégrer le pipeline principal (MCP officiel/documenté, connecteur, API, SDK, CLI ou scripts).

Ne pas figer Vue, React, Remotion, Motion Canvas, Three.js, Blender ou une autre technologie par habitude avant benchmark comparatif approuvé. Plusieurs outils spécialisés peuvent coopérer dans un pipeline hybride.

### 3.1 Contraintes matérielles et environnement vérifiés (1er décembre 2026)

- **Machine de référence :** MacBook Air **`Apple M1`** (`8` CPU / `7` GPU Metal), **`8 Go` de mémoire unifiée** (`8 589 934 592` octets), stockage **`47 Go` libres** sur `228 Go`, `macOS 27.2.1`.
- **Logiciels créatifs et techniques réellement installés sur le poste :**
  - `Blender 5.1.0` (Metal GPU OK ; exécution CLI hors sandbox requise sous ce poste pour éviter `SIGSEGV`) ;
  - `FFmpeg 9.0.1` + `ffprobe` (VideoToolbox H.264/HEVC/ProRes, `libx264`, `libx265`, `prores_ks`, `aac_at`) ;
  - `Figma 126.3.12` (MCP Figma configuré, `[À TESTER]` sur le lab) ;
  - `Node v21.7.1 / npm 10.8.3`, `Deno 2.9.6`, `Python 3.11.3` (`pillow`, `numpy`, `torch`, `demucs`, `openai-whisper`) ;
  - `Audacity 3.7.1.0` (GUI), `Godot 4.7.2`, `Inkscape 1.0`, `OBS 32.1.2`, `HandBrake 1.6.1`.
- **Confirmés ABSENTS :** **CapCut**, **DaVinci Resolve**, **Adobe After Effects / Premiere Pro**, `sox`, `imagemagick`.
- **Implication opérationnelle :** itérer via proxys légers et lots courts par plan ; surveiller la RAM (`< 8 Go`) et l'espace disque (`47 Go` libres) ; envisager un rendu cloud externe uniquement si une production finale le justifie après autorisation.

### 3.2 Hiérarchie de sélection des outils

1. Pilotage réel par un agent IA (MCP, API, SDK, CLI ou scripts).
2. Compatibilité avec l'environnement matériel et logiciel (`M1 8 Go`).
3. Qualité visuelle et contrôle artistique.
4. Automatisation, reproductibilité et exécution par lots.
5. Inspection, diagnostic, correction et relance.
6. Coût, licence et contraintes d'utilisation.
7. Maturité, documentation, stabilité et maintenabilité.

## 4. Pipeline de production de référence

1. Brief créatif et objectifs de communication.
2. Recherche de références et définition de la direction artistique.
3. Concept, script, storyboard et découpage en plans.
4. Benchmarks et choix technologiques par tâche (sans sélection prématurée).
5. Création des assets : typographie, graphismes, interfaces, images, modèles 3D, vidéo.
6. Animation, simulation et génération des plans.
7. Compositing, montage, étalonnage et design sonore.
8. Rendu et export selon les supports cibles.
9. Inspection visuelle et technique réelle (frames clés, planches temporelles, `ffprobe`).
10. Corrections et validation.
11. Rétrospective, capitalisation et mise à jour mémoire.

## 5. Exigences pour les agents IA

Les agents doivent : comprendre le brief ; proposer une direction visuelle cohérente ; décomposer en plans ; justifier leurs choix techniques ; réutiliser les ressources validées ; piloter les outils de manière reproductible ; exécuter et inspecter réellement les rendus avant toute conclusion ; distinguer faits observés, interprétations et hypothèses ; corriger les défauts et mettre à jour la mémoire persistante.

## 6. Qualité et critères d'évaluation

Évaluation adaptée au type de production : clarté du message, direction artistique, composition/hiérarchie visuelle, timing/rythme/courbes, matériaux/lumière/rendu, typographie/lisibilité, cohérence inter-plans, compositing/audio, conformité technique de l'export (`ffprobe`) et adaptation aux formats cibles.

## 7. Apprentissage continu et promotion des règles

Progression obligatoire avant de transformer une observation en règle du laboratoire :
`1. Observation` $\to$ `2. Hypothèse` $\to$ `3. Solution testée` $\to$ `4. Solution validée (inspectée)` $\to$ `5. Ressource réutilisable documentée`.

## 8. Organisation documentaire du laboratoire (`v0.3`)

1. **Mémoire automatique Antigravity / agents (`AGENTS.md` + `CLAUDE.md` + `.agents/skills/`) :** point d'entrée auto-chargé (`< 6 Ko`), léger et orienté routage.
2. **Tableau de bord opérationnel (`LAB_STATUS.md`) :** mission autorisée, roadmap, décisions actives, inventaire vérifié, rôles des agents.
3. **Documents structurants et références (racine du workspace) :**
   - `Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.3.md` (présent document — principes durables) ;
   - `Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.2.md` (manuel opérationnel, rôles et transmission) ;
   - `Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md` (historique chronologique, décisions et registre d'expériences) ;
   - `Motion_Design_Engineering_Playbook_Agent_IA.md` (référence technique d'animation) ;
   - `Manifeste_du_Motion_Design_Avancé___Directives_pour_Agent_IA.md` (source d'inspiration créative).
4. **Dépôts de production (`Projects/`) :** chaque projet conserve ses livrables versionnés de manière isolée et non destructive. *(Note : le regroupement en 5 fichiers ne s'applique qu'aux éventuels espaces externes soumis à quota de pièces jointes, non au présent dépôt local.)*

## 9. Règles de gouvernance et statuts

- Statuts obligatoires : **`PROPOSÉ`**, **`À TESTER`**, **`TESTÉ`**, **`VALIDÉ`**, **`NON CERTIFIÉ`**, **`ABANDONNÉ`**, **`REMPLACÉ`**.
- Aucune version antérieure (`Charte v0.2`, `Guide Maître v1.1`, `Journal v0.7`, `Greybox_v004`–`v007`) n'est supprimée ou écrasée.
- Toute décision structurante ou fin de mission entraîne la mise à jour de `LAB_STATUS.md` et du Journal courant.

## 10. Périmètre des références méthodologiques initiales

- **Motion Design Engineering Playbook :** référence d'ingénierie du mouvement (initialement orientée web/UI) à conserver et enrichir progressivement par les fiches vidéo/3D/compositing **validées**.
- **Manifeste du Motion Design Avancé :** recueil d'idées stylistiques et optiques à traiter comme source d'inspiration critique, jamais comme lois absolues.

## 11. Décisions ouvertes & statut du pilote NOVA ONE

- **Non arrêtés (`À TESTER` par benchmarks comparatifs) :** moteur 3D de production finale (`Blender EEVEE` vs `Cycles`), moteur 2D/typographie (`Motion Canvas`, `Remotion`, etc.), outil de compositing (`Blender Compositor`, etc.), pipeline d'assemblage/montage (`FFmpeg` et alternatives pilotables), pipeline sound design, format maître et éventuel rendu cloud déporté.
- **Statut NOVA ONE :** projet pilote destiné à éprouver toute la chaîne (`10–15 s` *Cinematic Product Reveal*). Modélisation suspendue ; `Greybox_v006 Variant B` retenue comme asset de référence pipeline ; `Greybox_v007` conservée comme candidate technique en attente d'approbation esthétique humaine.
