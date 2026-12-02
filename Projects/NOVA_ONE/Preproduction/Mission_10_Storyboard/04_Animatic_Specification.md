# 04 — Spécification de l'Animatique de référence (`24 fps`)

**Fichier vidéo produit (maquette 2D) :** [`Animatic/Animatic_NOVA_ONE_v01_540p_24fps.mp4`](./Animatic/Animatic_NOVA_ONE_v01_540p_24fps.mp4)  
**Planche QA extraite du MP4 :** [`Animatic/Animatic_Contact_Sheet_24fps.png`](./Animatic/Animatic_Contact_Sheet_24fps.png)  
**Hypothèse de cadence :** **`24 fps`** (`[À CONFIRMER]` par validation humaine avant Mission 11 ; `312 frames` exactes, `f000` à `f311`, durée totale `13,00 s`).  
**Statut :** Maquette temporelle et rythmique **`TESTÉ` / `PROPOSÉ`** (`NON CERTIFIÉ` pour le rendu 3D Blender final).

---

## 1. Spécification frame par frame (`f000..f311`)

| Plan | Plage frames | Durée | État initial (`start`) | Mouvement & Courbe d'easing | Temps de pause / Respiration (*Hang Time*) | État final (`end`) |
|---|---|---:|---|---|---|---|
| **SHOT_01** | `f000–f059` (`60 f`) | `2,50 s` | `f000` : fond `#16181C`, profil `v006 B` à `35 %` de luminance, échelle `0,94`, ondes cuivre à rayon minimal (`10–14 % H`) | Éveil lumineux `f000–f015` (`ease-out cubic`) ; croissance échelle `0,94 → 1,00` et expansion des deux ondes jusqu'à `f042` (`ease-out cubic`) | **`f042–f059` (`18 f` = `0,75 s`)** : silence visuel immobile sur la silhouette et l'onde figée | `f059` : profil centré net, ondes stabilisées, prêt pour coupe |
| **SHOT_02** | `f060–f119` (`60 f`) | `2,50 s` | `f060` : vue 3/4 `85 mm` (`v006 B`), zoom `1,00`, balayage lumineux (*Light Sweep*) à gauche (`18 % X`) | Push-in caméra continu `1,00 → 1,06` (`ease-in-out cubic`) + balayage spéculaire traversant la double facette (`18 % → 82 % X`) | Aucun arrêt complet (plan de tension sculpturale menant au *Match Cut*) | `f119` : zoom `1,06`, **amorce *Match Cut* `f116–f119`** (cercle cuivre se contractant sur la tête acoustique) |
| **SHOT_03** | `f120–f191` (`72 f`) | `3,00 s` | `f120` : bascule instantanée sur `#EAE4DC` (*Match Cut #1*) ; paire symétrique `v006 B` espacée à `±12,8 % W` (aucune collision) | Écartement stéréo fluide `±12,8 % → ±21,0 % W` (`f120–f156`, `ease-out cubic`) + expansion de 3 ondes 2D (`f120–f160`) + montée fondu texte *« Sound, sculpted. »* (`f134–f154`) | **`f156–f191` (`36 f` = `1,50 s`)** : **grande respiration centrale** (les écouteurs et le texte sont totalement calmes) | `f191` : paire stéréo stable, ondes ancrées, accroche lisible |
| **SHOT_04** | `f192–f251` (`60 f`) | `2,50 s` | `f192` : boîtier `v007` fermé en silhouette douce sur `#EAE4DC`, zoom `1,05` | Recul respirant `1,05 → 1,00` (`f192–f251`) + ouverture fluide du couvercle (`f198–f228`, `ease-in-out cubic`) | **`f228–f243` (`16 f` = `0,67 s`)** : boîtier ouvert lisible avant fermeture par masque | `f251` : **amorce *Hard Masking #2* (`f244–f251`)** : rideau `#16181C` + filet `#C98A54` balayant `0 → 100 % X` |
| **SHOT_05** | `f252–f311` (`60 f`) | `2,50 s` | `f252` : suite du *Hard Masking* (`f252–f259`) découvrant `#EAE4DC` de gauche à droite ; écouteur 3/4 à `6 % X` | Glissement d'installation écouteur (`6 % → 10 % X`, `f252–f272`, `ease-out`), entrée texte `NOVA ONE` + point cuivre (`f252–f270`) et sous-titre (`f264–f278`) | **`f272–f311` (`40 f` = `1,67 s`)** : **respiration finale immobile** pour lecture et mémorisation de la marque | `f311` : packshot équilibré immobile jusqu'à `13,00 s` |

---

## 2. Table exacte des synchronisations Image ↔ Son

| Repère temporel | Frame (`24 fps`) | Événement visuel | Événement sonore (`48 kHz` stéréo) |
|---|---|---|---|
| `00:00.00` | `f000` | Éveil progressif de `SHOT_01` sur `#16181C` | Fade-in doux (`0,35 s`) de la nappe harmonique grave chaude (`D2 / A2 / D3`) |
| `00:01.75` | `f042` | Fin d'expansion de l'onde cuivre (`SHOT_01` *hang time*) | Maintien pur de la nappe sans percussion |
| `00:02.50` | `f060` | Coupe nette vers `SHOT_02` (*Light Sweep* sur double facette) | Prolongation continue de la nappe (montée harmonique subtile jusqu'à `f119`) |
| **`00:05.00`** | **`f120`** | **Transition majeure #1 : *Match Cut* `#16181C` → `#EAE4DC`** | **Transitoire sec #1** + ouverture immédiate de l'accord stéréo chaud et lumineux |
| `00:06.50` | `f156` | Stabilisation de la paire stéréo (`SHOT_03` *hang time*) | Résonance stéréo stable et respirante |
| **`00:08.25`** | **`f198`** | Début d'ouverture fluide du boîtier (`SHOT_04`) | **Transitoire doux #2** (signature mécanique feutrée) |
| **`00:10.50`** | **`f252`** | **Transition majeure #2 : *Hard Masking* découvrant `SHOT_05`** | **Transitoire sec #3** marquant l'ancrage du packshot final |
| `00:11.33–13.00` | `f272–f311` | Tenue immobile finale (`1,67 s`) | Tenue de l'accord final puis *fade-out* progressif sur `12,15–13,00 s` |

---

## 3. Métriques `ffprobe` vérifiées sur l'animatique produite

Mesures relevées directement après génération par `Scripts/build_storyboard_and_animatic.py` :
- **Conteneur :** MP4 (`mov,mp4,m4a,3gp,3g2,mj2`), taille **`714 528` octets** (`~698 Ko`), débit global **`439 709` bps**, durée **`13,000000` s**.
- **Flux vidéo (`stream 0`) :** `h264` (`libx264`), **`960 × 540`**, **`24/1` fps**, **`312` frames**, `yuv420p` progressif.
- **Flux audio (`stream 1`) :** `aac` (`LC`), **`48 000` Hz**, **`2` canaux (stéréo)**, `611` frames audio.

---

## 4. Limites explicites de cette animatique (`NON CERTIFIÉ`)

1. Les plans utilisent les **images fixes Greybox `v006 B` et `v007` re-gradées en 2D** : les rotations 3D réelles (`SHOT_02`), l'ouverture mécanique du couvercle (`SHOT_04`, simulée ici par fondu `15_case_closed` → `14_case_open_earbuds`) et le détachement lumineux du titane satiné sur `#EAE4DC` (`SHOT_05`) restent **`NON CERTIFIÉ`** tant qu'ils ne sont pas rendus en 3D.
2. Sur `Animatic_Contact_Sheet_24fps.png` (`f256`, `f296`), on observe directement que le rendu original `01_three_quarter_ext.png` de `v006 B` offre un contraste très doux (faible) contre `#EAE4DC` : en production finale, l'éclairage 3D devra créer une séparation tonale plus franche entre l'argent chaud satiné et le fond pierre claire.
3. La piste audio maquette est une synthèse harmonique indicative Python (`numpy`/`wave`), non un mixage musical final normalisé LUFS.
