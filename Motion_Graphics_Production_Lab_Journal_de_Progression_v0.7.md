# Motion Graphics Production Lab
## Journal de progression et décisions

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