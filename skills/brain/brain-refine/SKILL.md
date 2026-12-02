---
name: brain-refine
description: Organise the Second Brain in brain/ — move notes into PARA folders, fix frontmatter, merge duplicates, repair wikilinks, update index.md and record the run in log.md. Use after adding notes or before a stage submission.
---

# brain-refine (SRS SK-5)

Keeps `brain/` tidy so ADRs and skills can cite **distilled** notes. Note format:
[Note schema](../../../brain/resources/note-schema.md). Vault map: [Index](../../../brain/index.md).

## Steps
1. **List what needs work**
   ```bash
   python -m scripts.check_repo
   ```
   Also open every note in `brain/inbox/`.
2. **File each inbox note** into the right PARA folder:
   - `projects/` — has a deadline (a stage, a feature in progress)
   - `areas/` — ongoing responsibility (ledger, security, testing…)
   - `resources/` — reference material (glossary, research)
   - `archive/` — finished or superseded (old drafts, done projects)

   Use `git mv` so history is kept. Set `para:` in the frontmatter to match the folder.
3. **Merge duplicates.** If two notes cover the same topic, keep one, move the unique points
   into it, and replace the other with a link (or archive it).
4. **Distil.** A note becomes `status: distilled` only when it has a one-line Summary, its claims
   were checked against the code or a cited source, and it links to related notes. Otherwise
   leave `status: raw`.
5. **Repair links.** Rename `[[wikilinks]]` to the new file names; link requirement IDs (FR-x,
   PC-x), ADRs and PRs where relevant (PC-2).
6. **Update `brain/index.md`** so every note in projects/areas/resources/inbox is listed once.
7. **Record the run** — append one row to `brain/log.md`:
   `| YYYY-MM-DD | brain-refine (<your name>) | moved N, merged N, fixed N links |`
8. **Verify** — `python -m scripts.check_repo` must print `Repository structure: OK`.
9. Commit on a feature branch and open a PR into `dev` (PC-6). Never edit `brain/archive/` content
   except to add files.

## Rules
- Never delete information without archiving it.
- Never mark a note distilled that you have not checked against the code.
- No secrets, tokens or personal data in notes (SK-8).
