# Proposal — bounded artifact-suitability gate demo (post-campaign, approval-gated)

**Status: proposal only — no runs without owner approval.** Fills the
specific missing criterion: **data flywheel** — does a newly captured
record change a later decision without manual repair? Secondary:
complexity reduction (measured setup/intervention effort vs a
conventional baseline). Labeled a post-campaign demonstrator — not
proof of historical prevention, no change to scored artifacts.

## Design

**Task family** — artifact + declared consumer contract → verdict:
- accept (contract satisfied), reject (contract violated), or
  **unknown** (insufficient evidence — must stay unknown, never
  resolve to approval).

**Case classes** (include favorable AND unfavorable — not selected to
force a win):
1. Superseded artifact offered for reuse.
2. Crop-length artifact offered to a full-length consumer.
3. Lineage conflicting with a declared input-tier rule.
4. Missing provenance — must yield `unknown`.
5. Clean artifact correctly accepted (control — flat should also pass).
6. Semantically-described conflict where flat retrieval should work
   (the record's own text is similar to the query — favorable-to-flat
   control).

**Three arms, same underlying facts:**
- **A — pinned Stella engine** (`engine/` slice, commit `6f127a64`,
  same code the validated evaluator ships): declared-edge consult on.
- **B — conventional structural baseline**: same records + same
  declared relationships in a plain adjacency map + version/status
  filtering + manifest/hash-join. Equal information, no edge semantics
  advantage.
- **C — strong flat/hybrid**: relationship/version facts made
  textually searchable, declared retrieval+rerank budget.

Retrieval produces an evidence set; a **shared deterministic checker**
(same code all arms) emits the verdict — retrieval is measured, the
checker is constant.

**Flywheel probe (the new measurement):** after arm-A/B/C pass 1,
inject one new record (e.g. a late supersession notice) and re-run
affected cases. Measure: does the next verdict update without manual
index repair? Manual interventions counted separately.

## Measured outcomes

- Correct accept / reject / unknown per arm (predeclared keys).
- Manual interventions after initial setup (the flywheel metric).
- Setup effort (lines/config written) + runtime per arm.
- Decisive-record coverage.

## Budgets and stop conditions

- ≤ 8 case instances × 3 arms × 2 passes; local models/scripts only,
  **$0**; ~half a day effort cap.
- **Stop conditions**: (a) any arm needs >1 manual repair to stay
  correct → record and stop; (b) ties everywhere → report the tie,
  that's a valid result; (c) scope creep beyond 8 cases → cut.
- **Strongest falsifier**: the conventional baseline (B) matches
  outcomes with less setup/maintenance effort — reported as such.

## What it would support if it works

"Adding one record updated the next suitability verdict without
manual repair" — a concrete data-flywheel demonstration, which the
current evidence set lacks. If B ties with less effort, the
contribution narrows to integrated evidence handling — still reported.
