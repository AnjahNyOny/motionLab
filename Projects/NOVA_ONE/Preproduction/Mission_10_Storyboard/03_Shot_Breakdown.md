# 03 — Découpage technique détaillé plan par plan (`Shot Breakdown`)

**Projet :** NOVA ONE — *Threshold of Silence* (`13,00 s` = `312 frames` à `24 fps` `[À CONFIRMER]`)  
**Statut :** **`PROPOSÉ`** (en attente de validation humaine)

---

## 1. Grille complète des 5 plans

| Élément | **SHOT_01** | **SHOT_02** | **SHOT_03** | **SHOT_04** | **SHOT_05** |
|---|---|---|---|---|---|
| **Identifiant** | `SHOT_01` | `SHOT_02` | `SHOT_03` | `SHOT_04` | `SHOT_05` |
| **Durée** | **`2,50 s`** (`f000–f059`, `60 f`) | **`2,50 s`** (`f060–f119`, `60 f`) | **`3,00 s`** (`f120–f191`, `72 f`) | **`2,50 s`** (`f192–f251`, `60 f`) | **`2,50 s`** (`f252–f311`, `60 f`) |
| **Objectif** | Poser l'identité graphique dès `t=0` et installer le silence attentif | Révéler la sculpture continue de la double facette `v006 B` | Matérialiser le son stéréo dans la clarté et formuler la promesse | Situer les écouteurs dans leur écrin complet sans lourdeur | Signer la marque avec une composition mémorable et respirante |
| **Composition** | Écouteur centré (`~68 %` hauteur cadre), grand espace négatif anthracite | Écouteur centré en 3/4 rapproché (couvrant `~78 %` hauteur, tête + haut de tige nets) | Paire symétrique centrée verticalement (`44 %` H), s'écartant autour du centre ; accroche centrée à `80 %` H | Boîtier centré en plan moyen (`~52 %` largeur cadre), large marge `#EAE4DC` | Composition asymétrique : écouteur 3/4 à gauche (`10–42 %` X), bloc titre à droite (`52–90 %` X) |
| **Caméra** | Orthographique profil pur (`+X`), fixe puis micro-push imperceptible (`0.94 -> 1.00`) | Perspective `85 mm`, plan moyen-rapproché (jamais macro extrême), léger push-in continu (`+6 %`) | Orthographique face (`02_ortho_front`), fixe (toute la dynamique vient des objets et ondes 2D) | Perspective `50 mm`, plan moyen, léger recul respirant (`1.05 -> 1.00`) | Perspective `85 mm`, quasi-fixe après stabilisation initiale (`f252–f272`) |
| **Produit** | `v006 Variant B` seul (tête + tige profil) ; titane satiné chaud | `v006 Variant B` seul (double facette + collet B1 + embout gris fumé visibles) | Paire `v006 Variant B` L/R complète vue de face | Boîtier + paire `v007` (couvercle fermé puis ouverture fluide à `-95°`, sans macro) | `v006 Variant B` seul en 3/4 héroïque (double facette tournée vers la lumière) |
| **Animation 3D** | Quasi immobile ; très légère rotation/entrée de `2°` sur `f000–f042`, arrêt net `f042–f059` | Rotation orbitale lente (`~8°`) accompagnant le balayage lumineux sur la facette | Translation symétrique douce des deux écouteurs vers L/R (`f120–f156`), arrêt `f156–f191` | Ouverture fluide du couvercle sur `f198–f228` (`ease-in-out`), tenue calme `f228–f244` | Micro-glissement d'installation (`f252–f272`), totalement immobile sur `f272–f311` |
| **Graphisme 2D** | Deux fins anneaux concentriques en alpha centrés sur la tête (`#C98A54` + gris subtil), extension `f004–f042` | Aucun élément 2D (pureté matière/lumière), amorce de cercle focal `#C98A54` sur `f116–f119` | 3 fines ondes concentriques 2D en alpha + accroche sans-serif sobre `Sound, sculpted.` `[À CONFIRMER]` | Aucun élément 2D jusqu'à `f244`, puis lame verticale `#16181C` + filet `#C98A54` (*Hard Masking*) | Logotype sans-serif `NOVA ONE` + point cuivre unique `#C98A54` + fin écho circulaire discret |
| **Lumière** | Contre-jour doux (*rim light* chaude) découpant le profil sur `#16181C` | *Strip softbox* animée (*Light Sweep*) glissant sur la double facette + *rim* cuivre | Éclairage studio diffus uniforme et propre sur `#EAE4DC`, ombres très douces | Lumière haute douce et diffuse (*silhouette douce* sur `#EAE4DC`, sans ombres dures) | Éclairage studio modelant l'argent chaud satiné contre `#EAE4DC` (séparation nette des bords) |
| **Transition** | *Entrée :* éveil depuis `#16181C` (`f000–f015`). *Sortie :* cut sec préparé vers `SHOT_02` | *Entrée :* cut franc sur facette. *Sortie :* **Transition majeure #1 (`Match Cut` à `f120`)** | *Entrée :* `Match Cut #1` (cercle tête → onde centrale `#EAE4DC`). *Sortie :* cut propre sur pause | *Entrée :* cut propre sur boîtier fermé. *Sortie :* **Transition majeure #2 (`Hard Masking` `f244–f259`)** | *Entrée :* achèvement du `Hard Masking #2`. *Sortie :* tenue finale nette à `13,00 s` |
| **Son** | Nappe harmonique grave chaude (`D2/A2/D3`, fade-in `0,35 s`) installant le calme | Montée subtile de tension harmonique jusqu'à `f119` | **`Transitoire sec #1` (`f120`, `5,00 s`)** + ouverture accord majeur stéréo chaleureux | **`Transitoire doux #2` (`f198`, `8,25 s`)** accompagnant l'ouverture mécanique fluide | **`Transitoire sec #3` (`f252`, `10,50 s`)** + résonance harmonique tenue et fade-out `12,15–13,00 s` |
| **Difficulté** | **Faible** (fond sombre uni, ortho simple, 2D légère) | **Moyenne** (calibrage *roughness* double facette continue sans faux insert + anti-banding `#16181C`) | **Moyenne** (alignement 3D ↔ ondes 2D alpha + détachement métal clair sur `#EAE4DC`) | **Élevée** (rendre le boîtier lisse `v007` élégant sans micro-détails ni artefacts d'ouverture) | **Moyenne-Élevée** (contraste du titane argent chaud sur fond `#EAE4DC` sans contour artificiel) |
| **Priorité** | **Indispensable** | **Indispensable** | **Indispensable** | **Facultatif / Ajustable** *(remplaçable par vue duo sans boîtier si `v007` échoue en LookDev)* | **Indispensable** |

---

## 2. Vérification arithmétique des durées

$$2{,}50\text{ s} + 2{,}50\text{ s} + 3{,}00\text{ s} + 2{,}50\text{ s} + 2{,}50\text{ s} = 13{,}00\text{ s}$$
$$60 + 60 + 72 + 60 + 60 = 312\text{ frames à }24\text{ fps exacts.}$$
