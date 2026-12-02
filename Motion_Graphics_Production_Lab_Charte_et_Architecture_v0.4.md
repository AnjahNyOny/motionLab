# Motion Graphics Production Lab
## Charte du projet et architecture de référence

**Version : 0.4 — 2 décembre 2026**  
**Statut : document de cadrage vivant** (succède à [`Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.3.md`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.3.md) et [`v0.2(3)`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.2(3).md), toutes deux conservées intactes comme archives historiques)

---

### Historique des changements (`v0.3 → v0.4`)
- **§1 & §2.A (Cibles élargies) :** intégration explicite des catégories de la directive stratégique (CGI produit, 2D/3D, logos/identités, Hero web, démos UI/apps, motion web & micro-interactions, typographie cinétique, publicités, réseaux sociaux).
- **§3.1 (Harmonisation inventaire) :** alignement de l'espace disque mesuré le `2026-12-02` (`~44 Go` libres, source vive dans [`LAB_STATUS.md`](./LAB_STATUS.md)).
- **§9.2–§9.5 (Gouvernance anti-dérive — Règles A à E) :** limitation stricte des cycles à `R1–R4` (aucune série `R5+` automatique), définition en 6 points de la fin d'une production (la perfection absolue n'est pas un critère de clôture), filtre obligatoire en 4 questions avant toute amélioration, priorité stratégique au développement du laboratoire polyvalent et distinction explicite *Améliorer une production* vs *Améliorer le laboratoire*.
- **§11 (Résolution de contradiction & clôture NOVA ONE) :** harmonisation avec `LAB_STATUS.md` sur le statut `VALIDÉ` (référence de travail pilote) du pipeline hybride `Blender + SVG/rsvg + FFmpeg` ; enregistrement de la **clôture officielle du pilote NOVA ONE** (`2026-12-02`, sans `Mission 13B` ni `R5`) et de la règle permanente de non-autorisation implicite (`§9.1`).

---

## 1. Mission

Construire un **laboratoire polyvalent de production Motion Design, CGI et expériences visuelles numériques, automatisé et assisté par des agents IA**, capable de concevoir, produire, inspecter, corriger et livrer des créations professionnelles de manière fiable, reproductible et capitalisable d'une production à l'autre.

Le système guide les agents IA (Antigravity / Gemini, Claude Code et futurs agents) afin qu'ils agissent comme une équipe de production complète : brief, direction artistique, conception, storyboard, création d'assets, animation, rendu, compositing, montage, design sonore, contrôle qualité indépendant, export et documentation.

---

## 2. Productions visées

### A. Priorité principale : contenus commerciaux, produit et numériques

Productions destinées aux produits, marques, sites web, applications et campagnes :

- présentations cinématiques de produits et CGI ;
- animations 2D et 3D ;
- animations de logos et identités visuelles ;
- animations Hero pour sites web ;
- démonstrations d'interfaces et d'applications ;
- Motion Design web et micro-interactions ;
- typographie cinétique ;
- vidéos publicitaires, de lancement et explications animées de fonctionnalités ;
- visuels statiques et campagnes animées pour les réseaux sociaux.

### B. Pipeline complémentaire : vidéo réaliste avec personnes `[À TESTER]`

Les plans réalistes mettant en scène des personnes pourront être générés séparément avec des outils vidéo IA (notamment Google Flow / modèles Veo disponibles au moment du projet), puis intégrés à des compositions contenant motion graphics, typographie, effets, transitions, éléments 3D et compositing. Aucun outil vidéo IA n'est garanti comme choix permanent.

### C. Ambition à long terme : publicité premium et niveau AAA

Le laboratoire doit pouvoir évoluer progressivement vers des publicités produit haut de gamme, environnements 3D complexes, simulations, matériaux/éclairages photoréalistes, compositing avancé et pipelines hybrides. Cette ambition est une direction de progression, pas une promesse automatique.

---

## 3. Principe fondamental : neutralité technologique

Le projet est indépendant des préférences technologiques personnelles. Chaque technologie est sélectionnée selon son adéquation créative, la qualité visuelle atteignable, la fiabilité du rendu, la compatibilité avec l'automatisation par agents, les possibilités d'inspection et de correction, les performances, le coût et la maintenabilité.

**Condition d'admissibilité :** un outil qui ne peut pas être piloté de manière exploitable par un agent IA ne peut pas intégrer le pipeline principal (MCP officiel/documenté, connecteur, API, SDK, CLI ou scripts).

Ne pas figer Vue, React, Remotion, Motion Canvas, Three.js, Blender ou une autre technologie par habitude avant benchmark comparatif approuvé. Plusieurs outils spécialisés peuvent coopérer dans un pipeline hybride.

### 3.1 Contraintes matérielles et environnement de référence

- **Machine de référence :** MacBook Air **`Apple M1`** (`8` CPU / `7` GPU Metal), **`8 Go` de mémoire unifiée** (`8 589 934 592` octets), stockage **`~44 Go` libres** sur `228 Go` (vérifié le `2026-12-02`, voir [`LAB_STATUS.md`](./LAB_STATUS.md) pour l'état vif), `macOS 27.2.1`.
- **Logiciels créatifs et techniques réellement installés sur le poste :**
  - `Blender 5.1.0` (Metal GPU OK ; exécution CLI hors sandbox requise sous ce poste pour éviter `SIGSEGV`) ;
  - `FFmpeg 9.0.1` + `ffprobe` (VideoToolbox H.264/HEVC/ProRes, `libx264`, `libx265`, `prores_ks`, `aac_at`) ;
  - `Figma 126.3.12` (MCP Figma configuré, `[À TESTER]` sur le lab) ;
  - `Node v21.7.1 / npm 10.8.3`, `Deno 2.9.6`, `Python 3.11.3` (`pillow`, `numpy`, `torch`, `demucs`, `openai-whisper`) ;
  - `Audacity 3.7.1.0` (GUI), `Godot 4.7.2`, `Inkscape 1.0`, `OBS 32.1.2`, `HandBrake 1.6.1`.
- **Confirmés ABSENTS :** **CapCut**, **DaVinci Resolve**, **Adobe After Effects / Premiere Pro**, `sox`, `imagemagick`.
- **Implication opérationnelle :** itérer via proxys légers et lots courts par plan ; surveiller la RAM (`< 8 Go`) et l'espace disque disponible ; envisager un rendu cloud externe uniquement si une production finale le justifie après autorisation.

### 3.2 Hiérarchie de sélection des outils

1. Pilotage réel par un agent IA (MCP, API, SDK, CLI ou scripts).
2. Compatibilité avec l'environnement matériel et logiciel (`M1 8 Go`).
3. Qualité visuelle et contrôle artistique.
4. Automatisation, reproductibilité et exécution par lots.
5. Inspection, diagnostic, correction et relance.
6. Coût, licence et contraintes d'utilisation.
7. Maturité, documentation, stabilité et maintenabilité.

---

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
10. Corrections ciblées (cadre `R1–R4`) et validation.
11. Rétrospective, capitalisation en ressources réutilisables et mise à jour mémoire.

---

## 5. Exigences pour les agents IA

Les agents doivent : comprendre le brief ; proposer une direction visuelle cohérente ; décomposer en plans ; justifier leurs choix techniques ; réutiliser les ressources validées ; piloter les outils de manière reproductible ; exécuter et inspecter réellement les rendus avant toute conclusion ; distinguer faits observés, interprétations et hypothèses ; corriger uniquement les défauts justifiés et mettre à jour la mémoire persistante.

---

## 6. Qualité et critères d'évaluation

Évaluation adaptée au type de production : clarté du message, direction artistique, composition/hiérarchie visuelle, timing/rythme/courbes, matériaux/lumière/rendu, typographie/lisibilité, cohérence inter-plans, compositing/audio, conformité technique de l'export (`ffprobe`) et adaptation aux formats cibles.

---

## 7. Apprentissage continu et promotion des règles

Progression obligatoire avant de transformer une observation en règle ou ressource du laboratoire :
`1. Observation` $\to$ `2. Hypothèse` $\to$ `3. Solution testée` $\to$ `4. Solution validée (inspectée)` $\to$ `5. Ressource réutilisable documentée`.

---

## 8. Organisation documentaire du laboratoire (`v0.4`)

1. **Mémoire automatique Antigravity / agents (`AGENTS.md` + `CLAUDE.md` + `.agents/skills/`) :** point d'entrée auto-chargé (`< 6 Ko`), léger et orienté routage.
2. **Tableau de bord opérationnel (`LAB_STATUS.md`) :** mission autorisée, roadmap, décisions actives, inventaire vérifié, rôles des agents.
3. **Documents structurants et références (racine du workspace) :**
   - `Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md` (présent document — principes durables) ;
   - [`Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.3.md`](./Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.3.md) (manuel opérationnel, rôles, comportement des agents et transmission) ;
   - [`Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) (historique chronologique, décisions et registre d'expériences) ;
   - [`Motion_Design_Engineering_Playbook_Agent_IA.md`](./Motion_Design_Engineering_Playbook_Agent_IA.md) (référence technique d'animation) ;
   - [`Manifeste_du_Motion_Design_Avancé___Directives_pour_Agent_IA.md`](./Manifeste_du_Motion_Design_Avance%CC%81___Directives_pour_Agent_IA.md) (source d'inspiration créative).
4. **Archives historiques préservées en lecture seule stricte :** `Charte v0.2(3)`, `Charte v0.3`, `Guide Maître v1.1(1)`, `Guide Maître v1.2`, `Journal v0.7`, ainsi que les versions archivées des projets (`Greybox_v004`–`v007`, `References`).

---

## 9. Gouvernance, statuts et règles anti-dérive

### 9.1 Vocabulaire obligatoire des statuts & règles d'intégrité
- Statuts obligatoires : **`PROPOSÉ`**, **`À TESTER`**, **`TESTÉ`**, **`VALIDÉ`**, **`NON CERTIFIÉ`**, **`ABANDONNÉ`**, **`REMPLACÉ`**.
- Aucune version antérieure ni aucun livrable de production archivé n'est supprimé ou écrasé.
- Aucun agent ne peut déclarer une validation artistique humaine à la place de l'utilisateur ni interpréter une autorisation ponctuelle comme une autorisation générale pour les missions suivantes.
- **Règle d'autorisation stricte (permanente) :** **Une suggestion, une recommandation ou une interprétation d'un agent ne constitue jamais une autorisation humaine.** Toute modification dépassant le périmètre explicitement approuvé doit être suspendue jusqu'à une nouvelle autorisation.

### 9.2 Priorité stratégique du laboratoire & distinction des deux objectifs (Règles D & E)
- **Priorité stratégique :** construire un système de production **polyvalent, reproductible, automatisable, pilotable par des agents IA, capable de produire plusieurs catégories de contenus, évolutif et documenté**.
- **Rôle des projets pilotes :** démontrer les capacités du laboratoire et en extraire des ressources réutilisables (scripts, templates, bibliothèques d'effets/transitions, procédures QA, skills, profils d'export, documentation de coûts/limites). Un projet pilote ne doit jamais monopoliser indéfiniment les ressources du laboratoire au détriment de son évolution.
- **Distinction obligatoire entre deux objectifs :**
  - **Améliorer une production :** augmenter la qualité d'un livrable particulier.
  - **Améliorer le laboratoire :** améliorer les méthodes, outils, scripts, presets, compétences et capacités réutilisables.
  - **Arbitrage :** lorsque les deux objectifs entrent en concurrence, la priorité stratégique revient au **développement du laboratoire**, sous réserve de livrer une production pilote conforme à son objectif initial.

### 9.3 Limitation des cycles de révision (Règle A)
- **Cycle de référence :**
  - **`R1`** : première version exploitable.
  - **`R2`** : correction des défauts importants.
  - **`R3`** : stabilisation et validation.
  - **`R4`** : intégration finale contrôlée, uniquement si nécessaire.
- **Interdiction des séries interminables :** aucune série automatique de révisions `R5`, `R6`, `R7`, etc.
- **Dérogation exceptionnelle :** une révision supplémentaire n'est autorisée que lorsqu'un défaut bloquant, une non-conformité importante ou un problème démontré compromet le résultat. Elle exige une **autorisation humaine distincte** et doit comporter obligatoirement :
  1. Un problème précisément identifié.
  2. Une justification.
  3. Un périmètre limité.
  4. Des critères d'acceptation.
  5. Un critère explicite de clôture.

### 9.4 Définition de la fin d'une production (Règle B)
Une production peut être déclarée terminée lorsque ces **6 critères** sont réunis :
1. Le brief initial est satisfait.
2. Les défauts bloquants sont corrigés.
3. La qualité est acceptable pour le support visé.
4. Les contrôles techniques sont réussis.
5. Les livrables sont exportés et documentés.
6. Les enseignements réutilisables sont capitalisés.

**La perfection absolue n'est pas un critère de clôture.**

### 9.5 Filtre obligatoire avant toute proposition d'amélioration (Règle C)
Avant de proposer une modification, l'agent doit répondre explicitement aux 4 questions suivantes :
1. Quel défaut concret cette modification corrige-t-elle ?
2. Quel bénéfice mesurable apporte-t-elle ?
3. Ce bénéfice justifie-t-il le temps, le coût et le risque de régression ?
4. Est-elle nécessaire pour atteindre l'objectif initial ?

Si la modification ne répond pas à un besoin suffisamment démontré, elle doit être **reportée ou abandonnée**.

---

## 10. Périmètre des références méthodologiques initiales

- **Motion Design Engineering Playbook :** référence d'ingénierie du mouvement (initialement orientée web/UI) à conserver et enrichir progressivement par les fiches vidéo/3D/compositing **validées**.
- **Manifeste du Motion Design Avancé :** recueil d'idées stylistiques et optiques à traiter comme source d'inspiration critique, jamais comme lois absolues.

---

## 11. État technologique & statut final clôturé du pilote NOVA ONE

- **Architecture pilote NOVA ONE (`VALIDÉ` comme référence de travail pilote) :** pipeline hybride `Blender 5.1.0` (`EEVEE` préviz `540p` + `Cycles Metal 1080p` par lots courts `12–15 f` avec pauses `60 s`) + `SVG / rsvg-convert` + `FFmpeg libx264 CRF 18` + `ffprobe` (`loudnorm` 2 passes `-14,0 LUFS`).
- **Moteurs & domaines non encore tranchés pour la polyvalence Lab (`À TESTER` post-NOVA ONE) :** moteur 2D/UI/typographie avancé (`Motion Canvas`, `Remotion`, `Figma MCP`), compositing nodal avancé (`Blender Compositor`), sound design automatisé, vidéo IA hybride (`Veo / Flow`) et éventuel rendu cloud déporté.
- **Statut final officiel de NOVA ONE (`CLÔTURÉ` le `2026-12-02` en tant que pilote) :**
  - Intégration technique `Mission 13A-R4` **`VALIDÉ`** et correction de conformité `D5` (`NOVA_ONE_SHOT_04B_r4_compliant.blend`, `master_render_preset_r4_compliant.json`) **`VALIDÉ`**.
  - LookDev évalué humainement sur les planches et la prévisualisation (favorable pour clôture du pilote, sans certification d'un film final prêt à livrer).
  - Film final `Cycles 1080p` (`312 f`) **non produit** (`ABANDONNÉ`) ; audio final et micro-grain `8-bit` **non finalisés** (`NON CERTIFIÉ`) ; **aucune `Mission 13B`, aucune `R5` et aucun nouveau rendu autorisés**.
  - Toutes les scènes (`*_prod.blend`, `*_r4.blend`, `SHOT_04B_r4_compliant`), presets, scripts, audits, planches et rapports sont conservés en lecture seule.
  - **Suite stratégique :** capitalisation des enseignements et ressources réutilisables du Lab, puis nouveaux pilotes représentatifs d'autres catégories.
