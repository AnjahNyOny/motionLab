# Mission 12.1 — Protocole de Test Continu 1080p & Validation LookDev

**Date :** 2026-12-02  
**Statut :** Référence d'exécution Mission 12.1 (`TESTÉ` après exécution ; aucune production 312 frames autorisée).  
**Base de référence (lecture seule) :** scènes autonomes Mission 12 (`Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scenes/NOVA_ONE_SHOT_{02,04B,05}.blend`), issues de `NOVA_ONE_v006_Variant_B.blend`.

---

## 1. Objectifs du protocole

1. Mesurer de manière continue et sans extrapolation à partir d'une seule image le coût réel du rendu master **`1920x1080`** sous **`Blender 5.1.0 Cycles Metal`** (`48 samples`, `adaptive_threshold = 0.02`, `OPENIMAGEDENOISE`, `AgX - Medium High Contrast`).
2. Étudier objectivement le ralentissement observé en fin de lot sur `SHOT_05` lors de la Mission 12, en relevant la télémétrie système réelle disponible sur macOS M1 sans présumer un throttling thermique sans preuve.
3. Comparer objectivement et visuellement `720p` (Mission 12) vs `1080p` (Mission 12.1), puis préparer les planches et extraits animés finaux de revue LookDev (statut **`NON CERTIFIÉ`** en attente d'approbation humaine).

---

## 2. Configuration de rendu testée (identique aux Hero 1080p Mission 12)

| Paramètre | Lot 1 : `SHOT_05` (12 frames continues) | Lot 2 : `SHOT_02` (6 frames continues) |
|---|---|---|
| Scène source (lecture seule) | `Mission_12_LookDev_Pilot/Scenes/NOVA_ONE_SHOT_05.blend` | `Mission_12_LookDev_Pilot/Scenes/NOVA_ONE_SHOT_02.blend` |
| Plage continue | `f06..f17` (`12 frames`) — inclut sortie *Hard Masking*, packshot et référence `f14` | `f06..f11` (`6 frames`) — inclut cœur *Light Sweep* et référence `f09` |
| Moteur & Device | `CYCLES`, `METAL (Apple M1 GPU - 7 cores)` | `CYCLES`, `METAL (Apple M1 GPU - 7 cores)` |
| Résolution | `1920x1080` (`100 %`, PNG `8-bit`) | `1920x1080` (`100 %`, PNG `8-bit`) |
| Échantillonnage & Denoiser | `48` samples, `adaptive_sampling = True` (`0.02`), `OPENIMAGEDENOISE` | `48` samples, `adaptive_sampling = True` (`0.02`), `OPENIMAGEDENOISE` |
| Rayons & Couleur | `max_bounces=4`, `diffuse=2`, `glossy=2`, `AgX - Medium High Contrast` | `max_bounces=4`, `diffuse=2`, `glossy=2`, `AgX - Medium High Contrast` |
| Transparence & Sol | `film_transparent = True` (`RGBA`), `Shadow_Floor.is_shadow_catcher = True` | `film_transparent = False` (`RGB`, fond `#16181C`) |
| Exécution | Headless hors sandbox (`BypassSandbox: true`, obligatoire sous peine de `SIGSEGV`) | Headless hors sandbox (`BypassSandbox: true`), précédé d'une **pause mesurée de `60 s`** |

---

## 3. Télémétrie système relevée

Sur ce MacBook Air M1 (`macOS 27.2.1`, `8 Go` RAM unifiée), les commandes `pmset -g therm` (`error 0xe00002bc`) et `sysctl machdep.xcpm` (`unknown oid`) ne sont pas exposées par le système. Les indicateurs réellement observables et enregistrés avant, pendant (à chaque frame) et après chaque lot sont :
1. **`NSProcessInfo.processInfo.thermalState`** (API Apple `Foundation` interrogée via `ctypes` : `0=nominal`, `1=fair`, `2=serious`, `3=critical`).
2. **Mémoire du processus Blender** : `resource.getrusage(RUSAGE_SELF).ru_maxrss` (converti en Mo).
3. **Pression mémoire système** : `memory_pressure -Q` (`System-wide memory free percentage`).
4. **Utilisation du swap** : `sysctl vm.swapusage` (`total`, `used`, `free` en Mo).
5. **Espace disque disponible** (`shutil.disk_usage`) et journalisation des erreurs éventuelles.

---

## 4. Règle d'interprétation

- Aucun throttling thermique ne sera déclaré confirmé si `thermalState` reste `0 (nominal)` sans mesure de température directe ; dans ce cas, toute dérive observée sera documentée comme un **ralentissement mesuré dont la cause thermique reste une hypothèse probable non instrumentée**.
- Le LookDev sera présenté dans `Boards/` et `Videos/` sous statut explicite **`NON CERTIFIÉ`** pour décision artistique humaine finale.
