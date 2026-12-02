# Manifeste du Motion Design Avancé : Directives pour Moteur de Rendu et Agents IA (Carbon / Neon)

Ce document rassemble les principes fondamentaux, les règles d'architecture spatiale et les techniques de post-production optique nécessaires pour générer des animations UI et publicitaires de niveau "Apple Style Motion Graphics". Il doit servir de référentiel mathématique et perceptif pour toute génération vidéo automatisée.

## 1. Principes Physiques Fondamentaux de l'Animation (Les 12 Principes Adaptés)

*   **Slow In & Slow Out (Amortissement non-linéaire) :** Abandon absolu des transitions linéaires. Utilisation de courbes d'interpolation (Easing) personnalisées, de Bézier cubiques ou de physique de ressort (Springs : masse, tension, friction).
*   **Anticipation Gravitationnelle :** Un élément effectue un très léger mouvement inverse avant son action principale (ex: une carte s'enfonce légèrement avant de glisser vers le haut).
*   **Inertie et Chevauchement (Follow Through & Overlapping Action) :** Désynchronisation des mouvements (Staggering). Lorsqu'un conteneur parent s'arrête, ses enfants (textes, icônes) continuent leur course sur quelques pixels avant de se stabiliser.
*   **Squash & Stretch (Conservation de masse) :** Un objet qui accélère s'étire dans le sens de la vélocité et se compresse sur l'axe perpendiculaire, proportionnellement à sa vitesse, avant de retrouver son volume initial au repos.
*   **Arcs de Trajectoire (Bézier Spatiaux) :** Les déplacements spatiaux (X, Y) suivent des trajectoires curvilignes, simulant la physique naturelle d'un balancier, et non des lignes droites parfaites.
*   **Action Secondaire (Micro-réactions) :** L'action principale déclenche des répercussions (ex: un bouton percutant son emplacement génère une infime onde de choc ou dilatation des éléments voisins).

## 2. Architecture Spatiale et Ingénierie de la Caméra (L'axe Z)

*   **Traversées d'Espace (Pass-through) :** Abandon des disparitions par opacité. La caméra plonge *à travers* les éléments UI (cartes, boutons) avec un zoom extrême, transformant l'objet en nouvel environnement.
*   **Profondeur de Champ Optique (Depth of Field) :** Séparation des plans. La caméra virtuelle fait le point sur le composant actif, appliquant un flou (Blur) proportionnel à la distance géométrique des calques d'avant et d'arrière-plan.
*   **Parallaxe Cinématique :** Différentiel de vitesse lors des panoramiques. Les éléments au second plan se déplacent plus lentement, et leur échelle découle de la distance focale.

## 3. Lumière, Matière et Compositing Optique (Le "Polish")

*   **Lumière Dynamique et Spécularité :** Les surfaces UI réagissent à des sources lumineuses (balayages/Light Sweeps). Les bords captent des reflets spéculaires intenses lors des rotations.
*   **Glassmorphism Avancé (Réfraction) :** Les calques translucides ne se contentent pas de flouter l'arrière-plan ; ils déforment chromatiquement et dispersent la lumière sur leurs bords.
*   **Motion Blur Vélocimétrique :** Flou de mouvement directionnel calculé par vecteur de vitesse instantané pour chaque élément (ou sommet géométrique), gardant les éléments lents rasoirs.
*   **Aberration Chromatique Temporelle (RGB Split) :** Lors des impacts ou accélérations extrêmes, désalignement des canaux RGB de quelques pixels dans la direction du mouvement pendant 2-4 frames.
*   **Bloom Réactif :** Éblouissement optique (surbrillance baveuse) sur les pixels adjacents lorsque les éléments très clairs atteignent leur pic de vélocité ou d'échelle.
*   **Dithering et Bruit Temporel :** Application d'un grain dynamique (bruit de luminance) pour lier la composition, éviter le color banding et casser la perfection clinique du vectoriel.
*   **Distorsion Topologique (Displacement Maps) :** Liquéfaction ou torsion mathématique des pixels lors du morphing entre deux géométries radicalement différentes.

## 4. Typographie Cinétique et Typo-Physique

*   **Dynamic Push (Masse Typographique) :** Les mots sont des objets solides avec un volume. L'insertion d'un mot écarte physiquement ses voisins avec collision et transfert d'énergie cinétique.
*   **Élasticité de Lecture (Rubber Stretch) :** Les caractères, empattements et ligatures s'étirent et se déforment individuellement à l'apparition.
*   **Contraste d'Échelle Agressif :** Alternance brutale entre une typographie envahissant 90 % du viewport et des micro-annotations techniques.
*   **Compensation Visuelle de Masse :** Le moteur physique ajuste automatiquement l'amortissement du ressort en fonction du `font-weight` (un texte Black a plus d'inertie qu'un texte Thin).

## 5. Ingénierie Perceptive et Rythme (Guidage Oculaire)

*   **Macro-rythme et Speed Ramping :** Alternance extrême entre des mouvements foudroyants et des ralentis intenses (Hang time au sommet des courbes, Slow-motion pour l'analyse visuelle).
*   **Loi de Fitts Visuelle (Zéro Recherche) :** L'élément critique de la scène B émerge ou converge exactement au point focal où l'attention de la scène A s'est terminée. L'œil de l'utilisateur reste immobile.
*   **Révélation par Écrêtage (Hard Masking) :** L'opacité globale n'est pas une transition valide. Les éléments se dévoilent via des masques directionnels ou émergent de leur propre Bounding Box.
*   **Sorties Asymétriques (Hiérarchie de Disparition) :** Les éléments secondaires quittent l'écran quelques fractions de seconde avant l'action principale pour nettoyer le chemin visuel.
*   **Match Cut Structurel :** La géométrie finale d'une scène devient l'ancre de départ de la suivante (ex: poignée d'une tasse -> courbure d'un bouton), conservant l'inertie lors du raccord.

## 6. Design Sonore Computationnel (Foley Algorithmique)

*   **Corrélation Masse/Fréquence :** Synthèse audio indexée sur les dimensions UI. Grand conteneur = onde basse fréquence (Thud) ; petit élément = haute fréquence (Clic).
*   **Doppler Spatial :** Modulation du panoramique (L/R) et de la hauteur (Pitch) synchronisée avec la vélocité horizontale pour simuler le passage dans l'espace physique.