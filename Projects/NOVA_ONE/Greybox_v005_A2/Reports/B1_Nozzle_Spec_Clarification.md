# Note de Clarification Documentaire — Canule Option B / Configuration B1

- **Date :** 2026-12-01
- **Mission :** MISSION 05 — NOVA ONE A2 v2 (Reconstruction Greybox Blender)
- **Statut de la spécification source :** [`NOVA_ONE_A2_v2_Nozzle_Tip_Interface_Design_Spec.md`](../../References/Earbuds_Conception/NOVA_ONE_A2_v2_Nozzle_Tip_Interface_Design_Spec.md) conservée strictement en **lecture seule** (aucune modification du document source).

---

## 1. Objet de la clarification

La spécification source `NOVA_ONE_A2_v2_Nozzle_Tip_Interface_Design_Spec.md` comporte une incohérence interne entre sa section de référence sans détails facultatifs (§1) et la configuration **B1** (§2.2) retenue pour la mission :

1. **Tableau maître §1.1 et découpage §1.2 (avant arbitrage des détails §2) :**
   - Fût cylindrique `Ø 4,50 mm` indiqué sur `s ∈ [0,00 ; 2,70] mm`.
   - Collerette `Ø 4,90 mm` indiquée sur `s ∈ [2,70 ; 3,30] mm` (avec arête de transition droite à `s = 2,70 mm` et bout `s = 3,30 → 3,60 mm`).
2. **Détail facultatif B1 (§2.2, retenu par décision utilisateur) :**
   - Fût arrière lisse `Ø 4,50 mm` sur `s = 0,00 → 2,50 mm`.
   - Rampe arrière à `45°` sur `s = 2,50 → 2,70 mm`.
   - Plateau nominal `Ø 4,90 mm` sur `s = 2,70 → 3,25 mm` (`L = 0,55 mm`).
   - Rampe avant à `30°` sur `s = 3,25 → 3,60 mm`.
   - Épaulement arrière facultatif (`Ø 5,30 mm` à `s = 1,40 mm`) **EXCLU** : la surface extérieure de la canule reste lisse à `Ø 4,50 mm` jusqu'à `s = 0,00 mm`.

Le maintien de `s = 2,70 mm` comme fin du fût `Ø 4,50 mm` dans le tableau §1.1 contredirait le début de la rampe arrière `45°` à `s = 2,50 mm` et la fin du plateau à `s = 3,25 mm`. **Pour la CAO Blender de la Mission 05, la séquence B1 est appliquée intégralement.**

---

## 2. Vérification mathématique des longueurs axiales et diamètres

Repère axial `s` depuis `P_nozzle` (`s = 0,00 mm` à l'émergence théorique sur la tête, `+s` vers le conduit auditif selon $\vec{u}$) :

- Rayon du fût arrière : $r_{\text{shaft}} = 4,50 / 2 = \mathbf{2,2500\text{ mm}}$.
- Rayon du plateau de collerette : $r_{\text{flange}} = 4,90 / 2 = \mathbf{2,4500\text{ mm}}$.
- Saut radial : $\Delta r = 2,4500 - 2,2500 = \mathbf{0,2000\text{ mm}}$.

### 2.1 Squelette linéaire théorique (avant congés `R 0,08 mm`)

| Zone | Intervalle nominal `s` (mm) | Longueur axiale exacte | Angle | Diamètre départ → arrivée |
|---|---|---|---|---|
| **Fût arrière lisse** | `0,0000 → 2,5000` | `2,5000 mm` | `0°` | `Ø 4,5000 → Ø 4,5000 mm` |
| **Rampe arrière (retrait)** | `2,5000 → 2,7000` | $\Delta s_{45} = 0,2000 / \tan(45^\circ) = \mathbf{0,2000\text{ mm}}$ | `45,00°` | `Ø 4,5000 → Ø 4,9000 mm` |
| **Plateau de collerette** | `2,7000 → 3,2500` | $\mathbf{0,5500\text{ mm}}$ | `0°` | `Ø 4,9000 → Ø 4,9000 mm` |
| **Rampe avant (entrée)** | `3,2500 → 3,5964` *(cote nominale `3,60`)* | $\Delta s_{30} = 0,2000 / \tan(30^\circ) = \mathbf{0,346410\text{ mm}}$ *(arrondi `0,35` dans la spec)* | `30,00°` | `Ø 4,9000 → Ø 4,5000 mm` |

**Note de précision sur la rampe avant :**
- La longueur trigonométrique exacte d'une rampe `30°` pour $\Delta r = 0,2000\text{ mm}$ est $0,2000 \times \sqrt{3} = \mathbf{0,346410\text{ mm}}$, ce qui porte l'extrémité de la pente à $3,25 + 0,346410 = \mathbf{3,596410\text{ mm}}$.
- L'écart par rapport à la cote nominale `3,6000 mm` vaut $3,6000 - 3,596410 = \mathbf{0,00359\text{ mm}}$ (`3,6 µm`), ce qui est absorbé exactement par le raccord frontal tangent `R = 0,08 mm` aboutissant à `s = 3,6000 mm` (longueur totale exacte `L_nozzle = 3,6000 mm`).

### 2.2 Géométrie CAO lissée avec rayons nominaux `R = 0,08 mm`

Pour raccorder en continuité $G^1$ (tangence exacte) les quatre transitions d'arêtes avec $R = 0,0800\text{ mm}$ :

1. **Raccord fût → rampe `45°` (autour du sommet `(s = 2,5000 ; r = 2,2500)`) :**
   - Distance tangente : $t_{45} = R \tan(45^\circ / 2) = 0,0800 \times \tan(22,5^\circ) = \mathbf{0,033137\text{ mm}}$.
   - Fin du cylindre droit `Ø 4,50 mm` : $s = 2,5000 - 0,033137 = \mathbf{2,466863\text{ mm}}$.
   - Arc concave `R = 0,0800 mm` de $\alpha = -90^\circ$ à $-45^\circ$ (centre en `(2,466863 ; 2,330000)`), aboutissant en `(2,523431 ; 2,273431)`.
2. **Raccord rampe `45°` → plateau `Ø 4,90` (autour du sommet `(s = 2,7000 ; r = 2,4500)`) :**
   - Segment droit `45°` de `(2,523431 ; 2,273431)` à `(2,676569 ; 2,426569)` (longueur inclinée `0,216569 mm`).
   - Arc convexe `R = 0,0800 mm` de $\alpha = 135^\circ$ à $90^\circ$ (centre en `(2,733137 ; 2,370000)`), aboutissant sur le plateau en `(2,733137 ; 2,450000)`.
3. **Plateau cylindrique `Ø 4,9000 mm` (`r = 2,4500 mm`) :**
   - S'étend sur `s ∈ [2,733137 ; 3,228564] mm` (longueur cylindrique pure `0,495427 mm`, correspondant aux `0,5500 mm` entre sommets théoriques `2,70 → 3,25`).
4. **Raccord plateau → rampe `30°` (autour du sommet `(s = 3,2500 ; r = 2,4500)`) :**
   - Distance tangente : $t_{30} = R \tan(30^\circ / 2) = 0,0800 \times \tan(15^\circ) = \mathbf{0,021436\text{ mm}}$.
   - Arc convexe `R = 0,0800 mm` de $\alpha = 90^\circ$ à $60^\circ$ (centre en `(3,228564 ; 2,370000)`), aboutissant en `(3,268564 ; 2,439282)`.
5. **Rampe avant `30°` + congé frontal aboutissant à `s = 3,6000 mm` :**
   - Segment droit `30°` descendant depuis `(3,268564 ; 2,439282)` jusqu'au point de tangence du congé frontal `R = 0,0800 mm` centré en `(s_c = 3,520000 ; r_c = 2,201739)`, soit `(s = 3,560000 ; r = 2,271021)` (longueur inclinée `0,336522 mm`, pente exacte `30,00°`).
   - Arc frontal `R = 0,0800 mm` de $\alpha = 60^\circ$ à $0^\circ$, atteignant la face frontale exacte à `s = 3,600000 mm` (`r = 2,201739 mm`), reliée par face avant chanfreinée à l'alésage acoustique interne `Ø 2,80 mm`.

### 2.3 Racine d'ancrage dans la tête (`s < 0,00 mm`)

La surface de la tête acoustique (`p ≈ 2,2–2,4`) étant courbe au droit de `P_nozzle`, l'intersection d'un cylindre `Ø 4,50 mm` avec la coque de tête varie selon l'angle azimutal autour de l'axe de canule entre `s = -0,54 mm` et `s = +0,13 mm`. Afin de garantir un maillage **fermé, manifold et sans interstice**, la canule conserve son fût lisse `Ø 4,50 mm` jusqu'à `s = -0,60 mm` puis se referme en racine d'ancrage à l'intérieur de la tête jusqu'à `s = -1,00 mm` (`r ≤ 2,25 mm`). Aucun épaulement ni surépaisseur extérieure n'est présent au-delà de `Ø 4,50 mm`.

---

## 3. Portée et limites

- Cette note clarifie uniquement la convention géométrique CAO retenue pour la modélisation Greybox Blender.
- Elle **n'invente aucune propriété mécanique** et **ne certifie aucun effort de montage ou de rétention** (qui restent `NON CERTIFIÉS` sans données LSR Shore A et essais/FEA).
