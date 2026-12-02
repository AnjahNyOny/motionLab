# 02 — Rapport comparatif, limites et recommandations (Mission 11)

**Rappel méthodologique strict :**
- Ce rapport distingue explicitement les **faits techniques mesurés (`VALIDÉ`)** des **appréciations visuelles/artistiques (`NON CERTIFIÉ`, soumises à validation humaine)**.
- **Aucun moteur définitif n'est figé** sans votre accord explicite.

---

## 1. Comparatif critique par domaine technique

### 1.1 Moteur 3D Blender (`Cycles Metal` vs `BLENDER_EEVEE` / EEVEE Next)

| Critère | `Cycles Metal` (`GPU M1 7 cores`) | `BLENDER_EEVEE` (`5.1.0`) |
|---|---|---|
| **Vitesse (`540p` / `1080p`)** | `3,04 s/f` (`540p`) · `13,53 s/f` (`1080p`) | **`0,55 s/f`** (`540p`, `5,6×` plus rapide) · **`1,91 s/f`** (`1080p`, `7,1×` plus rapide) |
| **Qualité réflexions & *Light Sweep* (`SHOT_02`)** | Reflets métalliques francs, contraste studio net, fidèle au *Negative Fill* | Sous-exposé sur métaux sans sonde d'irradiance/HDRI (réflexions d'environnement plus pauvres) |
| **Qualité *DoF f/2.8* (`SHOT_04B`)** | Bokeh optique lisse et naturel dès `32` samples | Légères marches / bruit de flou visibles sur l'écouteur d'arrière-plan (`32` samples) |
| **Export Alpha + ombre (`SHOT_05 Sol. 1+2`)** | **`is_shadow_catcher` natif** : produit un RGBA propre avec ombre douce directement compositable sur `#EAE4DC` | Pas de *Shadow Catcher* natif direct en `film_transparent` ; nécessite passe d'ombre séparée ou fond 3D en scène |
| **Contrainte thermique M1 (refroidissement passif)** | `70 min` projetés pour `312 f 1080p` en continu $\to$ **risque de throttling thermique** sans découpage par lots (`60–72 f`) | `~10 min` projetés pour `312 f 1080p` $\to$ très confortable pour prévisualisations et itérations rapides |

- **Constat technique (`VALIDÉ`) :** **`BLENDER_EEVEE`** domine largement pour les **tests d'animation, animatiques 3D et prévisualisations rapides `540p`**, tandis que **`Cycles Metal`** produit des résultats nettement plus propres sur **le *Shadow Catcher* RGBA (`SHOT_05`), la *DoF f/2.8* (`SHOT_04B`) et les reflets *Negative Fill***.
- **Point d'exécution (`VALIDÉ`) :** les deux moteurs nécessitent `BypassSandbox` uniquement pour la commande `Blender -b` (`SIGSEGV 139` en sandbox standard).

### 1.2 LookDev : `SHOT_05` (`Sol. 1+2`), `SHOT_04B` et test expérimental `4A` (`v007`)
- **`SHOT_05` (`Sol. 1 + Sol. 2`) :** le test prouve visuellement (`BM3_BM4_2D_and_Compositing_Board.png`) que la combinaison **Cycles `is_shadow_catcher` (RGBA) + *Negative Fill* + compositing sur `#EAE4DC` pur** élimine complètement la ligne d'horizon disgracieuse vue dans le rendu in-camera tout en gardant un modelé métallique riche et une ombre d'assise nette. *(Appréciation artistique finale `NON CERTIFIÉ` : à valider par l'utilisateur.)*
- **`SHOT_04B` (`v006 B` DoF `f/2.8`) :** le *rack focus* réel fonctionne sans aucun défaut géométrique ni risque de maillage (`2,0–3,6 s/frame`).
- **Test expérimental `4A` (`v007` boîtier) :** rendu propre et rapide (`3,81 s` Cycles / `0,92 s` EEVEE), sans erreur technique ; toutefois, l'image brute confirme que la coque `v007` reste très lisse sans micro-détails industriels, renforçant le bien-fondé de votre choix de **`4B` comme version principale**.

### 1.3 Motion Design 2D (`SVG + rsvg-convert` vs `Pillow SS 2×` vs absents)
- **`SVG + rsvg-convert` (`116,2 ms/f` `540p`, `0,17 s` `1080p`, `58 Mo` RAM) :** syntaxe déclarative pure (courbes de Bézier, épaisseurs sous-pixel, typographie CSS exacte, facilité maximale d'édition par agent IA), rendu parfaitement net au zoom pixel.
- **`Python Pillow SS 2× LANCZOS` (`31,2 ms/f` `540p`, `3,7×` plus rapide, `178 Mo` RAM) :** qualité quasi identique sur `NOVA ONE.`, mais API impérative moins naturelle pour des animations vectorielles complexes ou des courbes paramétriques évolutives.
- **`Motion Canvas` / `Remotion` :** non installés sur le poste ; au vu de la simplicité voulue par la Bible DA (*fines ondes circulaires + 2 niveaux typographiques + 1 masque Hard Masking*), **aucune installation lourde Node/Chromium n'est techniquement indispensable** à ce stade (`SVG + rsvg-convert` couvre 100 % des besoins 2D du storyboard en `~36 s` pour `312 frames`!).

### 1.4 Compositing (`FFmpeg filter_complex` vs `Python NumPy/Pillow`)
- Les deux méthodes produisent un résultat visuellement indiscernable (`MAE = 0,784 / 255` sur `BM4`), sans frange alpha visible ni *color banding* sur `#EAE4DC`.
- `Python NumPy/Pillow` (`0,165 s/f`) permet un contrôle mathématique exact des alpha/dithering, tandis que `FFmpeg filter_complex` (`0,406 s/f`) intègre directement le flux vidéo final sans fichiers intermédiaires supplémentaires si l'on enchaîne en une passe.

### 1.5 Montage, Audio & Encodage (`FFmpeg 9.0.1`)
- **`libx264` (`CRF 18`) :** **`0,304 s`** pour `48 frames` (`2 s` vidéo + audio `AAC 48 kHz`), fonctionne **100 % dans le sandbox standard**, qualité maîtrisée et poids léger (`142 Ko`).
- **`h264_videotoolbox` :** bloqué par le sandbox (`exit 187`) — aucun intérêt de contourner le sandbox pour gagner quelques dixièmes de seconde alors que `libx264` est déjà quasi instantané et supérieur en contrôle qualité (`CRF`).
- **Audio `loudnorm` :** atteint exactement **`-14,0 LUFS`** et **`-4,7 dBFS` peak** de façon reproductible en CLI.

---

## 2. Limites matérielles & techniques observées (`MacBook Air M1 8 Go`)

1. **Plafond thermique sur `Cycles Metal` en `1080p` :** `~70 minutes` théoriques pour `312 frames` en un seul bloc exposent au *throttling* thermique (machine sans ventilateur) et à la dérive mémoire. **Règle opérationnelle obligatoire :** rendre impérativement par lots courts par plan (`60–72 frames` max par exécution, soit `~13–16 min` par plan en `1080p` Cycles) avec pause thermique entre lots.
2. **Espace disque (`~47 Go` libres) :** l'export `312 frames` `1080p` RGBA non compressées pèse environ `~300–600 Mo` par lot — très gérable à condition de purger les séquences intermédiaires après validation de chaque lot.
3. **Limites visuelles identifiées à améliorer en Phase LookDev (Mission 12) :**
   - Sur `BM3_BM4` (`SHOT_05`), l'onde cuivre circulaire (`cx = 28 %`) frôle l'ombre portée à gauche : son centre et son rayon devront être calés exactement sur la tête acoustique de l'écouteur (`SHOT_05`).
   - Sur `BM1` (`SHOT_02`), les parties très claires du *Light Sweep* frôlent la saturation sous `AgX` : baisser légèrement l'intensité de la *strip light* (`0,38 -> 0,26`) préservera tout le dégradé métallique.

---

## 3. Recommandation d'architecture de production (`[PROPOSÉ]`, en attente de choix humain)

| Domaine | Chaîne recommandée (`[PROPOSÉ]`) | Motif principal | Statut |
|---|---|---|---|
| **3D (Prototypage / Animatique 3D)** | `Blender 5.1.0` — **`BLENDER_EEVEE`** | `5,6×`–`7,1×` plus rapide (`~3 min` pour `312 f 540p`), idéal pour valider caméra et timing | `PROPOSÉ` |
| **3D (Rendu Master Final `1080p`)** | `Blender 5.1.0` — **`Cycles Metal`** par lots de `60–72 f` | Indispensable pour le *Shadow Catcher* RGBA (`SHOT_05`), le bokeh `DoF f/2.8` (`SHOT_04B`) et les reflets *Negative Fill* | `PROPOSÉ` |
| **Motion 2D / Typo / Ondes** | **`SVG + rsvg-convert`** *(piloté par Python)* | Netteté vectorielle pure, `~36 s` pour `312 f`, zéro dépendance nouvelle à installer | `PROPOSÉ` |
| **Compositing & Montage & Audio** | **`FFmpeg 9.0.1` (`filter_complex` + `loudnorm` + `libx264 CRF 18`)** | 100 % exécutable dans le sandbox standard, reproductible, `-14 LUFS` vérifiés | `PROPOSÉ` |

---

## 4. Distinction stricte : Validé techniquement vs Non certifié (validation humaine requise)

- **Validé techniquement (`VALIDÉ`) :**
  - Exécution reproductible des 5 maillons (Blender `Cycles Metal` + `BLENDER_EEVEE`, `SVG + rsvg-convert`, `Pillow SS2x`, compositing `FFmpeg`/`Python`, encodage `libx264` + `loudnorm -14 LUFS` + `ffprobe`) sur `M1 8 Go` (`pic RSS <= 2,20 Go`).
  - Découverte factuelle : `is_shadow_catcher` Cycles résout proprement le détourage ombre `SHOT_05` ; `h264_videotoolbox` échoue en sandbox (`exit 187`).
- **Reste `NON CERTIFIÉ` (nécessite votre approbation humaine) :**
  - L'appréciation esthétique du shader titane argent chaud satiné, de l'intensité du *Negative Fill*, du bokeh `4B`, et du rendu `4A` (`v007`).
  - La sélection officielle des moteurs recommandés ci-dessus avant de passer au **LookDev complet / Production pilote (Mission 12)**.
