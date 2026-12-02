# Motion Graphics Production Lab — Instructions Permanentes des Agents IA

Ce document est chargé automatiquement par Antigravity / Gemini pour tout le workspace `Motion Design Lab`. Il constitue le point d'entrée obligatoire avant toute action.

## 1. Nature et priorité stratégique du laboratoire
- **Priorité stratégique :** Bâtir un laboratoire polyvalent, reproductible, automatisable et pilotable par agents IA (CGI/produits, 2D/3D, logos, Hero web, démos UI/apps, micro-interactions, typo cinétique, pubs, réseaux sociaux), de la DA à l'export et la capitalisation.
- **Distinction obligatoire :** Toujours séparer **Améliorer une production** (qualité d'un livrable précis) et **Améliorer le laboratoire** (outils, scripts, presets, templates, QA, skills réutilisables). En cas de concurrence, la priorité revient au **développement du laboratoire**, sous réserve d'une production pilote conforme à son objectif.
- **Statut NOVA ONE :** **Pilote clôturé (`2026-12-02`)** — aucune `Mission 13B`, aucune `R5` et aucun nouveau rendu autorisés ; livrables archivés en lecture seule (priorité : capitalisation Lab & nouveaux pilotes).

## 2. Démarrage obligatoire de toute nouvelle conversation / sous-agent
1. Lire intégralement [`LAB_STATUS.md`](./LAB_STATUS.md) (mission active, roadmap, décisions figées, inventaire matériel/logiciel réel).
2. Selon la tâche, charger à la demande :
   - Règles durables & architecture : [`Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md`](./Motion_Graphics_Production_Lab_Charte_et_Architecture_v0.4.md)
   - Procédures, rôles & gouvernance agents : [`Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.3.md`](./Motion_Graphics_Production_Lab_Guide_Maitre_Agents_IA_v1.3.md)
   - Historique & erreurs passées : [`Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md`](./Motion_Graphics_Production_Lab_Journal_de_Progression_v0.8.md) (sections `>= 20` en priorité)
   - Références méthodologiques : [`Motion_Design_Engineering_Playbook_Agent_IA.md`](./Motion_Design_Engineering_Playbook_Agent_IA.md) et [`Manifeste_du_Motion_Design_Avancé___Directives_pour_Agent_IA.md`](./Manifeste_du_Motion_Design_Avance%CC%81___Directives_pour_Agent_IA.md) (non normatif).
3. Ne jamais relancer une tâche déjà terminée sans instruction explicite ; ne jamais supposer qu'un outil est installé sans l'avoir vérifié.

## 3. Règles non négociables
1. **Neutralité technologique & filtrage IA :** Tout outil du pipeline principal doit être pilotable de manière fiable par agent (CLI, API, SDK, script Python/TS, ou MCP documenté). Ne jamais figer un moteur global avant benchmark comparatif approuvé par l'utilisateur.
2. **Respect du matériel (`MacBook Air Apple M1 · 8 Go RAM unifiée · ~44 Go libres`) :**
   - Éviter les scènes monolithiques lourdes ; privilégier proxys légers, lots courts par plan et mesure mémoire/durée (voir `LAB_STATUS.md`).
   - `Blender 5.1.0` (`/Applications/Blender.app/Contents/MacOS/Blender -b`) déclenche `SIGSEGV` dans le sandbox standard ; utiliser l'exécution autorisée hors sandbox uniquement pour Blender.
3. **Le rendu réel et l'inspection priment sur le code :** Inspecter réellement images, planches et métriques `ffprobe` avant de conclure.
4. **Préservation stricte des livrables versionnés :** Ne jamais supprimer, déplacer ou écraser d'anciens projets (`Greybox_v004`–`v007`, `References`) ni les archives documentaires (`Charte v0.2`/`v0.3`, `Guide Maître v1.1`/`v1.2`, `Journal v0.7`).
5. **Vocabulaire des statuts :** Utiliser **`PROPOSÉ`**, **`À TESTER`**, **`TESTÉ`**, **`VALIDÉ`**, **`NON CERTIFIÉ`**, **`ABANDONNÉ`**, **`REMPLACÉ`**. Ne jamais déclarer une validation artistique humaine à la place de l'utilisateur.
6. **Gouvernance anti-dérive (`R1–R4`, filtre 4 questions & clôture) :**
   - Cycle limité à **`R1`** (exploitable) $\to$ **`R2`** (défauts importants) $\to$ **`R3`** (stabilisation) $\to$ **`R4`** (intégration contrôlée si nécessaire). **Aucune série automatique `R5+`.** Toute révision supplémentaire exige un défaut bloquant démontré + problème/justification/périmètre/critères d'acceptation/clôture + autorisation humaine distincte.
   - Avant toute proposition d'amélioration, vérifier : (1) défaut concret, (2) bénéfice mesurable, (3) justification coût/risque, (4) nécessité pour l'objectif initial ; reporter/abandonner sinon.
   - Distinguer **défaut bloquant** / **amélioration importante** / **préférence esthétique** ; refuser de présenter une amélioration facultative comme nécessaire ; signaler tout risque de prolongation inutile ; rappeler l'objectif initial avant toute révision ; proposer la clôture dès les 6 critères satisfaits (la perfection absolue n'est pas un critère).
7. **Autorisations strictes :** Ne pas installer de logiciel lourd, ne rien acheter, ne pas lancer de rendu massif sans accord humain. **Une suggestion, une recommandation ou une interprétation d'un agent ne constitue jamais une autorisation humaine.** Toute modification dépassant le périmètre explicitement approuvé doit être suspendue jusqu'à une nouvelle autorisation ; aucune autorisation ponctuelle ne vaut autorisation générale.

## 4. Clôture de mission & mémoire persistante
À la fin de toute mission importante (et avant le compte rendu final), activer [`.agents/skills/lab-mission-closeout/SKILL.md`](./.agents/skills/lab-mission-closeout/SKILL.md) pour actualiser [`LAB_STATUS.md`](./LAB_STATUS.md), ajouter une entrée datée au Journal courant, et lister fichiers créés, modifiés et préservés.
