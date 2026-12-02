# Inventaire Complet des Fichiers et Reproductibilité — Mission 07 (`Greybox_v007_A2_Balanced_B`)

- **Racine projet :** `Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/`
- **Date :** 2026-12-01

---

## 1. Commandes de reproduction autonomes

Aucune dépendance vers `Greybox_v006_A2_Sculptural_Study/Scripts/` ou vers des chemins temporaires. Seul le boîtier Stage 1 `Projects/NOVA_ONE/Greybox_v004/Blender/NOVA_ONE_Greybox_v004_step1.blend` est lu en entrée (lecture seule) pour reconstruire la scène v007 autonome :

```bash
# 1. Reconstruction Blender, sauvegarde autonome, audit complet A–F + V1–V3 et 16 rendus Greybox
/Applications/Blender.app/Contents/MacOS/Blender -b \
  --python "Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Scripts/run_v007_freeze.py"

# 2. Génération des 3 diagrammes techniques V1/V2/V3 et de la planche finale 16 vues
python3 "Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Scripts/v007_diagnostics_plots.py"
```

---

## 2. Inventaire complet des fichiers produits

| Dossier / Fichier | Taille (octets) | Rôle exact |
|---|---:|---|
| `Blender/NOVA_ONE_v007_A2_Balanced_B.blend` | `849 825` | Scène Blender 5.1.0 finale figée, autonome, couvercle à `0°` (`18` objets, `0` dépendance externe) |
| `Blender/NOVA_ONE_v007_A2_Balanced_B.blend1` | `856 763` | Sauvegarde automatique Blender issue du passage précédant le correctif collet |
| `References/NOVA_ONE_v006_Variant_B_source.blend` | `684 915` | Copie de sauvegarde figée de la scène v006 Variante B retenue (lecture seule) |
| `Scripts/v007_geometry.py` | `38 425` | Générateur géométrique autonome Variante B (`v1.0.0`) : corps B, canule B1, `TIP_FREE` G1 raffiné |
| `Scripts/v007_audit.py` | `56 981` | Moteur d'audit exact A–F + vérifications V1/V2/V3 + matrice de statuts (`v1.0.0`) |
| `Scripts/v007_render.py` | `16 774` | Moteur de rendu Greybox neutre Cycles Metal 16 vues (`960×600`, `48` échantillons) (`v1.0.0`) |
| `Scripts/run_v007_freeze.py` | `8 620` | Orchestrateur complet build → sauvegarde → audit → rendus → log (`v1.0.0`) |
| `Scripts/v007_diagnostics_plots.py` | `25 566` | Générateur `PIL/NumPy` des 3 diagrammes V1–V3 et de la planche finale 16 vues (`v1.0.0`) |
| `Reports/audit_v007_Balanced_B.json` | `86 499` | Export JSON complet des métriques, maillages, V1/V2/V3 et Audits A–F |
| `Reports/01_Technical_Validation_Report_v007.md` | — | Rapport technique détaillé V1, V2, V3, Audits A–F et tableau avant/après |
| `Reports/02_Mission07_Synthesis_and_Freeze_Report.md` | — | Rapport de synthèse et freeze (observations / calculs / hypothèses / non-certifiés) |
| `Reports/03_File_Inventory_v007.md` | — | Présent inventaire et commandes de reproduction |
| `Logs/v007_Balanced_B.log` | `2 199` | Journal d'exécution Blender (`total = 133,132 s`, `Peak RSS = 941,69 MB`) |
| `Renders/01_three_quarter_ext.png` | `688 069` | Vue 1 : Trois-quarts extérieur (`PERSP 85 mm`) |
| `Renders/02_ortho_front.png` | `620 035` | Vue 2 : Face orthographique (`ORTHO R+L`) |
| `Renders/03_ortho_profile.png` | `595 760` | Vue 3 : Profil externe `+X` (`ORTHO`) |
| `Renders/04_ortho_rear.png` | `600 274` | Vue 4 : Vue arrière `+Y` (`ORTHO R+L`) |
| `Renders/05_ortho_top.png` | `605 884` | Vue 5 : Vue supérieure `+Z` (`ORTHO`) |
| `Renders/06_ortho_bottom.png` | `600 427` | Vue 6 : Vue inférieure `-Z` (`ORTHO`) |
| `Renders/07_inner_ear_side.png` | `574 338` | Vue 7 : Vue intérieure côté oreille `-X` (`ORTHO`) |
| `Renders/08_closeup_head_stem.png` | `716 585` | Vue 8 : Gros plan transition tête-tige (`PERSP`) |
| `Renders/09_closeup_double_facet.png` | `721 639` | Vue 9 : Gros plan double facette `8,5°` (`PERSP`) |
| `Renders/10_closeup_microvent.png` | `640 291` | Vue 10 : Gros plan micro-évent A1 (`PERSP`) |
| `Renders/11_closeup_nozzle_b1.png` | `625 374` | Vue 11 : Gros plan canule B1 + collet organique (`ORTHO`) |
| `Renders/12_section_tip_free.png` | `703 364` | Vue 12 : Coupe axiale `TIP_FREE` G1 / canule B1 (`ORTHO`) |
| `Renders/13_wireframe.png` | `741 702` | Vue 13 : Wireframe quads réels (`PERSP`) |
| `Renders/14_case_open_earbuds.png` | `780 919` | Vue 14 : Écouteurs dans boîtier ouvert à `-95°` (`PERSP`) |
| `Renders/15_case_closed.png` | `751 944` | Vue 15 : Boîtier fermé à `0°` (`PERSP`) |
| `Renders/16_section_clearances.png` | `780 618` | Vue 16 : Coupe frontale des jeux et dégagements à `0°` (`ORTHO`) |
| `Renders/Diag_V1_TIP_FREE_Continuity.png` | `218 990` | Diagramme technique V1 (coupe `TIP_FREE`, G0/G1/G2, `9,454° → 3,474°`) |
| `Renders/Diag_V2_DoubleFacet_Section_Normals.png` | `234 759` | Diagramme technique V2 (coupes `Z=24 / 16,5`, normales, `8,5°` vs `21,351°`) |
| `Renders/Diag_V3_Nozzle_B1_Collar_Zones.png` | `206 160` | Diagramme technique V3 (séparation collet / B1 / interférence alésage) |
| `Renders/NOVA_ONE_v007_A2_Balanced_B_Final_Board.png` | `2 638 128` | Planche contact finale regroupant les `16` vues Greybox neutres |

---

## 3. Contrôle de non-régression des versions antérieures

Vérifié après la dernière exécution :
- `Projects/NOVA_ONE/Greybox_v004/` (`Dec 1 16:31`, `NOVA_ONE_Greybox_v004_step1.blend` `Dec 1 16:39`) : **intact**.
- `Projects/NOVA_ONE/Greybox_v005_A2/` (`Dec 1 18:27`) : **intact**.
- `Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/` (`Dec 1 21:07`, `NOVA_ONE_v006_Variant_B.blend` `Dec 1 21:26`) : **intact**.
- `Projects/NOVA_ONE/References/` (`Dec 1 16:56`) : **intact**.
