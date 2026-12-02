# Mission 12.1 — Recommandation Finale GO / NO-GO (Résolution & LookDev)

**Date :** 2026-12-02  
**Référence architecture :** `Blender EEVEE` (prévisualisation) + `Blender Cycles Metal` (master lorsque justifié) + `SVG + rsvg-convert` (2D) + `FFmpeg` / `ffprobe` / `libx264 CRF 18`.  
**Statut LookDev :** **`NON CERTIFIÉ`** — prêt pour décision artistique humaine finale.

---

## 1. Réponses aux trois questions de clôture (§8)

### Question 1 — *Le master `1080p` est-il techniquement viable ?*
**Réponse : OUI — `VALIDÉ` techniquement par lots courts (`12–18 frames`).**
- Les deux tests continus (`SHOT_05` `12 f` en `324,738 s`, `SHOT_02` `6 f` en `59,232 s`) se sont terminés avec **`0` erreur**, `thermalState = 0 (nominal)` constant et aucune dérive de vitesse en fin de lot.
- Visuellement (`Comparison_720p_vs_1080p_Board.png` et split-screen animé), le `1080p` natif apporte un gain de piqué objectif mesuré (`×2,35` à `×2,95` sur la variance du Laplacien) très visible sur le micro-grain titane (`SHOT_02`), la lisibilité du logotype `NOVA ONE.` et la finesse des ondes cuivre (`SHOT_05`).
- **Contrainte identifiée :** le coût temps est `~2,6×` celui du `720p` (`~1 h 15 – 1 h 50` de calcul pur estimées sur `312 f`, hors pauses), et le pic RSS monte à `2,89 Go` avec un swap système atteignant `3,3–3,78 Go` sur ce MacBook Air `8 Go`. Le `1080p` est donc viable **uniquement avec exécution séquentielle par lots de `12–18 frames` + redémarrage Blender + pause `60 s`**, en fermant toute application lourde inutile pendant les rendus.
- **Alternative pragmatique disponible :** si vous souhaitez réduire le temps machine avant la validation finale, le pipeline permet aussi un master 3D `720p` (`~20–54 min`) composité dans une timeline `1080p` avec les calques 2D/typo `SVG` en `1080p` natif (`2,67 s` pour `12 f`), voire un `1080p` sélectif sur `SHOT_02` et `SHOT_05`.

### Question 2 — *Le LookDev peut-il être soumis à validation artistique finale ?*
**Réponse : OUI — prêt pour revue humaine (`NON CERTIFIÉ` tant que vous n'avez pas tranché).**
Les paramètres de référence ont été conservés intacts (aucun défaut technique bloquant détecté) et regroupés plan par plan :
- [`LookDev_Final_SHOT_02_Board.png`](../Boards/LookDev_Final_SHOT_02_Board.png) (`1080p` continu `f06..f11`) : titane argent chaud satiné, micro-grain, double facet `v006 B`, *Light Sweep* sous `AgX`.
- [`LookDev_Final_SHOT_04B_Board.png`](../Boards/LookDev_Final_SHOT_04B_Board.png) (`Hero 1080p` + progression `f00..f17`) : duo `v006 Variant B`, DoF `f/2.8`, *rack focus* arrière $\to$ avant, ondes 2D.
- [`LookDev_Final_SHOT_05_Board.png`](../Boards/LookDev_Final_SHOT_05_Board.png) (`1080p` continu `f06..f17`) : fond `#EAE4DC`, *Negative Fill*, *Shadow Catcher*, onde cuivre, `NOVA ONE.` sans sous-titre.
- [`LookDev_Final_Review_Animated_1080p.mp4`](../Videos/LookDev_Final_Review_Animated_1080p.mp4) (`1,50 s` `1080p` avec habillage sonore provisoire `-13,9 LUFS`).

### Question 3 — *La production complète de NOVA ONE (`312 frames`) peut-elle commencer sans risque technique majeur ?*
**Réponse : `GO CONDITIONNEL` — OUI techniquement, NON sans votre feu vert.**
- **Ce qui est sécurisé :** l'architecture hybride complète, le compositing RGBA sans troncature, l'export `libx264 CRF 18` vérifié par `ffprobe`, l'absence d'instabilité GPU Metal sur `12 frames` continues `1080p`, et l'isolation stricte des livrables précédents.
- **Conditions techniques impératives pour Mission 13 :**
  1. Passer d'abord l'intégralité des `312 frames` en prévisualisation **`EEVEE 540p`** (~`3–4 min`) pour valider tout le montage/timing avant tout lot Cycles.
  2. Découper les rendus master **Cycles Metal** en lots courts (`12–18 frames` en `1080p`, `18–36 frames` en `720p`), avec **pause de `60 s`** entre lots et surveillance du swap (`vm.swapusage`).
  3. Maintenir la direction sonore provisoire (`Sound, sculpted.`, ambient électronique minimaliste chaleureuse, `2–3` transitoires synchronisés, mixage final non figé avant l'assemblage des `13 s` complètes).

---

## 2. Décisions humaines demandées avant la Mission 13 (`312 frames`)

1. **Validation artistique du LookDev (`SHOT_02`, `SHOT_04B`, `SHOT_05`) :** approuvez-vous les 3 planches finales et l'extrait animé tels quels pour la production complète, ou demandez-vous des retouches ciblées ?
2. **Choix de la résolution Master Cycles pour les 312 frames :**
   - **Option 1 (recommandée qualité) :** Master `1080p` intégral par lots de `12–18 frames` (~`1 h 15 – 1 h 50` de calcul + pauses).
   - **Option 2 (hybride rapide) :** Cycles `720p` + 2D `1080p` natif (ou `1080p` uniquement sur les plans clés).
3. **Validation du texte et de l'audio provisoires :** confirmation du maintien de `Sound, sculpted.` et du brief musical pour l'assemblage des `13 secondes`.
