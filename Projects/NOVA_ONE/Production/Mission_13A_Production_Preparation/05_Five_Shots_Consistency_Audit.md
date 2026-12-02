# 05 — Audit de Cohérence des Cinq Plans (`SHOT_01` à `SHOT_05`)

**Date :** 2026-12-02  
**Sources :** [`Metrics/five_shots_audit.json`](./Metrics/five_shots_audit.json) · [`Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png`](./Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png) · [`Boards/Mission_13A_Global_Contact_Sheet_312f.png`](./Boards/Mission_13A_Global_Contact_Sheet_312f.png)  
**Statut :** **`VALIDÉ`** (cohérence technique inter-plans à `100 %`, `0` anomalie de continuité ; validation artistique LookDev toujours **`NON CERTIFIÉ`**)

---

## 1. Tableau maître de correspondance temporelle et technique (`312 frames`)

| Plan | Plage globale | Plage locale `.blend` | Compte | Durée | Mode Cycles / EEVEE | Couches 2D | Plages calmes (*Hang Times*) |
|---|---|---|---:|---|---|---|---|
| **`SHOT_01`** | `f000–f059` | `0..59` (`+0`) | `60 f` | `2,50 s` | `RGB` / `RGB` | `SHOT_01_2d` (2 anneaux tête) | `f042–f059` (`18 f` = `0,75 s`) |
| **`SHOT_02`** | `f060–f119` | `0..59` (`+60`) | `60 f` | `2,50 s` | `RGB` / `RGB` | `SHOT_02_2d` (amorce `f116–f119`) | Aucune (*Light Sweep* continu) |
| **`SHOT_03`** | `f120–f191` | `0..71` (`+120`) | `72 f` | `3,00 s` | `RGBA` / `RGBA` | `SHOT_03_2d` (3 ondes + `Sound, sculpted.`) | `f156–f191` (`36 f` = `1,50 s`) |
| **`SHOT_04B`** | `f192–f251` | `0..59` (`+192`) | `60 f` | `2,50 s` | `RGBA` / `RGBA` | `SHOT_04B_2d` + `SHOT_04B_mask` (`f244–f251`) | `f228–f243` (`16 f` = `0,67 s`) |
| **`SHOT_05`** | `f252–f311` | `0..59` (`+252`) | `60 f` | `2,50 s` | `RGBA` (`Shadow_Floor`) / `RGB` | `SHOT_05_2d` + `SHOT_05_mask` (`f252–f259`) | `f272–f311` (`40 f` = `1,67 s`) |
| **TOTAL** | **`f000–f311`** | — | **`312 f`** | **`13,00 s`** | — | **`432` PNG 2D (`540p`)** | **`110 f` calmes** |

---

## 2. Vérifications transversales (`five_shots_audit.json`)

1. **Matériaux LookDev v2 strictement identiques (`materials_identical_across_5_shots = True`) :**
   - `DA_Warm_Satin_Titanium_v2` : `Base Color = (0.65, 0.61, 0.55, 1.0)`, `Metallic = 0.92`, `Anisotropic = 0.22`, `TexNoise Scale = 4500.0`, `Detail = 3.0`, `Roughness = 0.55`, `MapRange = [0.21, 0.27]`, `Bump = 0.04 / 1.2e-5`.
   - `DA_Smoked_Silicone_v2` : `Base Color = (0.115, 0.120, 0.132, 1.0)`, `Metallic = 0.0`, `Roughness = 0.62`.
2. **Colorimétrie & Paramètres de rendu (`all_presets_passed = True`) :**
   - Les 5 scènes partagent exactement `sRGB`, `AgX`, `AgX - Medium High Contrast`, `exposure = 0.0`, `gamma = 1.0`, `24 fps`, `PNG 8-bit`, `48 spp`, `adaptive_threshold = 0.02`, `OPENIMAGEDENOISE`, `max_bounces = 4` (`diffuse = 2`, `glossy = 2`).
3. **Continuité d'éclairage :**
   - Plans sombres (`SHOT_01`, `SHOT_02`) : monde `#16181C` (`0.55`), accent cuivre chaud sur rim light, continuité tonale sur l'écouteur droit entre `f059` et `f060`.
   - Plans clairs (`SHOT_03`, `SHOT_04B`, `SHOT_05`) : monde `#EAE4DC` (`0.88`), couple lumière studio + *Negative Fill* maintenant la séparation tonale du titane argent chaud et du silicone gris fumé sans ombre dure.
4. **Continuité des 2 transitions majeures (vérifiée sur [`Transitions_MatchCut_f120_HardMask_f252_Board.png`](./Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png)) :**
   - ***Match Cut #1* (`f120` = `5,00 s`) :** cercle cuivre contractant sur `f116–f119` (`SHOT_02`) enchaînant à `f120` sur l'onde cuivre centrale (`SHOT_03`) et le duo symétrique sans collision (`gap = 7,372 mm`).
   - ***Hard Masking #2* (`f244–f259`, pivot `f252` = `10,50 s`) :** fermeture gauche $\to$ droite `#16181C` + filet `#C98A54` sur `f244–f251` (`SHOT_04B`), écran plein `#16181C` à `f251` et `f252`, puis ouverture continue gauche $\to$ droite `f252–f259` découvrant `SHOT_05`.
5. **Noms de fichiers et compatibilité FFmpeg :**
   - `SHOT_<ID>_f<global:03d>.png`, `SHOT_<ID>_2d_f<global:03d>.png`, `SHOT_<ID>_mask_f<global:03d>.png`, tous normalisés en `RGBA` côté 2D pour éviter toute rupture de flux `concat`.
   - Particularité `EEVEE` préviz sur `SHOT_05` : le plan `Shadow_Floor` est volontairement visible en `RGB` (`is_shadow_catcher = False`), comme prévu dans le preset ; sous `Cycles 1080p` (`SHOT_05_f252..f311`), le basculement automatique en `RGBA` + `is_shadow_catcher = True` assure une intégration sans couture sur `#EAE4DC`.
