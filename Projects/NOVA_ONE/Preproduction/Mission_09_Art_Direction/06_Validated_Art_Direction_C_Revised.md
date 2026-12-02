# 06 — Bible de Direction Artistique Validée : Direction C Révisée (« Sculpted Acoustic Studio »)

**Projet :** NOVA ONE — *Cinematic Product Reveal* (`10–15 s`, pilote du Motion Graphics Production Lab)  
**Statut de la Direction Artistique :** **`VALIDÉ`** (approbation humaine explicite le 2026-12-01 ; remplace l'ancienne piste provisoire *Silver/Graphite* et les variantes brutes A/B/C)  
**Statut des rendus/shaders/moteurs associés :** **`NON CERTIFIÉ`** (aucun shader, test de rendu ou choix de moteur n'a encore été exécuté sur cette base).

---

## 1. Synthèse de la décision

La direction retenue reprend **l'ossature narrative, audio-visuelle et légère sur M1 de la Direction C**, tout en appliquant les **6 corrections issues de la critique indépendante** ([`05_Independent_Art_Direction_Critique.md`](./05_Independent_Art_Direction_Critique.md)) afin d'éliminer le pastiche *Nothing/Teenage Engineering* et les éléments 3D kitsch ou trop lourds.

- **Actifs géométriques de référence (lecture seule, modélisation suspendue) :**
  - Écouteur : [`NOVA_ONE_v006_Variant_B.blend`](../../Greybox_v006_A2_Sculptural_Study/Blender/NOVA_ONE_v006_Variant_B.blend) (`VALIDÉ` comme référence pipeline).
  - Boîtier + ensemble : [`NOVA_ONE_v007_A2_Balanced_B.blend`](../../Greybox_v007_A2_Balanced_B/Blender/NOVA_ONE_v007_A2_Balanced_B.blend) (`VALIDÉ` technique / `NON CERTIFIÉ` esthétique-silicone).

---

## 2. Les 6 paramètres figés de « Sculpted Acoustic Studio »

### 2.1 Palette chromatique propriétaire
Abandon définitif du rouge vermillon `#FF441A` et du gris béton froid de C brute. Alternance maîtrisée entre clarté chaleureuse et profondeur sombre :

| Rôle | Couleur / HEX | Usage prévu |
|---|---|---|
| **Fond clair principal** | Pierre / lin clair `#EAE4DC` | Séquences haute lisibilité, respirations typographiques, vues ortho |
| **Fond sombre d'alternance** | Anthracite mat profond `#16181C` | Séquence d'ouverture/révélation et contraste silhouette |
| **Corps produit** | Titane argent chaud satiné *(shader à calibrer)* | Coque et tige continues `v006 B` sans sur-brillance plastique |
| **Embout `TIP_FREE`** | Silicone gris fumé mat | Contraste doux et lisible sur fond clair comme sur fond sombre |
| **Accent unique** | Cuivre-ambre satiné `#C98A54` | Micro-point focal, onde acoustique clé ou accent typographique unique |

### 2.2 Fidélité géométrique stricte à `v006 Variant B` & `v007`
- **Aucune triche géométrique :** la double facette (`8,5°` / `21,35°`) de `v006 B` étant une surface continue sans gorge usinée ni insert encastré, la différenciation entre le plateau et le flanc doit venir uniquement du **réglage de rugosité (`roughness`)** et de **l'angle de lumière rasante**.
- **Traitement honnête du boîtier `v007` :** le boîtier Greybox étant lisse et dépourvu de charnière détaillée ou LED, il est mis en scène en **silhouette douce, contre-jour propre et mouvement fluide d'ouverture/fermeture**, jamais en extrême macro statique.

### 2.3 Grammaire graphique unifiée
- **Suppression totale** des anneaux 3D en verre épais (`C1` initial) et de l'esthétique brutaliste agressive (`C3` initial).
- **Un seul motif graphique :** de **fines lignes d'ondes géométriques 2D en alpha** (vecteur pur), calées sur les axes des vues quasi-orthographiques et trois-quarts réelles de `v006 B`.

### 2.4 Rythme épuré (`10–15 s`)
- **2 transitions majeures maximum** sur l'ensemble du film (pas d'empilement de 5 effets) :
  1. Un ***Match Cut* géométrique** reliant le profil quasi-orthographique `v006 B` à la silhouette du boîtier qui s'ouvre.
  2. Une **révélation par *Hard Masking*** nette vers le plan final de signature.
- Intégrer **2 vrais temps de respiration (*hang times*)** pour laisser apprécier les courbes du produit.

### 2.5 Typographie sobre
- **Suppression de tout faux jargon technique** (`01->02`, `HARD MASKING`, etc.).
- Une seule famille **sans-serif géométrique contemporaine** nette, limitée à **2 niveaux hiérarchiques maximum** (`NOVA ONE` + 1 bénéfice court ou signature de marque), avec espacement équilibré (ni tracking excessif de A, ni serif fine fragile de B).

### 2.6 Direction sonore
- Associer **2 à 3 transitoires secs et précis** calés au frame près sur les changements d'état (coupe *Match Cut*, ouverture du boîtier) à une **vraie matière musicale harmonique chaude et stéréo** (basses rondes, espace acoustique ouvert) afin de vendre le plaisir d'écoute.

---

## 3. Implications pour les prochaines étapes (calibrage Phase 0 & Phase 1)

Cette DA validée simplifie et oriente directement les futurs benchmarks techniques (non encore lancés) :
- **3D (`M1 8 Go`) :** pas besoin de SSS complexe sur silicone ni de réfraction de verre ou de pierre haute densité ; priorité à des **shaders métal satiné / mat propres** et des **éclairages studio nets** rapides sous Blender `EEVEE Next` vs `Cycles Metal`.
- **2D / Typo :** besoin confirmé d'un moteur pilotable par agent capable d'exporter des **calques vectoriels nets (fines ondes + typographie) avec canal alpha** synchronisés au frame près.
- **Montage / Audio :** validation de l'assemblage `FFmpeg 9.0.1`, du calage des transitoires audio sur la piste musicale chaude et de la QA temporelle (contrôle d'absence de *banding* dans `#16181C` et fidélité colorimétrique dans `#EAE4DC`).
