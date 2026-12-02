# Mission 12 — Évaluation Finale & Décision Go / No-Go NOVA ONE

**Date :** 2026-12-01  
**Question posée :** *« Notre pipeline hybride est-il suffisamment fiable, reproductible et performant pour commencer la production complète de NOVA ONE ? »*

---

## 1. Décision recommandée : **`GO CONDITIONNEL`**

Sur le plan **technique et opérationnel**, la réponse est **OUI sous conditions strictes** (**`GO CONDITIONNEL`**) : le pipeline complet (`Blender EEVEE` → `Blender Cycles Metal` → `SVG + rsvg-convert` → `FFmpeg compositing / audio -14 LUFS / libx264 CRF 18` → `ffprobe` + planches `QA`) a démontré bout-en-bout qu'il est **fiable, reproductible et compatible** avec le MacBook Air M1 (`8 Go` de RAM unifiée, pic mémoire Cycles contenu à `2,36 Go`, EEVEE à `427,62 Mo`).

En revanche, la mise en production des `312 frames` (`13 s` @ `24 fps`) **ne doit pas démarrer immédiatement** tant que les conditions humaines et techniques ci-dessous ne sont pas levées.

---

## 2. Synthèse par critères

| Critère | État observé | Niveau | Commentaire factuel |
|---|---|---|---|
| **Fiabilité bout-en-bout** | 4 lots Blender (`exit 0`), SVG (`RGBA`), 3 MP4 (`54 f`, `2,25 s`), `-14,0 LUFS` vérifiés par `ffprobe` | **`VALIDÉ`** | Les 2 fragilités détectées pendant le pilote (absence de `drawtext`, sortie `RGB` sur masque opaque entraînant une coupure à `37 f`) sont désormais verrouillées par `ensure_rgba()`, `split=2` et une assertion `nb_frames`. |
| **Reproductibilité** | Scripts déterministes `01` à `04`, fichiers `.blend` autonomes sans écraser `v006 B`, métriques JSON horodatées | **`VALIDÉ`** | Un opérateur ou agent peut relancer n'importe quelle étape isolément à l'identique. |
| **Performance M1 8 Go** | EEVEE `540p` : `37,88 s` pour `54 f` ; Cycles `720p` : `337,5 s` pour `54 f` ; pic RSS `2,36 Go` | **`VALIDÉ` (par lots)** | La RAM reste très confortable (`< 30 %` des `8 Go`), mais une dérive thermique de `~+22 %` apparaît dès `18 frames` continues sur `SHOT_05` (*Shadow Catcher*). |
| **Cohérence LookDev / DA** | Planches `QA_01`–`QA_03` inspectées : titane satiné, DoF `f/2.8`, *Negative Fill*, *Shadow Catcher*, onde cuivre + `NOVA ONE.` sans sous-titre | **`NON CERTIFIÉ`** | Techniquement cohérent avec la Bible DA *Sculpted Acoustic Studio*, mais l'appréciation esthétique relève exclusivement de la validation humaine. |

---

## 3. Conditions obligatoires pour le passage en production complète (`13 s`)

### Conditions techniques (à maintenir impérativement dans les scripts de production)
1. **Découpage strict par lots courts pour Cycles :** limiter les appels Blender Cycles à **`18–36 frames` maximum par lot** (en particulier sur `SHOT_05` et tout plan utilisant `is_shadow_catcher`), avec pause de refroidissement entre lots, afin de contenir le throttling du MacBook Air M1 sans ventilateur.
2. **Séparation stricte des usages EEVEE vs Cycles :** utiliser `EEVEE 540p` uniquement pour les passes d'animation, de cadrage et d'animatique (`~3–4 min` estimées sur `312 f`), et réserver `Cycles Metal` à l'étalonnage LookDev et au rendu master (indispensable sur `SHOT_05` où EEVEE affiche la géométrie du sol).
3. **Maintien des garde-fous compositing :** conserver la normalisation `RGBA` (`ensure_rgba`), l'interdiction de réutiliser un flux `filter_complex` sans `split`, l'incrustation texte par PNG (`PIL`/`rsvg-convert`) à la place de `drawtext`, et la vérification systématique `ffprobe` (`nb_frames`, `duration_s`, `LUFS`).
4. **Non-dépendance confirmée de `4A v007` :** la variante `4B` (`v006 Variant B`) fonctionne sans erreur et reste l'unique référence de production ; `4A v007` n'est pas requise et demeure hors périmètre.

### Décisions humaines requises avant de lancer la production complète
1. **Validation esthétique du pilote (`QA_01`, `QA_02`, `QA_03` et `Pilot_Cycles_Master_720p_24fps.mp4`) :**
   - Approuver ou ajuster l'aspect du titane argent chaud satiné (grain, intensité du *Light Sweep* sur `SHOT_02`), la lisibilité de l'onde cuivre et la typographie `NOVA ONE.` sur `#EAE4DC` (`SHOT_05`), ainsi que la profondeur de champ / *rack focus* de `SHOT_04B`.
2. **Arbitrage résolution / budget de calcul du Master final (`720p` vs `1080p`) :**
   - Soit conserver `1280x720` (`36` samples) pour l'itération finale rapide (`~20–55 min` extrapolées) avant un éventuel master `1080p`, soit valider un mini-test continu `1080p` (`6–12 frames`) pour chiffrer le coût réel `1080p` sur `312 frames` (ordre de grandeur extrapolé `~47 min – 2 h 35` de calcul pur, hors pauses thermiques).
3. **Statut des textes & bande son :** confirmer le maintien provisoire ou la mise à jour de l'accroche (`Sound, sculpted.`) sur le reste des plans du storyboard et définir la piste audio définitive.

---

## 4. Prochaine étape suggérée (non autorisée sans accord humain)

Après revue humaine des planches `QA_01`–`QA_03` et des vidéos dans [`Videos/`](../Videos/) :
- **Si ajustements LookDev :** itérer uniquement sur les paramètres validés dans `01_prepare_scenes.py` / `03_generate_svg_2d.py` sur le pilote `54 frames`.
- **Si validation OK :** ouvrir la **Mission 13 (Production complète 13 s / 312 frames)** avec découpe automatisée en lots de `18–24 frames`, validation préviz `EEVEE 540p` complète (`~3–4 min`), puis rendu master `Cycles` par lots séquentiels.
