# Mission 12.1 — Rapport de Stabilité, Performance & Comparatif Résolution (`720p` vs `1080p`)

**Date :** 2026-12-02  
**Machine :** MacBook Air `Apple M1` (CPU `8` cœurs / GPU `7` cœurs Metal, châssis passif sans ventilateur), `8 Go` RAM unifiée, `macOS 27.2.1`, ~`44,25–44,63 Go` libres sur disque.  
**Moteur testé :** `Blender 5.1.0` `CYCLES` `METAL`, `1920x1080`, `48` samples, `adaptive_sampling = True` (`0.02`), `OPENIMAGEDENOISE`, `max_bounces = 4`, `AgX - Medium High Contrast`.

---

## 1. Synthèse des deux tests continus `1080p`

Sources : [`Metrics/test_1080p_SHOT_05_12f.json`](../Metrics/test_1080p_SHOT_05_12f.json) et [`Metrics/test_1080p_SHOT_02_6f.json`](../Metrics/test_1080p_SHOT_02_6f.json).

| Test continu | Plage | Frames | `total_render_s` | `batch_wall_s` | `first_frame_s` | `avg_frame_s` | `subsequent_avg_s` | `min / max / médiane` (s) | `total_output_mb` | Pic RSS (Mo) | Erreurs |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **`SHOT_05` 1080p** (*Shadow Catcher* `RGBA`) | `f06..f17` | 12 | 324,738 | 325,078 | 29,233 | 27,061 | 26,864 | `25,750` / `29,233` / `26,683` | 14,00 | 2 893,66 | 0 |
| **`SHOT_02` 1080p** (fond `#16181C` `RGB`) | `f06..f11` | 6 | 59,232 | 59,400 | 11,149 | 9,872 | 9,617 | `9,331` / `11,149` / `9,614` | 9,91 | 2 681,27 | 0 |

---

## 2. Détail image par image et télémétrie système

### 2.1 `SHOT_05` — `12 frames` continues `1080p` (`f06..f17`)
*Pré-lot Blender : `thermalState = 0 (nominal)`, `memory_free_pct = 39 %`, `swap_used = 2 245,44 Mo`, `peak_rss = 212,77 Mo`.*

| Frame | Temps (s) | Taille (Ko) | Pic RSS (Mo) | `thermalState` | RAM libre (%) | Swap utilisé (Mo) |
|---:|---:|---:|---:|---|---:|---:|
| `f06` | 29,233 | 1 195,17 | 2 220,02 | `0 (nominal)` | 49 % | 3 227,25 |
| `f07` | 26,841 | 1 192,98 | 2 220,02 | `0 (nominal)` | 56 % | 3 403,81 |
| `f08` | 25,750 | 1 195,21 | 2 251,45 | `0 (nominal)` | 56 % | 3 390,94 |
| `f09` | 27,892 | 1 195,09 | 2 258,91 | `0 (nominal)` | 59 % | 3 531,75 |
| `f10` | 26,629 | 1 195,19 | 2 299,94 | `0 (nominal)` | 53 % | 3 491,75 |
| `f11` | 26,575 | 1 195,25 | 2 750,67 | `0 (nominal)` | 58 % | 3 653,62 |
| `f12` | 28,130 | 1 195,15 | 2 750,67 | `0 (nominal)` | 54 % | 3 332,69 |
| `f13` | 26,737 | 1 195,26 | 2 750,67 | `0 (nominal)` | 54 % | 3 268,62 |
| `f14` | 26,575 | 1 195,23 | 2 750,67 | `0 (nominal)` | 54 % | 3 415,81 |
| `f15` | 27,543 | 1 195,33 | 2 750,67 | `0 (nominal)` | 52 % | 3 483,12 |
| `f16` | 26,443 | 1 195,32 | 2 893,66 | `0 (nominal)` | 57 % | 3 628,94 |
| `f17` | 26,390 | 1 195,22 | 2 893,66 | `0 (nominal)` | 61 % | 3 572,94 |

### 2.2 `SHOT_02` — `6 frames` continues `1080p` (`f06..f11`, après pause de `60 s`)
*Pré-lot Blender : `thermalState = 0 (nominal)`, `memory_free_pct = 63 %`, `swap_used = 3 292,94 Mo`, `peak_rss = 211,09 Mo`.*

| Frame | Temps (s) | Taille (Ko) | Pic RSS (Mo) | `thermalState` | RAM libre (%) | Swap utilisé (Mo) |
|---:|---:|---:|---:|---|---:|---:|
| `f06` | 11,149 | 1 685,88 | 2 125,00 | `0 (nominal)` | 46 % | 3 247,44 |
| `f07` | 10,070 | 1 687,55 | 2 125,00 | `0 (nominal)` | 56 % | 3 734,75 |
| `f08` | 9,569 | 1 690,43 | 2 448,88 | `0 (nominal)` | 53 % | 3 702,75 |
| `f09` | 9,453 | 1 692,15 | 2 549,00 | `0 (nominal)` | 53 % | 3 702,75 |
| `f10` | 9,660 | 1 696,58 | 2 681,27 | `0 (nominal)` | 53 % | 3 678,69 |
| `f11` | 9,331 | 1 700,16 | 2 681,27 | `0 (nominal)` | 57 % | 3 781,00 |

---

## 3. Analyse objective de la stabilité et de la gestion thermique

Source télémétrie externe : [`Metrics/recovery_telemetry.json`](../Metrics/recovery_telemetry.json).

1. **Télémétrie système disponible :** sur ce MacBook Air M1, `pmset -g therm` (`0xe00002bc`) et `sysctl machdep.xcpm` (`unknown oid`) ne retournent pas de capteur matériel. L'indicateur officiel exposé et mesuré tout au long des tests est **`NSProcessInfo.processInfo.thermalState`**, accompagné de `memory_pressure -Q` et `sysctl vm.swapusage`.
2. **Absence de preuve de throttling thermique :**
   - `thermalState` est resté strictement à **`0 (nominal)`** à chaque instant : avant, pendant les 12 frames de `SHOT_05` (`5 min 25 s` de calcul continu), durant la pause, et pendant les 6 frames de `SHOT_02`.
   - Contrairement à l'hypothèse soulevée sur le lot `720p` de la Mission 12 (où `f02` = `9,702 s` montait à `11,918 s` à `f16` sans télémétrie), **le test continu `1080p` de `SHOT_05` (`325 s`) ne montre aucune dérive croissante en fin de lot** : après `f06` (`29,233 s`, compilation/initialisation), les frames `f07` à `f17` oscillent de façon stable autour de `26,68 s` (`f07 = 26,841 s`, `f17 = 26,390 s`). Idem sur `SHOT_02` (`f07 = 10,070 s`, `f11 = 9,331 s`).
   - Par conséquent, **aucun throttling thermique n'est confirmé** sur des lots allant jusqu'à `5 min 25 s`. Un ralentissement sur des sessions encore plus longues reste une possibilité physique sur un châssis passif, mais non constatée ici.
3. **Pression mémoire & Swap (point de vigilance principal identifié) :**
   - En `1080p` (`48 samples` + OIDN), le pic RSS de Blender atteint **`2 893,66 Mo`** sur `SHOT_05` (contre `1 719,27 Mo` en `720p` Mission 12, soit `+68 %`) et **`2 681,27 Mo`** sur `SHOT_02` (contre `1 769,72 Mo` en `720p`).
   - Sur `8 Go` de RAM unifiée avec un système déjà chargé, le swap utilisé augmente de `2 356,62 Mo` (`pre_SHOT_05_12f`) à `3 444,94 Mo` (`post_SHOT_05_12f_t0`), redescend de **`144 Mo`** après la pause de `60 s` (`3 300,94 Mo`, RAM libre passant de `64 %` à `68 %`), puis remonte à **`3 749,00 Mo`** (sur `4 096 Mo` alloués) après `SHOT_02`.
   - Cette hausse de swap explique aussi les légères oscillations de `±1 s` entre frames (`f09`, `f12`, `f15`) et confirme la pertinence de fermer Blender entre chaque lot court plutôt que d'enchaîner un rendu continu de 312 frames dans un seul processus.
4. **Règle opérationnelle retenue :** lots bornés à **`12–18 frames` en `1080p`** (ou `18–36 frames` en `720p`), processus Blender redémarré à chaque lot pour libérer les buffers `2,7–2,9 Go`, et **pause réelle de `60 s`** entre lots.

---

## 4. Comparaison avec la Mission 12 (`720p` & `Hero 1080p`) et écarts `720p` vs `1080p`

Sources : [`Metrics/comparison_and_exports_metrics.json`](../Metrics/comparison_and_exports_metrics.json), [`Boards/Comparison_720p_vs_1080p_Board.png`](../Boards/Comparison_720p_vs_1080p_Board.png), [`Videos/Comparison_720p_vs_1080p_SplitScreen_1080p.mp4`](../Videos/Comparison_720p_vs_1080p_SplitScreen_1080p.mp4).

### 4.1 Coût de calcul réel (Mission 12 vs Mission 12.1)
- **`SHOT_05` :** `10,430 s/f` en `720p` (`36 spp`, M12) vs `27,061 s/f` en `1080p` continu (`48 spp`, M12.1) $\to$ facteur **`2,59×`** en temps par frame (`29,853 s` sur la frame isolée `Hero` M12 vs `26,864 s` en régime établi M12.1).
- **`SHOT_02` :** `3,777 s/f` en `720p` (`36 spp`, M12) vs `9,872 s/f` en `1080p` continu (`48 spp`, M12.1) $\to$ facteur **`2,61×`** en temps par frame (`9,105 s` sur le still `Hero` M12 lancé à chaud vs `9,617 s` en régime établi M12.1 à froid).

### 4.2 Qualité visuelle et métriques objectives (`1080p` natif vs `720p` upscalé Lanczos)

| Zone comparée | MAE RGB (`0–255`) | PSNR (dB) | Variance Laplacien `720p up` | Variance Laplacien `1080p` | Ratio de micro-détail (`1080p / 720p up`) | Constat visuel inspecté (`Comparison_720p_vs_1080p_Board.png`) |
|---|---:|---:|---:|---:|---:|---|
| `SHOT_02 f09` (titane satiné & arête) | 0,588 | 40,54 | 54,43 | 160,44 | **`2,948×`** | Micro-grain satiné plus fin et régulier, arête de double facette plus tranchante en `1080p`. |
| `SHOT_05 f14` (produit + ombre) | 0,544 | 42,94 | 15,18 | 35,76 | **`2,355×`** | Transition *Negative Fill* plus précise ; écart très subtil sur le dégradé doux de l'ombre au sol. |
| `SHOT_05 f14` (typo `NOVA ONE.` + onde) | 0,544 | 42,94 | 198,73 | 516,79 | **`2,600×`** | Bords du logotype et tracés cuivre `1–2 px` nettement plus ciselés en `1080p` (gain 2D très visible pour un coût négligeable : `2,665 s` / `12 f`). |

---

## 5. Projections prudentes pour `312 frames` (`13 s` @ `24 fps`)

> [!NOTE]
> Projections calculées **à partir des moyennes continues mesurées** (`9,872 s/f` et `27,061 s/f` en `1080p` ; `3,777 s/f`, `4,544 s/f` et `10,430 s/f` en `720p`). `SHOT_04B` n'ayant pas été re-testé en lot continu `1080p` (`11,406 s` en still `Hero` M12, soit ~`1,25×` `SHOT_02` Hero), sa contribution exacte en `1080p` reste à confirmer au premier lot de production.

- **Scénario A — Tout `720p` (`36 spp`) + masterisation 2D/compositing `720p` ou `1080p` :** ~`20` à `54 min` de rendu 3D brut selon la proportion de plans avec *Shadow Catcher*.
- **Scénario B — Tout `1080p` (`48 spp`) par lots de `12–18 frames` + pauses `60 s` :** selon la part de plans sans sol (`~10–13 s/f`) vs plans avec *Shadow Catcher* (`~27,06 s/f`), **~`51 min` (plancher théorique sans Shadow Catcher) à `141 min` (plafond 100 % Shadow Catcher)**, soit un ordre de grandeur réaliste autour de **~`1 h 15 – 1 h 50`** de calcul pur (+ ~`15–20 min` de pauses `60 s` cumulées sur ~`18–22` lots).
- **Exports vidéo (`libx264 CRF 18`, `1920x1080`, `24 fps`) :** `0,16 s` à `0,91 s` par extrait, `peak_rss_mb = 692,81 Mo` pour le compositing + planches `PIL`, `4` MP4 contrôlés par `ffprobe` sans erreur (`nb_frames = 6, 12, 18, 36`).
