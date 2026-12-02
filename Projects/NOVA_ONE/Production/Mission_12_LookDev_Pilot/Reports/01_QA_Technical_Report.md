# Mission 12 — Rapport Technique & QA du Pilote de Production NOVA ONE

**Date :** 2026-12-01  
**Périmètre testé :** Pilote hybride sur 3 plans prioritaires (`SHOT_02`, `SHOT_04B`, `SHOT_05`) à raison de `18 frames` (`0,75 s` @ `24 fps`) par plan, soit `54 frames` (`2,25 s`) au total, plus `1` rendu héroïque `1080p` par plan.  
**Statut technique du pipeline pilote :** **`VALIDÉ` (technique)** sur le périmètre `54 frames` exécuté.  
**Statut artistique / LookDev :** **`NON CERTIFIÉ`** dans l'attente d'une validation esthétique humaine explicite.

---

## 1. Synthèse de l'architecture hybride éprouvée

| Maillon | Outil / Version vérifiée | Usage dans le pilote | Statut technique | Exécution sandbox |
|---|---|---|---|---|
| Préparation & lookdev 3D | `Blender 5.1.0` (`01_prepare_scenes.py`) | Scènes autonomes `.blend` à partir de `NOVA_ONE_v006_Variant_B.blend` (lecture seule) | **`VALIDÉ`** | Hors sandbox (`BypassSandbox: true`, obligatoire sous peine de `SIGSEGV`) |
| Prévisualisation | `Blender 5.1.0 BLENDER_EEVEE` | `54 frames` @ `960x540`, `32` samples (`Metal/GPU`) | **`VALIDÉ`** | Hors sandbox (`BypassSandbox: true`) |
| Rendu Master | `Blender 5.1.0 CYCLES` | `54 frames` @ `1280x720` (`36` samples + OIDN) + `3` stills `1080p` (`48` samples) sur `METAL (Apple M1 GPU - 7 cores)` | **`VALIDÉ`** | Hors sandbox (`BypassSandbox: true`) |
| Motion 2D vectoriel | `SVG + rsvg-convert` + `PIL` (`03_generate_svg_2d.py`) | Overlays `SHOT_04B`, onde + typo `SHOT_05`, rideau *Hard Masking*, normalisation `RGBA` | **`VALIDÉ`** | Sandbox standard |
| Compositing, Audio & Export | `FFmpeg 9.0.1` + `ffprobe` (`04_compose_export_qa.py`) | Compositing multi-couches `2D/3D`, mix stéréo normalisé `-14 LUFS`, `libx264 CRF 18`, 3 MP4 + 3 planches QA | **`VALIDÉ`** | Sandbox standard |

---

## 2. Métriques réelles mesurées par plan

### 2.1 Rendu 3D — `EEVEE 540p` (`32 samples`, lot unique séquentiel)
Source : [`Metrics/render_eevee_540p.json`](../Metrics/render_eevee_540p.json).

| Plan | Config | Frames | 1re frame (s) | Moy./frame (s) | Moy. suivantes (s) | Total plan (s) | Taille sortie (Mo) | Pic RSS (Mo) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `SHOT_02` | `960x540`, opaque (`#16181C`) | 18 | 1,003 | 0,529 | 0,501 | 9,528 | 7,72 | 401,89 |
| `SHOT_04B` | `960x540`, `RGBA` transparent | 18 | 0,820 | 0,765 | 0,762 | 13,772 | 6,29 | 427,62 |
| `SHOT_05` | `960x540`, opaque (sol EEVEE) | 18 | 0,803 | 0,808 | 0,808 | 14,542 | 7,40 | 427,62 |
| **Total lot EEVEE** | **54 frames séquentielles** | **54** | — | — | — | **37,880** | **21,41** | **427,62** |

### 2.2 Rendu 3D — `Cycles Metal 720p` (`36 samples`) + `Hero 1080p` (`48 samples`, OIDN)
Sources : [`Metrics/render_cycles_SHOT_02.json`](../Metrics/render_cycles_SHOT_02.json), [`Metrics/render_cycles_SHOT_04B.json`](../Metrics/render_cycles_SHOT_04B.json), [`Metrics/render_cycles_SHOT_05.json`](../Metrics/render_cycles_SHOT_05.json).

| Plan | Config `720p` | 1re frame (s) | Moy./f `720p` (s) | Moy. suiv. `720p` (s) | Total `18 f` (s) | Taille `720p` (Mo) | Pic RSS `720p` (Mo) | `Hero 1080p` (s / Ko) | Total lot (s) | Pic RSS lot (Mo) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SHOT_02` | `1280x720`, opaque | 6,045 | 3,777 | 3,643 | 67,980 | 13,52 | 1769,72 | 9,105 s / 1692,62 Ko (f09) | 77,13 | 2289,78 |
| `SHOT_04B` | `1280x720`, `RGBA` DoF `f/2.8` | 6,121 | 4,544 | 4,451 | 81,792 | 12,37 | 1795,23 | 11,406 s / 1503,41 Ko (f14) | 93,24 | 2360,14 |
| `SHOT_05` | `1280x720`, `RGBA` *Shadow Catcher* | 13,041 | 10,430 | 10,277 | 187,743 | 9,98 | 1719,27 | 29,853 s / 1195,28 Ko (f14) | 217,79 | 1719,27 |
| **Somme des 3 lots** | **54 f `720p` + 3 Hero `1080p`** | — | — | — | **337,515** | **35,87** | **max 1795,23** | **50,364 s (3 stills)** | **388,16** | **max 2360,14** |

> [!IMPORTANT]
> **Dérive thermique observée sur MacBook Air M1 (châssis sans ventilateur) :** sur `SHOT_05` (*Shadow Catcher* Cycles `720p`), une fois le pic d'initialisation de `f00` (`13,041 s`) passé, les frames `f02`–`f05` se stabilisent entre `9,702 s` et `9,875 s`, puis le temps par frame glisse progressivement à partir de `f13` (`10,497 s`) jusqu'à `11,918 s` (`f16`) et `11,165 s` (`f17`), soit environ **`+22 %`** au-dessus du plancher mesuré. Ce constat justifie techniquement l'imposition de lots courts (`18–36 frames` max) sur les plans *Shadow Catcher*.

### 2.3 Génération 2D (`SVG + rsvg-convert`) & Compositing/Export (`FFmpeg`)
Sources : [`Metrics/svg_2d_metrics.json`](../Metrics/svg_2d_metrics.json) et [`Metrics/export_qa_metrics.json`](../Metrics/export_qa_metrics.json).

- **2D vectoriel (`peak_rss_mb: 65,70 Mo`) :**
  - `SHOT_04B` (`18 f`, `1280x720`) : `1,037 s` (`57,61 ms/f`, moyenne `45,47 Ko/PNG`).
  - `SHOT_05` (`18 f` overlay + `18 f` masque *Hard Masking*, `1280x720`) : `2,785 s` (`154,72 ms/f` par paire logique, moyenne `46,70 Ko/PNG`).
  - `SHOT_05_hero_1080p` : `0,141 s` (`73,26 Ko`), canal alpha vérifié (`min_alpha=0`, `max_alpha=255`, `22 147` pixels opaques, `16 957` pixels d'anticrénelage).
- **Audio & Compositing (`peak_rss_mb: 34,77 Mo`) :**
  - Compositing `SHOT_05_hero_1080p_comp.png` : `0,966 s`.
  - Audio stéréo `48 000 Hz` : cible `-14,0 LUFS`, mesuré post-normalisation **`-14,0 LUFS`** et True Peak **`-1,9 dBFS`**.
- **Exports vidéo H.264 (`libx264 CRF 18`, `yuv420p`, `24/1 fps`, `aac 192 kbps`, contrôlés via `ffprobe`) :**

| Fichier | Résolution | Durée (s) | Frames | Temps export (s) | Taille (octets) | Débit global (bps) |
|---|---|---:|---:|---:|---:|---:|
| `Pilot_Cycles_Master_720p_24fps.mp4` | `1280x720` | 2,25 | 54 | 0,682 | 281 039 | 999 249 |
| `Pilot_EEVEE_Preview_540p_24fps.mp4` | `960x540` | 2,25 | 54 | 0,482 | 198 522 | 705 856 |
| `Comparison_EEVEE_vs_Cycles_720p_24fps.mp4` | `1280x720` | 2,25 | 54 | 0,408 | 310 622 | 1 104 433 |

---

## 3. Extrapolations prudentes vers le film complet (13 s = 312 frames @ 24 fps)

> [!NOTE]
> Les chiffres ci-dessous sont des **extrapolations arithmétiques indicatives** fondées sur les vitesses mesurées sur `18 frames`, et non des mesures d'exécution complète.

- **Passe de prévisualisation `EEVEE 540p` (`312 frames`) :** à `0,529`–`0,808 s/f`, un rendu complet prendrait environ **`165 s` à `252 s`** (soit **~3 à 4 min**).
- **Passe Master `Cycles 720p` (`312 frames`, `36 samples`) :** selon la part relative de plans sans sol (`~3,78–4,54 s/f`) vs plans avec *Shadow Catcher* (`~10,43 s/f`), l'ordre de grandeur brut se situe entre **`1 180 s` et `3 255 s`** (**~20 à 55 min** de calcul pur, hors pauses thermiques entre lots).
- **Passe Master `Cycles 1080p` (`312 frames`, `48 samples`) :** les mesures `Hero 1080p` (`9,105 s`, `11,406 s`, `29,853 s` sur `1` frame incluant le coût de démarrage de scène mais sans accumulation thermique prolongée) suggèrent un ordre de grandeur d'environ **~47 min (`312 × 9,105 s`) à ~2 h 35 (`312 × 29,853 s`)** de calcul pur, hors pauses de refroidissement et hors dérive thermique. Une mesure sur `6–12 frames` consécutives en `1080p` reste **`À TESTER`** avant tout engagement sur un rendu final `1080p` intégral.

---

## 4. Résultats de l'inspection visuelle QA (`QA_01` – `QA_03`)

Inspection directe effectuée sur les 3 planches générées :
1. **`QA_01_Hero_1080p_LookDev_Board.png` :**
   - **`SHOT_02` :** rendu sombre `#16181C`, double facette `v006 Variant B` nette le long de l'arête, micro-grain titane satiné lisible au zoom `2x` sans écrêtage ni bruit résiduel gênant, embout silicone gris fumé bien séparé. Statut esthétique : **`NON CERTIFIÉ`** (en attente d'accord humain).
   - **`SHOT_04B` :** duo `v006 Variant B` bien cadré avec marge inférieure propre sur la tige, netteté nette sur la tête et l'embout silicone de l'écouteur avant-plan droit (`f14`) et bokeh progressif sur l'écouteur arrière gauche. Statut esthétique : **`NON CERTIFIÉ`**.
   - **`SHOT_05` :** séparation tonale claire sur `#EAE4DC` via le *Negative Fill* (bordure ombrée côté droit du corps) et ombre de contact *Shadow Catcher* vers le bas-droite. L'onde cuivre vectorielle entoure proprement la tête acoustique sans chevaucher `NOVA ONE.` (sans sous-titre). Statut esthétique : **`NON CERTIFIÉ`**.
2. **`QA_02_EEVEE_vs_Cycles_Comparison_Board.png` :**
   - Confirme la pertinence d'`EEVEE 540p` pour valider cadrage, rythme et trajectoires (`~6x` à `~13x` plus rapide selon le plan : `3,777/0,529`, `4,544/0,765`, `10,430/0,808`).
   - Met en évidence une limite visuelle attendue sur `SHOT_05` en EEVEE : l'absence de *Shadow Catcher* dédié laisse apparaître le plan de sol beige et sa ligne d'horizon en haut à droite, contrairement à Cycles où la couche `RGBA` se fond sans couture dans le fond `#EAE4DC`.
3. **`QA_03_Master_Video_Temporal_Sheet.png` :**
   - Vérifie la continuité temporelle réelle des `54 frames` (`0,00 s` → `2,21 s`) extraites du H.264 final : évolution du *Light Sweep* (`f00`, `f08`, `f17`), bascule nette du *rack focus* arrière → avant entre `f18`, `f26` et `f35` avec expansion des ondes 2D, puis rideau complet *Hard Masking* `#16181C` à `f36` (`1,50 s`) s'ouvrant proprement sur le packshot en `f42` et `f53`.

---

## 5. Incidents techniques découverts et corrigés durant le pilote

1. **Absence du filtre `drawtext` dans `FFmpeg 9.0.1` local :** ce binaire Homebrew n'embarque pas `libfreetype`, provoquant un échec (`exit 8`) lors du titrage split-screen. **Correctif appliqué :** génération des cartouches texte en `PNG RGBA` via `PIL` puis incrustation par filtre `overlay` dans `04_compose_export_qa.py`.
2. **Troncature silencieuse `concat` à `37 frames` (`1,54 s`) :** `rsvg-convert` exporte un PNG `RGB` (sans canal alpha) lorsque l'image SVG est 100 % opaque (`SHOT_05_mask_f000.png` au moment de l'occlusion totale du *Hard Masking*), alors que `f001..f017` sont en `RGBA` ; combiné à la réutilisation non splittée du flux de fond `[6:v]`, FFmpeg reconfigurait le graphe et coupait `SHOT_05` à 1 frame. **Correctifs appliqués :**
   - fonction `ensure_rgba()` imposant le mode `RGBA` sur 100 % des PNG vectoriels dans `03_generate_svg_2d.py` ;
   - ajout de `[6:v]split=2[bg04][bg05];` dans `04_compose_export_qa.py` ;
   - assertion bloquante `nb_frames == 54` après `ffprobe` sur chacun des 3 MP4.

---

## 6. Limites connues du pilote

- Le pilote ne couvre que `54 frames` (`3 x 18 frames`) en `720p` (`36` samples) et `3` images fixes `1080p` (`48` samples) : il ne certifie ni la durée de rendu en séquence continue `1080p`, ni la cadence thermique sur une journée entière.
- La bande son générée par synthèse Python sert uniquement à valider la chaîne `-14 LUFS`, `ffprobe` et la synchro sur les 2 transitoires ; elle ne constitue pas la musique finale du film.
- `Blender 5.1.0 -b` exige l'exécution hors sandbox (`BypassSandbox: true`), le sandbox standard provoquant un `SIGSEGV`.
- `h264_videotoolbox` reste inutilisable dans le sandbox standard (`exit 187`), `libx264 CRF 18` assurant l'export de référence.
