# Revue Artistique & Dossier d'Arbitrage Humain — Mission 13A-R3

**Date :** 2026-12-02  
**Base documentaire :** [`Mission_13A_R2_Prototype_Report.md`](./Mission_13A_R2_Prototype_Report.md) · [`08_Artistic_Correction_Plan.md`](../Mission_13A_Production_Preparation/08_Artistic_Correction_Plan.md) · [`06_Validated_Art_Direction_C_Revised.md`](../../Preproduction/Mission_09_Art_Direction/06_Validated_Art_Direction_C_Revised.md)  
**Preuves visuelles examinées :** [`Board_A1`](./Boards/Board_A1_Transition_SHOT04B_to_SHOT05.png) · [`Board_A2`](./Boards/Board_A2_Transition_SHOT02_to_SHOT03.png) · [`Board_B`](./Boards/Board_B_SHOT04B_DoF_Comparison_1080p.png) · [`Board_C1`](./Boards/Board_C1_SHOT01_Awakening_Comparison.png) · [`Board_C2`](./Boards/Board_C2_SHOT02_MetallicSweep_Comparison.png) · [`Board_C3`](./Boards/Board_C3_SHOT03_SHOT05_Lighting_Comparison_1080p.png) · [`Board_D`](./Boards/Board_D_Waves_System_EEVEE_vs_Cycles.png) · [`Proto_A1_SplitWipe_BeforeAfter_540p.mp4`](./Videos/Proto_A1_SplitWipe_BeforeAfter_540p.mp4) · [`Proto_A2_ApertureReveal_BeforeAfter_540p.mp4`](./Videos/Proto_A2_ApertureReveal_BeforeAfter_540p.mp4)  
**Protection stricte :** aucune scène de production (`*_prod.blend`), aucun matériau LookDev v2, aucun preset maître, ni `LAB_STATUS.md` / `Journal v0.8` n'a été modifié. Aucun rendu complet des `312` frames n'est lancé.

---

## 1. Synthèse des résultats & séparation des niveaux de décision

Les prototypes isolés de la Mission 13A-R2 ont permis de trancher techniquement chaque piste de correction et d'isoler exactement les choix qui relèvent encore d'une **validation artistique humaine** :

| Axe | Validation technique (`VALIDÉ` / `TESTÉ` / `REJETÉ`) | Recommandation artistique (`PROPOSÉ`) | Décision humaine obligatoire (`DÉCISION HUMAINE REQUISE`) |
|---|---|---|---|
| **A1 — *Direct Split-Wipe* (`SHOT_04B → SHOT_05`)** | **`VALIDÉ`** (`0` frame noire, pic noir réduit de `99,58 %` à `1,44 %`, `0` horizon `EEVEE`). | Adopter le *Direct Split-Wipe* (`f247–f256`, lame `#16181C` + filet `#C98A54`). | Approuver l'adoption de A1 en remplacement du rideau bloquant. |
| **A2 — *Acoustic Aperture Reveal* (`SHOT_02 → SHOT_03`)** | **`TESTÉ`** (saut `f119→f120` réduit de `+210,51` à `+160,73`, rayon raccordé à `0,165 H` derrière le produit). | Adopter l'ouverture radiale douce (`f120–f123`) au lieu du flash plein cadre. | Arbitrer *Acoustic Aperture Reveal* vs cut franc classique. |
| **Fond sombre `RGBA` (`SHOT_01` & `SHOT_02`)** | **`TESTÉ`** (`#16181C` sRGB `lum = 23,7` vs rendu `AgX` `lum = 3..5` ; `f000` corps médian `12,2`). | Calibrer le fond de compositing sur un anthracite très profond **`#0B0C0F`** `(11, 12, 15)` (ou rehausser la rim `f000` sur `#16181C`). | Arbitrer `#16181C` exact (DA littérale) vs `#0B0C0F` (profondeur `AgX`). |
| **B — DoF `SHOT_04B` (`f/2.8` vs `f/6.3` vs `f/9.0`)** | **`VALIDÉ`** (`Lap` tête avant : `12,74 → 18,90` à `f/6.3`, `23,97` à `f/9.0` ; bokeh arrière préservé, temps `11,3–11,7 s/f`). | Retenir **`f/9.0`** (ou `f/8.0`) pour une double facette avant nette et sculpturale. | Arbitrer **`f/6.3`** (bokeh plus doux) vs **`f/9.0`** (netteté avant complète). |
| **C1 — `SHOT_01` Éveil `Rim → Key`** | **`VALIDÉ`** (`Cycles 1080p f000` lisible à `lum = 25,17`, `f042` sans surexposition). | Adopter l'éveil 2 temps (avec légère hausse rim initiale à `0,055–0,065 W` si `#16181C` conservé). | Confirmer le rythme progressif d'ouverture. |
| **C2 — `SHOT_02` Sweep & embout silicone** | **`TESTÉ`** (`L_Strip_Sweep 34°` préserve le satiné, mais embout `lum_mean = 229,9` vs `151,0` réf.). | **Corriger d'abord par la lumière** (drapeau/masque doux sur l'embout ou retour `L_Soft_Fill 0,045` + angle sweep) sans toucher au matériau partagé. | Arbitrer : correction lumière locale `SHOT_02` seule vs assombrissement global `DA_Smoked_Silicone_v2`. |
| **C3 — `World Strength` (`SHOT_03`, `05`) & `NegFill`** | **`VALIDÉ`** sur `SHOT_03` (`w=0,62`/`0,52`) et `NegFill_Right 180 mm` (`SHOT_05`) ; **`REJETÉ`** sur `Shadow_Floor 380 mm`. | Retenir **`world_strength = 0,62`** homogène sur `SHOT_03` & `05`, `NegFill 180 mm`, et `Shadow_Floor 1200 mm` + masque alpha doux sous `NOVA ONE.`. | Arbitrer `w = 0,62` vs `0,52` (`SHOT_03`) et `0,62` vs `0,72` (`SHOT_05`), et approuver le masque alpha sur `Shadow_Floor 1200 mm`. |
| **D — Ondes 2D (`D1_sober` vs `D2_warm`)** | **`VALIDÉ`** (`0 px` devant produit sur `5/5` plans, `bg_max_err = 0`, déphasage `+5 f`, `0` horizon `EEVEE`). | Adopter **`D1_sober`** (`#C98A54` + `#B5ABA0` / `#7A726A`). | Arbitrer **`D1_sober`** (neutre architectural) vs **`D2_warm`** (cuivre adouci). |

---

## 2. Comparaisons visuelles dans le contexte temporel (`0,00 s → 13,00 s`)

### Séquence 1 · `0,00–2,50 s` (`SHOT_01` · `f000–f059`) — *Éveil silencieux*
- **Comparaison visuelle ([`Board_C1`](./Boards/Board_C1_SHOT01_Awakening_Comparison.png)) :** en référence M13A, `SHOT_01` s'ouvre dès `f000` avec un corps métallique déjà fortement éclairé (`mean_lum = 12,92` en Cycles) puis sature le haut de la tête à `f042`. Le prototype `C1` installe à `f000` une pure silhouette sculptée par un liseré cuivre fin (`L_Profile_Rim 0,042 W`), avant de déployer progressivement le volume satiné entre `f006` et `f026` et d'offrir un modelé riche et non brûlé à `f042`.
- **Point critique mesuré (interaction fond sombre) :** dans le rendu `Cycles 1080p` de référence (`RGB`), le monde `#16181C` (`strength = 0,55`) sous `AgX - Medium High Contrast` descend à `(3, 4, 5)` (`lum ~3,8`). Dans le prototype `RGBA`, le corps de l'écouteur à `f000` présente une luminance médiane de **`12,2`** (`p10 = 4,0`). Composité sur `#16181C` littéral `(22, 24, 28)` (`lum = 23,7`), le flanc sombre de l'écouteur devient **plus noir que le fond** (`12,2 < 23,7`), créant un léger effet de silhouette découpée en négatif à `f000`. Sur un fond `#0B0C0F` `(11, 12, 15)` calibré `AgX`, ce basculement disparaît totalement.

### Séquence 2 · `2,50–5,00 s` (`SHOT_02` · `f060–f119`) — *Sculpture de la double facette*
- **Comparaison visuelle ([`Board_C2`](./Boards/Board_C2_SHOT02_MetallicSweep_Comparison.png)) :** le resserrement de `L_Strip_Sweep` à `34°` préserve un reflet satiné organique le long de la double facette sans aspect plastique ni chromé.
- **Point critique mesuré (embout silicone) :** les mesures ROI sur les rendus `Cycles 1080p` montrent un écart inattendu entre les plans :
  - `SHOT_02 Ref f090` : `lum_mean = 151,0` (`p90 = 231,1`, `max = 236,0`)
  - **`SHOT_02 Proto f090`** : **`lum_mean = 229,9`** (`p90 = 238,0`, `max = 241,0`) — l'embout silicone apparaît quasi blanc ! *Cause :* l'orientation de `L_Strip_Sweep` (`34°` à `x = 0` à `f090`) vise directement la face frontale de l'embout `R_Tip` (`x = +6..+12 mm`) avec `0,27 W`, et la baisse de `L_Soft_Fill` augmente le contraste local.
  - Comparaison sur plans clairs : `SHOT_03` (`154,6`), `SHOT_05` (`174,6`), `SHOT_04B` (`191,7`) — le silicone gris fumé y reste lisiblement gris moyen et ne blanchit pas comme sur `SHOT_02`.

### Séquence 3 · `5,00–8,00 s` (`SHOT_02 → SHOT_03` · `f120–f191`) — *Match Cut #1 & Clarté stéréo*
- **Transition `f116–f124` ([`Board_A2`](./Boards/Board_A2_Transition_SHOT02_to_SHOT03.png) & [`Proto_A2`](./Videos/Proto_A2_ApertureReveal_BeforeAfter_540p.mp4)) :** dans M13A, la coupe `f119 → f120` inflige un flash plein écran de `+210,51` points de luminance. Avec *Acoustic Aperture Reveal*, le cercle cuivre à `f119` (`r = 0,165 H`, désormais derrière le produit) amorce à `f120` l'expansion circulaire de `#EAE4DC` (`+160,73` au centre à `f120`, plein écran atteint à `f123` en `125 ms`), reliant visuellement la forme géométrique au transitoire sec #1.
- **Éclairage & Ondes `SHOT_03` ([`Board_C3`](./Boards/Board_C3_SHOT03_SHOT05_Lighting_Comparison_1080p.png) & [`Board_D`](./Boards/Board_D_Waves_System_EEVEE_vs_Cycles.png)) :** à `w = 0,62` (+ `L_Spec_Strip`), le titane se détache franchement sur `#EAE4DC` avec des reflets verticaux propres sur la double facette tout en gardant un silicone gris fumé équilibré (`lum_mean = 154,6`). À `w = 0,52`, les flancs s'assombrissent légèrement davantage (`SHOT_03` gagne en drame mais s'éloigne un peu de la clarté high-key de `SHOT_04B`). Les ondes déphasées (`+5 f`) apportent une respiration acoustique nette derrière le duo (`0` chevauchement).

### Séquence 4 · `8,00–10,50 s` (`SHOT_04B` · `f192–f251`) — *Rack focus cinématique*
- **Comparaison DoF ([`Board_B`](./Boards/Board_B_SHOT04B_DoF_Comparison_1080p.png)) :** le passage de `f/2.8` (`0,25 mm` de DoF) à `f/6.3` ou `f/9.0` transforme radicalement la lisibilité du plan :
  - À `f/2.8` (`Ref` comme `Proto`), le zoom `2,5×` sur la tête avant montre un métal flou et un bruit de bokeh granuleux sur l'embout arrière.
  - À **`f/6.3`** (`Lap_tête = 18,90`), la forme de la tête avant devient lisible tout en conservant un flou d'arrière-plan très prononcé (`Lap_arrière = 17,29`), au prix d'une légère douceur résiduelle sur l'arête externe de la double facette.
  - À **`f/9.0`** (`Lap_tête = 23,97`, `Lap_embout = 37,53`), l'ensemble de l'écouteur avant — tête, collet, silicone et double facette avec son micro-grain — devient **parfaitement net**, tandis que l'écouteur arrière (`Lap_arrière = 13,80`) reste clairement flou et hiérarchisé.
- **Sortie `f247–f256` ([`Board_A1`](./Boards/Board_A1_Transition_SHOT04B_to_SHOT05.png) & [`Proto_A1`](./Videos/Proto_A1_SplitWipe_BeforeAfter_540p.mp4)) :** le *Direct Split-Wipe* balaie continûment l'image sans aucune frame noire (`max_dark = 1,44 %` contre `99,58 %`), gardant le regard ancré sur les produits pendant toute la transition.

### Séquence 5 · `10,50–13,00 s` (`SHOT_05` · `f252–f311`) — *Packshot signature `NOVA ONE.`*
- **Comparaison visuelle ([`Board_C3`](./Boards/Board_C3_SHOT03_SHOT05_Lighting_Comparison_1080p.png) & [`Board_D`](./Boards/Board_D_Waves_System_EEVEE_vs_Cycles.png)) :**
  - En `EEVEE 540p` (`RGBA` sans `Shadow_Floor`), la ligne d'horizon disparaît totalement et les ondes passent derrière l'écouteur, alignant enfin la prévisualisation sur le comportement `Cycles`.
  - En `Cycles 1080p`, l'élargissement de `NegFill_Right` (`180×180 mm` à `x = 86 mm`) lisse nettement le dégradé sombre sur la tête titane par rapport au patch net de `M12.1`.
  - En revanche, le rétrécissement géométrique de `Shadow_Floor` à `380×380 mm` a **échoué (`Correction rejetée`)** : le bord physique du plan projette une coupure droite visible à travers `NOVA ONE.` (`logo_zone_max_alpha = 89` vs `72`).

---

## 3. Analyse des interactions croisées entre corrections

Les paramètres ne sont pas indépendants ; cinq couplages directs doivent guider votre arbitrage :

1. **Couplage `Fond sombre RGBA` × `SHOT_01 f000` × `A2` (`SHOT_02→03`) × `A1` (lame `#16181C`) :**
   - En passant `SHOT_01` et `SHOT_02` en `RGBA` pour placer les ondes derrière le produit, le fond sombre n'est plus rendu par `AgX` (`lum ~4`) mais injecté tel quel par `FFmpeg`.
   - Si le fond vaut `#16181C` (`(22, 24, 28)`), le corps sombre de `SHOT_01` à `f000` (`lum = 12,2`) paraît plus foncé que le fond, et le saut vers `SHOT_03` reste doux (`lum 31 → 192`). Si le fond est calibré sur `#0B0C0F` (`(11, 12, 15)`), la silhouette de `SHOT_01` sort du noir pur sans effet de découpe sombre, mais l'écart de luminance au *Match Cut* `f119 → f120` augmente légèrement (`~15 → 188`) tout en restant progressif sur `4` frames via *Acoustic Aperture Reveal*.
2. **Couplage `Éclairage SHOT_02` × `Matériau DA_Smoked_Silicone_v2` :**
   - `DA_Smoked_Silicone_v2` (`Base Color = 0,115` linéaire) est partagé par les `5` plans. L'assombrir dans le matériau affecterait `SHOT_03`, `04B` et `05` (où le silicone est déjà très bien équilibré à `lum 153–192`). Il faut donc corriger l'exposition de l'embout **localement par l'éclairage sur `SHOT_02` uniquement** (petit drapeau/absorbeur ou décalage de trajectoire/taille de `L_Strip_Sweep`).
3. **Couplage `SHOT_04B DoF` (`f/6.3` vs `f/9.0`) × `Ondes 2D` (`D1` vs `D2`) :**
   - À `f/9.0`, les bords nets de l'écouteur avant se détachent avec précision sur les anneaux arrière ; un contraste trop chaud/saturé sur les anneaux secondaires pourrait concurrencer l'écouteur arrière flouté, d'où la synergie naturelle entre `f/9.0` et la palette sobre `D1_sober` (`#B5ABA0`).
4. **Couplage `SHOT_05 Shadow_Floor` × `Direct Split-Wipe (A1)` :**
   - Dans `Direct Split-Wipe`, le côté gauche entrant (`SHOT_05`) dévoile le fond `#EAE4DC` dès `f247`. Un `Shadow_Floor` de `1200×1200 mm` nettoyé par un **masque de fondu alpha doux en compositing FFmpeg** (conservant `100 %` de l'ombre sous la tige pour `x < 35 % W` et retombant linéairement à `0 %` avant `x = 48 % W`) garantit que la zone sous `NOVA ONE.` soit `100 %` `#EAE4DC` pur dès le passage de la lame, sans bord géométrique.
5. **Couplage `EEVEE 540p` vs `Cycles 1080p` :**
   - Avec `RGBA` sur les `5` plans et le masquage de `Shadow_Floor` uniquement en `EEVEE` préviz, la prévisualisation `EEVEE` reproduit fidèlement la géométrie, l'occlusion des ondes et les deux transitions du futur master `Cycles 1080p`.

---

## 4. Avantages, limites et recommandations par arbitrage

### 1. `A1` — *Direct Split-Wipe* (`SHOT_04B → SHOT_05`)
- **Avantages :** supprime totalement les `3` frames noires `f250–f252` (`99,58 %` $\to$ `1,44 %`), zéro coût Cycles supplémentaire (masquage 2D au compositing FFmpeg sur `SHOT_04B` déjà immobile dès `f228` et `SHOT_05` figé sur `f247–f251`).
- **Limites :** nécessite de figer `SHOT_04B` (`f251`) sur `f252–f256` et `SHOT_05` (`f252`) sur `f247–f251` sous le volet en mouvement (imperceptible à `24 fps` sur une lame de `11` frames dont `f247`/`f256` sont aux extrémités).
- **Recommandation :** **Adopter `A1` (`Direct Split-Wipe`, `f247–f256`)**.

### 2. `A2` — *Acoustic Aperture Reveal* vs Cut franc (`SHOT_02 → SHOT_03`)
- **Avantages (*Aperture Reveal*) :** transforme un flash stroboscopique brutal (`+210,51`) en un mouvement organique motivé par l'anneau cuivre (`r = 0,165 H`), synchronisé à `f120` (*Transitoire sec #1*), sans effet 3D kitsch.
- **Limites :** ajoute un masque circulaire `125 ms` (`f120–f123`) ; si on préfère un montage cut pur façon cinéma minimaliste, un cut franc reste plus sec mais conserve le choc de luminance.
- **Recommandation :** **Adopter *Acoustic Aperture Reveal* (`f120–f123`)**.

### 3. `Fond sombre` (`SHOT_01` & `SHOT_02` en `RGBA`) : `#16181C` DA vs Noir profond `AgX`
- **Avantages `#16181C` (`(22, 24, 28)`):** correspond au code HEX exact de la Bible DA et à la lame `A1`.
- **Limites `#16181C` :** plus clair que le noir rendu sous `AgX` (`(3, 4, 5)`), créant un léger contraste inversé sur `SHOT_01 f000` (corps à `lum = 12,2` sur fond `23,7`).
- **Avantages `#0B0C0F` (`(11, 12, 15)`):** préserve la profondeur cinéma `AgX` de `M12.1`/`M13A` et élimine la découpe sombre à `f000`, tout en permettant l'occlusion `RGBA` des ondes derrière l'écouteur.
- **Recommandation :** **Retenir `#0B0C0F` `(11, 12, 15)`** pour le fond composité de `SHOT_01` et `SHOT_02` (ou, si `#16181C` strict exigé, relever `L_Profile_Rim` `f000` à `0,065 W` et `L_Profile_Fill` `f000` à `0,012 W`).

### 4. `B` — Profondeur de champ `SHOT_04B` (`f/6.3` vs `f/9.0`)
- **Avantages `f/6.3` :** bokeh arrière plus prononcé (`Lap_arrière = 17,29` doux) tout en récupérant l'essentiel de la tête avant (`18,90`).
- **Limites `f/6.3` :** légère douceur résiduelle sur la périphérie externe de la double facette avant.
- **Avantages `f/9.0` :** netteté cristalline de la tête, du collet et de la double facette avant (`Lap = 23,97`), bruit de bokeh minimal, écouteur arrière toujours clairement flouté (`13,80`), rendu plus rapide (`11,71 s` vs `12,28 s`).
- **Recommandation :** **Retenir `f/9.0`** (à défaut `f/8.0` si vous souhaitez un peu plus de flou arrière).

### 5. `C3` — Intensités `World Strength` (`SHOT_03` & `SHOT_05`)
- **`SHOT_03` (`0,62` vs `0,52`) :** `0,62` (+ `L_Spec_Strip 0,14 W` + `NegFill ±95 mm`) offre le meilleur équilibre entre éclat high-key fidèle à `#EAE4DC` et modelé métallique ; `0,52` est légèrement plus dramatique/sombre sur les flancs.
- **`SHOT_05` (`0,62` vs `0,72`) :** `0,62` (+ `NegFill 180 mm` + `L_Key_Lateral 0,42 W`) sculpte franchement le titane contre `#EAE4DC` ; `0,72` adoucit un peu les ombres internes et rapproche la luminosité de la tige de `#EAE4DC`.
- **Recommandation :** **Retenir `world_strength = 0,62`** sur **`SHOT_03` ET `SHOT_05`** (cohérence de densité entre les plans clairs, à étendre par cohérence à `SHOT_04B` ou à tester sur `SHOT_04B` lors de l'intégration).

### 6. `D` — Palette des ondes 2D (`D1_sober` vs `D2_warm`)
- **`D1_sober` (`#C98A54` + `#B5ABA0` / `#7A726A`) :** garde le cuivre `#C98A54` comme **accent unique** conformément à la Bible DA (`§2.1`), avec des harmoniques pierre neutres très lisibles.
- **`D2_warm` (`#C98A54` + `#C4A488` / `#8F7660`) :** teinte beige-cuivre plus chaleureuse sur les cercles secondaires, légèrement plus décorative.
- **Recommandation :** **Retenir `D1_sober`**.

### 7. `C2` — Traitement de l'embout silicone trop clair sur `SHOT_02`
- **Option 1 (Éclairage local `SHOT_02` seul, matériau intact) :** réorienter ou reculer légèrement `L_Strip_Sweep` (ou ajouter un petit drapeau `Flag_Tip` invisible caméra entre le sweep et l'embout gauche à `f060–f105`) et rétablir `L_Soft_Fill = 0,045 W` afin de garder la même densité grise (`lum ~150`) que sur `M13A Ref` et `SHOT_03` sans altérer `DA_Smoked_Silicone_v2`.
- **Option 2 (Modification globale matériau) :** baisser l'albédo de `DA_Smoked_Silicone_v2` (`0,115 → 0,065`) sur les 5 plans (risque d'assombrir excessivement `SHOT_03`, `04B` et `05` déjà bien calibrés).
- **Recommandation :** **Retenir l'Option 1 (éclairage local `SHOT_02` seul)**, vérifiée par `1` still `Cycles 1080p` avant production.

### 8. `Shadow_Floor` `SHOT_05` — Solution large avec dégradé alpha
- **Constat :** `Shadow_Floor 380 mm` est **`REJETÉ`** (bord rectangulaire visible à travers `NOVA ONE.`).
- **Solution retenue :** conserver `Shadow_Floor` à **`1200×1200 mm`** (zéro arête dans le cadre) et appliquer dans `FFmpeg` un **masque multiplicateur alpha doux** sur la passe `Cycles RGBA` pour les zones extérieures à l'ombre de contact (`alpha` préservé à `100 %` pour `x < 36 % W`, fondu cosinus doux vers `0 %` sur `x = 36 % → 47 % W`, `0 %` garanti pour `x >= 47 % W` sous `NOVA ONE.`, tout en préservant l'écouteur 3D intact puisque le produit s'arrête avant `43 % W`).
- **Vérification géométrique exacte requise :** vérifier en `1` still `Cycles 1080p` que l'extrémité droite de la tête écouteur (`x ≈ 41 % W`) est entièrement à gauche de la zone où le fondu touche l'ombre portée — et appliquer le fondu uniquement sous la ligne de tige (`y > 68 % H`) pour ne jamais rogner un pixel d'écouteur !

---

## 5. Vérification de conformité avec la DA C révisée (`06_Validated_Art_Direction_C_Revised.md`)

| Pilier de la Bible DA C révisée | Conformité des corrections retenues | Vigilance / Écart éventuel |
|---|---|---|
| **1. Palette `#EAE4DC` / `#16181C` + accent `#C98A54`** | **Conforme** (`#EAE4DC` exact `max_err = 0`, accent cuivre unique préservé avec `D1_sober`). | Seul arbitrage : `#16181C` exact (`(22,24,28)`) vs `#0B0C0F` (`(11,12,15)`) correspondant au rendu réel sous `AgX`. |
| **2. Fidélité géométrique stricte `v006 B`** | **100 % conforme** (aucun changement de maillage, lecture nette de la double facette améliorée sur `SHOT_04B` à `f/9.0`). | Aucune dérive. |
| **3. Grammaire graphique unifiée (2D alpha uniquement)** | **100 % conforme** (ondes 2D vectorielles déphasées strictement derrière le produit sur `5/5` plans). | Veiller à ce que l'ouverture `A2` reste rapide (`125 ms`) et sobre pour ne pas paraître décorative. |
| **4. Rythme épuré (2 transitions max + 2 respirations)** | **100 % conforme** (`Match Cut #1` à `f120` via `A2`, `Hard Masking #2` à `f252` via `A1` *Direct Split-Wipe*, respirations `1,50 s` et `1,67 s` intactes). | Aucune transition ajoutée. |
| **5. Typographie sobre sans jargon** | **100 % conforme** (`Sound, sculpted.` provisoire + `NOVA ONE.` sans sous-titre). | Textes définitifs toujours en attente de validation finale. |
| **6. Direction sonore** | **100 % conforme** (alignement strict des 3 transitoires à `5,00 s`, `8,25 s`, `10,50 s` préservé). | Piste finale non figée. |

---

## 6. Matrice finale des décisions (Arbitrage humain)

| ID | Point à arbitrer | Statut technique | Option recommandée (`PROPOSÉ`) | Alternative disponible | Choix humain |
|---|---|---|---|---|---|
| **D1** | Transition `SHOT_04B → SHOT_05` (`A1`) | **`VALIDÉ`** | **Adopter *Direct Split-Wipe*** (`f247–f256`, `0` frame noire) | Option B rideau linéaire sans palier (`f247–f256`) | `[ ]` Recommandée / `[ ]` Alt |
| **D2** | Transition `SHOT_02 → SHOT_03` (`A2`) | **`TESTÉ`** | **Adopter *Acoustic Aperture Reveal*** (`f120–f123`) | Cut franc avec raccord anneau cuivre `0,165 H` | `[ ]` Recommandée / `[ ]` Alt |
| **D3** | Fond sombre `SHOT_01` & `02` en `RGBA` | **`TESTÉ`** | **Noir anthracite calibré `AgX` `#0B0C0F`** (`(11,12,15)`) | `#16181C` littéral + hausse rim `SHOT_01 f000` (`0,065 W`) | `[ ]` Recommandée / `[ ]` Alt |
| **D4** | Ouverture DoF `SHOT_04B` (`B`) | **`VALIDÉ`** | **`f/9.0`** (tête + double facette nettes, bokeh arrière doux) | **`f/6.3`** (bokeh arrière plus prononcé) | `[ ]` `f/9.0` / `[ ]` `f/6.3` |
| **D5** | `World Strength` plans clairs (`C3`) | **`VALIDÉ`** | **`0,62`** homogène sur `SHOT_03` et `SHOT_05` | `0,52` (`SHOT_03`) / `0,72` (`SHOT_05`) | `[ ]` `0,62` / `[ ]` Autre |
| **D6** | Palette ondes 2D (`D`) | **`VALIDÉ`** | **`D1_sober`** (`#C98A54` + `#B5ABA0` / `#7A726A`) | **`D2_warm`** (`#C98A54` + `#C4A488` / `#8F7660`) | `[ ]` `D1_sober` / `[ ]` `D2_warm` |
| **D7** | Silicone clair sur `SHOT_02` (`C2`) | **`TESTÉ`** | **Correction éclairage local `SHOT_02`** (shader v2 intact) | Ajustement global `DA_Smoked_Silicone_v2` | `[ ]` Recommandée / `[ ]` Alt |
| **D8** | Ombre de contact `SHOT_05` (`Shadow_Floor`) | **`VALIDÉ`** *(stratégie)* | **`Shadow_Floor 1200 mm` + fondu alpha zone `NOVA ONE.`** | Conserver ombre large `M12.1` (`1200 mm` brute) | `[ ]` Recommandée / `[ ]` Alt |

*(Rappel des deux décisions éditoriales déjà ouvertes en Mission 13A : maintien/modification de `Sound, sculpted.` et activation du micro-grain anti-banding `8-bit` en `1080p`.)*

---

## 7. Verdict final

### Verdict : **`Prêt pour arbitrage humain`**

Toutes les comparaisons visuelles (en `EEVEE 540p` et `Cycles Metal 1080p`), les métriques objectives et les analyses d'interactions sont disponibles pour vous permettre de trancher les **8 points de la matrice ci-dessus**.

**Condition post-arbitrage (avant `Mission 13B`) :** dès réception de vos choix, une courte passe d'intégration mettra à jour le pipeline de production et exécutera **2 micro-contrôles `Cycles 1080p` (`1` frame chacun, ~`30 s` au total)** pour les deux ajustements non encore rendus en image finale (`Shadow_Floor 1200 mm` + fondu alpha sur `SHOT_05`, et drapeau/sweep anti-surexposition embout sur `SHOT_02`), suivie d'une préviz `EEVEE 540p` complète vérifiée avant toute autorisation de **Mission 13B**.
