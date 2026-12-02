# 03 — Estimation Complète de la Production (`312 images` / `13 s` @ `24 fps`)

**Date :** 2026-12-02  
**Base storyboard :** [`07_Storyboard_Refinement_and_Validation.md`](../../Preproduction/Mission_10_Storyboard/07_Storyboard_Refinement_and_Validation.md) (`312 frames`, `f000–f311`, `13,00 s`, `16:9`, `24 fps`, `SHOT_04 = 4B`, `SHOT_05 = Sol. 1+2`).  
**Règle stricte :** les mesures continues réelles sont séparées des extrapolations sur les plans non encore rendus en 3D (`SHOT_01`, `SHOT_03`). **Aucun rendu complet n'est lancé.**

---

## 1. Tableau d'estimation par plan en Master `1080p` (`Cycles Metal`, `48 spp`, OIDN)

| Plan | Plage & Nb d'images | Base de calcul (Réel vs Extrapolé) | Temps moyen / image | Durée calcul pur estimée | Confiance | Risques techniques principaux | Stratégie de rendu recommandée |
|---|---|---|---:|---:|---|---|---|
| **`SHOT_01`** | `f000–f059` (**`60 f`**) | **Extrapolé (analogie `SHOT_02`)** : scène sombre sans *Shadow Catcher*, non encore créée | `~9,9–12,0 s/f` *(réf. `SHOT_02`: `9,872 s/f`)* | **`~9,9 à 12,0 min`** (`592–720 s`) | **Moyen** | Scène `.blend` `SHOT_01` non préparée ; cadrage éveil/onde à caler en EEVEE d'abord | `4` lots de `15 f` + pauses `60 s` |
| **`SHOT_02`** | `f060–f119` (**`60 f`**) | **Mesure réelle M12.1** (`6 f` continues `1080p` : `59,232 s`) | **`9,872 s/f`** *(mesuré)* | **`~9,9 min`** (`592 s`) | **Élevé** | Banding possible sur `#16181C` en PNG `8-bit` ; pic RSS `2,68 Go` | `4` lots de `15 f` + pauses `60 s` |
| **`SHOT_03`** | `f120–f191` (**`72 f`**) | **Extrapolé (analogie `SHOT_02`/`04B`)** : duo stéréo sans *Shadow Catcher*, non encore créée | `~10,0–13,0 s/f` | **`~12,0 à 15,6 min`** (`720–936 s`) | **Moyen** | Scène `.blend` `SHOT_03` non préparée ; `Match Cut #1` à aligner strictement avec `SHOT_02` | `5` lots de `14–15 f` + pauses `60 s` |
| **`SHOT_04B`** | `f192–f251` (**`60 f`**) | **Mesure réelle M12.2** (`12 f` continues `1080p` : `153,023 s`) | **`12,752 s/f`** *(mesuré)* | **`~12,8 min`** (`765 s`) | **Élevé** | Pression RAM/swap (`2,73 Go` RSS, swap pic `4,45 Go`, pic ponctuel à `17,5 s/f`) | `5` lots de `12 f` + pauses `60 s` *(fermer apps lourdes)* |
| **`SHOT_05`** | `f252–f311` (**`60 f`**) | **Mesure réelle M12.1** (`12 f` continues `1080p` : `324,738 s`) | **`27,061 s/f`** *(mesuré)* | **`~27,1 min`** (`1 624 s`) | **Élevé** | Coût `~2,7×` dû au *Shadow Catcher* ; RSS `2,89 Go` ; dérive possible sur lot `> 12–18 f` | `5` lots de `12 f` + pauses `60 s` |
| **TOTAL `1080p`** | **`312 images`** | **`180 f` sur bases mesurées (`57,7 %`) + `132 f` par analogie (`42,3 %`)** | — | **`~71,7 à 77,4 min`** *(~1 h 12 – 1 h 18 calcul pur)* | **Moyen-Élevé** | Pression swap cumulée sur `8 Go` si Blender non redémarré ; oubli d'injection preset | **`23` lots courts (`12–15 f`) + `22` pauses `60 s`** |

### Bilan temps mural & stockage (`1080p` complet)
- **Temps mural réaliste (hors préviz EEVEE et retouches) :** `~72–77 min` de calcul pur + `22 min` de pauses `60 s` + `~1,5 min` de chargement Blender (`~4 s` × `23` lots) = **`~95 à 101 min` (`~1 h 35 à 1 h 45`)**, soit une fenêtre confortable de `2 h` à `2 h 30` en incluant le contrôle QA de chaque lot.
- **Espace disque estimé :** `~450–520 Mo` pour les `312` PNG Cycles `1080p` (basé sur `1,65 Mo/f` `SHOT_02`, `1,48 Mo/f` `SHOT_04B`, `1,17 Mo/f` `SHOT_05`), plus `< 400 Mo` pour les calques 2D SVG/PNG, préviz EEVEE et exports vidéo (`< 1 Go` au total sur ~`44 Go` disponibles).
- **Prévisualisation complète préalable (`EEVEE 540p`, `312 frames`) :** extrapolée des `0,529–0,808 s/f` de Mission 12 $\to$ **`~3 à 4 min`** avant de lancer le moindre lot Cycles.

---

## 2. Comparaison avec l'alternative `720p` (`36 samples`)

| Option | Calcul pur `312 f` | Temps mural avec lots & pauses | Qualité visuelle |
|---|---:|---:|---|
| **`1080p` (`48 spp`)** *(recommandé si qualité prime)* | `~72–77 min` | **`~1 h 35 – 1 h 45`** | Piqué supérieur mesuré (`×2,35` à `×2,95` Laplacien), micro-grain titane et typo nets. |
| **`720p` (`36 spp`)** *(alternative rapide)* | `~21–24 min` | **`~30–35 min`** | `~2,6×` à `2,8×` plus rapide, RSS `< 1,8 Go`, mais perte de netteté sur grain & micro-détails upscalés. |

---

## 3. Optimisations possibles (non décomptées des estimations ci-dessus)

Le storyboard comporte **`110 frames` de respirations/stabilisations** où la caméra est immobile ou quasi immobile (notamment la tenue packshot `f272–f311` sur `SHOT_05` = `40 frames`, et la respiration `f156–f191` sur `SHOT_03` = `36 frames`). Sur `SHOT_05`, où le packshot est totalement fixe (`f10..f17` du pilote, et `f272–f311` du storyboard), réutiliser une image maîtresse *held frame* (avec grain temporel au compositing) permettrait potentiellement d'économiser `~30–38` rendus Cycles à `27 s/f` (`~13–17 min` gagnées), **à condition de valider qu'aucune micro-animation lumineuse ni mouvement d'onde 3D n'est présent sur cette plage**. Par prudence, l'estimation de `~1 h 35 – 1 h 45` conserve le rendu de toutes les `312 frames`.
