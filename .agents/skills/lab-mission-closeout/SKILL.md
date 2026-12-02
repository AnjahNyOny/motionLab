---
name: lab-mission-closeout
description: >-
  Use this skill at the end of every significant Motion Graphics Production Lab
  mission to update persistent workspace memory (LAB_STATUS.md and the active
  Journal_de_Progression), enforce status discipline, verify non-modification
  of archived deliverables, and prepare clean inter-conversation handoff.
---

# Lab Mission Closeout & Persistent Memory Update

Execute this checklist before writing the final user report of any substantial mission.

## 1. Verify Evidence & Statuses
- Confirm every claimed file, path, dimension, timing, render, or command exit code was directly observed after the final edit.
- Tag every item strictly with **`PROPOSÉ`**, **`À TESTER`**, **`TESTÉ`**, **`VALIDÉ`**, **`NON CERTIFIÉ`**, **`ABANDONNÉ`**, or **`REMPLACÉ`**.
- Never upgrade an untested component, silhouette look, or mechanical assumption to `VALIDÉ`.

## 2. Update Operational Memory (`LAB_STATUS.md`)
Read [LAB_STATUS.md](../../../LAB_STATUS.md) and apply targeted edits:
1. Update **Mission actuellement autorisée** and **Prochaine phase proposée**.
2. Record any new human or technical decision in **Décisions stratégiques et techniques actives** (marking superseded decisions rather than rewriting history silently).
3. Update **Roadmap globale** statuses (`À TESTER` -> `TESTÉ` / `VALIDÉ` only when actually inspected).
4. Register any newly tested/validated script or installed tool under **Environnement matériel et outils**.
5. Keep `LAB_STATUS.md` concise (`< 8 KB`).

## 3. Append to the Active Journal of Progression
Open the latest `Motion_Graphics_Production_Lab_Journal_de_Progression_v*.md` in the workspace root (currently `v0.8`) and append one concise, dated section:
- **Objectif & Périmètre**
- **Modifications & Livrables** (clickable relative paths)
- **Faits observés vs Hypothèses / Non certifié**
- **Erreurs rencontrées & Solutions** (feed the experience registry)
- **Décisions remplaçant d'anciennes règles** (if any)

Do NOT rewrite historical sections or modify archived versions (`v0.7`, `v0.2`, `v1.1`).

## 4. Update Structural Docs Only When Durable Rules Change
- Edit `AGENTS.md` (and `CLAUDE.md` if needed) **only** if a workspace-wide rule, startup order, or hardware constraint changed. Keep `AGENTS.md` strictly `< 6 KB` (well under Antigravity's `24 KB` per-file cap) and **without YAML frontmatter**.
- Evolve `Charte_et_Architecture` or `Guide_Maitre` into a new version only when durable governance or multi-agent workflow rules change.
- Update `Motion_Design_Engineering_Playbook_Agent_IA.md` only with techniques that passed the 5-step promotion path (*Observation -> Hypothèse -> Solution testée -> Solution validée -> Ressource réutilisable*).

## 5. Final Integrity & Handoff Check
- Verify archived projects (`Greybox_v004`–`v007`, `References`) and prior doc versions remain untouched.
- In the final response, explicitly report: files created, files updated, files intentionally left unchanged, items `NON CERTIFIÉ`, and exact next step awaiting human authorization.
