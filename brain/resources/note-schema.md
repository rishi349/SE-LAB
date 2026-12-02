---
title: Note Schema
para: resource
status: distilled
tags: [process, brain]
requirements: [PC-1, PC-2, PC-4]
updated: 2026-12-02
---
# Note Schema

Every note in `inbox/`, `projects/`, `areas/` and `resources/` starts with this frontmatter
(checked by `python -m scripts.check_repo`):

```yaml
---
title: Idempotency            # human title
para: area                    # inbox | project | area | resource (must match the folder)
status: distilled             # raw (unchecked) | distilled (summarised, linked, checked vs code)
tags: [ledger]
requirements: [FR-2]          # SRS IDs this note supports
adrs: [ADR-0005]              # ADRs that cite this note
sources: [app/..., https://...]
updated: 2026-12-02
---
```

Body: `# Title`, a one-line **Summary**, `## Key points`, `## Related` with `[[wikilinks]]`.

A note becomes **distilled** when: it has a summary, every claim was checked against the code or a
cited source, and it links to related notes. Only distilled notes may be cited by ADRs and skills (PC-4).
See [[glossary]] · [[index]].
