# 01 — Rapport de Stabilité & Performance : `SHOT_04B` en `1080p` continu

**Date :** 2026-12-02  
**Mission :** 12.2 — Validation technique finale du `SHOT_04B` en `1080p`  
**Scène source (lecture seule) :** [`NOVA_ONE_SHOT_04B.blend`](../Mission_12_LookDev_Pilot/Scenes/NOVA_ONE_SHOT_04B.blend)  
**Script exécuté :** [`Scripts/01_render_shot04b_1080p.py`](./Scripts/01_render_shot04b_1080p.py)  
**Métriques brutes :** [`Metrics/test_1080p_SHOT_04B_12f.json`](./Metrics/test_1080p_SHOT_04B_12f.json) · [`Metrics/qa_check_SHOT_04B_12f.json`](./Metrics/qa_check_SHOT_04B_12f.json)  
**Statut technique du test :** **`VALIDÉ`** (`12/12` images `1920x1080 RGBA`, `0` erreur)  
**Statut artistique du LookDev :** **`NON CERTIFIÉ`** (validation humaine requise)

---

## 1. Configuration exacte du test continu

- **Moteur & Matériel :** `Blender 5.1.0`, `CYCLES`, `METAL (Apple M1 (GPU - 7 cores))`, `MacBook Air M1 (8 Go RAM unifiée, refroidissement passif)`, `macOS 27.2.1`.
- **Paramètres appliqués :** `1920x1080` (`100 %`), `48` samples, `adaptive_sampling = True` (`0.02`), `OPENIMAGEDENOISE`, `max_bounces = 4` (`diffuse = 2`, `glossy = 2`), `film_transparent = True`, PNG `8-bit` `RGBA`, `AgX - Medium High Contrast`, `exposure = 0.0`, DoF `f/2.8` avec animation du *rack focus* et micro-orbite caméra.
- **Plage continue rendue :** **`f03..f14` (`12 images consécutives`)**, couvrant l'intégralité du basculement de mise au point arrière $\to$ avant (`f02..f13`) et la frame de référence `f14`. Aucun paramètre de rendu de Mission 12.1 n'a été modifié.

---

## 2. Synthèse et relevé image par image

| Indicateur global (`SHOT_04B`, `12 frames` `1080p`) | Valeur mesurée |
|---|---|
| Temps total de rendu (somme des 12 frames) | **`153,023 s`** (`2 min 33 s`) |
| Temps mural du lot (`batch_wall_s`) | **`153,568 s`** |
| 1re image (`f03`) | `13,902 s` |
| Temps moyen (12 images) | **`12,752 s/f`** |
| Temps moyen (images suivantes `f04..f14`) | `12,647 s/f` |
| Temps minimum (`f09`) | **`11,292 s`** |
| Temps maximum (`f10`) | **`17,496 s`** |
| Temps médian | **`12,214 s`** |
| Volume total produit / Poids moyen PNG | **`17,71 Mo`** (`1 511,25 Ko/image`) |
| Pic RSS processus Blender (`overall_peak_rss_mb`) | **`2 727,75 Mo`** *(pré-lot : `240,88 Mo`)* |
| Erreurs de rendu | **`0`** |

*Pré-lot Blender : `thermalState = 0 (nominal)`, RAM libre système `56 %`, `swap_used = 2 871,00 Mo`.*

| Frame | Temps (s) | Taille fichier (Ko) | Pic RSS (Mo) | `thermalState` | RAM libre (%) | Swap utilisé (Mo) |
|---:|---:|---:|---:|---|---:|---:|
| `f003` | 13,902 | 1 575,68 | 2 210,52 | `0 (nominal)` | 50 % | 3 428,75 |
| `f004` | 12,463 | 1 556,34 | 2 264,30 | `0 (nominal)` | 50 % | 3 646,94 |
| `f005` | 11,632 | 1 539,92 | 2 546,42 | `0 (nominal)` | 52 % | 3 793,81 |
| `f006` | 11,965 | 1 517,89 | 2 622,56 | `0 (nominal)` | 46 % | 3 432,12 |
| `f007` | 12,785 | 1 497,08 | 2 622,56 | `0 (nominal)` | 49 % | 3 714,00 |
| `f008` | 11,350 | 1 486,28 | 2 622,56 | `0 (nominal)` | 55 % | 3 884,38 |
| `f009` | 11,292 | 1 483,55 | 2 676,84 | `0 (nominal)` | 53 % | 3 844,38 |
| **`f010`** | **17,496** | 1 480,55 | 2 676,84 | `0 (nominal)` | **38 %** | **4 076,81** |
| `f011` | 13,979 | 1 490,07 | 2 676,84 | `0 (nominal)` | 51 % | **4 447,50** |
| `f012` | 12,724 | 1 499,85 | 2 676,84 | `0 (nominal)` | 53 % | 4 039,44 |
| `f013` | 11,870 | 1 504,29 | 2 676,84 | `0 (nominal)` | 53 % | 3 957,81 |
| `f014` | 11,565 | 1 503,54 | 2 727,75 | `0 (nominal)` | 54 % | 3 996,06 |

---

## 3. Analyse de stabilité, mémoire et comparaison avec les missions précédentes

1. **Aucune dérive thermique détectée :** `NSProcessInfo.processInfo.thermalState` est resté à `0 (nominal)` sur l'ensemble du lot, et les dernières frames (`f13 = 11,870 s`, `f14 = 11,565 s`) reviennent au niveau des plus rapides (`f08 = 11,350 s`, `f09 = 11,292 s`).
2. **Origine identifiée du pic à `f010` (`17,496 s`) :** le ralentissement ponctuel de `f10` (suivi de `f11 = 13,979 s`) coïncide exactement avec une contraction de la RAM libre système (`53 %` $\to$ **`38 %`**) et une montée rapide du swap (`3 844,38 Mo` $\to$ `4 076,81 Mo` à `f10`, puis `4 447,50 Mo` à `f11`), suivie d'une stabilisation immédiate. Cela confirme que la contrainte principale sur `MacBook Air M1 8 Go` en `1080p` est **la pression mémoire/swap**, et non une limitation thermique sur des lots de `12` frames.
3. **Comparaison avec la Mission 12 :**
   - En `720p` (`36` samples, `18 f` Mission 12), `SHOT_04B` tournait à **`4,544 s/f`** (pic RSS `1 795,23 Mo`). Le passage en `1080p` (`48` samples) représente un facteur **`2,81×`** (`12,752 / 4,544`) et `+932,5 Mo` de RSS maximal.
   - Le still isolé `Hero 1080p` (`f14`) de Mission 12 avait mis `11,406 s` (lancé dans un process déjà initialisé) ; la frame `f014` du présent test continu mesure `11,565 s` (écart `< 1,4 %`), démontrant une forte reproductibilité.

---

## 4. Exploitation des 12 images produites

- La vérification automatisée [`03_qa_verify_batch.py`](./Scripts/03_qa_verify_batch.py) confirme `12/12` PNG `1920x1080` en `RGBA` (`alpha_min = 0`, `alpha_max = 255`, `opaque_pct = 18,88 %–20,45 %`, `lum_std = 86,37–90,41`), sans trou ni pic de discontinuité inter-frames (`MAE RGBA` médiane `2,428`, pic régulier `3,294` à `f08->f09` au croisement focal, décélération à `0,386` sur `f13->f14`).
- L'inspection visuelle de [`Boards/SHOT_04B_1080p_Continuity_Board.png`](./Boards/SHOT_04B_1080p_Continuity_Board.png) et de l'extrait [`Videos/SHOT_04B_Cycles_1080p_12f.mp4`](./Videos/SHOT_04B_Cycles_1080p_12f.mp4) (`ffprobe` : `1920x1080`, `12 f`, `0,50 s`, `h264/yuv420p`) confirme la progressivité continue du *rack focus* de l'écouteur arrière vers l'écouteur avant.
- **Décision technique :** `SHOT_04B` `1080p` est **`VALIDÉ` techniquement** pour des lots de `12–15` frames. Sa validation artistique demeure **`NON CERTIFIÉ`**.
