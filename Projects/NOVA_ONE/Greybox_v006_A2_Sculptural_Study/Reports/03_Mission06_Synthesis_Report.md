# Rapport de Synthèse — Mission 06 : NOVA ONE A2 Sculptural Refinement

- **Date :** 2026-12-01
- **Statut global :** **ÉTUDE COMPARATIVE PRÊTE POUR DÉCISION UTILISATEUR** — **Aucune variante n'est sélectionnée ou approuvée esthétiquement par l'agent.**
- **Espace de travail indépendant :** `Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/`

---

## 1. Positionnement objectif des trois propositions (cotes nominales identiques)

Les trois variantes conservent strictement la hauteur `31,00 mm`, la tête `12,80 × 15,00 × 14,00 mm`, `Origin_R_world = (+23,50 ; +0,50 ; +9,50) mm`, la canule Option B / B1 (`Ø 4,50 / Ø 4,90 mm`, `L = 3,60 mm`, sans épaulement `Ø 5,30 mm`), le micro-évent A1 isolé localement et l'embout `TIP_FREE` (`Ø 11,20 / Ø 5,80 / Ø 4,10 mm`, `L = 7,30 mm`) à dôme G1 corrigé (`alpha = 30,0°`, écart discret `9,454°` vs `67,25°` en v005).

1. **Variante A — Organic Flow**
   - **Lecture sculpturale :** Priorité à la fluidité organique. Double facette très subtile (`4,5°`), arête centrale très large (`1,35 / 0,90 mm`), transition tête-tige la plus ouverte (`6,601°` max sur le cou pur) et galbe de tige plus doux (`camber = -0,35 mm`).
   - **Compromis observé :** Volume minimal (`2043,16 mm³`) et jeu boîtier maximal (`2,0622 mm` sur `Lid_Liner`), mais facette architecturale discrète sous éclairage neutre (`7,741°` transverse max).
   - **Planche :** [`Variant_A_12views_Sheet.png`](../Renders/Variant_A_12views_Sheet.png) · **Scène :** [`NOVA_ONE_v006_Variant_A.blend`](../Blender/NOVA_ONE_v006_Variant_A.blend)

2. **Variante B — Balanced A2**
   - **Lecture sculpturale :** Équilibre 80 % organique / 20 % architectural. Transition tête-tige en courbe en S fluide (`9,432°` max sur le cou pur) associée à une double facette `8,5°` lisible sans arête vive (`r_ridge = 0,45 / 0,34 mm`, dièdre transversal max `21,351°`).
   - **Compromis observé :** Jeu boîtier intermédiaire (`1,9864 mm` sur `Lid_Liner`, `d_eff = 1,8641 mm`), silhouette de profil équilibrée entre douceur et tension.
   - **Planche :** [`Variant_B_12views_Sheet.png`](../Renders/Variant_B_12views_Sheet.png) · **Scène :** [`NOVA_ONE_v006_Variant_B.blend`](../Blender/NOVA_ONE_v006_Variant_B.blend)

3. **Variante C — Architectural A2**
   - **Lecture sculpturale :** Surfaces plus tendues (`p_stem = 3,25 / p_head = 2,85`), double facette `12,5°` nette à crête adoucie serrée (`r_ridge = 0,22 / 0,18 mm`, `shoulder_inset = 0,32 mm`), lecture technique marquée en vue de dessus (`05_ortho_top`) et 3/4 (`01`).
   - **Compromis observé :** Jeu boîtier le plus serré des trois (`1,9147 mm` sur `Lid_Liner`, `d_eff = 1,7924 mm`, toujours sans collision), transition tête-tige plus nerveuse (`14,547°` max sur le cou pur).
   - **Planche :** [`Variant_C_12views_Sheet.png`](../Renders/Variant_C_12views_Sheet.png) · **Scène :** [`NOVA_ONE_v006_Variant_C.blend`](../Blender/NOVA_ONE_v006_Variant_C.blend)

---

## 2. Correctifs communs vérifiés par rapport à v005

- **Bande horizontale `Z = 24 mm` éliminée :** passage de `8,96°–9,62°` (v005) à `2,295°` (A), `1,988°` (B) et `1,796°` (C) — toutes `< 3°`, sans anneaux serrés globaux.
- **Pincement tête-tige résolu :** passage de `40,88°` (v005) à `6,601°` (A), `9,432°` (B), `14,547°` (C) sur la jonction cou (`Z ∈ [13,0 ; 18,8]`). L'arête à `21,7°–23,7°` à `Z = 20,16–20,18 mm` correspond au raccord local du collet nozzle documenté en section 3 du [rapport d'audit comparatif](./02_Comparative_Audit_Report_ABC.md).
- **Intégration collerette nozzle B1 :** bossage organique local (`87–94` sommets relevés selon variante, `max_s = 0,12 mm`) sans modifier ni la canule B1 ni son point/axe d'émergence, et sans épaulement arrière `Ø 5,30 mm`.
- **`TIP_FREE` G1 corrigé :** courbe de Bézier cubique tangente à `30,0°` au tore de nez (`9,454°` d'écart discret à `n_tor = 8`, contre `67,25°` en v005), cotes nominales préservées, aucun `TIP_ASSEMBLED` inventé.
- **Intégrité et cinématique :** `0` non-manifold, `0` auto-intersection, `1` îlot connexe par objet, symétrie L/R `0,0 mm` Hausdorff, `0` collision sur le balayage couvercle `0° → -95°` et l'extraction verticale `+Z` (`0 → 45 mm`).

---

## 3. Statuts de validation et limites de périmètre

| Domaine | Statut | Observation exacte |
|---|---|---|
| Préservation v004 / v005 / References | **CONFORME** | Aucun fichier antérieur modifié |
| Cotes nominales, cinématique boîtier & symétrie L/R | **VALIDÉ TECHNIQUEMENT** | Audits A–F complets pour A, B et C |
| Comportement silicone (`TIP_FREE` montage/déformation) | **NON CERTIFIÉ** | Aucune simulation FEA ni modèle `TIP_ASSEMBLED` réalisé |
| Choix esthétique A / B / C | **NON VALIDÉ (EN ATTENTE HUMAINE)** | L'agent ne sélectionne aucune variante |
| LookDev / Étape 3 (logements moulés) / Animation | **NON EXÉCUTÉ (HORS PÉRIMÈTRE)** | Respect strict des exclusions Mission 06 |

---

## 4. Inventaire complet des livrables (`Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/`)

- **Planche comparative principale :** [`Renders/NOVA_ONE_A2_v006_ABC_Comparison_Board.png`](../Renders/NOVA_ONE_A2_v006_ABC_Comparison_Board.png)
- **Planches 12 vues par variante :** `Variant_A_12views_Sheet.png`, `Variant_B_12views_Sheet.png`, `Variant_C_12views_Sheet.png` + `12` rendus neutres individuels par variante (`Renders/Variant_{A,B,C}/01_three_quarter_ext.png` à `12_wireframe.png`)
- **Scènes Blender 5.1.0 :** `Blender/NOVA_ONE_v006_Variant_{A,B,C}.blend`
- **Rapports :**
  - [`Reports/01_Technical_Diagnostic_v005.md`](./01_Technical_Diagnostic_v005.md)
  - [`Reports/02_Comparative_Audit_Report_ABC.md`](./02_Comparative_Audit_Report_ABC.md)
  - [`Reports/03_Mission06_Synthesis_Report.md`](./03_Mission06_Synthesis_Report.md)
  - `Reports/audit_Variant_{A,B,C}.json`
- **Scripts reproductibles (`Scripts/`) :**
  - `v006_diagnostic_v005.py`, `v006_sculptural_geometry.py` (`v1.0.0`), `v006_audit.py`, `v006_render.py`, `run_v006_variant.py` (`v1.0.0`), `make_v006_boards.py` (`v1.0.0`)
  - Commande variante : `/Applications/Blender.app/Contents/MacOS/Blender -b --python "Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Scripts/run_v006_variant.py" -- --variant <A|B|C>`
  - Commande planches : `python3 "Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Scripts/make_v006_boards.py"`
- **Journaux :** `Logs/v006_Variant_{A,B,C}.log`

---

## 5. Guide de lecture pour la décision utilisateur

Pour choisir directement sur [`NOVA_ONE_A2_v006_ABC_Comparison_Board.png`](../Renders/NOVA_ONE_A2_v006_ABC_Comparison_Board.png) :
1. **Ligne `Trois-quarts extérieur` & `Gros plan double facette` :** comparer la lisibilité de l'arête centrale A2 et des deux facettes externes entre **A** (organique quasi continu), **B** (facette présente à crête progressive) et **C** (plans tendus et arête définie).
2. **Ligne `Vue de dessus +Z` :** comparer l'enveloppe angulaire de la tête (elliptique douce en **A**, semi-facettée en **B**, trapézoïdale adoucie en **C**).
3. **Ligne `Vue de face [ORTHO]` & `Gros plan tête / tige` :** comparer la fluidité du cou interne et le galbe externe de la tige.
4. **Prochaine action attendue :** confirmer **Variante A**, **Variante B**, **Variante C**, ou spécifier un ajustement hybride avant toute reconstruction finale Greybox v006.
