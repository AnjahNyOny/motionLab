# Rapport de Correction de Conformité Technique D5 — `SHOT_04B` (Mission 13A-R4)

**Date :** 2026-12-02  
**Nature :** Correction technique de conformité isolée (pas de nouvelle révision artistique).  
**Statut :** **`VALIDÉ`** (`all_acceptance_criteria_passed = true` — intervention clôturée).  
**Restrictions respectées :** aucun rendu `Cycles 1080p` ni `EEVEE` lancé, aucune `Mission 13B` démarrée, aucune modification des scènes existantes (`*_prod.blend`, `*_r4.blend`), des matériaux partagés ni du preset maître original.

---

## 1. Fichiers créés (isolés, sans écrasement)

- Script d'exécution & d'audit : [`Scripts/08_fix_shot04b_d5_compliance.py`](./Scripts/08_fix_shot04b_d5_compliance.py)
- Preset isolé conforme : [`Config/master_render_preset_r4_compliant.json`](./Config/master_render_preset_r4_compliant.json) (`schema_version = 2.0.1-r4-compliant`)
- Scène `SHOT_04B` isolée conforme : [`Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend`](./Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend)
- Audit comparatif JSON complet (`4` scènes + SHA-256) : [`Metrics/shot04b_d5_compliance_audit.json`](./Metrics/shot04b_d5_compliance_audit.json)

---

## 2. Comparatif exact des paramètres (`SHOT_04B`)

| Paramètre | `M13A_prod` (réf.) | `R2_proto` | `R4_original` | `R4_compliant` | Statut |
|---|---:|---:|---:|---:|---|
| **`World.Background.Strength`** | `0,88` | `0,88` | `0,62` | **`0,88`** | Rétabli (conforme M13A/R2) |
| **`L_Key.energy`** | `0,30 W` | `0,30 W` | `0,38 W` | **`0,30 W`** | Rétabli (conforme M13A/R2) |
| **`L_Rim.energy`** | `0,18 W` | `0,18 W` | `0,20 W` | **`0,18 W`** | Rétabli (conforme M13A/R2) |
| **`NegFill_Right.location`** | `(72, -20, 26) mm` | `(72, -20, 26) mm` | `(86, -12, 28) mm` | **`(72, -20, 26) mm`** | Rétabli (identique M13A/R2) |
| **`NegFill_Right.rotation_euler`** | `(1.587095, 0, -1.902856)` | `(1.587095, 0, -1.902856)` | `(1.611873, 0, -1.735945)` | **`(1.587095, 0, -1.902856)`** | Rétabli (identique M13A/R2) |
| **`NegFill_Right.scale`** | `(0.11, 0.11, 1.0)` | `(0.11, 0.11, 1.0)` | `(0.16, 0.16, 1.0)` | **`(0.11, 0.11, 1.0)`** | Rétabli (identique M13A/R2) |
| **`camera.dof.aperture_fstop`** | `2,8` | `6,3` *(testé `9,0`)* | `9,0` | **`9,0`** | Conservé (`D4`) |

---

## 3. Preuves d'audit et d'intégrité (`shot04b_d5_compliance_audit.json`)

- **Diff strict `R4_original` $\to$ `R4_compliant` :** exactement `6` clés modifiées (`world.strength`, `lights.L_Key.energy`, `lights.L_Rim.energy`, `NegFill_Right.{location_m, rotation_euler, scale}`). **Aucune autre différence** (caméra, animation `focus_distance` aux frames `0/6/36/59`, `RGBA` `film_transparent = True`, colorimétrie `AgX`, géométrie).
- **Matériaux partagés :** `DA_Warm_Satin_Titanium_v2`, `DA_Smoked_Silicone_v2` et `DA_Negative_Fill_v2` strictement identiques à `M13A_prod` (`materials_identical_to_M13A = true`).
- **Validation preset (`master_cycles_1080p` natif/rechargé & `preview_eevee_540p` runtime) :** `0` écart (`preset_verification_passed = true`).
- **Intégrité SHA-256 (`15/15` fichiers existants vérifiés avant/après, `all_protected_files_intact = true`) :** `NOVA_ONE_SHOT_04B_prod.blend`, `master_render_preset.json`, `NOVA_ONE_SHOT_04B_proto.blend`, les 5 `*_r4.blend` originaux, `master_render_preset_r4.json`, la vidéo MP4 R4 et les documents de gouvernance (`LAB_STATUS.md`, `AGENTS.md`, `Charte v0.4`, `Guide Maître v1.3`, `Journal v0.8`) sont **100 % intacts**.
