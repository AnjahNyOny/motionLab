# 02 — Audit du Preset Maître de Rendu & Preuve de Reproductibilité

**Date :** 2026-12-02  
**Scripts d'audit exécutés :** [`Scripts/02_audit_scenes_and_presets.py`](./Scripts/02_audit_scenes_and_presets.py) & [`Scripts/03_verify_reproducibility_and_controls.py`](./Scripts/03_verify_reproducibility_and_controls.py)  
**Métriques brutes :** [`Metrics/five_shots_audit.json`](./Metrics/five_shots_audit.json) · [`Metrics/preset_reproducibility_check.json`](./Metrics/preset_reproducibility_check.json)  
**Statut :** **`VALIDÉ`** (0 écart sur 5 scènes × 3 profils ; reproductibilité Cycles `1080p` confirmée à `PSNR = 97,81 dB`)

---

## 1. Contrôle de conformité native des 5 scènes `.blend` de production

Chaque scène `Scenes/NOVA_ONE_<SHOT>_prod.blend` a été ouverte en lecture seule sous `Blender 5.1.0` et comparée à [`Config/master_render_preset.json`](./Config/master_render_preset.json) **avant toute injection runtime** (`native_master_cycles_1080p_check`), puis testée en bascule runtime vers `preview_eevee_540p` et `legacy_cycles_720p`.

| Scène | Taille (octets) | Audit natif `master_cycles_1080p` | Bascule `preview_eevee_540p` | Bascule `legacy_cycles_720p` | Écarts relevés |
|---|---:|---|---|---|---:|
| `NOVA_ONE_SHOT_01_prod.blend` | `368 678` | **`PASS`** (`CYCLES`, `1920×1080`, `48 spp`, `OIDN`, `RGB`) | **`PASS`** (`BLENDER_EEVEE`, `960×540`, `32 spp`, `RGB`) | **`PASS`** (`1280×720`, `36 spp`, `RGB`) | **`0`** |
| `NOVA_ONE_SHOT_02_prod.blend` | `369 987` | **`PASS`** (`CYCLES`, `1920×1080`, `48 spp`, `OIDN`, `RGB`) | **`PASS`** (`BLENDER_EEVEE`, `960×540`, `32 spp`, `RGB`) | **`PASS`** (`1280×720`, `36 spp`, `RGB`) | **`0`** |
| `NOVA_ONE_SHOT_03_prod.blend` | `368 515` | **`PASS`** (`CYCLES`, `1920×1080`, `48 spp`, `OIDN`, `RGBA`) | **`PASS`** (`BLENDER_EEVEE`, `960×540`, `32 spp`, `RGBA`) | **`PASS`** (`1280×720`, `36 spp`, `RGBA`) | **`0`** |
| `NOVA_ONE_SHOT_04B_prod.blend` | `368 185` | **`PASS`** (`CYCLES`, `1920×1080`, `48 spp`, `OIDN`, `RGBA`, `DoF f/2.8`) | **`PASS`** (`BLENDER_EEVEE`, `960×540`, `32 spp`, `RGBA`) | **`PASS`** (`1280×720`, `36 spp`, `RGBA`) | **`0`** |
| `NOVA_ONE_SHOT_05_prod.blend` | `369 309` | **`PASS`** (`CYCLES`, `1920×1080`, `48 spp`, `OIDN`, `RGBA`, `Shadow_Floor=True`) | **`PASS`** (`BLENDER_EEVEE`, `960×540`, `32 spp`, `RGB`, `Shadow_Floor=False`) | **`PASS`** (`1280×720`, `36 spp`, `RGBA`) | **`0`** |

---

## 2. Différences documentées entre plans (justification technique)

| Paramètre différentiel | `SHOT_01` | `SHOT_02` | `SHOT_03` | `SHOT_04B` | `SHOT_05` |
|---|---|---|---|---|---|
| **Monde (`World` lin. / Strength)** | `#16181C` (`0.55`) | `#16181C` (`0.55`) | `#EAE4DC` (`0.88`) | `#EAE4DC` (`0.88`) | `#EAE4DC` (`0.88`) |
| **Mode Cycles / EEVEE** | `RGB` / `RGB` | `RGB` / `RGB` | `RGBA` / `RGBA` | `RGBA` / `RGBA` | `RGBA` (`Shadow_Floor`) / `RGB` |
| **Caméra** | `ORTHO` `+X` (`85.1→80.0 mm`) | `PERSP 85 mm` | `ORTHO` face (`118.0 mm`) | `PERSP 85 mm` (`DoF f/2.8`) | `PERSP 85 mm` (`shift_x 0.24→0.21`) |
| **Écouteurs visibles** | `R` | `R` | `L + R` | `L + R` | `R` |
| **Plage globale ↔ locale** | `f000–f059` ↔ `0..59` | `f060–f119` ↔ `0..59` | `f120–f191` ↔ `0..71` | `f192–f251` ↔ `0..59` | `f252–f311` ↔ `0..59` |

---

## 3. Preuve de reproductibilité des rendus précédents (`M12.1`)

Test exécuté par [`Scripts/03_verify_reproducibility_and_controls.py`](./Scripts/03_verify_reproducibility_and_controls.py) :
- **Scène testée en lecture seule :** [`NOVA_ONE_SHOT_02.blend`](../Mission_12_LookDev_Pilot/Scenes/NOVA_ONE_SHOT_02.blend) (aucune sauvegarde).
- **Profil appliqué via `render_preset_lib.py` :** `master_cycles_1080p` (`check_frame_range=False`), rendu de la frame `f09` vers [`Renders/Controls/repro_SHOT_02_f009_1080p.png`](./Renders/Controls/repro_SHOT_02_f009_1080p.png) en `11,216 s`.
- **Comparaison pixel à pixel avec la référence M12.1** ([`SHOT_02_f009.png`](../Mission_12_1_Resolution_and_LookDev/Renders/Cycles_1080p/SHOT_02/SHOT_02_f009.png)) :
  - `resolution_match` : **`True`** (`1920×1080`)
  - `mae_rgb_0_255` : **`0.0`**
  - `max_abs_diff` : **`1`** (sur `255`, variation stochastique Metal/OIDN négligeable)
  - `psnr_db` : **`97,81 dB`** (`reproducible_pass = True`)

---

## 4. Point d'attention non bloquant avant Mission 13B

L'option `anti_banding_grain_cycles_1080p` est explicitement fixée à `false` dans `master_render_preset.json` (cohérent avec M12.1 et M12.2, alors que M12 `720p` utilisait `noise=alls=1:allf=t`). Son activation uniforme sur les dégradés `#16181C` et `#EAE4DC` en `8-bit` reste **`NON CERTIFIÉ`** et devra faire l'objet d'un arbitrage humain avant la Mission 13B.
