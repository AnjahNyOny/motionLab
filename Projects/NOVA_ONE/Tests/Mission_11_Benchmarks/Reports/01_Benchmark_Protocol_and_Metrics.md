# 01 — Protocole et métriques mesurées des benchmarks (Mission 11)

**Machine de test (`VALIDÉ`) :** MacBook Air `Apple M1` (`8` CPU / `7` GPU Metal), `8 Go` RAM unifiée, `macOS 27.2.1`, refroidissement passif.  
**Actifs sources (lecture seule) :** `NOVA_ONE_v006_Variant_B.blend`, `NOVA_ONE_v007_A2_Balanced_B.blend` (test limité `4A`).  
**Règle de mesure RAM :** sur macOS, `resource.getrusage(RUSAGE_SELF).ru_maxrss` est en octets (`MB = ru_maxrss / 1024²`).

---

## 1. Benchmark 1 — Animation 3D (`SHOT_02` *Light Sweep* + arc `8°` + push-in `+6 %`)

**Script :** [`Scripts/bm1_2_blender_lookdev_and_anim.py`](../Scripts/bm1_2_blender_lookdev_and_anim.py) (`Blender 5.1.0 -b`, hors sandbox uniquement pour Blender).  
**Paramètres :** `12` frames consécutives à `960×540` (`32` samples adaptatifs ; OIDN activé sous Cycles, raytracing activé sous `BLENDER_EEVEE`), puis `1` frame `1920×1080` (`48` samples Cycles / `64` samples EEVEE).

| Mesure observée | `Cycles Metal` (`METAL GPU 7 cores`) | `BLENDER_EEVEE` (`EEVEE Next`) | Ratio (`Cycles / EEVEE`) |
|---|---:|---:|---:|
| **Frame 0 (compilation/init)** | `6,072 s` | `2,505 s` | `2,42×` |
| **Moyenne frames suivantes (`f01–f11`)** | **`3,044 s/f`** | **`0,546 s/f`** | **`5,58×`** |
| **Total lot `12 frames` (`540p`)** | `39,559 s` | `8,508 s` | `4,65×` |
| **Projection `60 frames` (`2,5 s` lot)** | `~185,7 s` (`3,1 min`) | `~34,7 s` | `5,35×` |
| **Projection `312 frames` (`13 s` @ `540p`)** | `~15,88 min` | **`~2,87 min`** | `5,53×` |
| **Frame unitaire `1920×1080`** | **`13,533 s`** | **`1,908 s`** | **`7,09×`** |
| **Projection `312 frames` (`13 s` @ `1080p`)** | `~70,37 min` *(hors throttling thermique)* | **`~9,92 min`** | `7,09×` |
| **Pic RSS mesuré sur BM1** | `1 643,34 Mo` | `2 203,30 Mo` *(cumulé processus)* | — |

*(Source brute : [`Metrics/bm1_2_blender_metrics.json`](../Metrics/bm1_2_blender_metrics.json).)*

---

## 2. Benchmark 2 — LookDev (`SHOT_05` Sol. 1+2, `SHOT_04B` DoF `f/2.8`, Exp. `4A v007`)

**Planche visuelle inspectée :** [`Outputs/Visual_Boards/BM1_BM2_3D_Cycles_vs_EEVEE_Board.png`](../Outputs/Visual_Boards/BM1_BM2_3D_Cycles_vs_EEVEE_Board.png).

| Scène / Test | `Cycles Metal` | `BLENDER_EEVEE` | Observation technique mesurée |
|---|---:|---:|---|
| **`SHOT_05` Beauty `540p` (`Sol. 1+2`)** | `4,658 s` | `0,792 s` | Cycles rend le gradient *Negative Fill* + ombre contact proprement ; EEVEE est `5,88×` plus rapide. |
| **`SHOT_05` Alpha RGBA `540p` (`film_transparent`)** | `9,306 s` | `0,504 s` | Cycles supporte **`is_shadow_catcher`** natif (ombre portée incluse dans l'Alpha) ; EEVEE ne l'a pas nativement (sol masqué). |
| **`SHOT_05` Beauty `1080p`** | `17,957 s` | `5,041 s` | Ratio `3,56×`. |
| **`SHOT_04B` Duo `v006 B` DoF `f/2.8` (`front` / `back`)** | `3,575 s` / `3,072 s` | `2,041 s` / `0,877 s` | Bokeh optique Cycles lisse ; EEVEE montre de légers artefacts de marches sur le flou DoF à `32` samples. |
| **`Exp. 4A` Boîtier `v007` (`540p` still)** | `3,808 s` | `0,924 s` | `v007` s'ouvre et se rend proprement sans erreur ni modification géométrique. |
| **Pic RSS global du processus Blender** | `2 203,30 Mo` | `2 203,30 Mo` | Reste nettement sous la barre critique des `8 Go` (marge OS préservée). |

---

## 3. Benchmark 3 — Motion Design 2D (`SVG + rsvg-convert` vs `Pillow SS 2×`)

**Script :** [`Scripts/bm3_2d_typo_and_waves.py`](../Scripts/bm3_2d_typo_and_waves.py) (sandbox standard).  
**Tâche :** `24` frames RGBA `960×540` (ondes `SHOT_03` + `Sound, sculpted.` puis *Hard Masking* + `NOVA ONE.` sans sous-titre `SHOT_05`) + `1` image `1920×1080` RGBA.  
**Candidats absents du poste (non installés, non testés) :** `Motion Canvas`, `Remotion`.

| Mesure observée | `SVG + rsvg-convert` (`2D-A`) | `Python Pillow 13.0.0 SS 2×` (`2D-B`) |
|---|---:|---:|
| **Total `24 frames` `540p` RGBA** | `2,789 s` | **`0,748 s`** (`3,73×` plus rapide) |
| **Temps moyen / frame (`540p`)** | `116,21 ms/f` | **`31,17 ms/f`** |
| **Projection `312 frames` (`13 s`)** | `36,26 s` | **`9,72 s`** |
| **Image unitaire `1920×1080` RGBA** | `0,168 s` (`55,37 Ko`) | `0,120 s` (`70,06 Ko`) |
| **Pixels semi-transparents AA (`1080p`)** | `14 450` px (`min=0, max=255`) | `25 399` px (`min=0, max=255`) |
| **Pic RSS mesuré** | **`58,05 Mo`** | `178,11 Mo` |

*(Source brute : [`Metrics/bm3_2d_metrics.json`](../Metrics/bm3_2d_metrics.json).)*

---

## 4. Benchmark 4 & 5 — Compositing & Export Vidéo/Audio (`FFmpeg 9.0.1`)

**Script :** [`Scripts/bm4_5_compositing_and_ffmpeg.py`](../Scripts/bm4_5_compositing_and_ffmpeg.py) (sandbox standard).  
**Planches inspectées :** [`BM3_BM4_2D_and_Compositing_Board.png`](../Outputs/Visual_Boards/BM3_BM4_2D_and_Compositing_Board.png) et [`BM5_Video_QA_Contact_Sheet.png`](../Outputs/Visual_Boards/BM5_Video_QA_Contact_Sheet.png).

### Benchmark 4 — Compositing `SHOT_05` (`Blender 3D Cycles Shadow Catcher RGBA` + `SVG 2D Alpha` sur `#EAE4DC`)
- **`FFmpeg filter_complex` (`overlay` + `noise=alls=1:allf=t`) :** **`0,4059 s`** (`1` frame `540p`).
- **`Python NumPy / Pillow` (`alpha_composite` + dithering `±1 LSB`) :** **`0,1647 s`** (`1` frame `540p`), pic RSS **`101,11 Mo`**.
- **Écart colorimétrique moyen (`MAE RGB` sur `0..255`) :** **`0,784`** (quasi identique visuellement, différence due au grain/dithering léger).

### Benchmark 5 — Montage `2,00 s` (`48 frames` @ `24 fps`) + Audio `48 kHz` (`loudnorm -14 LUFS`)
- **Audio normalisé (`FFmpeg loudnorm` + vérif `ebur128`) :** cible `-14,0 LUFS` $\to$ mesuré **`-14,0 LUFS`**, pic **`-4,7 dBFS`** (conforme `TP <= -1,5 dBTP`).
- **`Enc-A libx264` (`CRF 18`, `yuv420p`, `aac 192k`) dans sandbox :** **`0,304 s`**, taille **`142 192` octets**, `568 768 bps`, `960×540`, `24/1 fps`, **`48` frames exactes**, `duration = 2,000000 s` (vérifié `ffprobe`).
- **`Enc-B h264_videotoolbox` dans sandbox standard :** **ÉCHEC (`exit code 187`)** — l'encodeur matériel Apple VideoToolbox est bloqué par le sandbox macOS (nécessiterait `BypassSandbox` si retenu).

*(Source brute : [`Metrics/bm4_5_compositing_ffmpeg_metrics.json`](../Metrics/bm4_5_compositing_ffmpeg_metrics.json).)*
