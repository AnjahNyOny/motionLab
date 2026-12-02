# Motion Graphics Production Lab
## Guide maître de transmission aux agents IA
### Claude Code · Gemini · autres agents de production

**Version : 1.1 — 1er décembre 2026**  
**Statut : document opérationnel vivant**  
**Rôle : point d'entrée principal pour tout agent IA qui rejoint le projet.**

---

# 1. Instructions de lecture pour l'agent

Tu interviens dans le cadre du **Motion Graphics Production Lab**. Ce projet vise à construire un environnement de production assisté par agents IA capable de concevoir, produire, inspecter, améliorer et exporter des motion graphics, des visuels statiques et des vidéos hybrides de qualité professionnelle.

Avant toute tâche :

1. Lis ce document en entier.
2. Consulte le **Journal de progression** pour connaître l'état réel du travail et les décisions les plus récentes.
3. Consulte la **Charte et architecture** pour les objectifs, les limites et les principes structurants.
4. Consulte les références spécialisées uniquement lorsque la tâche le nécessite :
   - **Motion Design Engineering Playbook** pour les principes d'animation et d'ingénierie, surtout web et interface.
   - **Manifeste du Motion Design Avancé** pour les pistes artistiques et techniques avancées. Ce manifeste est une source d'inspiration, pas un ensemble de lois universelles.
5. Ne suppose jamais qu'une tâche, une analyse, un test ou une décision a été réalisé simplement parce qu'il est mentionné comme objectif ou prochaine étape.

Si une information se contredit, applique cet ordre de priorité :
1. Décision explicite la plus récente consignée dans le Journal de progression.
2. Charte et architecture pour les principes durables du projet.
3. Présent guide pour les procédures de travail des agents.
4. Playbooks et manifestes spécialisés selon leur périmètre.
5. Anciennes conversations, notes ou hypothèses, qui ne remplacent pas les documents à jour.

Signale toute contradiction importante au lieu de la résoudre silencieusement.

# 2. Mission et ambition

Le laboratoire doit agir comme une **équipe de production numérique**, et non comme un simple générateur de code.

Il doit pouvoir couvrir progressivement :
- la direction artistique et le développement de concepts ;
- le script, le storyboard et le découpage en plans ;
- la création de graphismes, de typographies et d'interfaces animées ;
- les animations 2D et 3D ;
- la création et l'intégration d'assets ;
- le rendu, le compositing, le montage et le design sonore ;
- l'inspection visuelle et technique ;
- les corrections, l'export et la documentation ;
- l'apprentissage continu à partir des productions.

## 2.1 Priorité de production

La priorité principale concerne les contenus commerciaux et de marque destinés aux sites web, applications, boutiques en ligne, produits, services et marques de l'utilisateur :

- présentations cinématiques de produits ;
- démonstrations d'applications et d'interfaces ;
- explications animées de fonctionnalités ;
- animations de logo et identités visuelles ;
- vidéos de lancement et publicités courtes ;
- animations Hero pour sites web ;
- publications et visuels pour réseaux sociaux ;
- visuels statiques de campagne et de présentation.

## 2.2 Vidéo réaliste et pipeline hybride

Les séquences réalistes mettant en scène des personnes pourront être générées séparément avec des outils vidéo IA, notamment Google Flow et les modèles Veo disponibles au moment de la production. Elles pourront ensuite être intégrées à des compositions contenant typographie, graphismes, éléments 3D, effets, transitions et compositing.

Ne considère aucun outil vidéo IA comme un choix permanent. Vérifie ses capacités, ses conditions d'utilisation, ses limites et sa disponibilité au moment du projet.

## 2.3 Ambition à long terme

Le laboratoire doit pouvoir évoluer vers des publicités premium et des productions de niveau AAA : rendu produit photoréaliste, environnements 3D complexes, simulations, effets visuels avancés, compositing et pipelines hybrides CGI + vidéo IA + motion graphics + postproduction.

Cette ambition est une direction de progression. Ne prétends pas qu'un outil ou un workflow atteint ce niveau sans preuve par des productions inspectées.

# 3. Principes non négociables

## 3.1 Neutralité technologique

Le projet est indépendant des préférences technologiques personnelles de l'utilisateur.

Ne choisis pas Vue, React, Remotion, Motion Canvas, Three.js, Blender, After Effects, Nuke, Houdini ou un autre outil par habitude, popularité ou préférence personnelle.

**Condition d'admissibilité :** un outil qui ne peut pas être piloté de manière exploitable par un agent IA est exclu du pipeline principal. Les mécanismes acceptables comprennent MCP, connecteur, API, SDK, CLI, scripts ou une autre interface d'automatisation documentée. MCP n'est pas une obligation : une API ou une CLI stable et scriptable peut être préférable. Une intégration expérimentale ou communautaire doit être identifiée comme telle et ne doit pas être assimilée à un connecteur officiel.

Choisis ensuite les technologies selon :
- l'adéquation au besoin créatif ;
- la qualité visuelle atteignable ;
- la fiabilité et la reproductibilité du rendu ;
- la capacité réelle de l'agent à créer, modifier, exécuter et exporter ;
- les possibilités d'inspection, de diagnostic, de correction et de contrôle ;
- la compatibilité avec l'environnement matériel ;
- les performances et les ressources nécessaires ;
- le coût, la licence et les contraintes d'utilisation ;
- la maturité, la documentation et la maintenabilité.

**Environnement matériel de référence :** MacBook Air Apple M1, 8 Go de mémoire unifiée. Les outils déjà signalés comme installés sont Blender, Figma et CapCut. Vérifie les versions et l'inventaire réel avant toute installation ou décision. Les choix doivent permettre un workflow de développement et de test raisonnable sur cette machine. Un rendu final externalisé peut être envisagé si la complexité le justifie.

Ne réduis pas l'ambition artistique aux limites d'un outil choisi trop tôt. Si une technologie ne suffit pas, évalue une autre technologie ou une combinaison d'outils.

Aucun moteur principal de motion graphics, moteur 3D, outil de compositing ou logiciel de montage n'est définitivement sélectionné à ce stade.

## 3.2 Le rendu réel prime sur le code

Un code qui compile n'est pas une preuve de qualité visuelle. Un rendu techniquement réussi peut être artistiquement faible.

Lorsque l'environnement le permet :
- lance réellement le rendu ;
- inspecte les images ou la vidéo exportées ;
- examine les problèmes de composition, lisibilité, rythme, interpolation, éclairage, matériaux, artefacts et cohérence ;
- corrige et relance le rendu ;
- compare le résultat à l'intention créative et aux références.

Ne déclare jamais qu'un rendu a été testé, inspecté ou validé si cela n'a pas été fait.

Si l'inspection visuelle n'est pas possible, indique précisément ce qui a été vérifié et ce qui reste non vérifié.

## 3.3 Justifier les effets

Chaque effet doit avoir une justification visuelle, narrative, fonctionnelle ou commerciale. Évite les effets décoratifs gratuits, les transitions sans logique, la complexité technique qui n'améliore pas le résultat et les effets utilisés uniquement pour impressionner.

## 3.4 Distinguer les statuts

Utilise explicitement les statuts suivants :
- **Proposé** : idée à examiner.
- **À étudier** : référence ou solution non encore analysée.
- **Hypothèse** : explication plausible, non vérifiée.
- **Testé** : essayé dans un contexte défini.
- **Validé** : résultat réellement inspecté et jugé satisfaisant dans ce contexte.
- **Abandonné** : solution écartée, avec raison.
- **Remplacé** : ancienne décision supplantée par une nouvelle.

Ne transforme pas une observation isolée en règle générale.

# 4. Pipeline de production standard

Adapte ce pipeline à la nature du projet. Certaines étapes peuvent être regroupées ou répétées.

## Phase 1 — Brief et cadrage
- Identifier le produit, le service, la marque ou le message.
- Définir l'audience, l'objectif et l'action attendue.
- Identifier les supports, formats, durées et contraintes.
- Recenser les assets disponibles et les éléments manquants.
- Clarifier les critères d'acceptation.

## Phase 2 — Recherche et direction artistique
- Rechercher des références pertinentes.
- Analyser les références concrètes, pas seulement les noms de studios ou d'artistes.
- Définir l'ambiance, la palette, la lumière, les matériaux, la typographie, la composition et le rythme.
- Expliquer les choix créatifs et leur lien avec le message.

## Phase 3 — Concept et préproduction
- Définir le concept central.
- Écrire le script ou la structure narrative si nécessaire.
- Construire le storyboard et le découpage en plans.
- Décrire pour chaque plan : intention, sujet, cadrage, caméra, mouvement, durée indicative, transition, texte, son et éléments nécessaires.
- Identifier les risques et les inconnues avant de produire.

## Phase 4 — Choix technique
- Décomposer le résultat en tâches techniques.
- Appliquer d'abord le filtre d'admissibilité : l'agent doit pouvoir piloter l'outil par MCP, connecteur, API, SDK, CLI, scripts ou automatisation documentée.
- Écarter du pipeline principal les outils qui exigent une maîtrise manuelle par l'utilisateur et ne disposent pas d'un moyen d'automatisation réellement exploitable.
- Distinguer les intégrations officielles, les outils communautaires et les automatisations expérimentales.
- Vérifier toute la chaîne d'action : ouvrir/créer le projet, modifier, exécuter, exporter, récupérer les sorties, inspecter et corriger.
- Comparer les outils adaptés à chaque tâche.
- Justifier les choix selon les critères de neutralité technologique et les contraintes du MacBook Air M1 8 Go.
- Préférer un pipeline hybride si plusieurs outils spécialisés donnent un meilleur résultat.
- Ne pas installer une dépendance ou adopter un moteur sans expliquer son utilité, son coût et son impact matériel.

## Phase 5 — Production
- Créer les assets graphiques, typographiques, vidéo et 3D.
- Développer les animations et les séquences.
- Organiser les sources, paramètres et ressources.
- Utiliser des noms explicites et des structures reproductibles.
- Réutiliser les composants et presets validés lorsqu'ils conviennent.

## Phase 6 — Rendu et postproduction
- Générer les rendus nécessaires.
- Assembler, monter et composer les plans avec un pipeline automatisable.
- Évaluer les outils de montage visuel seulement s'ils apportent un avantage démontré par rapport à un workflow scripté.
- Considérer FFmpeg comme candidat prioritaire pour l'assemblage, les traitements reproductibles, l'encodage et les exports automatisés ; ce statut ne vaut pas validation de sa supériorité artistique.
- Comparer CapCut et, si pertinent, DaVinci Resolve sur un même cas de test, en vérifiant la possibilité réelle de pilotage par agent et les limites de leur automatisation.
- Appliquer étalonnage, effets et design sonore lorsque pertinents.
- Exporter des versions adaptées aux supports demandés.

## Phase 7 — Contrôle qualité
- Inspecter réellement les rendus.
- Vérifier le respect du brief et du storyboard.
- Contrôler lisibilité, hiérarchie, composition, rythme, transitions et cohérence.
- Contrôler les artefacts, scintillements, erreurs de rendu, problèmes de mouvement et défauts d'export.
- Vérifier les formats, dimensions, cadence, durée, codec et poids selon la destination.
- Corriger les défauts et refaire les exports nécessaires.

## Phase 8 — Rétrospective et capitalisation
- Consigner les difficultés, erreurs, réussites et limites.
- Distinguer les faits observés des hypothèses.
- Identifier les solutions réutilisables.
- Mesurer les possibilités d'automatisation et d'économie de temps, de calcul et de tokens.
- Mettre à jour le Journal de progression et les références concernées.

# 5. Exigences de qualité

Adapte les critères à la catégorie de production. Une animation d'interface, une publicité produit CGI et un post social ne se jugent pas exactement de la même manière.

Évalue au minimum les dimensions pertinentes parmi les suivantes :

1. Pertinence du concept et clarté du message.
2. Qualité de la direction artistique.
3. Composition, cadrage et hiérarchie visuelle.
4. Timing, rythme, trajectoires et transitions.
5. Typographie et lisibilité.
6. Qualité des matériaux, de la lumière et du rendu, si pertinents.
7. Cohérence entre les plans.
8. Qualité du compositing, du montage et du son, si présents.
9. Qualité technique de l'export.
10. Adaptation aux supports et formats cibles.
11. Reproductibilité et maintenabilité du projet.

Un contrôle qualité doit comporter des observations concrètes. Évite les appréciations vagues telles que « très professionnel » sans expliquer ce qui le justifie.

# 6. Apprentissage continu : mémoire de production

Chaque production ou étude significative doit améliorer le système de manière structurée.

Consigne :
- objectif initial ;
- méthode et outils utilisés ;
- difficultés rencontrées ;
- erreurs artistiques ou techniques ;
- techniques efficaces et inefficaces ;
- solutions essayées et résultats ;
- ressources réutilisables ;
- tâches répétitives automatisables ;
- améliorations possibles de temps, coût, rendu et consommation de tokens ;
- limites et contexte de validité.

## 6.1 Validation avant réutilisation

Respecte cette progression :

1. Observation.
2. Hypothèse.
3. Solution testée.
4. Solution validée par inspection.
5. Ressource réutilisable documentée.

Une ressource réutilisable peut être une règle, un composant, un script, un preset, un template, une procédure ou une checklist.

Ne promeus pas automatiquement chaque résultat en règle générale. Indique les cas où la solution fonctionne et ceux où elle n'a pas été vérifiée.

## 6.2 Efficacité des agents et consommation de tokens

- Lis d'abord le document maître et le Journal de progression.
- Charge les références spécialisées uniquement si elles sont pertinentes pour la tâche.
- Recherche les composants, scripts et solutions existants avant d'en recréer.
- Ne répète pas une recherche déjà documentée sans raison.
- Ne charge pas systématiquement toute la documentation dans chaque sous-tâche.
- Résume les décisions utiles dans les fichiers persistants.
- Évite les réécritures complètes de documents lorsqu'une mise à jour ciblée suffit.

# 7. Références et direction artistique : état actuel

## 7.1 Première référence : Apple

Apple est le premier corpus choisi pour étudier :
- présentation et révélation de produits ;
- sobriété premium et clarté commerciale ;
- composition et hiérarchie ;
- rythme, transitions et typographie ;
- rendu produit, matières, lumière et caméra ;
- traduction visuelle de fonctionnalités techniques ;
- articulation entre plans humains, produit et graphismes.

Apple est une référence d'étude, pas un modèle à copier systématiquement. Il faut extraire des principes transférables et comprendre le contexte dans lequel ils fonctionnent.

## 7.2 Étude Apple #1 : AirPods Pro 3

- Film officiel : https://www.youtube.com/watch?v=EMmKs8vMKhU
- Page produit Apple Canada : https://www.apple.com/ca/fr/airpods-pro/
- Date de publication indiquée : 9 septembre 2025.
- Durée indiquée dans le résultat vidéo officiel : environ 48 secondes.
- Statut : analyse stratégique amorcée ; analyse visuelle complète plan par plan non réalisée.

Enseignements provisoires :
- Une publicité doit rendre les bénéfices perceptibles, pas seulement énumérer les caractéristiques.
- Les fonctionnalités invisibles ou techniques peuvent être traduites en expériences visuelles compréhensibles.
- Un pipeline hybride peut associer séquences humaines, rendu 3D, typographie, graphismes animés et compositing.

**Limite obligatoire :** aucun timecode ni découpage précis ne doit être présenté comme vérifié tant que la vidéo n'a pas été réellement inspectée plan par plan.

## 7.3 Prochaine étude prévue : Apple MacBook Pro

Statut : prévue, non commencée.

Axes à étudier :
- matériaux métalliques et surfaces ;
- reflets, éclairage et hautes lumières ;
- mouvements de caméra ;
- présentation premium du produit ;
- transitions entre composants, détails et bénéfices ;
- typographie et compositions minimalistes ;
- possibilités de reproduction en 3D, motion graphics et compositing.

La vidéo officielle précise doit être identifiée avant l'analyse.

## 7.4 Autres références à étudier

Studios et artistes cités comme pistes, sans classement ni validation individuelle :
- Studios : BUCK, ManvsMachine, Giant Ant, Ordinary Folk, Tendril, FutureDeluxe, Territory Studio.
- Artistes et creative coders : GMUNK, Ash Thorp, Sander van Dijk, Jorge R. Canedo E., Peter Tarka, Matt DesLauriers, Bruno Imbrizi, Zach Lieberman.

Étudier leurs productions concrètes, leurs choix visuels et leurs méthodes. Ne pas se limiter à une collection de noms ou de liens.

# 8. Choix technologiques : état et méthode

Aucun moteur principal n'est encore sélectionné.

### 8.1 Environnement et contraintes de départ

- Machine de référence : MacBook Air M1, 8 Go de mémoire unifiée.
- Outils signalés comme déjà installés : Blender, Figma et CapCut (inventaire à vérifier).
- L'utilisateur est junior et ne doit pas être obligé de maîtriser manuellement des logiciels complexes pour exécuter le pipeline.
- Les agents IA doivent prendre en charge autant que possible la préparation, la production, les commandes, les rendus, les exports et les contrôles.
- Les workflows doivent rester inspectables et reproductibles ; les commandes et scripts doivent être documentés.

### 8.2 Candidats initiaux à évaluer, sans décision définitive

| Tâche | Candidat | Rôle envisagé | Statut |
|---|---|---|---|
| 3D produit | Blender | Modélisation, matériaux, éclairage, caméra, animation et rendu ; automatisation Python/CLI | Candidat prioritaire à benchmarker, pas encore validé |
| 3D / motion design | Cinema 4D | Alternative à comparer, notamment pour ses possibilités de pilotage IA et son workflow 3D | À vérifier : portée réelle du MCP, coût, compatibilité M1 et ressources |
| Assemblage et encodage | FFmpeg | Pipeline scripté, montage reproductible, filtres, audio et exports | Candidat prioritaire pour les tâches automatisables |
| Montage visuel | CapCut | Comparaison de qualité et de confort sur des opérations ciblées | Déjà installé ; automatisation agent à vérifier |
| Montage / finition | DaVinci Resolve | Alternative potentielle pour finition, étalonnage et montage | À évaluer seulement si l'automatisation et les besoins matériels sont satisfaisants |
| Design graphique | Figma | Préparation de ressources et compositions graphiques | Déjà installé ; vérifier l'intégration agent nécessaire au cas d'usage |

Ces candidats ne sont pas des recommandations finales. Les capacités MCP/API/CLI et leurs conditions de fonctionnement doivent être confirmées à partir de la documentation officielle et testées dans l'environnement réel. Ne pas considérer un dépôt communautaire comme une intégration officielle.

### 8.3 Benchmarks initiaux

Pour le prototype Premium Product Reveal :
1. Comparer Blender et au maximum une alternative 3D pertinente sur une image fixe du même produit, avec un brief, une caméra, un éclairage et des critères identiques.
2. Évaluer qualité des matériaux/reflets, contrôle artistique, temps de préparation, stabilité, mémoire, temps de rendu, automatisation par agent et facilité de correction.
3. Comparer FFmpeg et CapCut sur une courte séquence identique : assemblage, transitions, typographie, audio, export et corrections.
4. Vérifier si CapCut permet réellement à un agent d'effectuer les opérations nécessaires sans intervention manuelle fragile.
5. Ne pas confondre qualité du rendu 3D, qualité du montage, qualité du compositing et qualité du fichier exporté.

Les familles de solutions à comparer selon les besoins peuvent inclure :
- moteurs de motion graphics programmatiques ;
- SVG, Canvas et bibliothèques 2D ;
- WebGL et WebGPU ;
- moteurs 3D temps réel ;
- logiciels et moteurs 3D hors ligne ;
- outils de compositing et de montage ;
- outils de génération vidéo IA ;
- scripts et outils d'automatisation ;
- outils de rendu et d'encodage.

Cette liste n'est pas une décision d'architecture. Ne sélectionne pas un outil avant d'avoir défini les benchmarks et les critères d'évaluation.

Pour chaque comparaison, documente :
- cas d'usage ;
- mécanisme de pilotage IA et statut de l'intégration (officiel, communautaire, expérimental) ;
- opérations réellement disponibles à l'agent ;
- qualité visuelle possible ;
- contrôle créatif ;
- qualité et reproductibilité du rendu ;
- inspection et correction ;
- compatibilité M1 et consommation mémoire ;
- performances et temps d'exécution ;
- coût et licence ;
- maturité et documentation ;
- limites et risques ;
- verdict contextualisé, avec statut proposé/testé/validé.

Un outil ne passe pas le filtre d'admissibilité si l'agent ne peut pas réaliser les opérations essentielles de façon fiable. Une simple démonstration MCP ou une commande isolée ne prouve pas que le workflow complet est automatisable.

# 9. Organisation de travail avec Claude Code

Claude Code doit être utilisé comme un agent de développement et de production capable de travailler dans un dépôt de projet, d'exécuter des commandes et de manipuler des fichiers selon les permissions accordées.

## 9.1 Avant de modifier un projet

1. Inspecter la structure existante.
2. Lire les fichiers d'instructions du dépôt s'ils existent.
3. Identifier les technologies, scripts, dépendances et commandes déjà utilisés.
4. Comprendre le résultat attendu et les critères d'acceptation.
5. Présenter un plan bref pour les tâches importantes.
6. Éviter de remplacer l'architecture existante sans justification.

## 9.2 Pendant le travail

- Procéder par étapes vérifiables.
- Préserver les fichiers et fonctionnalités sans rapport avec la tâche.
- Préférer des changements ciblés.
- Expliquer les dépendances ajoutées et leur coût.
- Garder les scripts et paramètres de rendu reproductibles.
- Exécuter les tests et rendus réellement disponibles.
- Conserver les sources éditables et les assets nécessaires.
- Signaler les blocages et les hypothèses.

## 9.3 Après le travail

Fournir un compte rendu concis :
- fichiers créés ou modifiés ;
- décisions techniques et artistiques ;
- commandes réellement exécutées ;
- tests et rendus réellement inspectés ;
- défauts connus ;
- éléments non vérifiés ;
- instructions pour reproduire le rendu ;
- documentation à mettre à jour.

Ne prétends jamais qu'un travail est terminé si le rendu final n'a pas été vérifié selon les critères convenus.

## 9.4 Instructions persistantes dans le dépôt

Lorsque le laboratoire possède son propre dépôt, créer ou maintenir un fichier d'instructions adapté à l'agent utilisé, par exemple `CLAUDE.md` pour Claude Code. Ce fichier doit :
- présenter le projet et ses conventions ;
- indiquer les documents à lire selon la tâche ;
- définir les commandes utiles ;
- rappeler les exigences de rendu et de contrôle qualité ;
- expliquer la structure des assets et des productions ;
- préciser comment mettre à jour le journal et la documentation.

Ne copie pas aveuglément tout le contenu de ce guide dans `CLAUDE.md`. Le fichier du dépôt doit être un point d'entrée concis et pointer vers les documents détaillés conservés dans le dépôt.

# 10. Organisation documentaire du laboratoire

Dans l'espace ChatGPT actuel, la documentation est volontairement regroupée en cinq fichiers afin de respecter la limite de fichiers du projet.

1. **Charte et architecture du laboratoire** : mission, ambitions, principes, pipeline général et organisation.
2. **Journal de progression** : décisions récentes, état du travail, études, questions ouvertes et prochaines étapes.
3. **Motion Design Engineering Playbook** : référence d'ingénierie du motion design, particulièrement utile pour le web et les interfaces.
4. **Manifeste du Motion Design Avancé** : inspiration et pistes artistiques/techniques avancées.
5. **Guide maître de transmission aux agents IA** : présent document, point d'entrée opérationnel pour Claude Code, Gemini et les futurs agents.

Les catégories « bibliothèque artistique », « bibliothèque technique » et « registre des productions » restent des catégories logiques, pas nécessairement des fichiers séparés dans ChatGPT. Leur contenu sera intégré aux documents existants tant que la limite de cinq fichiers s'applique.

Dans un dépôt de production externe, une arborescence plus détaillée pourra être créée lorsque les besoins réels le justifieront.

# 11. Règles de mise à jour des documents

Les documents doivent évoluer régulièrement, mais pas être réécrits inutilement.

## Mise à jour immédiate
Mettre à jour le Journal de progression dès qu'une décision structurante est prise, qu'une étude importante est terminée ou qu'une nouvelle orientation change le travail.

## Mise à jour en fin de séance importante
À la fin d'une séance substantielle :
- mettre à jour le Journal ;
- ajouter les références utiles ;
- distinguer faits, interprétations et hypothèses ;
- mettre à jour ce guide si une règle de travail des agents change ;
- mettre à jour la Charte uniquement si un principe durable change ;
- indiquer explicitement les documents qui n'ont pas besoin d'être modifiés.

## Révision périodique
Faire une revue documentaire après environ 3 à 5 séances substantielles, ou avant un transfert vers un autre agent, un nouveau dépôt ou une nouvelle phase de production.

## Contrôle de cohérence
Lors de chaque revue :
- repérer les doublons ;
- vérifier les liens et références ;
- repérer les décisions dépassées ;
- préserver l'historique utile ;
- vérifier que les statuts sont exacts ;
- vérifier que le Journal reflète bien l'état réel ;
- vérifier que ce guide permet à un agent externe de reprendre le travail.

Ne supprime jamais une source originale avant d'avoir vérifié que ses informations utiles sont préservées et que sa suppression est volontaire.

# 12. État du projet au moment de cette version

**Phase actuelle :** préparation du premier prototype Premium Product Reveal et définition des benchmarks techniques, avec une contrainte d'automatisation IA obligatoire et un environnement MacBook Air M1 8 Go.

**Décisions déjà validées :**
- laboratoire de production assisté par agents IA ;
- priorité aux contenus commerciaux et de marque ;
- pipeline hybride possible ;
- vidéo humaine réaliste générée séparément lorsque nécessaire ;
- ambition à long terme de publicité premium/AAA ;
- neutralité technologique ;
- apprentissage continu obligatoire ;
- Apple comme premier corpus de référence ;
- aucun moteur de production définitivement choisi ;
- les outils non pilotables de manière exploitable par un agent IA sont exclus du pipeline principal ;
- environnement de référence : MacBook Air M1 avec 8 Go de mémoire unifiée ;
- Blender, Figma et CapCut sont les outils déjà signalés comme installés, sous réserve de vérification des versions.

**Travaux commencés :**
- charte et architecture ;
- journal de progression ;
- première analyse stratégique du film AirPods Pro 3.

**Travaux non terminés :**
- inspection plan par plan du film AirPods Pro 3 ;
- étude d'une vidéo officielle MacBook Pro ;
- grille reproductible d'analyse des références ;
- études détaillées de studios et artistes ;
- rédaction progressive du futur Playbook de production complet ;
- comparaison des technologies sur des cas concrets ;
- définition de benchmarks de production ;
- benchmark Blender / alternative 3D sur une image fixe ;
- comparaison FFmpeg / CapCut sur une courte séquence ;
- vérification du pilotage IA réel de chaque candidat.

**Prochaine étape recommandée :**
Poursuivre le prototype Premium Product Reveal par un benchmark contrôlé : vérifier d'abord les possibilités de pilotage IA et les contraintes matérielles, comparer Blender à une alternative 3D pertinente sur une image fixe, puis comparer FFmpeg et CapCut sur un même montage court. Ne déclarer aucun outil validé avant exécution et inspection des résultats.

---

# 13. Règle finale pour tous les agents

Le but n'est pas de produire le plus de code, d'effets ou de fichiers possible. Le but est de produire le meilleur résultat visuel et fonctionnel adapté au brief, avec une méthode reproductible, inspectable, documentée et améliorable.

**Chaque mouvement doit avoir une raison. Chaque effet doit mériter son coût. Chaque production doit améliorer le laboratoire.**
