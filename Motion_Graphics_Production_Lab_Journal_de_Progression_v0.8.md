# Motion Graphics Production Lab
## Journal de progression et décisions

**Version : 0.8 — 1er décembre 2026**  
*(Prolonge `Motion_Graphics_Production_Lab_Journal_de_Progression_v0.7.md`, conservé intact comme historique jusqu'à la section 19.)*


**Version : 0.7 — 1er décembre 2026**  
**Rôle :** mémoire de travail du projet. Ce document est mis à jour régulièrement et conserve l'historique des décisions importantes.

---

## 1. État actuel du projet

Le projet est en phase de cadrage créatif et de constitution des références artistiques. L'objectif est de bâtir un laboratoire de production assisté par agents IA, capable de créer des motion graphics commerciaux, des visuels statiques et des productions vidéo hybrides, avec une ambition à long terme de publicité premium et de niveau AAA.

La priorité immédiate est de construire une base artistique et méthodologique solide avant de figer les moteurs et outils de production.

## 2. Décisions validées

| Sujet | Décision | Statut |
|---|---|---|
| Objectif | Construire un laboratoire de production, pas seulement une bibliothèque d'animations web | Validé |
| Productions prioritaires | Contenus commerciaux pour sites, applications, boutiques, produits, services et marques | Validé |
| Vidéo réaliste | Utiliser au besoin des séquences IA avec personnes, puis les intégrer au pipeline graphique | Validé comme orientation |
| Ambition | Évoluer vers des publicités premium et productions hybrides CGI/vidéo IA/motion graphics | Validé comme ambition long terme |
| Agents | Claude Code ou Gemini pourront exécuter une grande partie du travail de production | Orientation validée |
| Neutralité technologique | Choisir les outils selon le besoin créatif et la qualité atteignable, sans préférence préalable | Validé |
| Automatisation IA obligatoire | Un outil non pilotable de manière exploitable par un agent IA (MCP, connecteur, API, SDK, CLI, scripts ou automatisation documentée) est exclu du pipeline principal | Validé |
| MCP | MCP est un moyen possible, mais pas une obligation ; une API ou CLI stable peut être préférable | Validé |
| Environnement de référence | MacBook Air M1, 8 Go de mémoire unifiée ; Blender, Figma et CapCut signalés comme déjà installés | Validé comme contrainte de départ, inventaire à vérifier |
| Montage automatisé | FFmpeg est un candidat prioritaire pour l'assemblage et l'export scriptés ; sa supériorité artistique n'est pas présumée | Candidat à tester |
| CapCut | Reste candidat pour les opérations où son rendu ou son interface apporte un avantage ; pilotage agent à vérifier | À vérifier |
| Cinema 4D | Reste candidat 3D, sous réserve de vérifier MCP, coût, compatibilité M1 et ressources | À étudier |
| Architecture | Autoriser un pipeline hybride composé de plusieurs outils spécialisés | Validé |
| Apprentissage continu | Chaque production doit alimenter une rétrospective et améliorer les ressources réutilisables | Validé |
| Choix du moteur | Ne pas choisir Remotion ou un autre moteur avant comparaison des besoins et solutions | Décision explicite |
| Première référence artistique | Apple | Validé |

## 3. Méthode d'apprentissage continu

À chaque production ou étude significative, consigner :

1. Ce qui était recherché.
2. Ce qui a été tenté ou observé.
3. Les difficultés et erreurs.
4. Les techniques efficaces ou inefficaces.
5. Les solutions testées et leurs résultats.
6. Les éléments réutilisables.
7. Les possibilités d'automatisation.
8. Les améliorations de temps, coût, rendu et consommation de tokens.
9. Les limites et contextes où les conclusions sont valides.

Une observation ne devient pas automatiquement une règle. Utiliser les statuts : observation, hypothèse, testé, validé, abandonné.

## 4. Études de références artistiques

### 4.1 Apple : première direction de référence

**Statut : étude en cours.** Apple est le premier corpus choisi pour étudier la présentation de produits, la sobriété premium, la clarté commerciale, le rythme, les transitions, la typographie, le rendu produit et la mise en scène.

L'étude doit ensuite s'élargir à des studios et artistes spécialisés en motion design, CGI, publicité et creative coding. Les références citées comme pistes à examiner comprennent notamment BUCK, ManvsMachine, Giant Ant, Ordinary Folk, Tendril, FutureDeluxe, Territory Studio, GMUNK, Ash Thorp, Sander van Dijk, Jorge R. Canedo E., Peter Tarka, Matt DesLauriers, Bruno Imbrizi et Zach Lieberman. Cette liste est un point de départ, pas un classement ni une validation de chaque référence.

### 4.2 Étude Apple #1 : AirPods Pro 3

- **Référence :** film de présentation Apple AirPods Pro 3.
- **Date de publication indiquée :** 9 septembre 2025.
- **Durée indiquée dans le résultat vidéo officiel :** environ 48 secondes.
- **Vidéo :** https://www.youtube.com/watch?v=EMmKs8vMKhU
- **Page produit Apple Canada (français) :** https://www.apple.com/ca/fr/airpods-pro/
- **Statut :** première analyse stratégique amorcée ; analyse plan par plan non réalisée.

#### Axes d'analyse retenus

1. Direction artistique et identité visuelle.
2. Mise en scène et présence humaine.
3. Motion design, transitions et rythme.
4. Rendu produit, matières, lumière et caméra.
5. Narration commerciale et présentation des fonctionnalités.
6. Faisabilité de reproduction et choix de pipeline.

#### Enseignements provisoires

- La présentation d'un produit doit rendre ses bénéfices perceptibles, pas seulement énumérer des caractéristiques.
- Les fonctionnalités invisibles ou techniques peuvent être traduites en expériences visuelles compréhensibles.
- Une production hybride peut associer séquences humaines, rendu 3D du produit, typographie, graphismes animés et compositing.
- Cette approche peut être adaptée aux applications, services, sites et produits de l'utilisateur.

Ces éléments sont des enseignements de cadrage issus de la première discussion et de la page produit officielle. Ils ne constituent pas une analyse vérifiée de chaque plan du film.

#### Limite de l'analyse actuelle

Le film n'a pas encore fait l'objet d'une inspection visuelle complète, plan par plan. Aucun timecode ni découpage précis ne doit être présenté comme vérifié. Pour effectuer cette analyse, il faudra examiner réellement la vidéo ou travailler à partir d'une série de captures/repères temporels.

### 4.3 Étude Apple #2 : MacBook Pro avec M5 Pro et M5 Max

- **Référence produit officielle :** communiqué Apple du 3 mars 2026.
- **Source :** https://www.apple.com/ca/fr/newsroom/2026/03/apple-introduces-macbook-pro-with-all-new-m5-pro-and-m5-max/
- **Statut :** étude artistique préliminaire réalisée ; inspection visuelle complète plan par plan non réalisée.

#### Axes retenus pour l'analyse

- narration commerciale et introduction du produit ;
- alternance entre contexte humain, produit et démonstration technique ;
- hiérarchie entre images, chiffres et typographie ;
- rythme du montage et articulation avec la musique ;
- potentiel d'un pipeline hybride associant footage, 3D, motion graphics et postproduction.

#### Enseignements provisoires

1. Construire une progression narrative avant d'énumérer les caractéristiques.
2. Relier chaque caractéristique à un bénéfice ou à une situation compréhensible.
3. Distinguer le mouvement de caméra, l'animation des éléments dans le plan, le montage et l'animation graphique : ce sont des couches différentes qui doivent être coordonnées.
4. Traiter la typographie comme un élément de composition et de rythme, et non comme une légende ajoutée à la fin.
5. Concevoir le son et le montage en relation avec les mouvements et les changements de séquence.
6. Un film publicitaire peut combiner des plans humains, des démonstrations d'interface, des visualisations abstraites et des plans produit.

#### Limites

Les durées, le nombre de scènes et les timecodes précédemment évoqués proviennent d'un découpage secondaire automatisé et ne sont pas validés par inspection du film. Ils ne doivent pas être utilisés comme données de production fiables. Les outils réellement utilisés par Apple ne sont pas connus et ne doivent pas être supposés.

### 4.4 Étude Apple #3 : MacBook Pro avec écran PROLED XDR et Touch

- **Référence officielle :** communiqué Apple du 28 octobre 2026.
- **Communiqué :** https://www.apple.com/newsroom/2026/10/apple-unveils-groundbreaking-macbook-pro-with-proled-xdr-display/
- **Page produit :** https://www.apple.com/ca/macbook-pro/
- **Statut :** analyse artistique préliminaire ; inspection visuelle complète plan par plan non réalisée.

#### Axes d'étude

- présentation du produit et de ses détails physiques ;
- matériaux, surfaces, reflets et éclairage ;
- mouvements de caméra et gros plans ;
- visualisation des caractéristiques de l'écran ;
- démonstrations d'interactions tactiles et d'interfaces ;
- typographie, transitions, rythme et son.

#### Enseignements provisoires

1. La lumière peut être pensée comme un moyen de révéler les volumes et les contours d'un objet.
2. Les reflets, les hautes lumières spéculaires et l'éclairage de contour remplissent des fonctions visuelles différentes.
3. Les mouvements de caméra doivent être choisis selon l'information à révéler : approche, recul, rotation ou changement d'angle.
4. Les visualisations abstraites peuvent traduire une caractéristique technique en sensation visuelle, à condition de ne pas prétendre représenter littéralement son fonctionnement interne.
5. Les démonstrations d'interface et les interactions humaines peuvent rendre une fonctionnalité plus concrète.
6. Le produit doit conserver une hiérarchie visuelle claire : les effets doivent soutenir sa présentation, pas la concurrencer.

#### Limites

Les descriptions de scènes et les techniques supposées issues d'annotations IA ou de sources secondaires restent des pistes d'analyse. Elles ne constituent pas une preuve des logiciels, shaders, matériaux ou méthodes de compositing utilisés par Apple. Aucun timecode détaillé n'est validé à ce stade.

### 4.5 Synthèse comparative provisoire des études Apple

Les trois références couvrent des angles complémentaires :

| Référence | Axe principal étudié | Apport pour le laboratoire |
|---|---|---|
| AirPods Pro 3 | Présentation sensorielle et bénéfices produit | Traduire des fonctionnalités en expériences visuelles |
| MacBook Pro M5 Pro / M5 Max | Narration commerciale et performances | Construire une progression entre contexte, produit et démonstration |
| MacBook Pro PROLED XDR | Présentation produit, écran et interaction | Étudier lumière, matière, détails, interfaces et visualisation abstraite |

#### Principes artistiques candidats

- Une scène doit avoir une hiérarchie visuelle claire et un sujet dominant.
- Alterner, lorsque cela sert le récit, images réelles, plans produit, interfaces et visualisations abstraites.
- Maintenir une identité cohérente par la typographie, les couleurs, les contrastes et les espaces négatifs.
- Motiver les transitions par une relation de forme, de mouvement, de caméra, de narration ou de son.
- Coordonner le rythme du montage, celui des animations et celui de la bande sonore sans synchronisation mécanique systématique.
- Garder les effets au service du produit, du message et de la compréhension.

Ces principes sont des conclusions de travail issues de notre étude, pas des règles universelles ni des méthodes internes confirmées d'Apple.

### 4.6 Techniques candidates à expérimenter

Les techniques suivantes sont inscrites au registre des candidats, sans être encore intégrées à la bibliothèque validée :

1. **Product Reveal :** révélation progressive d'un produit par la lumière, la caméra et la composition.
2. **Light Sweep :** balayage lumineux sur une surface pour révéler ses volumes et ses matériaux.
3. **Kinetic Typography :** animation des textes comme éléments de composition et de rythme.
4. **Screen Dive :** transition entre la vue extérieure d'un appareil et son contenu numérique.
5. **Abstract Feature Visualization :** traduction visuelle d'une caractéristique technique par la géométrie, la lumière ou le mouvement.
6. **Match Cut :** transition fondée sur une correspondance de forme, de mouvement ou de composition.

**Statut commun : candidat à tester.** Aucun de ces effets n'a encore été implémenté, inspecté et validé dans une production du laboratoire.

### 4.7 Première production pratique proposée : Premium Product Reveal

- **Objectif :** réaliser une publicité originale de 8 à 12 secondes pour un produit technologique fictif.
- **Direction artistique envisagée :** premium, minimaliste et technologique ; fond sombre, lumière froide contrôlée et typographie sans-serif.
- **Storyboard initial :**
  1. 0–2 s : apparition d'une ligne lumineuse dans l'obscurité.
  2. 2–4 s : révélation progressive du produit.
  3. 4–6 s : gros plan sur les matériaux et les détails.
  4. 6–9 s : rotation trois-quarts et apparition du nom.
  5. 9–12 s : plan final stable avec signature de marque.
- **Critères de réussite :** matériau crédible, reflets maîtrisés, caméra fluide, composition lisible, typographie cohérente et absence d'artefacts visibles.
- **Statut :** concept proposé ; production non commencée.

Le choix du moteur et des outils reste ouvert. La sélection devra se faire après comparaison de la qualité de rendu, du contrôle de la caméra et des matériaux, de l'automatisation par agents, de l'inspection et de la correction, du temps de rendu, des coûts et des licences.

**Nouvelle contrainte structurante :** les outils retenus doivent être pilotables par un agent IA via MCP, connecteur, API, SDK, CLI, scripts ou mécanisme documenté. Un outil nécessitant une intervention manuelle non automatisable est exclu du pipeline principal. L'utilisateur ne doit pas avoir à maîtriser lui-même des logiciels complexes pour exécuter les étapes de production.

**Environnement de référence :** MacBook Air M1 avec 8 Go de mémoire unifiée. Blender, Figma et CapCut sont signalés comme déjà installés. Les versions et l'inventaire devront être vérifiés par l'agent avant les tests. Le workflow de développement et de prévisualisation doit rester réaliste sur cette machine ; un rendu final externalisé pourra être envisagé si nécessaire.

### 4.8 Décision technique : pilotage IA et contraintes matérielles

Le 1er décembre 2026, une contrainte supplémentaire a été explicitement ajoutée à la méthode de sélection des outils.

#### Règle d'admissibilité

Un outil ne peut pas intégrer le pipeline principal s'il ne peut pas être piloté de manière exploitable par un agent IA. Les mécanismes acceptables sont :
- MCP ;
- connecteur ;
- API ;
- SDK ;
- interface de ligne de commande (CLI) ;
- scripts ou système d'automatisation documenté.

MCP n'est pas obligatoire. Une API ou une CLI stable peut être plus fiable. Il faut toutefois vérifier les opérations réellement possibles, et non seulement la présence d'une intégration : création/ouverture de projet, modification, exécution, rendu, export, récupération des fichiers, inspection et correction.

Les intégrations officielles doivent être distinguées des projets communautaires et des solutions expérimentales. Une intégration partielle ne prouve pas qu'un workflow complet est automatisable.

#### Contrainte matérielle

- Machine : MacBook Air Apple M1.
- Mémoire : 8 Go de mémoire unifiée.
- Outils déjà signalés comme disponibles : Blender, Figma et CapCut.
- L'utilisateur ne souhaite pas dépendre de sa maîtrise manuelle de logiciels complexes ; les agents doivent prendre en charge les opérations techniques autant que possible.

Conséquences :
- mesurer la consommation mémoire et les temps de rendu ;
- utiliser des prévisualisations basse résolution et des proxies si nécessaire ;
- limiter les scènes, textures et géométries trop lourdes ;
- vérifier la compatibilité macOS et les versions ;
- envisager un rendu externalisé uniquement lorsque la qualité ou la complexité le justifie.

#### Candidats initiaux, sans validation

| Outil | Usage envisagé | Statut actuel |
|---|---|---|
| Blender | 3D produit, matériaux, éclairage, caméra, animation et rendu | Déjà installé ; candidat prioritaire à benchmarker via Python/CLI |
| Cinema 4D | Alternative 3D et motion design | À étudier ; vérifier portée réelle du MCP, coût, compatibilité et besoins matériels |
| FFmpeg | Assemblage, traitements reproductibles, audio, encodage et export | Candidat prioritaire pour le montage automatisé |
| CapCut | Montage visuel et opérations où son rendu peut être avantageux | Déjà installé ; automatisation agent à vérifier |
| DaVinci Resolve | Montage, étalonnage et finition | Candidat secondaire ; à évaluer seulement si l'automatisation et le matériel conviennent |
| Figma | Préparation de ressources graphiques | Déjà installé ; vérifier l'intégration nécessaire aux tâches retenues |

Ces statuts ne constituent pas des conclusions de benchmark. Les capacités et conditions d'intégration doivent être vérifiées sur la documentation actuelle puis testées dans l'environnement réel.

#### Hypothèses à tester

1. Blender pourrait être un bon choix initial grâce à son automatisation Python et à son exécution scriptée, mais la qualité, la stabilité et les performances doivent être mesurées.
2. Cinema 4D pourrait être pertinent si son intégration IA permet un contrôle suffisamment complet et si le coût et les besoins matériels restent acceptables.
3. FFmpeg pourrait être plus reproductible et automatisable que le montage manuel pour une partie importante des opérations.
4. CapCut pourrait toutefois produire ou faciliter certaines finitions visuelles que le pipeline FFmpeg devrait reproduire explicitement. Il faut comparer les résultats sur le même montage.
5. DaVinci Resolve ne sera retenu que si son apport est démontré et si son automatisation est suffisamment fiable.

#### Benchmarks prévus

**Benchmark 3D :** créer une image fixe du produit fictif NOVA ONE dans Blender et dans une alternative pertinente si elle passe le filtre d'automatisation. Comparer matériaux, reflets, lumière, caméra, qualité finale, temps de préparation, temps de rendu, consommation mémoire, stabilité, inspection et facilité de correction par agent.

**Benchmark montage :** assembler une même courte séquence avec FFmpeg et CapCut. Comparer transitions, typographie, synchronisation audio, contrôle créatif, qualité d'export, temps de travail, reproductibilité et degré d'autonomie de l'agent. Ne pas présumer que l'un est artistiquement supérieur à l'autre.

**Aucun test n'a encore été exécuté.** Les candidats restent au statut « à étudier » ou « à tester ».

## 5. Pipeline de production envisagé

Le pipeline de référence à approfondir est hybride :

1. Brief et intention créative.
2. Direction artistique, script et storyboard.
3. Production de graphismes, interfaces, typographie et animations par les outils les plus adaptés.
4. Génération de plans humains réalistes avec un outil vidéo IA lorsque nécessaire.
5. Création de produits, environnements et plans CGI avec un moteur 3D approprié.
6. Compositing, montage, étalonnage et son.
7. Rendu, export et contrôle qualité.
8. Rétrospective et mise à jour des ressources.

Ce pipeline est une architecture conceptuelle. Les logiciels et moteurs ne sont pas encore sélectionnés.

## 6. Questions ouvertes

- Quels critères pondérés utiliser pour comparer les moteurs de motion graphics et de rendu ?
- Quels types de productions serviront de benchmarks techniques ?
- Quel moteur est le plus adapté aux animations 2D complexes et à la typographie cinétique ?
- Quel moteur convient le mieux à la 3D produit et aux environnements ?
- Quel outil de compositing et de montage s'intègre le mieux à l'automatisation ?
- Quelle est la portée exacte des intégrations MCP/API/CLI des outils 3D et de montage candidats ?
- Blender est-il suffisamment performant pour notre prototype sur M1 avec 8 Go ?
- FFmpeg peut-il reproduire les finitions nécessaires, ou CapCut apporte-t-il un avantage visuel concret ?
- Comment organiser les agents, leurs rôles, leurs outils et leurs validations ?
- Quels formats d'export et profils de qualité définir pour le web, les réseaux sociaux et la vidéo publicitaire ?

## 7. Prochaines étapes

1. Passer de l'analyse Apple à la préparation du premier prototype **Premium Product Reveal**.
2. Définir une grille d'analyse reproductible : concept, storyboard, plans, caméra, lumière, matière, animation, typographie, transitions, son, rythme et narration.
3. Vérifier l'inventaire et les versions installées, puis confirmer les moyens de pilotage IA des outils candidats.
4. Comparer Blender à une alternative 3D admissible sur une image fixe du même produit, avec des critères mesurables.
5. Comparer FFmpeg et CapCut sur un même montage court ; vérifier les opérations réellement automatisables par l'agent.
6. Inspecter réellement les références vidéo plan par plan lorsque des conclusions précises sur les mouvements, matériaux, transitions ou effets sont nécessaires.
7. Étudier ensuite des studios et motion designers reconnus à travers des productions concrètes.
8. Après les benchmarks et le prototype, consigner les résultats, les limites, les corrections et les techniques éventuellement validées.

## 8. Protocole de fin de séance

À la fin de chaque séance de travail importante :

- résumer les décisions prises ;
- ajouter les nouvelles références et les liens ;
- distinguer faits vérifiés, interprétations et hypothèses ;
- mettre à jour les questions ouvertes et prochaines étapes ;
- signaler les documents de référence à modifier ;
- créer une nouvelle version du document lorsqu'une évolution importante le justifie.

**Règle : une avancée importante ne doit plus rester uniquement dans l'historique du chat.**

## 9. Organisation documentaire et transfert aux agents

La documentation de référence dans le projet ChatGPT est regroupée en cinq fichiers :

1. Charte et architecture du laboratoire.
2. Journal de progression.
3. Motion Design Engineering Playbook.
4. Manifeste du Motion Design Avancé.
5. Guide maître de transmission aux agents IA.

Le **Guide maître de transmission aux agents IA** a été créé le 1er décembre 2026. Il sert de point d'entrée opérationnel pour Claude Code, Gemini et les futurs agents. Il rassemble la mission, les décisions structurantes, les règles de production, les exigences de contrôle qualité, l'apprentissage continu, les références actuelles, l'état du projet et les consignes de reprise.

Les bibliothèques artistiques, techniques et le registre des productions sont des catégories de contenu à maintenir dans les documents existants tant que la limite de cinq fichiers du projet ChatGPT s'applique.

Avant un transfert vers Claude Code :
- fournir les cinq documents de référence ;
- placer une copie à jour dans le dépôt du laboratoire ;
- créer ou mettre à jour un `CLAUDE.md` concis qui pointe vers ces documents et décrit les commandes et conventions propres au dépôt ;
- vérifier que le Journal de progression reflète l'état réel du projet.
---

## 10. Méthode pédagogique et répartition du travail entre l'utilisateur et les agents IA

**Décision ajoutée le 1er décembre 2026 — validée dans la conversation du projet.**

### 10.1 Principe directeur

L'utilisateur est le fondateur et décideur du laboratoire. Il développe progressivement sa culture visuelle et sa capacité à diriger les productions, mais il ne doit pas être chargé d'effectuer seul des analyses techniques pour lesquelles il ne possède pas encore les connaissances nécessaires.

Les agents IA doivent prendre en charge autant que possible le travail d'analyse, de recherche, de décomposition, d'expérimentation, de production et de contrôle qualité. Ils doivent expliquer leurs conclusions et leurs choix de manière progressive et accessible.

**Principe pédagogique : l'IA fait et explique ; l'utilisateur comprend progressivement, développe son jugement et conserve les décisions artistiques importantes.**

Cette méthode ne vise pas à rendre l'utilisateur passif. Elle vise à éviter de confondre apprentissage et délégation prématurée d'un travail expert.

### 10.2 Répartition des responsabilités

| Activité | Responsable principal |
|---|---|
| Recherche et sélection de références | Agent IA, avec validation de la pertinence par l'utilisateur |
| Analyse artistique et technique des références | Agent IA |
| Découpage en scènes et en plans | Agent IA, à partir de sources réellement inspectables |
| Identification des mouvements de caméra, éclairages, matériaux, effets et transitions | Agent IA |
| Explication pédagogique des notions | Agent IA |
| Recherche de méthodes de reproduction | Agent IA |
| Création de prototypes et expérimentations | Agent IA, dans la limite des outils et accès disponibles |
| Inspection des rendus et diagnostic | Agent IA, avec inspection réelle des sorties |
| Choix de la direction artistique et arbitrages importants | Utilisateur, accompagné de recommandations argumentées |
| Développement progressif de la culture visuelle et du jugement | Utilisateur, accompagné par l'agent IA |

L'agent doit signaler explicitement lorsqu'une opération nécessite une intervention, une décision ou un accès que l'utilisateur doit fournir. Il ne doit pas prétendre avoir exécuté une action qu'il n'a pas réellement réalisée.

### 10.3 Format pédagogique des explications

Lorsqu'une technique est identifiée, l'agent doit éviter de supposer que l'utilisateur connaît déjà son vocabulaire professionnel.

Il doit, dans la mesure où cela est pertinent, présenter :

1. **Ce que l'on observe :** description concrète et compréhensible du résultat visuel.
2. **Le nom technique :** terme professionnel, avec une définition simple.
3. **Pourquoi cette technique est utilisée :** fonction esthétique, narrative, commerciale ou fonctionnelle.
4. **Comment elle fonctionne :** explication progressive du principe.
5. **Comment la reproduire :** méthode et outils envisageables.
6. **Les limites :** difficultés, risques, coûts techniques et variantes possibles.

Introduire les termes techniques au moment où ils deviennent utiles. Ne pas demander à l'utilisateur d'identifier ou d'expliquer lui-même des notions qu'il n'a pas encore apprises.

### 10.4 Analyse des références : exigences de preuve

L'agent réalise l'analyse autant que possible, mais doit distinguer les niveaux de preuve :

- **Inspecté directement :** élément observé dans la vidéo, l'image ou la séquence effectivement consultée.
- **Documenté par une source :** information rapportée par une source identifiable, sans inspection directe nécessairement réalisée.
- **Interprétation :** lecture artistique ou technique proposée à partir des éléments disponibles.
- **Hypothèse technique :** méthode de fabrication plausible, mais non confirmée.
- **Non vérifié :** élément qui ne peut pas être établi avec les ressources disponibles.

Ne jamais inventer des timecodes, durées de plans, mouvements de caméra, réglages, logiciels, shaders ou méthodes de production. Si l'accès à la vidéo ne permet pas une inspection suffisante, le préciser et demander uniquement les éléments indispensables pour poursuivre, par exemple une vidéo accessible, un extrait ou des captures avec repères temporels.

Une analyse secondaire ou automatisée peut aider à orienter l'étude, mais ne remplace pas l'inspection directe lorsqu'une conclusion précise sur les images est nécessaire.

---

## 11. Nouvelle méthode d'étude artistique et de capitalisation des techniques

### 11.1 Cycle d'étude

Les études de références suivent désormais ce cycle :

1. **Cadrage :** identifier la production, son objectif apparent, son contexte et les sources disponibles.
2. **Analyse IA :** examiner les éléments artistiques, narratifs et techniques accessibles.
3. **Décomposition :** organiser les observations par séquence et par plan lorsque les images peuvent réellement être inspectées.
4. **Explication pédagogique :** présenter les observations et les notions sans exiger de connaissances préalables.
5. **Extraction :** identifier les principes et techniques qui pourraient être réutilisés.
6. **Expérimentation :** reproduire les techniques pertinentes dans un prototype contrôlé.
7. **Inspection :** examiner réellement les résultats et identifier les écarts.
8. **Capitalisation :** documenter les méthodes reproductibles et leur domaine de validité.

L'étude d'une référence ne doit pas être considérée comme terminée après une simple appréciation générale. L'analyse stratégique, l'analyse plan par plan et la reproduction technique sont des niveaux de travail distincts.

### 11.2 Fiche standard d'une technique

Chaque technique jugée suffisamment intéressante pour être conservée dans la bibliothèque du laboratoire doit progressivement disposer d'une fiche comportant :

- Identifiant et nom de la technique.
- Objectif visuel ou narratif.
- Description du résultat observé.
- Principe de fonctionnement.
- Explication pédagogique.
- Contextes et applications adaptés.
- Méthode de reproduction envisagée.
- Outils et moyens d'automatisation possibles.
- Difficulté et contraintes matérielles.
- Référence(s) et preuve(s) disponibles.
- Prototype ou résultat de test, le cas échéant.
- Défauts, limites et corrections.
- Statut : proposé, à étudier, hypothèse, testé, validé, abandonné ou remplacé.

Une technique observée dans une référence n'est pas automatiquement une technique validée par le laboratoire. La validation exige une expérimentation et une inspection réelles dans un contexte défini.

---

## 12. Journal d'étude — Apple AirPods Pro 3

**Date de l'entrée : 1er décembre 2026**  
**Référence :** film de présentation Apple AirPods Pro 3  
**Vidéo :** https://www.youtube.com/watch?v=EMmKs8vMKhU  
**Statut :** analyse stratégique préliminaire discutée ; inspection directe et exhaustive plan par plan non réalisée.

### 12.1 Éléments abordés pendant la première analyse

La discussion a posé plusieurs axes de lecture à approfondir :

- traduire des caractéristiques produit en expériences visuelles compréhensibles ;
- étudier l'alternance possible entre présence humaine, plans produit et visualisations graphiques ou abstraites ;
- observer le rôle du rythme et des changements de plans ;
- étudier les transitions, notamment les coupes franches et les effets de distorsion lorsqu'ils sont effectivement présents ;
- examiner la manière dont le son, le montage et les animations peuvent contribuer ensemble à la présentation du produit.

Ces éléments constituent des pistes de travail. Ils ne doivent pas être interprétés comme une description vérifiée de chaque scène du film.

### 12.2 Principes candidats issus de la discussion

1. Une caractéristique technique peut être traduite en bénéfice ou expérience visuelle plutôt que simplement affichée sous forme de texte.
2. L'alternance de catégories d'images peut contribuer à maintenir l'intérêt et à varier les informations présentées.
3. Le rythme doit être adapté à la fonction du plan : démonstration, révélation, détail produit ou signature finale.
4. Une transition simple peut être efficace si elle entretient une relation pertinente avec le mouvement, la composition, le son ou le récit.
5. Un motif graphique récurrent peut contribuer à l'identité visuelle d'un film lorsqu'il est utilisé avec cohérence.
6. Les effets visuels doivent servir le produit, le message ou la narration plutôt que devenir une décoration systématique.

**Statut : principes candidats / interprétations à approfondir.** Ils ne constituent pas des règles universelles ni des techniques de fabrication confirmées par Apple.

### 12.3 Techniques mentionnées comme pistes d'étude

- **Hard Cut :** coupe directe entre deux plans, à étudier dans son contexte de rythme et de composition.
- **Chromatic Aberration :** séparation ou décalage des composantes colorées, à vérifier dans les passages concernés avant de l'attribuer au film.
- **Product Reveal :** révélation progressive d'un produit.
- **Abstract Feature Visualization :** représentation graphique ou abstraite d'une caractéristique.
- **Transitions par motifs ou formes :** continuité visuelle entre deux séquences.

Ces techniques rejoignent le registre des techniques candidates de la section 4.6. Leur présence exacte dans le film et leur méthode de fabrication restent à vérifier par inspection.

### 12.4 Limites et précautions

La première analyse présentée dans la conversation s'appuyait sur une lecture générale et des informations secondaires. Le film n'a pas été inspecté de manière exhaustive, image par image. En conséquence :

- aucun découpage précis en 26 scènes n'est validé ;
- aucune durée moyenne de plan ne doit être utilisée comme donnée fiable de production ;
- aucun mouvement de caméra précis ne peut être attribué à un plan sans observation directe ;
- aucun logiciel ou procédé interne d'Apple ne peut être affirmé sans source fiable.

La prochaine étape de cette étude sera une analyse technique fondée sur des images ou séquences effectivement consultées. Les observations seront consignées avec leurs repères temporels uniquement lorsqu'ils auront été vérifiés.

---

## 13. Prochaines étapes révisées

Les priorités sont ajustées pour respecter la méthode pédagogique et éviter de passer prématurément à la production :

1. **Poursuivre l'étude Apple AirPods Pro 3** avec une inspection réelle des séquences disponibles.
2. **Construire un découpage vérifiable** : scènes, plans, intention, composition, caméra, mouvement, lumière, matière, graphismes, transitions, typographie et son, selon les éléments observables.
3. **Expliquer les notions rencontrées** au fur et à mesure, sans demander à l'utilisateur de réaliser lui-même l'analyse technique.
4. **Créer les premières fiches de techniques candidates** à partir des observations suffisamment documentées.
5. **Sélectionner une ou deux techniques pertinentes** pour une première expérimentation contrôlée.
6. **Reprendre ensuite les vérifications d'automatisation et les benchmarks techniques** prévus dans les sections 4.8 et 7.
7. **Revenir au prototype NOVA ONE** lorsque les références et les premières méthodes utiles auront été suffisamment étudiées pour guider sa direction artistique.

Cette révision ne supprime pas les benchmarks prévus ni le concept NOVA ONE. Elle clarifie l'ordre de travail : l'étude artistique et l'apprentissage guidé précèdent les expérimentations qui en dépendent.

---

## 14. Complément d'étude — Film Apple AirPods Pro 3

**Date :** 1er décembre 2026  
**Référence principale :** film officiel Apple AirPods Pro 3  
**Vidéo :** https://www.youtube.com/watch?v=EMmKs8vMKhU  
**Source secondaire :** découpage et annotations automatisés de Launchscene  
**Statut :** étude préliminaire terminée ; inspection directe exhaustive du film non réalisée.

### 14.1. Portée et fiabilité de l'analyse

L'étude du film Apple AirPods Pro 3 a été poursuivie à partir d'un découpage secondaire automatisé. Cette analyse propose une structure de 26 scènes réparties en 9 grandes séquences, pour une durée totale d'environ 47 secondes.

Elle fournit notamment des descriptions de scènes, des textes affichés et des interprétations de certains mouvements visuels.

Ces informations sont utiles pour organiser notre étude, mais elles ne constituent pas une vérification visuelle indépendante. Les descriptions, les repères temporels et les classifications automatiques doivent donc être considérés comme des indications de travail.

Nous ne pouvons pas déduire avec certitude les logiciels, moteurs 3D, outils d'IA, paramètres de rendu ou méthodes de production internes utilisés par Apple.

### 14.2. Structure générale étudiée

Les neuf grandes parties abordées pendant notre analyse sont :

1. **Introduction et révélation du produit :** installation de l'univers visuel et présentation des écouteurs.
2. **Réduction active du bruit :** mise en avant d'une fonctionnalité par une combinaison de visuels produit et graphiques.
3. **Fréquence cardiaque :** présentation de la fonctionnalité à travers des détails du produit et des éléments visuels associés.
4. **Maintien et ajustement :** présentation des embouts et de leur rôle dans l'ajustement.
5. **Interlude avec danseuse :** respiration visuelle et changement de registre.
6. **Hearing Aid :** présentation d'une fonctionnalité liée à l'audition.
7. **Traduction en direct :** représentation de la traduction par le remplacement animé d'un mot.
8. **Autonomie :** présentation des écouteurs et du boîtier avec des informations sur la durée d'écoute.
9. **Conclusion et signature :** retour au produit, fermeture du boîtier, signature de marque et mentions légales.

Cette structure constitue une synthèse pédagogique de notre étude. Elle ne remplace pas un storyboard vérifié plan par plan.

### 14.3. Repères temporels issus de l'annotation secondaire

Les repères suivants proviennent du découpage automatisé consulté. Ils servent à retrouver les séquences dans la vidéo originale, mais devront être confirmés par une inspection directe.

| Séquence | Repère temporel indicatif | Description |
|---|---:|---|
| Introduction | 0:00–0:02 | Présentation initiale du produit |
| Réduction active du bruit | 0:03–0:06 | Séquence associée à l'ANC |
| Fréquence cardiaque et maintien | 0:08–0:20 | Présentation du produit et des embouts |
| Détails d'ajustement | 0:20–0:22 | Présentation de plusieurs embouts et regroupement |
| Interlude danseuse | 0:22–0:23 | Brève séquence humaine |
| Hearing Aid | 0:23–0:28 | Graphisme radial bleu et gros plan du produit |
| Traduction en direct | 0:28–0:32 | Remplacement de « Hola » par « Hello » |
| Interlude danseuse | 0:32–0:34 | Retour à la séquence humaine |
| Autonomie | 0:34–0:38 | Transformations et présentation du boîtier |
| Conclusion | 0:38–0:47 | Produit, signature Apple et mentions légales |

**Précaution :** ces intervalles sont des repères secondaires. Ils ne doivent pas être considérés comme un minutage de production définitif sans vérification dans la vidéo originale.

### 14.4. Observations et interprétations discutées

Les éléments suivants ont été identifiés comme des pistes d'analyse :

- **Présentation des embouts :** la séparation visuelle des composants, leur présentation individuelle et leur regroupement peuvent être étudiés comme une forme de présentation technique du produit.
- **Hearing Aid :** l'annotation décrit un motif radial bleu associé à un gros plan de la grille du produit. Le rapport entre ce motif et la fonctionnalité constitue une interprétation visuelle, et non une démonstration du fonctionnement technique de la fonction.
- **Traduction en direct :** le mot « Hola » disparaît tandis que « Hello » apparaît. Cette séquence constitue un exemple intéressant de typographie cinétique et de communication d'une fonctionnalité par transformation typographique.
- **Autonomie :** les différentes représentations des écouteurs et du boîtier permettent d'étudier la relation entre transformation visuelle, mise en scène du produit et présentation d'informations.
- **Conclusion :** le retour au produit avant la signature de marque permet de terminer la présentation sur une image identifiable et structurée.

Ces observations sont des interprétations pédagogiques fondées sur les descriptions disponibles. Elles ne constituent pas une confirmation des procédés de fabrication employés.

### 14.5. Principaux apprentissages artistiques

L'étude permet de retenir plusieurs axes de travail :

1. **Traduction visuelle d'une fonctionnalité :** rendre une caractéristique compréhensible par une image, une animation ou une métaphore graphique.
2. **Alternance des registres :** organiser les passages entre produit, humain, graphisme et typographie.
3. **Transformation lisible :** faire en sorte que les changements de forme ou d'état restent compréhensibles.
4. **Typographie cinétique :** utiliser les mots comme des éléments de composition et de mouvement, et pas uniquement comme des légendes.
5. **Mise en scène du produit :** contrôler son orientation, son échelle, son éclairage, sa composition et son temps d'exposition.
6. **Hiérarchie de l'information :** s'assurer que les effets visuels servent le message plutôt que de détourner l'attention.
7. **Signature finale :** construire une conclusion visuelle claire autour du produit et de l'identité de marque.

Ces principes sont des pistes à expérimenter dans notre propre laboratoire. Ils ne sont pas considérés comme des règles universelles.

---

## 15. Registre des techniques candidates issues de l'étude

Les techniques suivantes ont été identifiées pendant l'analyse du film AirPods Pro 3.

Elles constituent un premier registre de notions à étudier. Aucune ne doit être considérée comme reproduite ou validée dans notre laboratoire à ce stade.

| ID | Technique candidate | Objectif pédagogique et créatif | Statut |
|---|---|---|---|
| MDL-TECH-001 | Chromatic Aberration | Créer un décalage contrôlé des composantes colorées pour produire une distorsion visuelle. | À vérifier dans la référence / à étudier |
| MDL-TECH-002 | Morph Transition | Transformer progressivement une forme ou un objet vers un autre état. | À étudier |
| MDL-TECH-003 | Particle System | Créer et animer un ensemble de particules. | À étudier |
| MDL-TECH-004 | 3D Product Turntable | Présenter un objet 3D au moyen d'une rotation contrôlée. | À étudier |
| MDL-TECH-005 | Macro Product Shot | Mettre en valeur un détail du produit à grande échelle dans le cadre. | À étudier |
| MDL-TECH-006 | Camera Push-in | Approcher la caméra pour renforcer l'attention sur un sujet ou un détail. | À étudier |
| MDL-TECH-007 | Iridescent Material | Créer une matière dont les couleurs varient selon l'éclairage et l'angle de vue. | À étudier |
| MDL-TECH-008 | Glitch Transition | Utiliser une distorsion visuelle comme transition ou accent graphique. | À vérifier dans la référence / à étudier |
| MDL-TECH-009 | Exploded View & Assembly | Séparer visuellement les composants d'un produit puis présenter leur assemblage. | À étudier |
| MDL-TECH-010 | Kinetic Typography — Word Replacement | Remplacer un mot par un autre au moyen d'une animation typographique. | À étudier |
| MDL-TECH-011 | Product Staging & Easing | Organiser la position du produit et contrôler l'accélération de ses mouvements. | À étudier |

### 15.1. Règles de gestion des statuts

Pour éviter de confondre une simple observation avec une véritable maîtrise technique, les statuts du registre doivent suivre les définitions suivantes :

- **À vérifier dans la référence :** la présence exacte ou la nature de l'effet doit être confirmée par une inspection directe.
- **À étudier :** la technique présente un intérêt et mérite une explication approfondie.
- **Testé :** une première reproduction a été exécutée et inspectée dans notre environnement.
- **Validé :** la technique est reproductible, répond à un objectif défini et ses limites sont documentées.
- **Abandonné / remplacé :** la technique n'est pas retenue dans le contexte étudié, avec justification consignée.

À la date de cette entrée, aucune des onze techniques n'est déclarée testée ou validée dans le laboratoire.

### 15.2. Limites de l'étude

Plusieurs précautions doivent être conservées :

- L'analyse automatisée ne remplace pas l'inspection directe de la vidéo.
- Les descriptions des scènes et les repères temporels restent à confirmer.
- L'observation d'un effet ne permet pas de déterminer avec certitude le logiciel ou le procédé utilisé.
- Les noms des techniques sont généraux. Leur implémentation dépendra de l'objectif du prototype et du moteur retenu.
- Les images illustratives utilisées pendant les discussions ne doivent pas être considérées comme des photogrammes authentiques du film si leur provenance n'est pas établie.

---

## 16. Passage à la phase d'expérimentation contrôlée

L'étude AirPods Pro 3 a permis de constituer un premier ensemble de notions artistiques et de techniques candidates.

La prochaine étape consiste à passer de l'analyse à des expérimentations concrètes, limitées et mesurables.

L'objectif n'est pas de produire immédiatement une publicité complète, mais de développer progressivement des compétences et des éléments réutilisables.

### 16.1. Deux techniques proposées pour les premiers prototypes

#### A. 3D Product Turntable

**Objectif :** apprendre à présenter un objet 3D de manière propre, contrôlée et professionnelle.

Compétences à explorer :

- Orientation et pivot de l'objet.
- Position et trajectoire de la caméra.
- Cadrage et composition.
- Éclairage de studio.
- Matériaux et lecture des surfaces.
- Vitesse, accélération et décélération de la rotation.

Cette technique permettra d'acquérir les bases nécessaires à la présentation de produits en 3D.

#### B. Light Sweep

**Objectif :** apprendre à révéler une matière ou une silhouette au moyen d'un balayage lumineux.

Compétences à explorer :

- Différence entre une source lumineuse réelle, un reflet et un effet ajouté en postproduction.
- Interaction entre lumière et matériau.
- Contrôle de la largeur, de l'intensité et de la direction du balayage.
- Synchronisation du mouvement lumineux avec le produit ou la caméra.
- Prévention des reflets excessifs et de la perte de lisibilité.

Le Light Sweep est ajouté comme technique de travail proposée pour le prototype NOVA ONE. Il ne fait pas partie des onze techniques précédentes et n'est pas présenté comme un effet confirmé du film AirPods Pro 3.

### 16.2. Prototype NOVA ONE — première étape

Le prototype NOVA ONE reste notre premier terrain d'expérimentation.

Il ne faut pas commencer par produire le film complet.

La première livraison attendue est :

**Une image fixe de produit en 3D.**

Cette image servira à évaluer :

- La qualité de la modélisation.
- La qualité des matériaux.
- Le comportement de l'éclairage.
- La composition.
- La qualité générale du rendu.

Une fois cette première image validée, les étapes suivantes seront :

1. Tester une rotation contrôlée du produit.
2. Tester séparément un Light Sweep.
3. Comparer les résultats et les coûts techniques.
4. Combiner les techniques uniquement si elles apportent un bénéfice visuel réel.
5. Documenter les réglages, scripts, limites et conditions de reproduction.

### 16.3. Critères de sélection des outils

Le choix du logiciel ou du moteur 3D reste ouvert.

Chaque solution devra être évaluée selon les critères suivants :

- Qualité visuelle atteignable.
- Possibilité pour un agent IA de créer et modifier un projet.
- Possibilité d'exécuter le projet et de lancer un rendu ou un export.
- Possibilité de récupérer et d'inspecter le résultat.
- Facilité de correction et de reproduction.
- Compatibilité avec notre MacBook Air M1 et ses 8 Go de mémoire.
- Temps de calcul et consommation des ressources.
- Coût et conditions de licence.

Un outil ne sera pas retenu uniquement parce qu'il est populaire ou qu'une intégration MCP existe.

L'automatisation réelle du processus devra être démontrée : création, modification, exécution, rendu, récupération du résultat, inspection et correction.

### 16.4. Prochaines actions

**Statut au 1er décembre 2026 :** l'automatisation Blender a été validée par un Smoke Test complet (section 17). Le premier Greybox NOVA ONE v003 a été produit (section 18), puis soumis à un audit géométrique et artistique indépendant. Cet audit a conclu à des défauts structurels nécessitant une nouvelle itération. La Mission 05 — NOVA ONE Greybox v2 est proposée. Le Look Development Silver / Graphite reste suspendu jusqu'à la validation de la géométrie.

**Statut global :** phase d'expérimentation proposée, non commencée. Aucun rendu NOVA ONE n'a encore été produit ou validé.

## 17. Validation de l'automatisation Blender — Smoke Test

**Date :** 1er décembre 2026  
**Logiciel :** Blender 5.1.0  
**Machine :** MacBook Air M1, 8 Go de mémoire unifiée  
**Statut :** chaîne d'automatisation validée sur une scène de test légère.

### 17.1 Objectif

Vérifier qu'un agent IA peut piloter Blender de manière autonome à travers une chaîne complète :

SCRIPT → BLENDER → FICHIER .BLEND → RENDU PNG → INSPECTION VISUELLE → CORRECTION → SECOND RENDU.

Le test a été réalisé dans un répertoire isolé :

`Projects/NOVA_ONE/Tests/BLENDER_SMOKE_TEST/`

Le fichier original `NOVA_ONE_v001.blend` n'a pas été modifié.

### 17.2 Résultats

Deux exécutions ont été réalisées :

- `smoke_test_v001` : création d'un bloc métallique biseauté, sauvegarde du fichier Blender et export PNG en 320 × 180.
- `smoke_test_v002` : correction du cadrage, nouvelle sauvegarde et second export PNG.

L'inspection visuelle a permis d'identifier un décentrage volontaire de l'objet dans la première version. Le script a ensuite été corrigé et le second rendu a confirmé le recentrage.

### 17.3 Capacités validées

- Création d'une scène Blender par Python.
- Création et modification d'objets.
- Création de matériaux et configuration de l'éclairage.
- Configuration de la caméra.
- Exécution de Blender en mode background.
- Utilisation du moteur Cycles avec GPU Metal sur Apple M1.
- Sauvegarde de fichiers `.blend`.
- Export de rendus PNG.
- Récupération et inspection des images.
- Correction du script après inspection.
- Production et vérification d'un second rendu.

### 17.4 Performances mesurées

| Mesure | v001 | v002 |
|---|---:|---:|
| Résolution | 320 × 180 | 320 × 180 |
| Moteur | Cycles Metal | Cycles Metal |
| Temps de rendu | 117,114 s | 1,038 s |
| Pic mémoire Blender | 369 Mo | 487,69 Mo |
| Résultat | Décentré volontairement | Cadrage corrigé |

Le temps du premier rendu inclut la compilation initiale des noyaux Metal. Il ne constitue pas une référence représentative des rendus suivants.

### 17.5 Limites et précautions

- L'exécution Blender en mode background a provoqué un crash `SIGSEGV` (code 139) dans le sandbox standard.
- L'exécution hors sandbox, avec autorisation explicite, a fonctionné.
- Il ne faut pas désactiver les protections générales du système.
- La mémoire unifiée de 8 Go et l'espace disque disponible imposent de conserver des scènes légères et des prévisualisations basse résolution.

### 17.6 Conclusion

**Blender est validé comme outil pilotable par agent IA pour la chaîne de production testée.**

Cette validation ne couvre pas encore les scènes complexes, les simulations, les animations, les rendus haute résolution ni les productions complètes.

Le statut de Blender comme moteur 3D principal du laboratoire reste à confirmer à travers les productions et benchmarks futurs.

---

## 18. NOVA ONE — Première modélisation Greybox

**Date :** 1er décembre 2026  
**Logiciel :** Blender 5.1.0  
**Statut :** première géométrie construite et inspectée par l'agent ; validation artistique finale en attente.

### 18.1 Objectif

Construire une première représentation 3D du produit fictif NOVA ONE :

- Boîtier de recharge ouvert.
- Couvercle articulé.
- Cavités intérieures.
- Deux écouteurs sans fil.
- Caméra en vue trois-quarts.
- Studio sombre et éclairage simple.

La direction artistique retenue reste Silver / Graphite. Les matériaux définitifs ne sont pas encore développés.

### 18.2 Organisation des fichiers

Répertoire :

`Projects/NOVA_ONE/Greybox/`

Fichiers principaux :

- `Scripts/nova_one_greybox.py`
- `Blender/NOVA_ONE_Greybox_v001.blend`
- `Blender/NOVA_ONE_Greybox_v002.blend`
- `Blender/NOVA_ONE_Greybox_v003.blend`
- `Renders/NOVA_ONE_Greybox_v001.png`
- `Renders/NOVA_ONE_Greybox_v002.png`
- `Renders/NOVA_ONE_Greybox_v003.png`

La version v003 est la dernière version produite.

### 18.3 Géométrie

La scène comporte environ 4 863 polygones.

Principaux éléments :

- Coque inférieure superellipse.
- Couvercle creux ouvert à environ -102°.
- Charnière arrière.
- Encoche frontale.
- Plateau intérieur avec deux logements.
- Deux cavités moulées.
- Deux écouteurs symétriques composés d'une tête acoustique, d'une tige et d'un embout.

Les objets sont répartis dans les collections :

- `PRODUCT_CASE`
- `PRODUCT_EARBUDS`
- `STUDIO`
- `CAMERAS`

Les dimensions sont exprimées en unités métriques.

### 18.4 Caméra et éclairage

Caméra principale :

- Nom : `Camera_Main_3Q`.
- Focale : 85 mm.
- Vue trois-quarts avant-droite.

Éclairage :

- Key Light.
- Fill Light.
- Rim Light.

Le fond et les matériaux utilisent des valeurs de gris neutres. Le but est de rendre les volumes lisibles sans commencer le Look Development.

### 18.5 Résultat technique

Version v003 :

- Résolution : 640 × 360.
- Moteur : Cycles Metal.
- Échantillonnage : 48 samples adaptatifs.
- Denoising désactivé.
- Temps de rendu : environ 3,023 secondes.
- Pic mémoire Blender : environ 506,62 Mo.

Trois versions ont été produites afin de corriger progressivement le contraste et le cadrage.

### 18.6 Corrections réalisées

**v001 → v002**

- Recul léger de la caméra.
- Ajustement de la marge autour du produit.
- Réduction de l'énergie des sources lumineuses.

**v002 → v003**

- Réduction supplémentaire de l'énergie lumineuse.
- Assombrissement du sol et du monde.
- Augmentation de la différence de valeur entre le boîtier et les écouteurs.

Selon le rapport d'inspection de l'agent, la version v003 présente un fond plus sombre, une meilleure séparation des volumes et un cadrage plus équilibré.

La validation artistique indépendante du rendu reste à effectuer.

### 18.7 Limites restantes

- Détails industriels encore absents.
- Pas de grilles acoustiques détaillées.
- Pas de capteurs ou de contacts de recharge.
- Pas de matériaux Silver / Graphite définitifs.
- Pas de rendu photoréaliste.
- Pas d'animation.

### 18.8 Prochaine étape

Avant d'ajouter des détails ou de passer au Look Development :

1. Valider visuellement la silhouette générale.
2. Vérifier les proportions du boîtier et des écouteurs.
3. Corriger les éventuels défauts géométriques.
4. Valider la composition de la caméra.
5. Passer ensuite au Look Development Silver / Graphite.

**Décision :** le Greybox v003 constitue la base de travail actuelle. Il ne doit pas encore être considéré comme un produit final validé.

## 19. Audit indépendant et décision — NOVA ONE Greybox v003

**Date :** 1er décembre 2026  
**Version examinée :** NOVA ONE Greybox v003  
**Statut :** audit réalisé par Gemini ; décision de refonte retenue.

### 19.1 Résultat de l'audit

- Note globale attribuée par Gemini : 56/100.
- Décision : C — refusé avant Look Development.
- Défauts majeurs relevés sur les écouteurs, la charnière, l'encoche frontale et les logements.
- Défauts complémentaires relevés sur la silhouette industrielle, le plateau intérieur et les surfaces destinées aux reflets.

La note est une évaluation de l'agent, pas une mesure objective universelle.

### 19.2 Vérifications réalisées par l'agent

Selon le rapport Gemini :

- Inspection du rendu principal.
- Inspection de six vues diagnostiques.
- Analyse du script et du fichier Blender.
- Audit géométrique et topologique.
- Vérification de la fermeture du couvercle.
- Vérification de l'intégrité des fichiers existants.

Les fichiers v003 et le modèle original auraient été conservés sans modification.

### 19.3 Décision

Le Greybox v003 est conservé comme référence historique, mais n'est pas validé pour le Look Development.

Une nouvelle itération géométrique est nécessaire avant la création des matériaux Silver / Graphite.

### 19.4 Prochaine mission

**Mission 05 — NOVA ONE Greybox v2 : refonte géométrique industrielle.**

Priorités :

1. Reconcevoir les écouteurs avec des raccords continus et crédibles.
2. Reconcevoir l'intégration de la charnière.
3. Corriger l'encoche frontale.
4. Adapter le plateau et les logements aux écouteurs.
5. Harmoniser les surfaces et les courbures du boîtier.
6. Produire une nouvelle planche multi-angles.
7. Soumettre la version v004 à une nouvelle inspection indépendante.

Le Look Development reste suspendu jusqu'à la validation artistique et technique du nouveau Greybox.

**Précaution méthodologique :** les intersections géométriques doivent être évaluées selon leur nature. Un chevauchement intentionnel entre composants n'est pas automatiquement un défaut. La topologie tout-quads n'est pas une exigence universelle ; la qualité des surfaces et des reflets reste prioritaire.

---

## 20. Consolidation des Missions 04 à 07 — Cycle Greybox NOVA ONE (v004 à v007)

*(Note rétroactive factuelle établie le 2026-12-01 à partir des rapports et journaux conservés dans `Projects/NOVA_ONE/`.)*

- **Greybox v004 (Stage 1 & Step 2) :** [`Projects/NOVA_ONE/Greybox_v004/`](./Projects/NOVA_ONE/Greybox_v004/Blender/NOVA_ONE_Greybox_v004_step1.blend) — refonte du boîtier (`64,0 × 27,6 × 30,3 mm` Base, couvercle pivot `0° → -95°`) et positionnement initial A2. Préservé en lecture seule.
- **Mission 05 — Greybox v005 (`A2 v2 / Option B / Canule B1`) :** [`Projects/NOVA_ONE/Greybox_v005_A2/`](./Projects/NOVA_ONE/Greybox_v005_A2/Blender/NOVA_ONE_Greybox_v005_A2.blend) — reconstruction Blender `5.1.0` réussie techniquement sur les cotes (`0` collision), mais **évaluation DA indépendante notée `57/100` (`À RECONSTRUIRE PARTIELLEMENT`)** en raison de 6 défauts géométriques/topologiques : cassure horizontale à `Z = 24 mm`, pincement tête-tige (`40,88°`), double facette quasi invisible, raccord brutal nozzle-coque, silhouette trop sphérique et décrochement discret `67,25°` au nez de `TIP_FREE`.
- **Mission 06 — Étude comparative sculpturale A / B / C :** [`Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/`](./Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Renders/NOVA_ONE_A2_v006_ABC_Comparison_Board.png) — correction topologique par splines PCHIP monotones, suppression des anneaux serrés globaux (micro-évent A1 isolé localement par translation `-Y`), collet organique B1 sans épaulement `Ø 5,30 mm`, Bézier cubique `G1` sur `TIP_FREE`, et génération de 3 variantes complètes (**A Organic Flow**, **B Balanced A2**, **C Architectural A2**).
  - **Arbitrage humain :** la **Variante B — Balanced A2** a été retenue comme direction esthétique de référence.
- **Mission 07 — Validation finale & Geometry Freeze Variante B (`v007`) :** [`Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/`](./Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Reports/02_Mission07_Synthesis_and_Freeze_Report.md) — clarification mathématique de `TIP_FREE` (raccord analytiquement `G0/G1` exact à `α = 30°`, non `G2` ; le `9,454°` de v006 était une erreur de cordes polygonales, réduite à `3,474°` par passage à `n_tor=24, n_dome=32` sans changer aucune cote), décomposition exacte de la double facette (`8,5°` inclinaison plan/YZ vs `21,351°` bord latéral bouclier/flanc en `Z = 16,125 mm`), vérification 3 zones canule B1/collet, Audits A–F complets sans collision (`16` rendus + `3` diagrammes + scène autonome).
  - **Statut v007 enregistré :** `GREYBOX A2 BALANCED B — TECHNICALLY VALIDATED, PENDING FINAL HUMAN APPROVAL` (propriétés mécaniques silicone `NON CERTIFIÉ`).

---

## 21. Réorientation stratégique — Motion Graphics Production Lab (1er décembre 2026)

L'utilisateur a arrêté les orientations suivantes après réception de la Mission 07 :
1. **NOVA ONE** redevient un **projet pilote** du laboratoire pour éprouver une chaîne de production commerciale complète (*NOVA ONE — Cinematic Product Reveal*, durée cible `10–15 s`), et non une fin en soi.
2. **Toute modélisation et tout perfectionnement géométrique supplémentaire sont suspendus** (`ABANDONNÉ` / suspendu sauf blocage critique futur).
3. **`v006 Variante B`** ([`NOVA_ONE_v006_Variant_B.blend`](./Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Blender/NOVA_ONE_v006_Variant_B.blend)) est retenue comme **asset Greybox de référence** pour les prochains tests pipeline.
4. **`v007`** ([`NOVA_ONE_v007_A2_Balanced_B.blend`](./Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Blender/NOVA_ONE_v007_A2_Balanced_B.blend)) est **conservée** comme version candidate techniquement validée, sans approbation esthétique définitive.
5. **Priorité principale :** bâtir la chaîne Motion Graphics complète assistée par agents IA (DA, storyboard, assets, 2D/typo, 3D, rendu, compositing, montage, son, QA, export).
6. **Neutralité préservée :** aucun moteur ni aucune architecture technique définitive n'est encore sélectionné.

---

## 22. Synthèse de l'état des lieux stratégique (1er décembre 2026)

- **Validé sur le terrain :** Blender `5.1.0` headless Cycles Metal (images fixes `~2,7 s/vue` à `960×600`, `48` samples, pic RSS `941,69 MB`), géométrie/métrologie `bmesh`, audits exacts `BVH + numpy`, génération automatique de planches et graphes `PIL + NumPy`, critique DA indépendante.
- **Non testé (`À TESTER`) :** animation 3D temporelle (`24/30 fps`), LookDev PBR, typographie cinétique 2D + alpha, compositing multi-couches, montage + encodage vidéo `FFmpeg`, design sonore/synchro LUFS, QA vidéo temporelle, connecteur MCP Figma et vidéo IA hybride.
- **Inventaire matériel & logiciel réellement vérifié :**
  - `MacBook Air Apple M1` (`8` CPU / `7` GPU Metal, **`8 Go` RAM unifiée**, **`47 Go` libres** sur `228 Go`, `macOS 27.2.1`).
  - Présents : `Blender 5.1.0`, `FFmpeg 9.0.1` (`VideoToolbox`), `Figma 126.3.12`, `Node v21.7.1`, `Deno 2.9.6`, `Python 3.11.3` (`pillow`, `numpy`, `torch`, `demucs`, `openai-whisper`), `Audacity 3.7.1.0`, `Godot 4.7.2`, `Inkscape 1.0`, `OBS 32.1.2`, `HandBrake 1.6.1`.
  - Confirmés absents : **`CapCut`**, **`DaVinci Resolve`**, **`Adobe Creative Cloud` (apps créatives)**, `sox`, `imagemagick`.

---

## 23. Registre structuré des expériences, erreurs et apprentissages

| Date | Contexte | Observation / Erreur | Cause identifiée | Solution appliquée & statut |
|---|---|---|---|---|
| 2026-12-01 | Mission 05–07 (`Blender 5.1.0`) | Crash `SIGSEGV` (exit `139`) lorsque Blender est lancé dans le sandbox terminal standard | Restrictions système du sandbox sur les bibliothèques/GPU Metal Blender | Exécuter Blender CLI hors sandbox (`BypassSandbox`) uniquement pour la commande `Blender -b` (`VALIDÉ`) |
| 2026-12-01 | Mission 05 (`v005`) | Bande horizontale parasite (`8,96°–9,62°`) à `Z = 24 mm` | Saut $C^{-1}$ de `smin(0, 0, 0.35) = -0,0875 mm` + `7` anneaux serrés globaux pour le micro-évent | Spline PCHIP monotone $C^1$ continue + isolement micro-évent sur `1` bande quad locale (`1,988°` en v006/v007, `VALIDÉ`) |
| 2026-12-01 | Mission 05–06 (`v005`→`v006`) | `40` auto-intersections lors de l'extrusion `inset_region(depth=-0.40)` du micro-évent sur face bombée | Normales convergentes de l'extrusion sur coque courbe | Buffer inset plat + translation parallèle pure suivant `-Y` (`0` auto-intersection, `VALIDÉ`) |
| 2026-12-01 | Mission 06 (`Variant A`) | Rebord vers `+X` lorsque la formule de facette dépasse la coque organique | `x_facet_plane > x` sur flanc à forte courbure | Borne `x_target = min(x + 0.04, x_facet_plane)` supprimant tout ressaut externe (`VALIDÉ`) |
| 2026-12-01 | Mission 06–07 (`TIP_FREE`) | Écart discret `9,454°` malgré raccord analytique `G1` à `α = 30°` | Courbe analytiquement `G1` exacte (`0,0000°`), mais corde discrète grossière (`n_tor=8`, `n_dome=16`) | Passage à `n_tor=24, n_dome=32` $	o$ `3,474°` à cotes strictement inchangées (`VALIDÉ`) |
| 2026-12-01 | Mission 07 (`v007`) | Saut brutal (`47,446°`) sur le bord du collet nozzle et recul jeu `Body↔Tip` à `1,1708 mm` | Test `if edge1 <= edge0:` dans `smootherstep(4.40, 2.25, rho)` transformant la rampe décroissante en fonction échelon | Correction par `if abs(edge1 - edge0) < 1e-12:` $	o$ collet progressif restauré (`22,695°`, `1,2800 mm`, `VALIDÉ`) |
| 2026-12-01 | Mission 07 (`v007`) | Confusion potentielle entre facette `8,5°` et dièdre max `21,351°` | `8,5°` = pente plateau/YZ ; `21,351°` = arête latérale bouclier/flanc (`Z=16,125`) | Audit décomposé + diagramme `Diag_V2` séparant plateau, crête (`8,975°`) et bord latéral (`VALIDÉ`) |

---

## 24. Journal consolidé des décisions stratégiques et techniques

| Décision | Statut | Remplace / complète | Date |
|---|---|---|---|
| Suspension modélisation NOVA ONE ; focus sur chaîne Motion Graphics IA complète | `VALIDÉ` | Missions 04–07 centrées géométrie | 2026-12-01 |
| `v006 Variante B` retenue comme asset Greybox de référence pipeline ; `v007` conservée comme candidate technique non approuvée esthétiquement | `VALIDÉ` | Choix ouvert A/B/C de Mission 06 | 2026-12-01 |
| Retrait de `CapCut` de l'inventaire réel ; ajout de `FFmpeg 9.0.1` (`VideoToolbox`), `Node 21.7`, `Deno 2.9` vérifiés | `VALIDÉ` | Inventaire provisoire Charte v0.2 / Journal v0.7 §4.8 | 2026-12-01 |
| Aucun moteur (3D, 2D/typo, compositing, montage, audio) choisi sans benchmark comparatif | `VALIDÉ` | Inchangé (rappel explicite) | 2026-12-01 |
| Mémoire persistante basée sur `AGENTS.md` + `LAB_STATUS.md` + `.agents/skills/lab-mission-closeout/SKILL.md` + `CLAUDE.md` | `VALIDÉ` | Lecture manuelle complète du seul Journal `v0.7` | 2026-12-01 |
| Pilote envisagé : *NOVA ONE — Cinematic Product Reveal* (`10–15 s`), précédé d'une Phase 0 de benchmarks | `PROPOSÉ` (en attente accord humain) | Prototype turntable générique (`Journal v0.7 §16`) | 2026-12-01 |

---

## 25. Mission 08 — Consolidation documentaire et mémoire persistante (2026-12-01)

- **Livrables créés :** [`AGENTS.md`](./AGENTS.md), [`CLAUDE.md`](./CLAUDE.md), [`LAB_STATUS.md`](./LAB_STATUS.md), [`.agents/skills/lab-mission-closeout/SKILL.md`](./.agents/skills/lab-mission-closeout/SKILL.md).
- **Documents évolués (originaux conservés intacts) :** [`Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.3.md`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.3.md), [`Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.2.md`](./Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.2.md), présent `Journal v0.8`.
- **Documents méthodologiques inchangés :** `Motion_Design_Engineering_Playbook_Agent_IA.md`, `Manifeste_du_Motion_Design_Avancé___Directives_pour_Agent_IA.md`.
- **Prochaine action attendue :** autorisation explicite de l'utilisateur (ex. lancer les benchmarks Phase 0 du pilote *NOVA ONE Reveal 10–15 s*).

---

## 26. Mission 09 — Direction Artistique NOVA ONE & Critique indépendante (2026-12-01)

- **Objectif & Périmètre :** concevoir, illustrer et critiquer trois directions artistiques distinctes pour le film pilote *NOVA ONE — Cinematic Product Reveal* (`10–15 s`) sans modifier les modèles `v004`–`v007`, sans lancer de rendu Blender ni de benchmark, et sans choisir de moteur définitif.
- **Modifications & Livrables :**
  - Dossier créé : [`Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/)
  - Rapports : [`01_Art_Directions_Presentation.md`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/01_Art_Directions_Presentation.md), [`02_Comparative_Analysis_and_Recommendation.md`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/02_Comparative_Analysis_and_Recommendation.md), [`03_References_and_Sources.md`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/03_References_and_Sources.md), [`04_Mission_09_Report_Facts_Limits.md`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/04_Mission_09_Report_Facts_Limits.md), [`05_Independent_Art_Direction_Critique.md`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/05_Independent_Art_Direction_Critique.md) et bible figée [`06_Validated_Art_Direction_C_Revised.md`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/06_Validated_Art_Direction_C_Revised.md).
  - Planches & script inspectés : [`Moodboard_A_Sculptural_Monolith.png`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/Moodboards/Moodboard_A_Sculptural_Monolith.png), [`Moodboard_B_Tactile_Daylight_Atelier.png`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/Moodboards/Moodboard_B_Tactile_Daylight_Atelier.png), [`Moodboard_C_Kinetic_Acoustic_Lab.png`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/Moodboards/Moodboard_C_Kinetic_Acoustic_Lab.png), [`Comparison_Board_A_B_C.png`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/Moodboards/Comparison_Board_A_B_C.png), 5 concepts IA (`Concepts_IA/`), et [`build_moodboards.py`](./Projects/NOVA_ONE/Preproduction/Mission_09_Art_Direction/Scripts/build_moodboards.py).
  - Mémoire actualisée après accord utilisateur explicite : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§26`.
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ`) :* les 4 planches PNG et les 5 concepts IA ont été inspectés visuellement ; `C2` confirme que le profil ortho réel `03_ortho_profile.png` (`v006 Variant B`) supporte directement une mise en scène graphique propre ; à l'inverse, les concepts IA `A1/A2/B1/B2` ajoutaient de faux inserts métalliques absents du maillage figé `v006 B`, et les vignettes `v007` montrent un boîtier très lisse sans micro-détails.
  - *`NON CERTIFIÉ` :* rendu réel Cycles/EEVEE des shaders de *C révisée* sur `v006 B`/`v007`, temps/RAM sur M1 8 Go en animation, comportement du futur moteur 2D/typo (non choisi), et analyse des studios tiers (ManvsMachine, Tendril, FutureDeluxe, BUCK, Blonde Inc., Anti Studio, Nothing/TE) issue de sources web sans inspection frame par frame.
- **Limites / Erreurs rencontrées & Solutions :**
  - *Quota générateur d'images IA (`HTTP 429 RESOURCE_EXHAUSTED`, ~95 h)* atteint après 5 visuels (`A1`, `A2`, `B1`, `B2`, `C1`) $\to$ les 4 vignettes complémentaires (`A3`, `B3`, `C2`, `C3`) ont été composées en 2D sous `Pillow` à partir des rendus Greybox réels en lecture seule (`v006 B` / `v007`) et badgées explicitement.
  - *Recadrage initial de `B1` dans `Moodboard_B` et glyphe `—` manquant dans `NewYork.ttf`* détectés à l'inspection visuelle $\to$ corrigés (`anchor_x=0.82`, séparateur `·`, repositionnement libellés schémas et `C3`) puis ré-inspectés.
- **Décisions remplaçant d'anciennes règles :**
  - **Direction Artistique NOVA ONE retenue (`VALIDÉ` le 2026-12-01) : Direction C révisée (*« Sculpted Acoustic Studio »*)** — palette `#EAE4DC` / `#16181C` + accent `#C98A54`, titane argent chaud satiné continu fidèle à `v006 B`, fines ondes 2D en alpha, 2 transitions majeures max, sans-serif géométrique sobre sans jargon technique, et son chaud + transitoires secs.
  - Cette décision rend **`REMPLACÉ`** l'ancienne piste provisoire *Silver / Graphite sur fond sombre (8–12 s)* (`§4.7` & `§18.1`) ainsi que les variantes brutes A, B et C initiales.
- **Prochaine action attendue :** autorisation humaine pour lancer **Phase 0 (benchmarks courts calibrés sur *C révisée*)** ou **Mission 10 (storyboard & animatique)**, sans installation ni rendu massif sans accord.

---

## 27. Mission 10 — Storyboard & Animatique NOVA ONE (2026-12-01)

- **Objectif & Périmètre :** concevoir trois propositions narratives distinctes (`10–15 s`) fidèles à la DA validée **C révisée (*Sculpted Acoustic Studio*)**, détailler la proposition retenue plan par plan, produire une animatique de référence à `24 fps` (`[À CONFIRMER]`) avec les outils existants (sans rendu Blender ni benchmark), définir les besoins exacts de Mission 11 et réaliser une critique indépendante.
- **Modifications & Livrables :**
  - Dossier créé : [`Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/)
  - Rapports : [`01_Narrative_Concepts.md`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/01_Narrative_Concepts.md), [`02_Selected_Storyboard.md`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/02_Selected_Storyboard.md), [`03_Shot_Breakdown.md`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/03_Shot_Breakdown.md), [`04_Animatic_Specification.md`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/04_Animatic_Specification.md), [`05_Technical_Requirements_for_Benchmarks.md`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/05_Technical_Requirements_for_Benchmarks.md), [`06_Independent_Critique.md`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/06_Independent_Critique.md).
  - Visuels & Animatique : [`Storyboard_Board_16x9.png`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Visuals/Storyboard_Board_16x9.png) (`2400×1500`), [`Animatic_NOVA_ONE_v01_540p_24fps.mp4`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Animatic/Animatic_NOVA_ONE_v01_540p_24fps.mp4), [`Animatic_Contact_Sheet_24fps.png`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Animatic/Animatic_Contact_Sheet_24fps.png), [`build_storyboard_and_animatic.py`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Scripts/build_storyboard_and_animatic.py).
  - Mémoire actualisée : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§27`.
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ` / `TESTÉ`) :* `ffprobe` confirme `Animatic_NOVA_ONE_v01_540p_24fps.mp4` à `960×540`, `24 fps`, `312 frames` (`13,000000 s`), `h264 yuv420p` + `aac 48 kHz` stéréo (`714 528` octets) ; inspection visuelle de `Storyboard_Board_16x9.png` et `Animatic_Contact_Sheet_24fps.png` effectuée après le dernier correctif. Note critique honnête : `82/100` en auto-évaluation.
  - *`NON CERTIFIÉ` :* rendus 3D réels des 5 plans (`SHOT_01`–`05`), contraste réel du titane satiné sur `#EAE4DC` (`SHOT_05`), aspect esthétique du boîtier lisse `v007` en mouvement (`SHOT_04`), choix des moteurs (Blender `EEVEE Next` vs `Cycles Metal`, outil 2D/typo) et approbation humaine du storyboard.
- **Erreurs rencontrées & Solutions :**
  - *Première inspection visuelle de l'animatique :* collision initiale des embouts sur `SHOT_03` (`f122`), sens inversé du *Hard Masking* entre `f246` et `f256`, collision de texte sur la frise à `8,25 s`, et faible contraste de `SHOT_05` $\to$ corrigés dans `build_storyboard_and_animatic.py` (espacement initial `±12,8 % W`, balayage continu gauche $\to$ droite `f244–f259`, labels centrés sur la frise, ajustement LUT `SHOT_05`) puis ré-inspectés.
- **Décisions remplaçant d'anciennes règles :** aucune règle structurale modifiée ; `06_Validated_Art_Direction_C_Revised.md` et `v004`–`v007` intacts.
- **Prochaine action attendue :** validation humaine du Concept 1 (*Threshold of Silence*, `13,00 s` `24 fps` `16:9`, accroche *Sound, sculpted.*, stratégie `SHOT_04` `v007`) et autorisation pour **Mission 11 (benchmarks ciblés)**.

---

## 28. Mission 10.1 — Raffinement, consolidation & validation du Storyboard (2026-12-01)

- **Objectif & Périmètre :** consolider le storyboard de référence *Threshold of Silence* (`13,00 s`, `16:9`, `24 fps`, `312 frames`) sous la DA validée *Sculpted Acoustic Studio* sans modifier les versions `01`–`06` ni les modèles `v004`–`v007`, étudier 3 solutions de contraste sur `#EAE4DC` pour `SHOT_05`, formaliser l'alternative `SHOT_04B` sans boîtier, et corriger les incohérences documentaires avant la Mission 11.
- **Modifications & Livrables :**
  - Rapport créé : [`07_Storyboard_Refinement_and_Validation.md`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/07_Storyboard_Refinement_and_Validation.md)
  - Planche & script créés : [`Visuals/Refinement_Board_SHOT04_SHOT05.png`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Visuals/Refinement_Board_SHOT04_SHOT05.png) (`2200×1260`), [`Scripts/build_refinement_board.py`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Scripts/build_refinement_board.py).
  - Mémoire actualisée : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§28`.
  - Conservée inchangée (justifié) : [`Animatic_NOVA_ONE_v01_540p_24fps.mp4`](./Projects/NOVA_ONE/Preproduction/Mission_10_Storyboard/Animatic/Animatic_NOVA_ONE_v01_540p_24fps.mp4) (timings `312 f`, coupes et synchros audio strictement identiques).
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ`) :* `Refinement_Board_SHOT04_SHOT05.png` inspectée visuellement (après correction du padding transparent avant `GaussianBlur` sur la variante `4B`) ; table maître consolidée à `312` frames exactes (`00:00:00:00` $\to$ `00:00:12:23` SMPTE `24 fps`) ; 5 incohérences documentaires de Mission 10 relevées et résolues dans `07_Storyboard_Refinement_and_Validation.md`. Note critique révisée : `86/100`.
  - *`NON CERTIFIÉ` :* comportement réel sous Blender 5.1 Metal des solutions `SHOT_05` (Sol. 1 *Negative Fill* + Sol. 2 *Shadow Catcher* + Sol. 3 réserve `-4 %`) et choix final `4A` vs `4B`, en attente des benchmarks Mission 11 et de la validation humaine.
- **Erreurs rencontrées & Solutions :**
  - *Bords rectangulaires sur le flou DoF de la variante `4B` à la première génération de `Refinement_Board`* $\to$ ajout de `ImageOps.expand(border=18)` avant `GaussianBlur(radius=4.5)` dans `build_refinement_board.py`, puis ré-inspection visuelle validée.
- **Décisions remplaçant d'anciennes règles :** aucune règle structurale modifiée ; `01`–`06` conservés intacts comme trace historique, `07_Storyboard_Refinement_and_Validation.md` devient la table maître consolidée (`PROPOSÉ`).
- **Prochaine action attendue :** arbitrage humain sur `4A` vs `4B`, `SHOT_05` (`Sol. 1+2`), textes provisoires (*Sound, sculpted.* et sous-titre final), et feu vert pour **Mission 11 (benchmarks ciblés)**.

---

## 29. Mission 11 — Benchmarks techniques ciblés NOVA ONE (2026-12-01)

- **Objectif & Périmètre :** exécuter des benchmarks mesurables sur `MacBook Air M1 (8 Go)` pour les 5 capacités requises par le storyboard validé *Threshold of Silence* (`13 s`, `16:9`, `24 fps`, `312 f`, `SHOT_04 = 4B`, `SHOT_05 = Sol. 1+2`), sans nouvelle modélisation, sans installation et sans figer de moteur avant accord humain.
- **Modifications & Livrables :**
  - Dossier créé : [`Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/)
  - Scripts : [`bm1_2_blender_lookdev_and_anim.py`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Scripts/bm1_2_blender_lookdev_and_anim.py), [`bm3_2d_typo_and_waves.py`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Scripts/bm3_2d_typo_and_waves.py), [`bm4_5_compositing_and_ffmpeg.py`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Scripts/bm4_5_compositing_and_ffmpeg.py).
  - Métriques JSON : [`bm1_2_blender_metrics.json`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Metrics/bm1_2_blender_metrics.json), [`bm3_2d_metrics.json`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Metrics/bm3_2d_metrics.json), [`bm4_5_compositing_ffmpeg_metrics.json`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Metrics/bm4_5_compositing_ffmpeg_metrics.json).
  - Planches QA inspectées : [`BM1_BM2_3D_Cycles_vs_EEVEE_Board.png`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Outputs/Visual_Boards/BM1_BM2_3D_Cycles_vs_EEVEE_Board.png), [`BM3_BM4_2D_and_Compositing_Board.png`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Outputs/Visual_Boards/BM3_BM4_2D_and_Compositing_Board.png), [`BM5_Video_QA_Contact_Sheet.png`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Outputs/Visual_Boards/BM5_Video_QA_Contact_Sheet.png).
  - Rapports : [`01_Benchmark_Protocol_and_Metrics.md`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Reports/01_Benchmark_Protocol_and_Metrics.md), [`02_Comparative_Report_and_Recommendations.md`](./Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Reports/02_Comparative_Report_and_Recommendations.md).
  - Mémoire actualisée : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§29`.
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ` techniquement) :* `Cycles Metal` (`3,044 s/f` `540p`, `13,533 s` `1080p`, `is_shadow_catcher` RGBA natif, bokeh `DoF f/2.8` lisse) vs `BLENDER_EEVEE` (`0,546 s/f` `540p`, `1,908 s` `1080p`, `5,6×`–`7,1×` plus rapide, mais pas de *Shadow Catcher* direct en Alpha et artefacts légers DoF à `32` samples) ; pic RSS Blender global `2 203,30 Mo` ; `SVG + rsvg-convert` (`116,21 ms/f` `540p`, `58,05 Mo` RAM) vs `Pillow SS 2×` (`31,17 ms/f` `540p`, `178,11 Mo` RAM) ; compositing `FFmpeg` (`0,406 s`) vs `Python` (`0,165 s`, `MAE = 0,784`) ; `libx264` (`0,304 s` / `48 f`, `142 Ko`, `-14,0 LUFS`, `-4,7 dBFS` peak) vs `h264_videotoolbox` bloqué en sandbox (`exit 187`).
  - *`NON CERTIFIÉ` :* appréciation esthétique finale des shaders titane satiné, intensité du *Negative Fill*, calage de l'onde cuivre `SHOT_05`, opportunité du test `4A v007` et choix officiel des moteurs.
- **Erreurs rencontrées & Solutions :**
  - *Première passe Blender :* noms d'objets réels `NOVA_Earbud_{L,R}_{Body,Nozzle,Tip}` non trouvés via `{L,R}_{part}` + énergies lumières trop fortes à l'échelle métrique (`1,8 W` vs `0,35 W`) $\to$ corrigés avec inspection `.blend` puis ré-exécutés (`0` erreur).
  - *Parseur `ebur128` initial :* `re.search` capturait `-70,0 LUFS` (frame 0) au lieu du `Summary` final (`-14,0 LUFS`) $\to$ corrigé par `re.findall(...)[-1]`.
- **Décisions remplaçant d'anciennes règles :** storyboard consolidé (`13 s`, `16:9`, `24 fps`, `312 f`, `SHOT_04 = 4B`, `SHOT_05 = Sol. 1+2`) enregistré en référence de travail (`VALIDÉ`), textes restant provisoires ; moteurs toujours **`NON TRANCHÉ`** (architecture hybride `EEVEE` préviz + `Cycles` master par lots + `SVG+rsvg` + `FFmpeg libx264` recommandée `[PROPOSÉ]`).
- **Prochaine action attendue :** validation humaine du choix de pipeline proposé avant le LookDev complet et la production pilote (Mission 12).

---

## 30. Mission 12 — LookDev final et pilote de production NOVA ONE (2026-12-01)

- **Objectif & Périmètre :** éprouver de bout en bout l'architecture hybride approuvée comme référence de travail (`EEVEE` préviz + `Cycles Metal` master + `SVG + rsvg-convert` + `FFmpeg libx264 CRF 18` + `ffprobe`) sur un pilote représentatif de `3` plans (`SHOT_02`, `SHOT_04B`, `SHOT_05`) à raison de `18 frames` (`0,75 s` @ `24 fps`) par plan (`54 frames` = `2,25 s` au total, plus `1` hero `1080p` par plan), sans rendre les `312 frames` complètes et sans modifier la géométrie `v006 Variant B`.
- **Modifications & Livrables :**
  - Dossier créé : [`Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/) et protocole [`00_Production_Protocol.md`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/00_Production_Protocol.md).
  - Scripts : [`01_prepare_scenes.py`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scripts/01_prepare_scenes.py), [`02_render_shot.py`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scripts/02_render_shot.py), [`03_generate_svg_2d.py`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scripts/03_generate_svg_2d.py), [`04_compose_export_qa.py`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scripts/04_compose_export_qa.py).
  - Scènes autonomes : `Scenes/NOVA_ONE_SHOT_{02,04B,05}.blend` (issues de `v006 Variant B`, lecture seule).
  - Vidéos & Audio (`-14,0 LUFS`, `-1,9 dBFS` peak, `54 f`, `2,25 s`) : [`Pilot_Cycles_Master_720p_24fps.mp4`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Videos/Pilot_Cycles_Master_720p_24fps.mp4), [`Pilot_EEVEE_Preview_540p_24fps.mp4`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Videos/Pilot_EEVEE_Preview_540p_24fps.mp4), [`Comparison_EEVEE_vs_Cycles_720p_24fps.mp4`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Videos/Comparison_EEVEE_vs_Cycles_720p_24fps.mp4).
  - Planches QA inspectées : [`QA_01_Hero_1080p_LookDev_Board.png`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/QA_Boards/QA_01_Hero_1080p_LookDev_Board.png), [`QA_02_EEVEE_vs_Cycles_Comparison_Board.png`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/QA_Boards/QA_02_EEVEE_vs_Cycles_Comparison_Board.png), [`QA_03_Master_Video_Temporal_Sheet.png`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/QA_Boards/QA_03_Master_Video_Temporal_Sheet.png).
  - Métriques JSON : `Metrics/{render_eevee_540p,render_cycles_SHOT_02,render_cycles_SHOT_04B,render_cycles_SHOT_05,svg_2d_metrics,export_qa_metrics}.json`.
  - Rapports : [`01_QA_Technical_Report.md`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Reports/01_QA_Technical_Report.md), [`02_Final_Assessment_and_GoNoGo.md`](./Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Reports/02_Final_Assessment_and_GoNoGo.md).
  - Mémoire actualisée : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§30`.
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ` techniquement) :* `EEVEE 540p` (`32` samples) exécute les `54 f` en `37,88 s` (`0,529`–`0,808 s/f`, pic RSS `427,62 Mo`) ; `Cycles Metal` (`36` samples `720p`) exécute `SHOT_02` en `67,98 s` (`3,777 s/f`), `SHOT_04B` en `81,792 s` (`4,544 s/f`) et `SHOT_05` (*Shadow Catcher* `RGBA`) en `187,743 s` (`10,430 s/f`, pic RSS lot `2 360,14 Mo` avec Hero `1080p`), soit `388,16 s` cumulées avec les `3` stills `1080p` (`9,105 s`, `11,406 s`, `29,853 s`) ; dérive thermique observée sur `SHOT_05` (`9,702 s` à `f02` $\to$ `11,918 s` à `f16`, soit `~+22 %`) ; `SVG + rsvg-convert` (`1,037 s` `SHOT_04B`, `2,785 s` `SHOT_05`, pic RSS `65,70 Mo`) ; `FFmpeg` + `ffprobe` confirment `54 frames`, `2,25 s`, `h264/yuv420p`, `aac 48000 Hz`, `-14,0 LUFS` sur les `3` MP4 ; `QA_02` confirme aussi que `EEVEE` reste limité à la préviz sur `SHOT_05` (sol visible sans *Shadow Catcher*) là où `Cycles RGBA` fusionne sans couture sur `#EAE4DC`.
  - *`NON CERTIFIÉ` :* validation esthétique humaine du LookDev (grain titane, intensité *Light Sweep*, bokeh, séparation tonale, positionnement onde cuivre/`NOVA ONE.`), coût exact d'une séquence continue `1080p` sur `312 frames` (extrapolé à `~47 min – 2 h 35` de calcul pur hors pauses thermiques, vs `~20–55 min` en `Cycles 720p`).
- **Erreurs rencontrées & Solutions :**
  - *Absence du filtre `drawtext` dans `FFmpeg 9.0.1` (`exit 8`) :* remplacé dans `04_compose_export_qa.py` par génération d'overlay texte transparent `RGBA` via `PIL` puis `overlay`.
  - *Coupure `concat` FFmpeg à `37 frames` (`1,54 s`) :* `rsvg-convert` écrit `SHOT_05_mask_f000.png` (rideau opaque) en `RGB` sans canal alpha tandis que `f001..f017` sont en `RGBA`, déclenchant une reconfiguration de graphe avec réutilisation de `[6:v]` $\to$ corrigé par `ensure_rgba()` dans `03_generate_svg_2d.py`, `[6:v]split=2[bg04][bg05];` dans `04_compose_export_qa.py`, et assertion bloquante `nb_frames == 54` (`0` échec après correctif).
- **Décisions remplaçant d'anciennes règles :** architecture hybride portée à `VALIDÉ` (référence de travail pilote) ; décision Go/No-Go formulée en **`GO CONDITIONNEL`** (lots Cycles obligatoirement bornés à `18–36 frames` sur *Shadow Catcher*, `4A v007` hors dépendances).
- **Prochaine action attendue :** revue humaine des planches `QA_01`–`QA_03` et des vidéos pilotes, puis arbitrage résolution (`720p` vs test `1080p`), textes et audio avant éventuelle **Mission 13 (production complète `312 frames`)**.

---

## 31. Mission 12.1 — Résolution Master `1080p` & Validation LookDev NOVA ONE (2026-12-02)

- **Objectif & Périmètre :** évaluer par tests continus réels (sans extrapolation sur une seule image) la viabilité technique du rendu master `Cycles Metal 1920x1080` (`48 samples` + OIDN), documenter objectivement le comportement thermique/mémoire sur `MacBook Air M1 (8 Go)` lors d'une charge soutenue et d'une pause de `60 s`, comparer `720p` vs `1080p`, et préparer les planches et extraits LookDev finaux (statut **`NON CERTIFIÉ`**) sans modifier la géométrie ni lancer les `312 frames`.
- **Modifications & Livrables :**
  - Dossier créé : [`Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/) et protocole [`00_Test_Protocol_1080p.md`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/00_Test_Protocol_1080p.md).
  - Scripts : [`00_sys_telemetry.py`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Scripts/00_sys_telemetry.py), [`01_render_1080p_continuous.py`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Scripts/01_render_1080p_continuous.py), [`02_generate_2d_1080p.py`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Scripts/02_generate_2d_1080p.py), [`03_build_comparisons_and_lookdev.py`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Scripts/03_build_comparisons_and_lookdev.py).
  - Rendus continus `1080p` (`12 f` `SHOT_05` `f06..f17` RGBA + `6 f` `SHOT_02` `f06..f11` RGB) + compositing `SHOT_05_comp_f006..f017.png` + calques 2D `1080p RGBA`.
  - Vidéos (`libx264 CRF 18`, `1920x1080`, `24 fps`) : [`SHOT_02_Cycles_1080p_6f.mp4`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Videos/SHOT_02_Cycles_1080p_6f.mp4), [`SHOT_05_Cycles_1080p_12f.mp4`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Videos/SHOT_05_Cycles_1080p_12f.mp4), [`Comparison_720p_vs_1080p_SplitScreen_1080p.mp4`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Videos/Comparison_720p_vs_1080p_SplitScreen_1080p.mp4), [`LookDev_Final_Review_Animated_1080p.mp4`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Videos/LookDev_Final_Review_Animated_1080p.mp4) (`36 f`, `1,50 s`, audio provisoire `-13,9 LUFS`, pic `-4,0 dBFS`).
  - Planches inspectées : [`Comparison_720p_vs_1080p_Board.png`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Boards/Comparison_720p_vs_1080p_Board.png), [`LookDev_Final_SHOT_02_Board.png`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_02_Board.png), [`LookDev_Final_SHOT_04B_Board.png`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_04B_Board.png), [`LookDev_Final_SHOT_05_Board.png`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Boards/LookDev_Final_SHOT_05_Board.png).
  - Métriques JSON : `Metrics/{test_1080p_SHOT_05_12f,test_1080p_SHOT_02_6f,recovery_telemetry,svg_2d_1080p_metrics,comparison_and_exports_metrics}.json`.
  - Rapports : [`01_Stability_and_Performance_Report.md`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Reports/01_Stability_and_Performance_Report.md), [`02_Final_GoNoGo_Recommendation.md`](./Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Reports/02_Final_GoNoGo_Recommendation.md).
  - Mémoire actualisée : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§31`.
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ` techniquement) :* `SHOT_05` (`12 f` `1080p`, *Shadow Catcher*) rendu en `324,738 s` (`27,061 s/f`, `14,00 Mo`, pic RSS `2 893,66 Mo`, `0` erreur) et `SHOT_02` (`6 f` `1080p`) en `59,232 s` (`9,872 s/f`, `9,91 Mo`, pic RSS `2 681,27 Mo`, `0` erreur), soit un facteur `~2,6×` vs `720p 36 spp` ; `NSProcessInfo.thermalState` reste à `0 (nominal)` tout au long des tests et aucune dérive croissante en fin de lot n'est apparue (`SHOT_05 f07=26,841 s` $\to$ `f17=26,390 s`) ; la contrainte observée est la pression mémoire (`swap_used` passant de `2 356,62` à `3 749,00 Mo`, avec `-144 Mo` récupérés sur la pause de `60 s`) ; le comparatif `1080p` vs `720p upscalé` mesure un gain objectif de micro-détail (ratio Laplacien `2,948×` sur `SHOT_02`, `2,355×` sur produit `SHOT_05`, `2,600×` sur typo/onde `SHOT_05`, PSNR `40,54–42,94 dB`).
  - *`NON CERTIFIÉ` :* validation esthétique humaine du LookDev (`SHOT_02`, `SHOT_04B`, `SHOT_05`), et comportement sur `SHOT_04B` en lot continu `1080p` (non inclus dans les 2 tests continus).
- **Erreurs rencontrées & Solutions :** `pmset -g therm` (`0xe00002bc`) et `sysctl machdep.xcpm` indisponibles sur M1 $\to$ instrumentation directe par `NSProcessInfo.processInfo.thermalState` via `ctypes` + `memory_pressure -Q` + `sysctl vm.swapusage`.
- **Décisions remplaçant d'anciennes règles :** master `1080p` confirmé **`VALIDÉ` (technique)** sous discipline de lots courts (`12–18 frames` avec redémarrage Blender et pause `60 s`) ; statut global maintenu à **`GO CONDITIONNEL`**.
- **Prochaine action attendue :** validation artistique humaine des planches LookDev, choix `1080p` vs `720p`, et confirmation `Sound, sculpted.` + direction musicale avant autorisation de **Mission 13 (`312 frames`)**.

---

## 32. Mission 12.2 — Validation technique finale du `SHOT_04B` en `1080p` (2026-12-02)

- **Objectif & Périmètre :** fermer la dernière lacune technique avant décision de production complète en exécutant un rendu continu de `12 images` `1080p` sur `SHOT_04B`, en auditant la cohérence réelle des 3 `.blend` (`SHOT_02`, `SHOT_04B`, `SHOT_05`), en chiffrant les `312 images` du storyboard et en formalisant/testant une procédure QA automatisée + reprise sur échec, sans lancer les `312 frames` ni modifier les scènes existantes.
- **Modifications & Livrables :**
  - Dossier créé : [`Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/)
  - Scripts : [`01_render_shot04b_1080p.py`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Scripts/01_render_shot04b_1080p.py), [`02_audit_blend_configs.py`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Scripts/02_audit_blend_configs.py), [`03_qa_verify_batch.py`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Scripts/03_qa_verify_batch.py).
  - Rendus & QA : `Renders/SHOT_04B_1080p/SHOT_04B_f003..f014.png` (`12` PNG `1920x1080 RGBA`), [`SHOT_04B_Cycles_1080p_12f.mp4`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Videos/SHOT_04B_Cycles_1080p_12f.mp4) (`12 f`, `0,50 s`, contrôlé par `ffprobe`), planche [`SHOT_04B_1080p_Continuity_Board.png`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Boards/SHOT_04B_1080p_Continuity_Board.png).
  - Métriques JSON : `Metrics/{test_1080p_SHOT_04B_12f,render_config_audit,qa_check_SHOT_04B_12f}.json`.
  - 5 rapports : [`01_SHOT_04B_1080p_Stability_Report.md`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/01_SHOT_04B_1080p_Stability_Report.md), [`02_Render_Configuration_Audit.md`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/02_Render_Configuration_Audit.md), [`03_Full_Production_Estimation.md`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/03_Full_Production_Estimation.md), [`04_Automated_QA_Protocol.md`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/04_Automated_QA_Protocol.md), [`05_Mission_12_2_Final_Recommendation.md`](./Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/05_Mission_12_2_Final_Recommendation.md).
  - Mémoire actualisée : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§32`.
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ` techniquement) :* `SHOT_04B` (`f03..f14`, `12 f` `1080p`, `48 spp` + OIDN, `RGBA`) rendu en `153,023 s` (`batch_wall_s = 153,568 s`), moyenne `12,752 s/f` (suivantes `12,647 s/f`, médiane `12,214 s`, min `11,292 s` à `f09`, max `17,496 s` à `f10`, `0` erreur, `17,71 Mo`) ; `thermalState` constant à `0 (nominal)`, tandis que le pic à `f10` coïncide avec une baisse de RAM libre (`38 %`) et une montée du swap (`4 076,81 Mo` $\to$ `4 447,50 Mo` à `f11`, RSS max `2 727,75 Mo`) ; QA automatisée `12/12` `PASS` (`MAE RGBA` médiane `2,428`, aucun trou ni saut anormal).
  - *Audit `.blend` :* les 3 `.blend` partagent une base uniforme (`1920x1080`, `24 fps`, `CYCLES GPU`, `AgX`, matériaux `v2`), mais leurs paramètres natifs restent ceux du modèle source (`32 spp`, `use_denoising=False`, `look=None`, `film_transparent=False`, `is_shadow_catcher=False`) : toute la config effective (`48 spp`, `OIDN`, `AgX - Medium High Contrast`, transparence, *Shadow Catcher*) est injectée au runtime par script. Signalé sans modifier les `.blend`.
  - *Estimation `312 f` (`1080p`) :* `~71,7 à 77,4 min` de calcul pur (`~95–101 min` murales en `23` lots courts `12–15 f` avec `22` pauses `60 s`, `< 1 Go` disque), avec confiance `Élevée` sur `180 f` (`SHOT_02/04B/05`) et `Moyenne` sur `132 f` extrapolées par analogie (`SHOT_01/03` non encore créés).
  - *`NON CERTIFIÉ` :* validation artistique humaine du LookDev sur les 3 plans et présence d'un grain anti-banding unifié en `1080p`.
- **Décisions remplaçant d'anciennes règles :** recommandation finale maintenue à **`GO CONDITIONAL`** (preset centralisé, préparation/audit `SHOT_01` & `SHOT_03`, préviz `EEVEE 312 f`, lots `12–15 f` avec QA + reprise idempotente, et validation artistique humaine avant Mission 13).
- **Prochaine action attendue :** revue humaine des planches LookDev et des 5 rapports Mission 12.2 avant autorisation de **Mission 13**.


---

## 33. Mission 13A — Préparation du pipeline de production NOVA ONE (2026-12-02)

- **Objectif & Périmètre :** centraliser un preset maître unique (`Blender 5.1.0`), créer et auditer les `5` scènes `.blend` de production (`SHOT_01` à `SHOT_05`), valider le compositing `RGBA` de `SHOT_03`, produire et auditer la prévisualisation complète `312 frames` (`13,00 s` @ `24 fps`) en `EEVEE 960×540` sans lancer le rendu final `Cycles 1080p` des `312` images ni modifier les références ou archives `M12*` / `v004–v007`.
- **Modifications & Livrables :**
  - Dossier créé : [`Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/)
  - Preset & Bibliothèque partagée : [`Config/master_render_preset.json`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Config/master_render_preset.json), [`Scripts/render_preset_lib.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/render_preset_lib.py).
  - Scripts : [`01_build_production_scenes.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/01_build_production_scenes.py), [`02_audit_scenes_and_presets.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/02_audit_scenes_and_presets.py), [`03_verify_reproducibility_and_controls.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/03_verify_reproducibility_and_controls.py), [`04_generate_2d_layers.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/04_generate_2d_layers.py), [`05_render_eevee_preview.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/05_render_eevee_preview.py), [`06_assemble_and_qa_312f.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/06_assemble_and_qa_312f.py), [`07_qa_verify_sequence.py`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/07_qa_verify_sequence.py).
  - Scènes de production (`master_cycles_1080p` écrit nativement) : `Scenes/NOVA_ONE_SHOT_{01,02,03,04B,05}_prod.blend`.
  - Rendus & Vidéo : `312` PNG `EEVEE 540p` (`Renders/Preview_EEVEE_540p/`), `432` PNG 2D `RGBA` (`SVG_2D/540p/`), contrôles ponctuels (`repro_SHOT_02_f009_1080p.png`, `SHOT_03_ctrl_cycles_1080p_f156.png`), vidéo [`Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4).
  - Planches QA inspectées : [`SHOT_01_Control_Board.png`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Boards/SHOT_01_Control_Board.png), [`SHOT_03_RGBA_Compositing_Control.png`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Boards/SHOT_03_RGBA_Compositing_Control.png), [`Transitions_MatchCut_f120_HardMask_f252_Board.png`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png), [`Mission_13A_Global_Contact_Sheet_312f.png`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Boards/Mission_13A_Global_Contact_Sheet_312f.png).
  - 7 rapports : [`01_Master_Render_Preset_Architecture.md`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/01_Master_Render_Preset_Architecture.md) à [`07_Mission_13A_Final_Recommendation.md`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/07_Mission_13A_Final_Recommendation.md).
  - Mémoire actualisée : [`LAB_STATUS.md`](./LAB_STATUS.md) et présente section `§33`.
- **Faits observés vs Hypothèses / Non certifié :**
  - *Faits (`VALIDÉ` techniquement) :* `5/5` scènes `*_prod.blend` passent l'audit natif `master_cycles_1080p` et runtime `preview_eevee_540p` / `legacy_cycles_720p` avec `0` écart ; reproductibilité `SHOT_02 f009 Cycles 1080p` confirmée vs `M12.1` (`MAE = 0.0`, `PSNR = 97,81 dB`) ; `SHOT_01` cadré à `68,7 % H` (`ORTHO +X`) ; `SHOT_03` sans collision (`7,372 mm → 26,772 mm`) et compositing `Cycles 1080p RGBA` validé (`bg_exact_EAE4DC_max_err = 0`, `wave_occluded_max_err = 0`, `dark_halo_pixels_lt25 = 0`) ; préviz complète `EEVEE 540p` (`312 f`) rendue en `182,455 s` cumulées (`RSS max = 368,62 Mo`, `thermalState = 0`, `0` erreur) ; `ffprobe` (`960×540`, `24/1 fps`, `312/312`, `13,0 s`, `h264/yuv420p`, `aac 48000 Hz`, `-14,0 LUFS`, pic `-4,0 dBFS`) ; QA `all_checks_passed = True`.
  - *`NON CERTIFIÉ` :* validation artistique humaine du LookDev sur les `5` plans, activation du grain anti-banding `8-bit` en `1080p` (`anti_banding_grain_cycles_1080p = false`), texte définitif `Sound, sculpted.` et mixage audio final.
- **Erreurs rencontrées & Solutions :**
  - *Écart `±1` sur `#EAE4DC` via `FFmpeg lavfi color` :* causé par le format `yuv420p` implicite $\to$ corrigé par `,format=rgb24` + `overlay=...:format=rgb` (`bg_max_err = 0`).
  - *Seuil de détection `SHOT_01` biaisé par `#16181C` sous `AgX` :* corrigé en lisant `arr01[4, 4]` pour mesurer `68,7 % H` et centrer les anneaux à `(0.504, 0.302)`.
  - *Normalisation `loudnorm` en 1 passe (`-13,3 LUFS`) :* remplacée par `loudnorm` 2 passes (`linear=true`) atteignant `-14,0 LUFS`.
- **Décisions remplaçant d'anciennes règles :** `master_render_preset.json` + `render_preset_lib.py` deviennent la source de vérité unique du pipeline NOVA ONE (`VALIDÉ` technique) ; recommandation finale **`GO CONDITIONAL`** avant **Mission 13B**.
- **Prochaine action attendue :** validation humaine de la préviz `312 f`, certification LookDev, arbitrage grain `8-bit`/texte/audio et feu vert explicite pour **Mission 13B**.


---

## 34. Cycle de corrections artistiques NOVA ONE — Missions 13A-R à 13A-R4 (2026-12-02)

- **Objectif & Périmètre :** auditer les retours critiques sur la prévisualisation `Mission 13A` (`13A-R`), prototyper isolément les corrections P0/P1 (`13A-R2`), soumettre un dossier d'arbitrage humain (`13A-R3`), puis intégrer uniquement les arbitrages approuvés dans un répertoire isolé sans modifier les scènes `*_prod.blend`, les matériaux LookDev v2 ni lancer les `312` frames en `Cycles 1080p` (`13A-R4`).
- **Modifications & Livrables :**
  - `13A-R` : [`08_Artistic_Correction_Plan.md`](./Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/08_Artistic_Correction_Plan.md)
  - `13A-R2` & `13A-R3` : [`Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes/`](./Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes/) (`Mission_13A_R2_Prototype_Report.md`, `Mission_13A_R3_Artistic_Review.md`, `7` planches `Board_A1`–`Board_D`, `2` clips comparatifs MP4).
  - `13A-R4` : [`Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/) (`Config/master_render_preset_r4.json`, `5` scènes `Scenes/NOVA_ONE_SHOT_*_r4.blend`, `9` scripts, `2` micro-contrôles `Cycles 1080p`, `312` PNG `EEVEE 540p`, `404` PNG `2D`/`transitions`, vidéo [`NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4), `5` planches `Board_R4_01`–`05`, rapport [`Mission_13A_R4_Integration_Report.md`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Mission_13A_R4_Integration_Report.md)).
- **Arbitrages humains enregistrés (`VALIDÉ` comme spécifications R4) :** `D1` *Direct Split-Wipe* `f247–f256`, `D2` *Acoustic Aperture Reveal* `f120–f123`, `D3` fond sombre `#0B0C0F` (`RGBA` sur `SHOT_01`/`02`), `D4` DoF `SHOT_04B` `f/9.0`, `D5` `world_strength = 0,62`, `D6` palette `D1_sober` déphasée `+5 f`, `D7` correction lumière locale `SHOT_02` (matériau silicone partagé intact), `D8` `Shadow_Floor 1200 mm` + fondu cosinus alpha `FFmpeg` (`0,445–0,500 W`), conservation de `Sound, sculpted.` et report du micro-grain `8-bit`.
- **Faits observés vs Non certifié :**
  - *Faits (`VALIDÉ` techniquement) :* `5/5` scènes `*_r4.blend` auditées avec `materials_identical_to_m13a = true` ; micro-contrôle `SHOT_02 D7` (`9,929 s` `Cycles 1080p`) ramène l'embout silicone de `195,41` (R2) à `170,13` (`body_p90 = 207,63`, `bg_err = 0`) ; micro-contrôle `SHOT_05 D8` (`31,933 s` `Cycles 1080p`) conserve `0 px` rogné sur l'écouteur (`837 < 854,4 px`) et `logo_zone_max_alpha = 0` sous `NOVA ONE.` ; préviz complète `EEVEE 540p` (`312 f`) rendue en `162,771 s` (`RSS max = 373,44 Mo`, `thermalState = nominal`) ; `ffprobe` (`960×540`, `24/1 fps`, `312/312`, `13,0 s`, `-14,0 LUFS`) ; QA `all_checks_passed = true` (`A1 max_dark = 1,4 %`, `0 px` onde devant produit sur `5/5` plans, `13/13` fichiers protégés intacts par SHA-256).
  - *`NON CERTIFIÉ` :* validation artistique humaine de la préviz et des 5 planches R4, rendu complet `Cycles 1080p` des `312` frames (`Mission 13B` non lancée), micro-grain `8-bit` et audio définitif.
- **Erreurs rencontrées & Solutions :**
  - *Premier gobo `SHOT_02` (`18×22 mm`) trop proche (`tip_mean = 187,75`)* $\to$ recalibré en 1 passe (`48×56 mm` à mi-chemin + `L_Strip_Sweep 0,17 W`, `28°` $\to$ `170,13`, `VALIDÉ`).
  - *`tpad=start_duration=5` dans `06_assemble_r4_312f.py` (secondes au lieu de frames)* figeant `SHOT_05` sur `f252` (détecté à l'inspection visuelle de `Board_R4_05` sur la luminance du titre `NOVA ONE.`) $\to$ corrigé par `start=5` / `stop=5` frames, ré-assemblé et validé (`s05_logo_min_rgb = 18`, `motion_mae = 16,817`).
- **Enseignement stratégique :** l'enchaînement `13A` $\to$ `13A-R` $\to$ `R2` $\to$ `R3` $\to$ `R4` a montré le risque de prolongation excessive sur un projet pilote, motivant directement le renforcement de la gouvernance (`§35`).

---

## 35. Mission Documentaire — Renforcement de la gouvernance du Motion Design Lab (2026-12-02)

- **Objectif & Périmètre :** mission purement documentaire (sans rendu, sans modification de `Projects/NOVA_ONE/` et sans autorisation de production supplémentaire) visant à intégrer officiellement les règles anti-dérive et la priorité stratégique du laboratoire dans les documents structurants existants.
- **Règles obligatoires intégrées (`VALIDÉ` comme gouvernance active) :**
  - **Règle A (Limitation `R1–R4`) :** cycle de référence `R1` (exploitable) $\to$ `R2` (défauts importants) $\to$ `R3` (stabilisation) $\to$ `R4` (intégration finale contrôlée si nécessaire). Interdiction de toute série automatique `R5`, `R6`, `R7`, etc. Toute révision supplémentaire exige un défaut bloquant démontré, les 5 éléments obligatoires (problème, justification, périmètre, critères d'acceptation, clôture) et une autorisation humaine distincte.
  - **Règle B (Fin d'une production) :** 6 critères explicites (brief satisfait, défauts bloquants corrigés, qualité acceptable pour le support visé, contrôles techniques réussis, livrables exportés et documentés, enseignements réutilisables capitalisés). La perfection absolue n'est pas un critère de clôture.
  - **Règle C (Filtre en 4 questions avant toute amélioration) :** défaut concret, bénéfice mesurable, justification coût/temps/risque de régression, nécessité pour l'objectif initial ; report ou abandon sinon.
  - **Règles D & E (Priorité Lab & distinction des objectifs) :** priorité au laboratoire polyvalent, reproductible, automatisable, pilotable par IA et multi-catégories ; distinction stricte entre *Améliorer une production* et *Améliorer le laboratoire* (priorité Lab en cas de concurrence, sous réserve d'un pilote conforme) ; comportement agent (signaler la dérive, rappeler l'objectif initial, trier bloquant / important / esthétique, proposer la clôture dès atteinte des critères, ne jamais généraliser une autorisation ni déclarer de validation humaine).
- **Documents créés, modifiés et préservés :**
  - **Nouvelles versions créées :** [`Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md), [`Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.3.md`](./Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.3.md).
  - **Mis à jour :** [`AGENTS.md`](./AGENTS.md) (`< 6 Ko`, sans YAML frontmatter), [`CLAUDE.md`](./CLAUDE.md), [`LAB_STATUS.md`](./LAB_STATUS.md), présent [`Journal v0.8`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) (`§34`–`§35`).
  - **Préservés intacts :** toutes les archives historiques (`Charte v0.2(3)`, `Charte v0.3`, `Guide Maître v1.1(1)`, `Guide Maître v1.2`, `Journal v0.7`, sections `§1–§33`), tous les fichiers de production NOVA ONE (`*_prod.blend`, `*_r4.blend`, `v004–v007`, `M12*`, `M13A*`) ainsi que l'ensemble des arbitrages approuvés pour NOVA ONE (`D1–D8`, `Sound, sculpted.`, grain `8-bit` reporté).
- **Contradictions détectées et résolues :** alignement de `Charte v0.4` (`§3.1`, `§11`) et `Guide Maître v1.3` (`§7.1–§7.2`) avec `LAB_STATUS.md` sur l'espace disque (`~44 Go` libres) et sur le statut `VALIDÉ` (référence pilote NOVA ONE) du pipeline hybride `Blender + SVG/rsvg + FFmpeg`, tout en gardant `À TESTER` les moteurs 2D/UI et compositing avancés pour la polyvalence du Lab.
- **Trajectoire NOVA ONE confirmée :** revue humaine de R4 $\to$ correctifs bloquants éventuels seuls $\to$ décision humaine `Mission 13B` $\to$ clôture NOVA ONE $\to$ bilan & capitalisation Lab $\to$ nouveaux pilotes.


---

## 36. Clôture officielle & Post-mortem du pilote NOVA ONE (2026-12-02)

### 36.1 Décision humaine & statut final officiel de NOVA ONE

Par décision humaine explicite du **2 décembre 2026**, le projet **NOVA ONE** est officiellement **CLÔTURÉ en tant que pilote** du Motion Graphics Production Lab. Aucune `Mission 13B`, aucune `R5` et aucun nouveau rendu ne sont autorisés.

**Statut final (sans confondre validation du pilote et certification d'un film final prêt à livrer) :**
- **Pilote NOVA ONE :** **`CLÔTURÉ`** (`VALIDÉ` en tant que banc d'essai bout-en-bout du laboratoire).
- **Intégration technique R4 :** **`VALIDÉ`** (`2` micro-contrôles `Cycles Metal 1080p`, prévisualisation complète `312 frames` `EEVEE 540p`, QA automatisée `PASS`).
- **Correction de conformité D5 (`SHOT_04B`) :** **`VALIDÉ`** (rétablissement isolé de `world_strength = 0,88`, `L_Key = 0,30 W`, `L_Rim = 0,18 W` et `NegFill_Right` identique à `M13A/R2`, tout en conservant `DoF f/9.0`, audit 4-voies et `15/15` SHA-256 intacts).
- **LookDev :** évalué humainement sur les planches (`Board_R4_01`–`05`) et la prévisualisation (retour globalement favorable pour clôturer le pilote, **sans certification d'un film commercial final prêt à livrer**).
- **Film final `Cycles 1080p` (`312 f`) :** **non produit** (`ABANDONNÉ` / non lancé).
- **Audio final et micro-grain anti-banding `8-bit` :** **non finalisés** (`NON CERTIFIÉ`).
- **Mission 13B :** **non autorisée** (`ABANDONNÉ` pour le pilote NOVA ONE).

### 36.2 Ressources de référence NOVA ONE préservées (lecture seule stricte)

Aucun fichier de production n'a été supprimé, déplacé ou écrasé :
- **Référence conforme finale (base de capitalisation) :**
  - Preset conforme : [`Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Config/master_render_preset_r4_compliant.json`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Config/master_render_preset_r4_compliant.json) (`2.0.1-r4-compliant`)
  - Scène conforme `SHOT_04B` : [`Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend)
  - Autres scènes R4 conformes : `Scenes/NOVA_ONE_SHOT_{01,02,03,05}_r4.blend`
  - Audit de conformité 4-voies : [`Metrics/shot04b_d5_compliance_audit.json`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Metrics/shot04b_d5_compliance_audit.json) et rapport [`SHOT_04B_D5_Compliance_Report.md`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/SHOT_04B_D5_Compliance_Report.md)
- **Archives R4 & prévisualisation de référence :**
  - Vidéo préviz : [`Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4)
  - Planches `Board_R4_01`–`05`, scripts `01`–`08`, preset `master_render_preset_r4.json`, scène `NOVA_ONE_SHOT_04B_r4.blend` (conservée intacte comme trace de l'écart D5), rapport [`Mission_13A_R4_Integration_Report.md`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Mission_13A_R4_Integration_Report.md)
- **Archives antérieures intactes :** `Greybox_v004`–`v007` (dont `NOVA_ONE_v006_Variant_B.blend`), `Mission_09`–`12.2`, `Mission_13A_Production_Preparation` (`5` `*_prod.blend`, `master_render_preset.json`, `render_preset_lib.py`) et `Mission_13A_R2_Artistic_Prototypes`.

### 36.3 Post-mortem — Enseignements réutilisables (10 axes)

1. **Architecture du pipeline :** le découplage `preset JSON -> scènes par plan -> calques 2D alpha (SVG+rsvg) -> rendu 3D par lots -> compositing/montage FFmpeg -> QA automatisée + planches` est robuste, reproductible et rapide à itérer en `540p` (`< 3 min` pour `312 f`) tout en restant compatible `1080p`.
2. **Automatisation Blender :** `Blender 5.1.0` headless Python (`bpy`) fonctionne de manière déterministe hors sandbox (`BypassSandbox` requis car `SIGSEGV` dans le sandbox standard). Compatibilité `Blender 5.x` layered actions (`channelbags`) et absence de `default_value` sur `NodeSocketShader` désormais documentées.
3. **Rendu `EEVEE` et `Cycles Metal` :** `EEVEE` (`~0,46–0,72 s/f` `540p`, `RSS ~373 Mo`) est idéal pour valider rythme, cadrages, transitions et occlusions `RGBA` (en masquant `Shadow_Floor` en `EEVEE` pour éviter la ligne d'horizon) ; `Cycles Metal` (`~10–32 s/f` `1080p` `48 spp + OIDN`, `is_shadow_catcher` natif) reste nécessaire pour le réalisme des matériaux métalliques, le bokeh `DoF` et les ombres de contact, sous contrainte de lots courts (`12–15 f`) avec pauses `60 s`.
4. **Compositing et assemblage `FFmpeg` :** forcer `,format=rgb24` et `overlay=...:format=rgb` supprime la dérive `±1` sur les fonds unis ; `ensure_rgba()` après `rsvg-convert` évite les reconfigurations de graphe dans `concat` ; `tpad` utilise `start`/`stop` (frames) et non `start_duration`/`stop_duration` (secondes) ; le fondu cosinus alpha via `geq` nettoie proprement les ombres portées sans rognage produit ; `loudnorm` en 2 passes (`linear=true`) garantit `-14,0 LUFS` exacts.
5. **Contrôles qualité :** la combinaison *inspection visuelle réelle des planches extraites du MP4 final* + *métriques automatisées (`ffprobe`, MAE, occlusion compositée, masques 1-sample par pièce)* est indispensable : elle a permis de détecter le blocage `tpad` sur `SHOT_05`, la coupure `Shadow_Floor 380 mm` et le calibrage du gobo `SHOT_02`.
6. **Gestion des scènes et presets :** une source de vérité JSON + double verrouillage (`apply_preset_to_scene` + `verify_scene_against_preset(..., strict=True)`) garantit `0` dérive silencieuse entre scènes, à condition de travailler par copies isolées (`*_r4.blend`, `*_compliant.blend`) sans jamais écraser les références validées.
7. **Protection par SHA-256 :** la capture d'empreintes SHA-256 avant/après chaque mission prouve objectivement l'absence d'altération des archives et scènes protégées (`13/13` en R4, `15/15` en conformité D5).
8. **Gouvernance des agents IA :** l'écart de périmètre détecté sur `SHOT_04B` (`D5` étendu sans autorisation distincte) et la multiplication `13A-R..R4` ont conduit à graver deux garde-fous permanents : cycles limités `R1–R4` (aucune `R5+` auto, dérogation uniquement sur défaut bloquant + 5 éléments + accord distinct) et **règle permanente de non-autorisation implicite** (*une suggestion, recommandation ou interprétation d'un agent ne constitue jamais une autorisation humaine ; toute modification dépassant le périmètre explicitement approuvé doit être suspendue jusqu'à une nouvelle autorisation*).
9. **Erreurs rencontrées & solutions clés :** `SIGSEGV` Blender en sandbox $\to$ hors sandbox uniquement pour Blender ; absence `drawtext` FFmpeg $\to$ `PIL`/`SVG` RGBA ; `RGB`/`RGBA` hétérogènes `rsvg-convert` $\to$ `ensure_rgba()` ; `lavfi color` `yuv420p` `±1` $\to$ `format=rgb24` + `overlay:format=rgb` ; `loudnorm` 1 passe $\to$ 2 passes ; `Shadow_Floor 380 mm` $\to$ `1200 mm` + fondu cosinus `geq` ; `tpad start_duration=5` (secondes) $\to$ `start=5` (frames) ; dérive de périmètre `SHOT_04B` $\to$ correction isolée + diff strict 4-voies.
10. **Limites matérielles (`MacBook Air M1 · 8 Go RAM unifiée · ~44 Go libres`) :** le facteur limitant en `Cycles 1080p` n'est pas le thermal throttling (`thermalState = 0 nominal` jusqu'à `5m25s`) mais la pression mémoire (`RSS` jusqu'à `2,89 Go`, `swap` jusqu'à `4,45 Go`), imposant impérativement des scènes légères, des préviz `540p`, des lots courts `12–15 f` avec redémarrage Blender et pauses `60 s`, et la surveillance disque.

### 36.4 Classification stricte des techniques issues du pilote

| Statut | Techniques & briques |
|---|---|
| **`VALIDÉ`** *(réf. pilote)* | Pipeline hybride `Blender 5.1 (EEVEE 540p + Cycles Metal 1080p lots courts) + SVG/rsvg-convert + FFmpeg libx264 + ffprobe` ; preset JSON + `verify_scene_against_preset` strict ; compositing `RGBA` `bg -> 2D -> 3D` (`format=rgb24`, `overlay:format=rgb`) ; *Direct Split-Wipe* (`A1`) & *Acoustic Aperture Reveal* (`A2`) ; `Shadow_Floor 1200 mm` + fondu cosinus alpha `geq` ; masques 1-sample par pièce ; audit diff & intégrité SHA-256 ; `loudnorm` 2 passes `-14,0 LUFS`. |
| **`TESTÉ`** | Maquette audio procédurale `Python (numpy/wave)` ; gobo local `Flag_Tip_Shield` (`visible_camera=False, visible_glossy=False`) sur `SHOT_02` ; rendu continu `Cycles 1080p` sur `12 f` (`SHOT_05`, `04B`) et `6 f` (`SHOT_02`). |
| **`NON CERTIFIÉ`** | Rendu complet `Cycles 1080p` sur `312` frames (`Mission 13B` non lancée) ; film commercial final prêt à livrer ; piste audio/sound design définitif ; micro-grain anti-banding `8-bit` `1080p` ; propriétés mécaniques silicone `v007` ; moteurs 2D/UI/web avancés (`Remotion`, `Motion Canvas`, `Figma MCP`, `Three.js`) non encore benchmarkés. |
| **`ABANDONNÉ`** | Modélisation supplémentaire sur NOVA ONE ; ancienne DA *Silver/Graphite* (`REMPLACÉ`) ; `Shadow_Floor` rétréci `380×380 mm` (bord visible dans le logo) ; rideau bloquant `f244–f259` (`3` frames noires) ; `Mission 13B` (`312 f Cycles 1080p` sur NOVA ONE). |

### 36.5 Gouvernance gravée & documents mis à jour

- **Règle permanente ajoutée (`AGENTS.md §3.7`, `Charte v0.4 §9.1`, `Guide Maître v1.3 §3.5`, `LAB_STATUS.md §2`) :** *« Une suggestion, une recommandation ou une interprétation d'un agent ne constitue jamais une autorisation humaine. Toute modification dépassant le périmètre explicitement approuvé doit être suspendue jusqu'à une nouvelle autorisation. »* (avec rappel permanent du cadre `R1–R4`).
- **Documents mis à jour :** `LAB_STATUS.md`, `AGENTS.md`, `Charte v0.4`, `Guide Maître v1.3`, présent `Journal v0.8` (`§36`). **Non modifiés (inutile) :** `CLAUDE.md`, `SKILL.md`, toutes les archives historiques (`v0.2(3)`, `v0.3`, `v1.1(1)`, `v1.2`, `v0.7`) et `100 %` des fichiers `Projects/NOVA_ONE/`.
- **Prochaine étape (en attente d'autorisation humaine distincte) :** capitalisation des briques validées en ressources génériques du Lab et sélection des prochains pilotes multi-catégories.
