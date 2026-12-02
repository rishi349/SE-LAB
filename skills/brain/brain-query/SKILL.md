---
name: brain-query
description: Answer questions about the Financial Ledger project from the Second Brain in brain/, citing the notes used, and draft ADR or design text from stored knowledge. Use when someone asks why something was designed a certain way.
---

# brain-query (SRS SK-6)

Answers questions from what the team has written down, with citations, instead of from memory.
Start at the [Index](../../../brain/index.md); cite only [distilled notes](../../../brain/resources/note-schema.md)
as authoritative.

## Steps
1. **Find candidate notes**
   - Read `brain/index.md` and pick notes whose titles match the question.
   - Search the vault:
     ```bash
     grep -ril "<keyword>" brain/ docs/adr/ docs/DESIGN.md
     ```
2. **Read them in this order of authority**
   1. `status: distilled` notes in `areas/` and `resources/`
   2. ADRs in `docs/adr/` and `docs/DESIGN.md`
   3. `status: raw` notes in `inbox/` — say they are unreviewed
   4. `archive/` — history only; say it is superseded
3. **Answer** in a few sentences, then list citations as paths, e.g.
   `brain/areas/idempotency.md`, `docs/adr/0005-idempotency-key-on-transaction.md`.
4. **If the vault has no answer**, say so plainly — do not guess — and append an open question to
   `brain/log.md`: `| YYYY-MM-DD | brain-query | open question: <question> |`.
5. **Drafting an ADR**: copy `docs/adr/0000-template.md`, fill Context/Decision/Consequences from
   the cited notes, and add a "Brain notes" line linking at least one distilled note (PC-4).

## Example
Q: "Why is the idempotency key stored on the transaction row?"
A: It makes duplicates impossible at the database level with one `UNIQUE(sender_user_id,
idempotency_key)` constraint, without a second table. Sources: `brain/areas/idempotency.md`,
`docs/adr/0005-idempotency-key-on-transaction.md`.
