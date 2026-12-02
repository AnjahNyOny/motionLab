# Rapport de Synthèse et Geometry Freeze — Mission 07 : NOVA ONE A2 Balanced B

- **Date :** 2026-12-01
- **Base esthétique officielle :** **Variante B — Balanced A2** (arbitrage humain Mission 06)
- **Statut de sortie :**
  > **`GREYBOX A2 BALANCED B — TECHNICALLY VALIDATED, PENDING FINAL HUMAN APPROVAL`**

---

## 1. Distinction stricte : Observations visuelles · Mesures calculées · Hypothèses

### A. Observations visuelles directes (inspection réelle des rendus)

Inspectés directement sur [`NOVA_ONE_v007_A2_Balanced_B_Final_Board.png`](../Renders/NOVA_ONE_v007_A2_Balanced_B_Final_Board.png), les diagrammes [`Diag_V1`](../Renders/Diag_V1_TIP_FREE_Continuity.png)–[`Diag_V3`](../Renders/Diag_V3_Nozzle_B1_Collar_Zones.png) et les vues individuelles [`07_inner_ear_side.png`](../Renders/07_inner_ear_side.png), [`12_section_tip_free.png`](../Renders/12_section_tip_free.png), [`14_case_open_earbuds.png`](../Renders/14_case_open_earbuds.png), [`15_case_closed.png`](../Renders/15_case_closed.png), [`16_section_clearances.png`](../Renders/16_section_clearances.png) :
- La silhouette de la variante B en argile neutre présente un dégradé continu tête-tige sans pincement sec (`02`, `07`, `08`) et sans bande horizontale parasite en pleine face externe (`01`, `03`, `09`).
- La double facette externe avec crête centrale adoucie est lisible sous l'éclairage rasant en trois-quarts (`01`), vue supérieure (`05`) et gros plan (`09`), sans aspect facetté brutal.
- La vue intérieure `-X` (`07`) et le gros plan canule (`11`) montrent une assise conque propre et une collerette organique discrète à la racine de la canule B1 sans épaulement arrière `Ø 5,30 mm`.
- Le micro-évent horizontal A1 est isolé localement sur la face arrière `+Y` (`04`, `10`) sans marquer les profils (`03`, `07`).
- La coupe `TIP_FREE / B1` (`12`) montre un nez lisse sans marche au raccord du tore et un recouvrement limité à l'alésage central, sans contact avec les flancs ni le fond du boîtier en coupe fermée (`16`).
- L'acceptabilité esthétique globale et l'ergonomie ressentie relèvent uniquement de l'examen visuel humain et ne sont **pas** déclarées approuvées par l'agent.

### B. Mesures calculées sur maillages finaux (`audit_v007_Balanced_B.json`)

- **Enveloppes et B1 :** `Body` = `12,8000 × 15,0000 × 31,0000 mm` ; `Nozzle` B1 = `Ø 4,5000 / Ø 4,9000 mm`, rampes `45,000° / 30,009°`, `L_exposée = 3,6000 mm` (sans `Ø 5,30 mm`) ; `TIP_FREE` = `Ø 11,2000 × 7,3000 mm`, `Ø_bore = 4,1000 mm`.
- **Continuité V1 (`TIP_FREE`) :** raccord $P_{\text{join}} = (8,253109\text{ ; }2,575000)\text{ mm}$ analytiquement **G0 et G1 exacts** ($\Delta\theta_{\text{analytique}} = 0,000000^\circ$, $\text{non G2}$ : $\kappa_{\text{tor}} = -2,8571$ vs $\kappa_{\text{dome}} = -0,1520\text{ mm}^{-1}$). Le chiffre `9,454°` de v006 correspondait à l'erreur polygonale à `n_tor=8, n_dome=16`, ramenée à **`3,474°`** en v007 (`n_tor=24, n_dome=32`) à cotes inchangées.
- **Décomposition V2 (double facette) :** `8,5°` = demi-angle nominal plan/YZ (`17,0°` théorique, `16,539°` mesuré à `Z=24`, crête `Y=0` = `8,975°`) ; `21,351°` = arête latérale périphérique bouclier/flanc en `(X=-0,408 ; Y=±2,703 ; Z=16,125 mm)`.
- **Audits A–F :** `0` non-manifold, `0` face dégénérée, `0` auto-intersection sur les 6 objets écouteurs ; `0` collision et `0` intervalle non certifié sur `0° → -95°` (`min_eff = 1,8641 mm` sur `Lid_Liner ↔ Body`) et sur `+Z` `0 → 45 mm` (`min = 3,6424 mm`) ; symétrie Hausdorff `L ↔ R = 0,0 mm`, `scale = (1,1,1)`, `det = +1,0`.

### C. Hypothèses et limites explicites de la validation

- Les analyses supposent des corps **rigides** aux coordonnées nominales de conception.
- **Éléments `NON CERTIFIÉ` :**
  1. Comportement élastomère du silicone (`TIP_FREE`) au montage sur la canule B1, effort de rétention, flambage et étanchéité acoustique (aucune FEA ni `TIP_ASSEMBLED`).
  2. Tolérances de fabrication / moulage par injection et jeu de charnière réel.
  3. Validation esthétique humaine finale de la scène figée.
- **Éléments `NON APPLICABLE` (non démarrés conformément au périmètre) :** LookDev / matériaux finaux / textures / logos, Étape 3 (logements moulés internes du boîtier), animation.

---

## 2. Préservation et autonomie

- `Greybox_v004/`, `Greybox_v005_A2/`, `Greybox_v006_A2_Sculptural_Study/` (y compris les variantes A et C) et `References/` sont restés strictement intacts.
- La scène finale [`NOVA_ONE_v007_A2_Balanced_B.blend`](../Blender/NOVA_ONE_v007_A2_Balanced_B.blend) est autonome (`external_libraries_count = 0`, `external_images_count = 0`, couvercle à `0,0°`, coupes booléennes exécutées uniquement en mémoire lors du rendu).
