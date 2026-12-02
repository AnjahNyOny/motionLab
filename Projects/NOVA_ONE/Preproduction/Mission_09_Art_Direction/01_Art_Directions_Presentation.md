# 01 — Présentation des trois Directions Artistiques : NOVA ONE (10–15 s)

**Projet :** NOVA ONE — *Cinematic Product Reveal* (`10–15 s`, pilote du Motion Graphics Production Lab)  
**Statut global des propositions :** **`PROPOSÉ`** — Aucune direction n'est validée sans approbation humaine explicite.  
**Actif 3D de référence :** [`NOVA_ONE_v006_Variant_B.blend`](../../Greybox_v006_A2_Sculptural_Study/Blender/NOVA_ONE_v006_Variant_B.blend) (`VALIDÉ` comme référence pipeline ; [`v007`](../../Greybox_v007_A2_Balanced_B/Blender/NOVA_ONE_v007_A2_Balanced_B.blend) conservée comme candidate technique `NON CERTIFIÉ` esthétiquement ; modélisation suspendue).  
**Note sur les moodboards :** les planches PNG associent **5 concepts générés par IA** (`A1`, `A2`, `B1`, `B2`, `C1`) illustrant l'intention DA et **4 études tonales / compositions graphiques 2D** réalisées sous `Pillow` à partir des rendus Greybox réels existants en lecture seule (`v006 Variant B` et `v007`). Ce ne sont ni des références réelles de studios ni des rendus LookDev Blender finaux.

---

## Synthèse rapide des trois partis pris

| Axe | Direction A — **Sculptural Monolith** | Direction B — **Tactile Daylight Atelier** | Direction C — **Kinetic Acoustic Lab** |
|---|---|---|---|
| **Polarité visuelle** | Dark-key / Chiaroscuro architectural (`#0A0B0E`) | High-key / Lumière naturelle minérale (`#EAE4DC`) | Graphisme suisse haut contraste (`#E6E8EC` / `#111317` / `#FF441A`) |
| **Matière phare** | Titane graphite micro-sablé + platine brossé | Céramique ivoire satinée + champagne brossé + travertin | Aluminium anodisé brut + graphite mat + accent vermillon |
| **Émotion dominante** | Précision horlogère, mystère, silence monumental | Sérénité organique, chaleur tactile, luxe éditorial | Énergie maîtrisée, clarté acoustique, audace graphique |
| **Moodboard associé** | [`Moodboard_A_Sculptural_Monolith.png`](./Moodboards/Moodboard_A_Sculptural_Monolith.png) | [`Moodboard_B_Tactile_Daylight_Atelier.png`](./Moodboards/Moodboard_B_Tactile_Daylight_Atelier.png) | [`Moodboard_C_Kinetic_Acoustic_Lab.png`](./Moodboards/Moodboard_C_Kinetic_Acoustic_Lab.png) |

---

## Direction A — « SCULPTURAL MONOLITH » (`[PROPOSÉ]`)
*Chiaroscuro architectural · Titane, basalte et lame de lumière*

### 1. Concept créatif et intention narrative
Traiter NOVA ONE non comme un gadget grand public, mais comme un **instrument acoustique taillé dans la masse**. Le film de `10–15 s` suit une révélation progressive par soustraction d'ombre : une fine ligne lumineuse révèle d'abord la géométrie exacte de la double facette (`Balanced A2`), avant que l'écouteur ne s'impose en monolithe flottant puis ne rejoigne son boîtier refermé dans un silence presque absolu.

### 2. Ambiance et émotion recherchées
Tension contenue, gravité calme, précision d'horlogerie. L'émotion repose sur la **retenue** : peu d'éléments à l'écran, un rythme posé avec de légers *hang times* optiques, donnant la sensation d'un objet dense et précieux.

### 3. Palette de couleurs
- **Noir obsidienne (`#0A0B0E`) — 55 % :** fond et ombres profondes (jamais `#000000` pur pour préserver les dégradés à l'encodage).
- **Anthracite basalte (`#16191F`) — 20 % :** socle minéral sombre et dégradés de cyclo.
- **Titane graphite (`#2B3038`) — 15 % :** corps principal des écouteurs et boîtier.
- **Platine brossé froid (`#B8C1CC`) — 8 % :** reflets rasants sur la double facette et typographie principale.
- **Cuivre ambre discret (`#C98A54`) — 2 % :** micro-reflet chaud secondaire sur le collet ou le filet d'ouverture du boîtier.

### 4. Matériaux et finition du produit (`Balanced A2`)
- **Coque & tige :** titane graphite micro-sablé (`roughness` ~0.32–0.40) offrant un grain fin qui diffuse les reflets sans bruit speculaire excessif.
- **Double facette latérale (`8,5°` / `21,35°`) :** métal platine brossé anisotrope très subtil qui « accroche » les balayages lumineux pour rendre la sculpture immédiatement lisible.
- **Embout `TIP_FREE` :** silicone charbon mat velouté (`roughness` ~0.65, léger *sheen* en contre-jour) contrastant avec le métal.
- **Boîtier :** coque sombre soft-touch mate à ligne de joint très nette captant un liseré lumineux à l'ouverture.

### 5. Direction de lumière
- **Éclairage soustractif :** grande source douce en bande (*strip softbox*) animée en **Light Sweep** qui parcourt la courbure PCHIP et la crête de la double facette.
- **Rim light rasante froide** à contre-jour pour détacher l'écouteur du fond `#0A0B0E`.
- **Contre-point chaud micro-dosé** (`#C98A54`) pour éviter une image cliniquement froide.

### 6. Environnement et arrière-plan
Studio minimaliste sombre : plan de basalte noir mat ou verre fumé très faiblement réfléchissant (`roughness` ~0.25–0.35), cyclo noir gradué sans horizon dur. Zéro décor narratif distrayant.

### 7. Composition et langage de caméra
- Focales longues (**85 mm à 135 mm**) pour aplatir la perspective et magnifier les courbes de `Balanced A2`.
- Profondeur de champ marquée en macro sur le raccord tête-tige et le collet B1.
- Mouvements lents et continus (arc orbital de 15°–25°, push-in retenu) avec beaucoup d'espace négatif sombre (60 %+ du cadre).

### 8. Style typographique
- **Famille :** Sans-serif géométrique fine et espacée (`Helvetica Neue Light` / `Inter Light`, tracking `+120` à `+180`).
- **Hiérarchie :** Titre centré ou aligné bas-gauche à faible emprise (`N O V A   O N E`), accompagné de micro-spécifications discrètes en mono (`SF Mono`, `10–12 pt` équivalent) apparaissant hors du produit.

### 9. Transitions et principes de mouvement
- Courbes *Slow In / Slow Out* très longues sur la fin (*cubic-bezier* à longue décélération).
- **Light Sweep** et **Match Cut** de courbure entre le gros plan de la double facette et la silhouette du boîtier qui se referme.
- Pas d'aberration chromatique agressive ni de glitch ; priorité à la fluidité optique continue.

### 10. Direction sonore
Design sonore minimaliste « physique et profond » : souffle grave sub-bass (`45–60 Hz`) à l'apparition de la lumière, micro-frottement métallique feutré lors du *Light Sweep*, clic magnétique mat et sec à la fermeture du boîtier, réverbération courte de salle en pierre.

### 11. Références visuelles concrètes
- **Tendril Studio** (grammaire hardware sombre : *IBM LinuxONE*, *Figure.02*, *Meta Little Wonders*).
- **Anti Studio** (*Devialet Gemini* : présence sculpturale sombre et contraste métal/mat).
- **ManvsMachine** (*Apple iMac Pro — Algorithmic Architecture* : découpe architecturale par la lumière).
*(Détails et sources dans [`03_References_and_Sources.md`](./03_References_and_Sources.md).)*

### 12. Avantages, limites et risques de production
- **Avantages :** met magnifiquement en valeur la double facette de `Balanced A2` ; décor simple léger en géométrie ; continuité naturelle avec les tests Greybox sombres existants.
- **Limites :** risque d'aspect « cliché Apple/tech sombre » déjà très répandu ; sollicite peu la chaîne 2D/typographie cinétique du Lab.
- **Risques techniques (`M1 8 Go`) :** dans les ombres très sombres, un faible nombre de *samples* Cycles génère du bruit visible et du *color banding* en H.264 — nécessite dithering léger au compositing et contrôle strict du *denoising* sans lisser le micro-grain titane.

---

## Direction B — « TACTILE DAYLIGHT ATELIER » (`[PROPOSÉ]`)
*Chaleur minérale · Céramique, lumière naturelle et luxe éditorial*

### 1. Concept créatif et intention narrative
Sortir radicalement du « studio noir technologique » pour présenter NOVA ONE comme un **objet du quotidien sculpté à vivre en pleine lumière**. Le film (`10–15 s`) s'ouvre sur la caresse d'une ombre architecturale sur une pierre calcaire claire, révèle la chaleur tactile de l'écouteur et du silicone translucide, puis s'achève dans une respiration sereine autour du boîtier ouvert comme un écrin d'atelier.

### 2. Ambiance et émotion recherchées
Sérénité, tactilité, confiance organique, élégance scandinave et architecturale. On doit presque « sentir » la fraîcheur lisse de la céramique et la souplesse du silicone sous les doigts.

### 3. Palette de couleurs
- **Plâtre sable chaud (`#EAE4DC`) — 45 % :** arrière-plan lumineux et murs d'atelier.
- **Travertin beige (`#D8CFC4`) — 25 % :** socle minéral texturé et ombres portées douces.
- **Céramique ivoire perle (`#F3EFEA`) — 20 % :** coque principale des écouteurs et du boîtier.
- **Champagne titane (`#C5B49B`) — 6 % :** double facette brossée et détails métalliques.
- **Espresso charbon (`#1E1B18`) — 4 % :** typographie éditoriale et micro-détails acoustiques (grille/évent).

### 4. Matériaux et finition du produit (`Balanced A2`)
- **Coque & tige :** céramique technique satinée ivoire (`clearcoat` très doux ~0.18, `roughness` ~0.25) révélant des reflets nacrés sur la courbure PCHIP.
- **Double facette :** insert ou finition champagne titane finement brossé (`#C5B49B`) créant un contraste bijou discret sans ostentation.
- **Embout `TIP_FREE` :** silicone lin-taupe mat avec **Subsurface Scattering (SSS)** léger pour capter la lumière solaire sur l'arc `α = 30°`.
- **Boîtier :** fini pierre/céramique mate minérale à grain ultra-fin.

### 5. Direction de lumière
- **Lumière naturelle directionnelle (« fin d'après-midi ») :** source solaire chaude (`~4200–4800 K`) projetant des ombres obliques douces à travers un *gobo* (persienne / verre cannelé).
- **Grand rebond diffus chaud** (*bounce* naturel du plâtre et du travertin) garantissant des ombres colorées riches sans jamais boucher les noirs.

### 6. Environnement et arrière-plan
Atelier architectural minimaliste : marche en pierre travertin/calcaire texturée, panneau de verre cannelé dépoli à l'arrière-plan pour casser la perfection numérique et créer de légers caustiques floutés.

### 7. Composition et langage de caméra
- Focales **50 mm à 85 mm** (regard humain naturel, moins compressé que le 135 mm).
- Travellings latéraux glissés et *rack focus* doux (passage du grain de pierre à l'embout silicone).
- Grands espaces négatifs clairs permettant d'accueillir la typographie comme dans une double page de magazine d'architecture.

### 8. Style typographique
- **Famille :** Contraste éditorial entre une **Serif contemporaine** (`New York` / `Bodoni 72`) pour l'accroche (*« Pureté tactile. »*) et une **Sans-serif humaniste nette** (`Avenir Next`) pour le nom produit `NOVA ONE`.
- **Placement :** asymétrique et respirant, calé sur la grille de l'ombre portée.

### 9. Transitions et principes de mouvement
- Mouvements organiques amortis (ressorts souples sans rebond sec, trajectoires en arcs lents).
- Transitions par **masques de lumière et d'ombre** (une ombre architecturale balaie l'image et fait passer du plan macro au plan boîtier).
- Aucune distorsion agressive ni effet numérique flashy.

### 10. Direction sonore
Paysage sonore acoustique et organique : léger souffle d'air ambiant chaleureux, texture de doigt effleurant la céramique/pierre, note de piano feutré ou harmonique acoustique chaude résonnant doucement à l'ouverture du boîtier, silence aéré.

### 11. Références visuelles concrètes
- **FutureDeluxe** (*Sonos Ace* : chaleur des matériaux et grilles minimalistes ; *Sonos Roam* : coloris ancrés dans des macro-mondes naturels).
- **ManvsMachine** (*Bang & Olufsen — Exist to Create* : honnêteté matérielle).
- **Blonde Inc. / Phillip Jacques** (*Bang & Olufsen — Beoplay Eleven* : direction éditoriale et mode *"Sound to be Seen"*).

### 12. Avantages, limites et risques de production
- **Avantages :** différenciation immédiate et mémorable face à 90 % des pubs d'écouteurs sombres ; image très valorisante pour le modèle `Balanced A2` en céramique claire ; excellente tolérance à la compression vidéo (peu de *banding* sombre).
- **Limites :** moins centrée sur la typographie cinétique rapide ou le compositing 2D/UI, qui sont pourtant des axes importants à tester pour le Lab.
- **Risques techniques (`M1 8 Go`) :** le **Subsurface Scattering (SSS)** sur le silicone et la **réfraction** du verre cannelé peuvent augmenter significativement les temps de rendu Cycles sur M1 — à maîtriser en limitant la réfraction/SSS aux seuls plans macro et en utilisant des textures pré-cuites/procédé léger pour le travertin.

---

## Direction C — « KINETIC ACOUSTIC LAB » (`[PROPOSÉ]`)
*Graphisme suisse · Aluminium anodisé, onde visuelle et typographie physique*

### 1. Concept créatif et intention narrative
Transformer la présentation de NOVA ONE en une **démonstration d'ingénierie acoustique rythmée et ultra-lisible**. Plutôt que de rester contemplatif, le film (`10–15 s`) alterne avec précision chirurgicale des vues produit ultra-nettes, des coupes quasi-orthographiques inspirées du dessin industriel et des ondes graphiques/typographiques qui réagissent physiquement à la géométrie des écouteurs et au tempo sonore.

### 2. Ambiance et émotion recherchées
Clarté radicale, vivacité intelligente, assurance design (« Swiss Design meets Audio Lab »). Le spectateur ressent immédiatement la **précision**, le **rythme** et l'**identité technologique assumée** sans lourdeur sombre.

### 3. Palette de couleurs
- **Gris béton technique clair (`#E6E8EC`) — 48 % :** fond studio cyclorama haute clarté.
- **Noir encre graphique (`#111317`) — 25 % :** blocs de rupture bicolores et typographie massive.
- **Aluminium anodisé argent (`#D4D8DF`) — 17 % :** corps principal des écouteurs et du boîtier.
- **Graphite technique (`#2A2E35`) — 7 % :** embout silicone fumé, cavités boîtier et micro-évent.
- **Vermillon signal (`#FF441A`) — 3 % :** accent chirurgical unique (repère L/R ou micro-anneau d'onde sonore et point typographique).

### 4. Matériaux et finition du produit (`Balanced A2`)
- **Coque & tige :** aluminium anodisé argent satiné (`metallic` ~0.85, `roughness` ~0.26) donnant une lecture limpide des reflets de studio et de la double facette.
- **Double facette :** arête franche soulignée par des réflexions de panneaux blancs/noirs très graphiques.
- **Embout `TIP_FREE` :** silicone gris fumé semi-mat (`#2A2E35`) permettant de détacher l'embout sur fond clair comme sur fond noir.
- **Micro-signature :** minuscule point/trait vermillon `#FF441A` servant de repère visuel d'orientation et de point focal (*Loi de Fitts visuelle*).

### 5. Direction de lumière
- **Éclairage graphique de studio produit :** larges panneaux (*softboxes* géométriques) générant des bandes spéculaires franches et propres, combinés à des drapeaux noirs (*negative fill*) pour sculpter des arêtes très contrastées.
- Aucune brume ni flare artificiel mou ; netteté optique maximale.

### 6. Environnement et arrière-plan
Espace graphique bicolore assumé : cyclorama gris clair `#E6E8EC` alternant en coupe franche avec des séquences sur fond noir encre `#111317`, ponctués de **lignes de grille suisses fines** et d'**anneaux géométriques concentriques** (représentant la propagation acoustique en 2D/3D légère).

### 7. Composition et langage de caméra
- Alternance franche entre **vues quasi-orthographiques pures** (profil exact, face, 90° — mettant directement en valeur la géométrie rigoureuse déjà auditée en `v006`/`v007`) et **plans dynamiques 35–50 mm** en apesanteur légère.
- Cadrages asymétriques stricts sur grille à 12 colonnes ; le produit et la typographie partagent l'espace à égalité.

### 8. Style typographique
- **Famille :** Sans-serif grotesque forte (`Helvetica Neue Bold` / `Condensed Bold`) + `SF Mono` pour les index techniques (`01 / A2`, `20 Hz — 20 kHz` indicatif ou codes labo sans jargon mensonger).
- **Traitement (*Manifeste §4*) :** **Contraste d'échelle agressif** (titre `NOVA ONE` occupant la largeur du cadre face à de minuscules annotations techniques) et **Dynamic Push** (un mot qui arrive repousse physiquement la grille ou l'écouteur).

### 9. Transitions et principes de mouvement
- **Speed Ramping assumé** (*Manifeste §5*) : transitions rapides claquées (*snappy easing*) entrecoupées de micro-pauses nettes sur l'écouteur.
- **Révélation par écrêtage (*Hard Masking*)** et **Match Cut géométrique** (ex. le cercle de la canule B1 / de l'embout `TIP_FREE` se transforme directement en anneau d'onde acoustique 2D `#FF441A` puis en profil du boîtier).
- **Loi de Fitts visuelle :** l'œil suit le micro-point vermillon `#FF441A` d'un plan à l'autre sans jamais chercher le sujet.

### 10. Direction sonore
Sound design rythmique, sec et tactile inspiré de la synthèse modulaire (clin d'œil Teenage Engineering) : clics mécaniques précis synchronisés au frame près sur les coupes de grille et le *Hard Masking*, impulsion grave propre à l'arrivée du mot `NOVA`, note pure synthétique brève à l'ouverture du boîtier, zéro réverbération boueuse.

### 11. Références visuelles concrètes
- **Teenage Engineering & Nothing (*Ear / Ear (2)*)** : rigueur de grille suisse, vues quasi-orthographiques, palette noir/blanc + accent rouge signal.
- **BUCK** (*Apple iMac Pro — Power to the Pro*, systèmes visuels *Google*) : chorégraphie typographique et graphique haute énergie.
- **FutureDeluxe** (*Sonos Era 300 — Feel Sound All Around*) : traduction visuelle de l'onde sonore.
- **ManvsMachine** (*Logitech G* / *Beats*) : abstraction géométrique au service du produit audio.

### 12. Avantages, limites et risques de production
- **Avantages :** exploite au maximum les atouts réels du Lab (**3D légère à matériaux propres + calques 2D/typo cinétique + compositing + synchro audio rythmique FFmpeg**) ; se prête parfaitement au format `16:9` et à une déclinaison `9:16` grâce à la grille modulaire ; faible coût RAM en rendu 3D (peu de SSS/réfraction lourde).
- **Limites :** demande une synchronisation montage/audio/2D beaucoup plus exigeante que la Direction A ; si l'easing ou les espacements de grille sont approximatifs, l'effet paraîtra vite « amateur » ou trop technique.
- **Risques techniques (`M1 8 Go`) :** le risque principal n'est pas le rendu Blender (léger sur matériaux métalliques/mats propres) mais l'**alignement inter-calques 3D ↔ 2D** et le respect du timing au *frame* près (nécessitera des prévisualisations animatiques rapides avant tout rendu final).
