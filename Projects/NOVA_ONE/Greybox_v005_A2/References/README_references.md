# Références et Environnement — MISSION 05 : NOVA ONE A2 v2 (Greybox_v005_A2)

## 1. Sources en lecture seule (préservées sans modification)

| Rôle | Fichier source | Statut de préservation |
|---|---|---|
| Spécification interface canule / embout Option B | `Projects/NOVA_ONE/References/Earbuds_Conception/NOVA_ONE_A2_v2_Nozzle_Tip_Interface_Design_Spec.md` | Lecture seule |
| Audit de cohérence final A2 v2 | `Projects/NOVA_ONE/References/Earbuds_Conception/NOVA_ONE_A2_v2_Final_Consistency_Audit.md` | Lecture seule |
| Arbitrage final Option B vs Option C | `Projects/NOVA_ONE/References/Earbuds_Conception/NOVA_ONE_A2_v2_Final_Nozzle_Tip_Arbitration.md` | Lecture seule |
| Étude mécanique d'interface | `Projects/NOVA_ONE/References/Earbuds_Conception/NOVA_ONE_A2_v2_Nozzle_Tip_Interface_Study.md` | Lecture seule |
| Référence visuelle 4 vues A2 | `Projects/NOVA_ONE/References/Earbuds_Conception/Proposal_A2_4views.png` | Lecture seule |
| Comparatif visuel A1 / A2 (micro-évent arrière A1) | `Projects/NOVA_ONE/References/Earbuds_Conception/NOVA_ONE_Earbuds_A1_A2_Comparison_Board.png` | Lecture seule |
| Scène boîtier référence Étape 1 | `Projects/NOVA_ONE/Greybox_v004/Blender/NOVA_ONE_Greybox_v004_step1.blend` | Lecture seule |

---

## 2. Paramètres de scène et conventions d'unités

- **Système d'unités :** `METRIC`
- **Scale Length :** `1.0`
- **Unité de travail interne Blender :** mètres (`1 BU = 1000 mm`)
- **Unité d'affichage dimensionnel :** `MILLIMETERS` (`mm`)
- **Échelles d'objets :** strictement `(1.0, 1.0, 1.0)` avec déterminant `+1.0` sur tous les composants.
- **Symétrie :** miroir géométrique réel `X -> -X` (inversion des sommets et de l'ordre des boucles de faces + recalcul des normales vers l'extérieur, sans échelle négative).
- **Matériaux :** strictement Greybox neutre (aucun LookDev, aucune texture finale, aucun branding).

---

## 3. Environnement matériel et logiciel vérifié

- **Machine de référence :** MacBook Air Apple M1, 8 Go de mémoire unifiée (macOS).
- **Blender :** `5.1.0` (`/Applications/Blender.app/Contents/MacOS/Blender`, commit `adfe2921d5f3`, build 2026-03-17).
- **Python embarqué Blender :** `3.13.9` avec `numpy 2.3.4`, `bmesh`, `mathutils.bvhtree.BVHTree`, `mathutils.geometry.closest_point_on_tri`.
- **Python système (planche de comparaison) :** `python3` avec `Pillow 13.0.0`.
- **Moteur de rendu :** `CYCLES` (GPU `METAL` Apple M1, 40 samples adaptatifs, sans denoising, `max_bounces = 4`).

---

## 4. Versions des scripts et commandes de reproduction

### Scripts du projet (`Projects/NOVA_ONE/Greybox_v005_A2/Scripts/`)
1. `a2_v2_geometry.py` (`v1.0.0`) — Reconstruction paramétrique des corps A2 v2 (`R`/`L`), double facette externe subtile, micro-évent horizontal A1, canule Option B / configuration B1 et embout `TIP_FREE`.
2. `a2_v2_audit.py` (`v1.0.0`) — Audits géométriques triangle-à-triangle, auto-intersections, métrologie B1 & `TIP_FREE`, audits A à F et certification cinématique/extraction continue.
3. `a2_v2_render.py` (`v1.0.0`) — Matériaux Greybox neutres, éclairage studio et génération des 14 vues de contrôle (`PERSP` et `ORTHO`).
4. `run_mission05_greybox_v005_a2.py` (`v1.0.0`) — Orchestrateur principal chargeant le boîtier Stage 1, générant la scène `.blend`, l'audit JSON, les rendus et le journal.
5. `make_comparison_sheet.py` (`v1.0.0`) — Assemblage de la planche de comparaison multi-vues (`Renders/NOVA_ONE_Greybox_v005_A2_Comparison_Sheet.png`).

### Commandes exactes d'exécution (depuis la racine du workspace)
```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python "Projects/NOVA_ONE/Greybox_v005_A2/Scripts/run_mission05_greybox_v005_a2.py"
python3 "Projects/NOVA_ONE/Greybox_v005_A2/Scripts/make_comparison_sheet.py"
```
