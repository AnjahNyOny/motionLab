# 06 — Rapport QA de la Prévisualisation Complète (`312 frames` `EEVEE 540p`)

**Date :** 2026-12-02  
**Vidéo assemblée :** [`Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4`](./Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4)  
**Planches QA inspectées :** [`Boards/Mission_13A_Global_Contact_Sheet_312f.png`](./Boards/Mission_13A_Global_Contact_Sheet_312f.png) · [`Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png`](./Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png)  
**Métriques QA brutes :** [`Metrics/qa_full_312f_report.json`](./Metrics/qa_full_312f_report.json) · [`Metrics/assembly_preview_eevee_540p_metrics.json`](./Metrics/assembly_preview_eevee_540p_metrics.json)  
**Statut QA automatisée :** **`VALIDÉ`** (`all_checks_passed = True`, `312/312` frames, `0` anomalie)  
**Statut artistique :** **`NON CERTIFIÉ`** (un passage QA automatisé ne vaut jamais certification artistique)

---

## 1. Métriques de rendu `EEVEE 540p` (`960×540`, `32 TAA samples`)

Chaque plan a été rendu dans un processus Blender indépendant avec vérification préalable bloquante du preset (`preset_verified = True` sur les 5 lots) :

| Plan | Plage globale | Frames | Temps total (s) | Moyenne (s/f) | Pic RSS (Mo) | `thermalState` | Erreurs |
|---|---|---:|---:|---:|---:|---|---:|
| **`SHOT_01`** | `f000–f059` | `60` | `28,606` | `0,477` | `355,80` | `0 (nominal)` | `0` |
| **`SHOT_02`** | `f060–f119` | `60` | `29,524` | `0,492` | `360,30` | `0 (nominal)` | `0` |
| **`SHOT_03`** | `f120–f191` | `72` | `32,340` | `0,449` | `365,62` | `0 (nominal)` | `0` |
| **`SHOT_04B`** | `f192–f251` | `60` | `44,577` | `0,743` | `368,62` | `0 (nominal)` | `0` |
| **`SHOT_05`** | `f252–f311` | `60` | `47,408` | `0,790` | `361,92` | `0 (nominal)` | `0` |
| **TOTAL** | **`f000–f311`** | **`312`** | **`182,455`** (`3 min 02 s`) | `0,585` | **`368,62` max** | **`0` constant** | **`0`** |

- **Génération 2D (`SVG + rsvg-convert`, `540p`) :** `432` PNG (`312` overlays + `120` masques) générés en `20,951 s`, pic RSS `30,88 Mo`.

---

## 2. Contrôles QA automatisés (`07_qa_verify_sequence.py`)

| Contrôle | Critère | Résultat observé | Statut |
|---|---|---|---|
| **1. Comptage 3D & 2D** | `312` PNG 3D + `432` PNG 2D, `0` manquant, `0` surplus | `312/312` (`SHOT_01:60`, `02:60`, `03:72`, `04B:60`, `05:60`) | **`PASS`** |
| **2. Intégrité & non-vacuité** | `PIL.verify()`, `load()`, taille `> 0`, `std(lum) >= 1.0` | `0` corrompue, `0` vide | **`PASS`** |
| **3. Résolution & Mode** | `960×540` `PNG`, `RGB` (`01,02,05`) / `RGBA` (`03,04B` + tous 2D) | `0` erreur de format, résolution ou mode | **`PASS`** |
| **4. Continuité inter-frames** | Mouvement actif sans doublon (`MAE > 0`) ni saut aberrant ; pauses conformes | `SHOT_01` méd. `0,094` (pause `0,0`) ; `SHOT_02` méd. `0,211` ; `SHOT_03` méd. `1,597` (pause `0,0`) ; `SHOT_04B` méd. `0,977` (pause `0,007`) ; `SHOT_05` méd. `0,371` (pause `0,0`) | **`PASS`** |
| **5. Flux vidéo (`ffprobe -count_frames`)** | `960×540`, `24/1 fps`, `312/312` frames, `13,00 s`, `h264/yuv420p` | `771 282` octets, `960×540`, `24/1`, `312/312`, `13,0 s`, `h264/yuv420p` | **`PASS`** |
| **6. Audio & Loudnorm (`ebur128`)** | `aac 48000 Hz stéréo`, `-14,0 ± 0,5 LUFS`, pic `<= -1,0 dBFS` | `aac 48000 Hz 2 ch`, **`-14,0 LUFS`**, pic **`-4,0 dBFS`**, transitoires à `5,00 s`, `8,25 s`, `10,50 s` | **`PASS`** |

---

## 3. Incident technique corrigé pendant la Mission 13A

Lors de la première exécution d'assemblage (`06_assemble_and_qa_312f.py`), la normalisation audio `loudnorm` en une seule passe a produit `-13,3 LUFS` (écart de `0,7 LU` hors de la tolérance QA `±0,5 LUFS`). Le script a été mis à jour vers une normalisation **`loudnorm` en deux passes (`linear=true`)**, ramenant la mesure exacte post-export à **`-14,0 LUFS`** (pic `-4,0 dBFS`).

---

## 4. Constats de l'inspection visuelle des planches

- Sur [`Boards/Mission_13A_Global_Contact_Sheet_312f.png`](./Boards/Mission_13A_Global_Contact_Sheet_312f.png) :
  - L'ouverture `SHOT_01` (`f000–f059`) installe clairement la silhouette de profil sur `#16181C` et les 2 fins anneaux concentriques autour de la tête acoustique.
  - Le passage vers `SHOT_02` (`f060–f119`), le *Match Cut #1* (`f120`), l'ouverture stéréo `SHOT_03` (`f120–f191`) avec `Sound, sculpted.`, le *rack focus* `SHOT_04B` (`f192–f251`), la fermeture/ouverture *Hard Masking #2* (`f244–f259`) et le packshot `SHOT_05` (`NOVA ONE.`, sans sous-titre) sont lisibles et conformes au storyboard.
- Sur [`Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png`](./Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png) :
  - Aucune discontinuité ni troncature à la jonction des 5 plans (`f119→f120` et `f251→f252`).
- **Limite connue de la prévisualisation EEVEE :** sur `SHOT_05`, la présence du sol `Shadow_Floor` opaque en `EEVEE` reste normale et attendue ; seul le rendu final `Cycles Metal` (`film_transparent = True`, `is_shadow_catcher = True`) efface le plan de sol sur `#EAE4DC`.
