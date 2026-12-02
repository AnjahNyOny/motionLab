# LAB_STATUS — État Opérationnel Officiel (Mémoire Vive)

**Dernière mise à jour :** 2026-12-02 (après **clôture officielle et post-mortem du pilote NOVA ONE**)  
**Source de vérité opérationnelle :** à lire en début de chaque session (voir [`AGENTS.md`](./AGENTS.md)).

---

## 1. État opérationnel & clôture officielle du pilote NOVA ONE
- **Statut NOVA ONE : PILOTE OFFICIELLEMENT CLÔTURÉ (`2026-12-02`)** — décision humaine actée ; **aucune `Mission 13B`, aucune `R5` et aucun nouveau rendu autorisés.**
  - **Intégration technique R4 :** **`VALIDÉ`** (`2` micro-contrôles `Cycles 1080p` + préviz `312 f` `EEVEE 540p` [`NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Videos/NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4) + QA `PASS`).
  - **Correction de conformité D5 (`SHOT_04B`) :** **`VALIDÉ`** ([`NOVA_ONE_SHOT_04B_r4_compliant.blend`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend), [`master_render_preset_r4_compliant.json`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Config/master_render_preset_r4_compliant.json), audit [`shot04b_d5_compliance_audit.json`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Metrics/shot04b_d5_compliance_audit.json)).
  - **LookDev :** évalué humainement sur les planches (`Board_R4_01`–`05`) et la prévisualisation (favorable pour clôturer le pilote, **sans certification d'un film final prêt à livrer**).
  - **Hors périmètre / non livré :** film final `Cycles 1080p` (`312 f`) **non produit** (`ABANDONNÉ`) ; audio final et micro-grain anti-banding `8-bit` **non finalisés** (`NON CERTIFIÉ`).
- **Prochaine phase proposée (`[PROPOSÉ]` / `[EN ATTENTE D'AUTORISATION HUMAINE]`) :**
  1. **Capitalisation Lab :** transformer les briques validées sur NOVA ONE (preset JSON, bibliothèque `render_preset_lib`, assemblage `FFmpeg`, QA automatisée, contrôle SHA-256, skills agents) en ressources génériques réutilisables.
  2. **Nouveaux pilotes de polyvalence :** tester le laboratoire sur d'autres catégories (démos UI/apps, Hero web, logo/typographie cinétique, motion 2D/3D).

---

## 2. Décisions stratégiques et techniques actives (à ne pas remettre en cause sans accord)

| Décision | Statut | Portée |
|---|---|---|
| **Clôture officielle du pilote NOVA ONE** (`13B` / `R5` / nouveaux rendus interdits) | `VALIDÉ` | Pilote clôturé le `2026-12-02` ; tous livrables préservés en lecture seule |
| **Priorité Lab** : laboratoire polyvalent, reproductible, automatisable > perfectionnisme pilote | `VALIDÉ` | En concurrence, développer le Lab prime (sous réserve d'un pilote conforme) |
| **Règle d'autorisation stricte :** une suggestion, recommandation ou interprétation d'un agent ne constitue **jamais** une autorisation humaine | `VALIDÉ` | Tout dépassement de périmètre est suspendu jusqu'à nouvelle autorisation (`AGENTS.md`, `Charte v0.4`, `Guide v1.3`) |
| **Gouvernance anti-dérive :** cycles `R1–R4`, aucune `R5+` auto, filtre 4 questions, 6 critères de clôture | `VALIDÉ` | Révision supplémentaire uniquement sur défaut bloquant + 5 éléments + accord distinct |
| **Références NOVA ONE archivées (lecture seule) :** `master_render_preset_r4_compliant.json` + `NOVA_ONE_SHOT_04B_r4_compliant.blend` + `SHOT_{01,02,03,05}_r4.blend` (et originaux `M13A *_prod.blend`, `R4`, `v004–v007`) | `VALIDÉ` | Base de référence complète pour la capitalisation post-pilote |
| Architecture hybride (`EEVEE` préviz + `Cycles Metal` lots + `SVG+rsvg` + `FFmpeg libx264` + `ffprobe`) | `VALIDÉ` (réf. pilote) | Validée pour 3D produit ; moteurs 2D/UI/web avancés Lab restent `À TESTER` |
| Préservation intégrale `Projects/NOVA_ONE/`, `References`, docs `v0.2`/`v0.3`/`v1.1`/`v1.2`/`v0.7` | `VALIDÉ` | Lecture seule stricte, vérifiée par SHA-256 |

---

## 3. Roadmap globale du Motion Graphics Production Lab

| Phase | Objectif | Statut | Prérequis humain |
|---|---|---|---|
| **Missions 01–12.2** | Cadrage, Greybox `v004–v007`, DA **C révisée**, Storyboard, Benchmarks, Pilote `1080p` | `VALIDÉ` | Livrables archivés |
| **Mission 13A, 13A-R..R4 & Conformité D5** | Preset maître, `5` scènes, arbitrages `D1–D8`, micro-contrôles `1080p`, préviz `312 f`, conformité `SHOT_04B` | `VALIDÉ` *(pilote)* | Pilote évalué humainement |
| **Mission Gouvernance (`v0.4` / `v1.3`)** | Règles `A`–`E`, cycles `R1–R4`, non-autorisation implicite dans Charte, Guide, `AGENTS.md` | `VALIDÉ` | Actif sur tout le workspace |
| **Mission 13B (NOVA ONE `312 f` `1080p`)** | Rendu final `Cycles Metal 1080p` de NOVA ONE | `ABANDONNÉ` | Non autorisée ; pilote clôturé |
| **Clôture & Post-mortem NOVA ONE** | Clôture documentaire, inventaire de référence et capitalisation des enseignements (`Journal §36`) | `VALIDÉ` | Terminé le `2026-12-02` |
| **Capitalisation Lab & Nouveaux Pilotes** | Templates/presets/scripts/QA génériques + tests polyvalence (UI/apps, Hero web, 2D/typo) | `PROPOSÉ` *(priorité active)* | **Autorisation humaine requise** |

---

## 4. Environnement matériel et ressources de référence (vérifié le 2026-12-02)

### Matériel & logiciels
- **Machine :** MacBook Air `Apple M1` (`8` CPU / `7` GPU Metal), **`8 Go` RAM unifiée**, **`~44 Go` libres** (`228 Go`), `macOS 27.2.1` (`thermalState=0` en lots `12–15 f` `1080p` + pauses `60 s`, pic RSS `2,89 Go`, swap jusqu'à `4,45 Go`).
- **Installés :** `Blender 5.1.0` (CLI hors sandbox requis car `SIGSEGV` en sandbox), `FFmpeg 9.0.1` + `ffprobe`, `rsvg-convert`, `Figma 126.3.12` (+ MCP `[À TESTER]`), `Python 3.11.3` (`pillow`, `numpy`, `torch`, `demucs`, `whisper`), `Node v21.7.1`, `Deno 2.9.6`, `Godot 4.7.2`, `Audacity 3.7.1.0`, `Inkscape 1.0`, `OBS 32.1.2`, `HandBrake 1.6.1`, `git 2.54.0`.
- **Confirmés ABSENTS :** `CapCut`, `DaVinci Resolve`, `Adobe CC`, `sox`, `imagemagick`, `playwright`.

### Ressources de référence NOVA ONE archivées (candidats capitalisation Lab)
- **Preset conforme de référence :** [`master_render_preset_r4_compliant.json`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Config/master_render_preset_r4_compliant.json) (scène conforme [`NOVA_ONE_SHOT_04B_r4_compliant.blend`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scenes/NOVA_ONE_SHOT_04B_r4_compliant.blend) + `SHOT_{01,02,03,05}_r4.blend`).
- **Scripts vérifiés :** [`render_preset_lib_r4.py`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/render_preset_lib_r4.py), [`06_assemble_r4_312f.py`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/06_assemble_r4_312f.py), [`07_qa_and_boards_r4.py`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/07_qa_and_boards_r4.py), [`08_fix_shot04b_d5_compliance.py`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/08_fix_shot04b_d5_compliance.py), ainsi que [`v007_diagnostics_plots.py`](./Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Scripts/v007_diagnostics_plots.py) et [`v007_audit.py`](./Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Scripts/v007_audit.py).
- **Rapports & audits clés :** [`Mission_13A_R4_Integration_Report.md`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Mission_13A_R4_Integration_Report.md), [`SHOT_04B_D5_Compliance_Report.md`](./Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/SHOT_04B_D5_Compliance_Report.md), [`Journal v0.8 §36`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md).

---

## 5. Répartition type des rôles d'agents (`[PROPOSÉ]`)
1. **Producteur / Orchestrateur** (cadence, garde-fou `R1–R4`, filtre 4 questions, non-autorisation implicite, budget RAM/disque, clôture).
2. **Directeur Artistique & Storyboarder** (brief, références, storyboard, animatique).
3. **Artiste Technique 3D** (LookDev, caméras, animation, lots de rendu).
4. **Motion Designer 2D / Typographe** (titres cinétiques, UI animées, alpha).
5. **Compositeur / Monteur / Sound Designer** (couches, montage `FFmpeg`, `-14 LUFS`, export).
6. **Contrôleur Qualité Indépendant** (inspection planches/vidéo + `ffprobe` + tri bloquant vs facultatif).
