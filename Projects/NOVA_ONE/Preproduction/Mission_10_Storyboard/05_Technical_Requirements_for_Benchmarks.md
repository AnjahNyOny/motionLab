# 05 — Besoins techniques pour les benchmarks (Mission 11)

**Objet :** Identifier uniquement les capacités techniques réellement exigées par le storyboard *Threshold of Silence* (`13,00 s` · DA *C révisée*) afin de calibrer une Mission 11 ciblée sur `MacBook Air M1 (8 Go RAM / 47 Go libres)`.  
**Rappel :** Aucun benchmark n'a été exécuté durant cette mission et aucun moteur définitif n'est encore sélectionné.

---

## 1. Capacités nécessaires par plan et par domaine

| Plan | Blender 3D (Shaders, Lumière, Caméra) | 2D / Typographie & Ondes Alpha | Compositing | Montage / Audio / QA (`FFmpeg`) |
|---|---|---|---|---|
| **SHOT_01** (`60 f`) | Caméra `ORTHO` profil sur `v006 B`, shader titane satiné + silicone mat, *rim light* chaude sur `#16181C`, export alpha/RGBA ou fond uni propre | 2 anneaux fins vectoriels `#C98A54` + gris animés en alpha (`ease-out cubic`) | Superposition propre 3D + ondes 2D ; dithering léger anti-banding dans `#16181C` | Assemblage lot court + contrôle *waveform* / absence de *color banding* |
| **SHOT_02** (`60 f`) | Caméra `PERSP 85 mm` (`+6 %` push-in + arc `8°`), **contraste de *roughness* entre double facette et coque continue `v006 B`**, *strip softbox* animée (*Light Sweep*) | Cercle focal `#C98A54` d'amorce *Match Cut* sur 4 frames (`f116–f119`) | Anti-banding `#16181C` + cohérence optique de l'amorce | Raccord exact à `f120` sur transitoire audio #1 |
| **SHOT_03** (`72 f`) | Caméra `ORTHO` face, translation symétrique G/D de la paire `v006 B`, éclairage studio propre **avec couche Alpha transparente** (ou fond `#EAE4DC` calibré sans couture) | 3 ondes concentriques 2D en alpha + typographie sans-serif *« Sound, sculpted. »* (`ease-out`) | Alignement géométrique sub-pixel entre têtes `v006 B` et centre des ondes 2D ; gestion ombres portées | Synchro `f120` + tenue respiration `f156–f191` |
| **SHOT_04** (`60 f`) | Caméra `PERSP 50 mm`, **animation d'ouverture du couvercle du boîtier** (`v007` à vérifier, ou alternative sans boîtier), éclairage doux sans ombre dure | Rideau *Hard Masking* vertical `#16181C` + filet `#C98A54` (`f244–f251`) | Masque de balayage au frame près entre `SHOT_04` et `SHOT_05` | Synchro `f198` sur transitoire doux #2 |
| **SHOT_05** (`60 f`) | Caméra `PERSP 85 mm`, **détachement net du titane argent chaud satiné sur fond clair `#EAE4DC`** (sans contour sombre sale), couche Alpha propre | Logotype `NOVA ONE` + point `#C98A54` + sous-titre optionnel + suite *Hard Masking* (`f252–f259`) | Intégration parfaite 3D alpha à gauche + typo vectorielle à droite sur `#EAE4DC` | Mixage piste musicale chaude + 3 transitoires + normalisation LUFS + QA `ffprobe` + planche contact |

---

## 2. Périmètre exact des benchmarks à prévoir en Mission 11

### Tests indispensables (court et ciblé sur `M1 8 Go`)
1. **Benchmark 3D (`Blender 5.1.0` — `EEVEE Next` vs `Cycles Metal`, lot court `2 s` / `48 f` à `540p` puis `1080p`) :**
   - Mesurer temps/frame, pic RAM (RSS) et comportement thermique sur 2 cas critiques de *C révisée* :
     - **Cas sombre (`SHOT_02`) :** *Light Sweep* sur double facette continue `v006 B` (contrôle de bruit + *banding* dans `#16181C`).
     - **Cas clair avec Alpha (`SHOT_03` / `SHOT_05`) :** détachement propre du titane satiné chaud sur fond `#EAE4DC` et propreté des bords Alpha (`Premultiplied` / `Straight`).
2. **Benchmark 2D / Typo Alpha (`Motion Canvas` vs `Remotion` vs `Python SVG/Cairo/PIL` — installation soumise à autorisation humaine préalable) :**
   - Comparer la capacité d'un agent IA à produire en CLI : **fines ondes concentriques nettes + typo sans-serif propre + *Hard Masking* + export vidéo/séquence PNG avec canal Alpha (`ProRes 4444` ou séquence PNG)** au frame près à `24 fps`.
3. **Benchmark Compositing + Montage + Audio (`FFmpeg 9.0.1` + `Blender Compositor`) :**
   - Tester le compositing multi-calques (`3D RGBA` + `2D Alpha` sur fond `#EAE4DC`), le dithering anti-banding `#16181C`, la synchro audio exacte des 3 transitoires sur une piste musicale test, la mesure LUFS et l'extraction de planche QA + `ffprobe`.

### Technologies et pistes explicitement ÉCARTÉES des benchmarks (gains de temps & RAM)
- **Subsurface Scattering (SSS) avancé et réfractions de verre/caustiques :** inutiles pour *C révisée* (pas de silicone translucide macro ni de verre cannelé).
- **Simulations physiques lourdes (fluides, particules massives, tissus Houdini/Blender) :** hors périmètre de la Bible DA.
- **Rendu direct 4K sur M1 8 Go :** inutile en Phase 0 ; viser validation `540p` (animatique) puis `1080p` (`1920×1080`) pour le pilote.
- **Outils GUI non pilotables (`CapCut`, `Audacity` manuel) :** exclus du pipeline principal selon `Guide Maître v1.2 §3.1`.

---

## 3. Question critique d'actif à arbitrer avant/pendant `SHOT_04`

Dans `NOVA_ONE_v007_A2_Balanced_B.blend`, le boîtier est validé techniquement (`0` collision) mais reste **`NON CERTIFIÉ` esthétiquement** (surface très lisse, pas de charnière visible ni LED). Deux options devront être tranchées en amont de la production de `SHOT_04` :
- **Option A :** valider une mise en scène **silhouette douce / contre-jour rapide (`2,5 s`)** de `v007` si le benchmark LookDev de Mission 11 donne un rendu satisfaisant.
- **Option B :** remplacer `SHOT_04` par un **plan duo de profil/trois-quarts des deux écouteurs `v006 Variant B`** (qui est déjà notre actif de référence approuvé) si `v007` paraît trop brut sans modélisation supplémentaire.
