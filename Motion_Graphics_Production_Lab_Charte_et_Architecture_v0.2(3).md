# Motion Graphics Production Lab
## Charte du projet et architecture de référence

**Version : 0.2 — 1er décembre 2026**  
**Statut : document de cadrage vivant**

---

## 1. Mission

Construire un environnement de production assisté par agents IA capable de concevoir, produire, inspecter, améliorer et exporter des motion graphics, des vidéos hybrides et des visuels statiques de qualité professionnelle.

Le système doit guider des agents tels que Claude Code ou Gemini afin qu'ils agissent comme une équipe de production : direction artistique, conception, animation, développement, rendu, compositing, contrôle qualité et documentation.

L'objectif n'est pas simplement de générer du code. L'objectif est d'obtenir un résultat visuel convaincant, techniquement fiable, reproductible et améliorable d'une production à l'autre.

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

### B. Pipeline complémentaire : vidéo réaliste avec personnes

Les plans réalistes mettant en scène des personnes pourront être générés séparément avec des outils vidéo IA, notamment Google Flow et les modèles Veo disponibles au moment de la production. Ces séquences pourront ensuite être intégrées à des compositions comprenant motion graphics, typographie, effets, transitions, éléments 3D et compositing.

Les capacités exactes des outils devront être vérifiées au moment du choix. Aucun outil n'est garanti comme choix permanent.

### C. Ambition à long terme : publicité premium et niveau AAA

Le laboratoire doit pouvoir évoluer vers :

- publicités produit haut de gamme ;
- environnements 3D complexes ;
- simulations et effets visuels avancés ;
- éclairage, matériaux et rendus photoréalistes ;
- compositing avancé ;
- productions hybrides mêlant CGI, vidéo IA, motion graphics et postproduction.

Cette ambition est une direction à atteindre progressivement, pas une promesse de qualité automatique.

## 3. Principe fondamental : neutralité technologique

Le projet est indépendant des préférences technologiques personnelles de l'utilisateur.

Chaque technologie doit être sélectionnée selon son adéquation au besoin créatif, la qualité visuelle atteignable, la fiabilité du rendu, la compatibilité avec l'automatisation par agents, les possibilités d'inspection et de correction, les performances, le coût et la maintenabilité.

**Condition d'admissibilité : un outil qui ne peut pas être piloté de manière exploitable par un agent IA ne peut pas intégrer le pipeline principal.** Les moyens acceptables comprennent notamment MCP, connecteur, API, SDK, interface en ligne de commande (CLI), scripts ou système d'automatisation documenté. MCP n'est pas obligatoire : une CLI ou une API stable peut être plus fiable. En revanche, une simple possibilité théorique d'automatisation ne suffit pas ; l'agent doit pouvoir exécuter les opérations utiles au workflow.

Ne pas choisir Vue, React, Remotion, Three.js, Blender ou une autre technologie par habitude ou popularité. Ne pas figer le moteur de rendu avant d'avoir comparé les besoins réels et les options pertinentes.

Ne jamais réduire l'ambition artistique aux limites d'un outil choisi trop tôt. Si une technique ne permet pas d'atteindre le résultat attendu, rechercher une technologie ou une combinaison mieux adaptée.

Le laboratoire pourra utiliser plusieurs outils spécialisés dans un même pipeline. Il n'est pas nécessaire qu'un seul moteur réalise toutes les tâches.

### 3.1 Contraintes matérielles et environnement initial

L'environnement de référence actuel est un **MacBook Air Apple M1 avec 8 Go de mémoire unifiée**. Les outils déjà disponibles comprennent notamment Blender, Figma et CapCut. Cet inventaire est provisoire et pourra être complété après vérification.

Les choix techniques doivent tenir compte de cette configuration : mémoire, performances thermiques, temps de rendu, stockage, compatibilité macOS et possibilités de prévisualisation légère. Il est permis de prévoir un rendu final externalisé ou exécuté sur une machine plus puissante si cela devient nécessaire, mais le développement et les tests de base doivent rester réalistes sur l'environnement disponible.

### 3.2 Hiérarchie de sélection des outils

Un outil candidat est évalué dans cet ordre :

1. Pilotage réel par un agent IA (MCP, connecteur, API, SDK, CLI ou scripts).
2. Compatibilité avec l'environnement matériel et logiciel.
3. Qualité visuelle et contrôle artistique.
4. Automatisation, reproductibilité et exécution par lots.
5. Inspection, diagnostic, correction et relance.
6. Coût, licence et contraintes d'utilisation.
7. Maturité, documentation, stabilité et maintenabilité.

La présence d'un MCP ne garantit pas à elle seule un workflow complet. Il faut vérifier ce que l'intégration permet réellement : créer ou ouvrir un projet, modifier les éléments, lancer un rendu, récupérer les sorties, inspecter le résultat et corriger les défauts.

## 4. Pipeline de production de référence

Le pipeline exact pourra varier selon le projet, mais devra généralement couvrir :

1. Brief créatif et objectifs de communication.
2. Recherche de références et définition de la direction artistique.
3. Concept, script, storyboard et découpage en plans.
4. Choix des méthodes et technologies par tâche.
5. Création des assets : typographie, graphismes, interfaces, images, modèles 3D, séquences vidéo.
6. Animation, simulation et génération des plans.
7. Compositing, montage, étalonnage et design sonore.
8. Rendu et export selon les supports cibles.
9. Inspection visuelle et technique du résultat réel.
10. Corrections et validation.
11. Rétrospective et capitalisation des apprentissages.

## 5. Exigences pour les agents IA

Les agents doivent :

- comprendre le brief et identifier les informations manquantes ;
- proposer une direction visuelle cohérente avant de produire ;
- décomposer les séquences complexes en plans et étapes ;
- justifier les choix de technologie et de rendu ;
- réutiliser les ressources validées lorsqu'elles conviennent ;
- produire les fichiers, scripts et paramètres nécessaires à la reproduction ;
- piloter les outils par leurs interfaces d'automatisation documentées plutôt que dépendre d'une manipulation manuelle par l'utilisateur ;
- lancer réellement les rendus et inspecter les sorties lorsque l'environnement le permet ;
- distinguer ce qui a été exécuté, inspecté, supposé ou non vérifié ;
- corriger les défauts constatés ;
- documenter les décisions réutilisables.

Un code qui compile n'est pas une preuve de qualité visuelle. Un rendu ne doit jamais être déclaré inspecté s'il n'a pas été réellement examiné.

## 6. Qualité et critères d'évaluation

Chaque production doit être évaluée selon des critères adaptés à son objectif :

- pertinence du concept et clarté du message ;
- qualité de la direction artistique ;
- composition, cadrage et hiérarchie visuelle ;
- timing, rythme, trajectoires et transitions ;
- qualité des matériaux, de la lumière et du rendu, si pertinents ;
- typographie et lisibilité ;
- cohérence entre les plans ;
- qualité du compositing et du son, si présents ;
- qualité technique de l'export ;
- adaptation aux formats et supports cibles.

Les standards doivent être définis en fonction du type de production. Une animation d'interface fonctionnelle et une publicité CGI n'ont pas exactement les mêmes critères.

## 7. Apprentissage continu et mémoire de production

Chaque production doit alimenter une boucle d'amélioration. Les agents consignent notamment :

- difficultés rencontrées ;
- erreurs artistiques ou techniques ;
- techniques efficaces et techniques décevantes ;
- méthodes trop coûteuses ou complexes ;
- ressources et composants réutilisables ;
- tâches répétitives automatisables ;
- optimisations de temps, de calcul et de tokens ;
- observations de direction artistique utiles.

### Progression obligatoire avant de transformer une observation en règle

1. **Observation** : un fait constaté dans une production.
2. **Hypothèse** : une explication ou une piste d'amélioration.
3. **Solution testée** : une modification réellement essayée.
4. **Solution validée** : un résultat vérifié dans un contexte défini.
5. **Ressource réutilisable** : règle, composant, script, preset ou procédure documentée.

Ne pas transformer automatiquement une observation isolée en règle universelle. Conserver les limites et le contexte de validité.

## 8. Organisation documentaire de référence

L'espace ChatGPT actuel est organisé autour de cinq documents principaux :

1. **Charte et architecture du laboratoire** — mission, ambitions, principes et organisation générale.
2. **Journal de progression** — décisions récentes, études, état actuel, points ouverts et prochaines étapes.
3. **Motion Design Engineering Playbook** — référence d'ingénierie du motion design, particulièrement utile pour le web et les interfaces.
4. **Manifeste du Motion Design Avancé** — source d'inspiration pour les principes artistiques et techniques avancés.
5. **Guide maître de transmission aux agents IA** — instructions opérationnelles permettant à Claude Code, Gemini et aux autres agents de comprendre le projet et de poursuivre le travail.

Les bibliothèques artistiques, techniques et le registre des productions restent des catégories de contenu. Tant que la limite de cinq fichiers s'applique dans le projet ChatGPT, leurs informations sont intégrées aux cinq documents existants plutôt que dispersées dans des fichiers supplémentaires.

Un dépôt de production externe pourra ensuite accueillir une organisation plus détaillée lorsque les besoins réels le justifieront. Ne pas confondre les cinq documents de référence du projet ChatGPT avec l'ensemble des fichiers de travail et des assets qui pourront exister dans un dépôt externe.

## 9. Règles de mise à jour documentaire

- Toute décision structurante est consignée dans le journal dès qu'elle est prise.
- Une décision durable est ensuite intégrée à la charte ou au playbook concerné.
- Une nouvelle référence artistique est ajoutée à la bibliothèque avec son lien, son contexte et les éléments à étudier.
- Une méthode technique n'entre dans la bibliothèque des méthodes validées qu'après test.
- À la fin d'une séance de travail importante, mettre à jour le journal et indiquer les documents qui doivent être révisés.
- Ne pas attendre la fin d'une grande phase pour créer ou mettre à jour les documents.
- Conserver un statut explicite : **proposé**, **à étudier**, **testé**, **validé**, **abandonné** ou **remplacé**.
- En cas de changement, noter ce qui a changé, pourquoi et quelle décision antérieure est remplacée.

## 10. Références de départ

Deux documents constituent des ressources initiales, mais leur périmètre doit être distingué :

- **Motion Design Engineering Playbook** : référence équilibrée sur la conception et l'ingénierie du motion design web. Utile pour les principes d'animation, l'accessibilité, les performances, la validation et les pratiques d'implémentation. Son périmètre initial est principalement le web et l'interface ; il ne couvre pas à lui seul toute la production vidéo/CGI visée par le laboratoire.
- **Manifeste du Motion Design Avancé** : recueil d'idées avancées concernant la physique du mouvement, la caméra, la lumière, le compositing, la typographie cinétique et le rythme. Il doit être traité comme une source d'inspiration et de pistes à évaluer, non comme un ensemble de lois absolues. Certaines prescriptions sont trop catégoriques pour être appliquées universellement.

Le futur Playbook de production du laboratoire devra intégrer et étendre ces apports sans confondre animation d'interface, motion graphics, 3D, vidéo et postproduction.

## 11. Décisions non prises

À ce stade, ne sont pas encore arrêtés :

- moteur principal de motion graphics ;
- moteur 3D principal ;
- logiciel ou pipeline de compositing ;
- outil de montage ;
- méthode d'orchestration IA et intégrations MCP/API/CLI à retenir ;
- pipeline 3D et montage adaptés au MacBook Air M1 8 Go ;
- architecture d'automatisation des agents ;
- formats maîtres et profils d'export définitifs ;
- organisation finale des dépôts et bibliothèques.

Ces choix feront l'objet d'études comparatives fondées sur des cas de production concrets.
