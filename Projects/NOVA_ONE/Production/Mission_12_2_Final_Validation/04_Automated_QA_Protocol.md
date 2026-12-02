# 04 — Protocole de Contrôle Qualité Automatisé (QA) & Procédure de Reprise

**Date :** 2026-12-02  
**Implémentation de référence testée :** [`Scripts/03_qa_verify_batch.py`](./Scripts/03_qa_verify_batch.py)  
**Preuve d'exécution sur `SHOT_04B` (`12 f` `1080p`) :** [`Metrics/qa_check_SHOT_04B_12f.json`](./Metrics/qa_check_SHOT_04B_12f.json) (`PASS`, `0` anomalie).

---

## 1. Contrôles QA obligatoires exécutés automatiquement après chaque lot

| # | Contrôle | Critère d'acceptation (`PASS`) | Preuve relevée sur `SHOT_04B 12f` |
|---|---|---|---|
| **1** | **Comptage attendu vs obtenu** | `len(files) == expected_count` et liste des indices exactement égale à `range(start, end + 1)` | `12 / 12` (`f003..f014`), `missing = []`, `extra = []` |
| **2** | **Intégrité & corruption** | Taille `> 0` octets, `PIL.Image.verify()` + `im.load()` sans exception, `std(luminance) >= 1.0`, `max_alpha > 0` si `RGBA` | `0` corrompue, `0` image noire/vide (`lum_std = 86,37..90,41`) |
| **3** | **Résolution exacte** | `im.size == (1920, 1080)` (ou `(960, 540)` en préviz EEVEE) sur 100 % des images | `res_errors = []` (`12 × [1920, 1080]`) |
| **4** | **Format & Mode couleur** | `im.format == "PNG"` et mode conforme au contrat du plan (`RGB` pour `SHOT_01..03`, `RGBA` strict pour `SHOT_04B`/`SHOT_05`) | `PNG`, `RGBA` (`alpha_min = 0`, `alpha_max = 255`) |
| **5** | **Cohérence des noms de fichiers** | Correspondance stricte avec `^<SHOT>_f(\d{3})\.png$`, zéro suffixe orphelin ou doublon | `naming_errors = []` |
| **6** | **Détection des erreurs de rendu** | Journal JSON du lot avec `errors == []` et `nb_frames == expected_count` ; `thermalState < 3` | `render_json_errors = []`, `render_json_count_ok = True` |
| **7** | **Continuité inter-frames** | Aucune paire adjacente à `MAE == 0.0` sur plan animé ; aucun saut brutal `MAE > 2,5 × médiane` (hors coupe franche connue) + inspection planche contact | `MAE RGBA` min `0,386`, médiane `2,428`, max `3,294`, `anomalies = []` |
| **8** | **Contrôle vidéo final (`ffprobe`)** | `nb_frames == nb_read_frames == attendu`, `width/height` exacts, `r_frame_rate == 24/1`, `h264/yuv420p`, audio `-14 ± 0,5 LUFS` et `Peak <= -1,0 dBFS` si piste présente | `SHOT_04B_Cycles_1080p_12f.mp4` : `12/12` f, `0,50 s`, `1920x1080`, `24/1`, `yuv420p` |

---

## 2. Procédure opérationnelle de reprise en cas d'échec d'un lot

1. **Ne jamais écraser les images valides du lot :** si un lot de `12–15` frames s'interrompt ou échoue au QA sur certaines frames, les images ayant passé les contrôles `1` à `5` sont conservées intactes.
2. **Diagnostic immédiat :**
   - Lire `Metrics/<lot>.json` (`errors`, `swap_used_mb`, `memory_free_pct`, `thermal_state_raw`) et le résultat QA JSON.
   - Vérifier si un crash Blender est lié au sandbox (`SIGSEGV` code `139` $\to$ vérifier `BypassSandbox: true`), à une saturation swap (`swap_used > 4 000 Mo` et `memory_free_pct < 30 %`) ou à un fichier corrompu/incomplet.
3. **Quarantaine & nettoyage ciblé :** déplacer ou supprimer **uniquement** les PNG identifiés dans `corrupted`, `blank_errors` ou incomplets (`size == 0`) ; ne jamais toucher aux autres plans ni aux anciennes missions.
4. **Refroidissement / Libération mémoire :** observer une pause minimale de **`60 à 120 s`** (et fermer toute application non indispensable) puis vérifier via `00_sys_telemetry.py` que `thermalState == 0 (nominal)` et que `swap_used` s'est stabilisé.
5. **Relance partielle idempotente :**
   - Relancer Blender uniquement sur la plage manquante (`--start <first_missing> --end <last_missing>` ou par unité de frame isolée, en mode *skip-existing* pour ne recalculer que les frames absentes/quarantainées).
   - Si l'échec vient d'une saturation mémoire sur un lot de `12–15` frames, **diviser la taille du lot par `2`** (passer à `6 frames` par appel Blender).
6. **Re-validation QA complète :** exécuter `03_qa_verify_batch.py` sur l'ensemble du plan réassemblé (`f_start..f_end`) afin de vérifier la continuité `MAE` à la jonction entre les anciennes frames et les frames reprises, avant d'autoriser l'assemblage `FFmpeg`.
7. **Critère d'escalade humaine (arrêt immédiat) :** si un lot échoue **deux fois de suite** sur la même frame ou si `thermalState >= 2 (serious)` persiste après `120 s` de pause, stopper la file et demander un arbitrage humain.
