# Audit receipts

This directory carries a **curated challenge-only evidence subset**. It is not
a copy of the internal audit store, run workspace, council transcript,
dataset, weights, checkpoint, mesh or video payload. Absolute host paths,
cloud project and bucket identifiers are intentionally replaced by artifact
hashes and release-relative descriptions.

## Contents

- `20261031/tier2_evidence_summary.json` — Tier-2 saved-output evidence:
  independent 30-episode integrity/readback result, retained runtime pins,
  the unmodified official packer rejection, and the independent input-origin
  hash classification. It records six Tier-1-conditioned episodes under
  Tier-2 labels and the remaining diagnostic/eligibility caveats.
- `20261031/ep18_variant_summary.json` — the completed Tier-3 ep18
  3.072M-step variant: its measured failure, configuration deviations from
  the selected recipe, and the bounded object-lineage check that passed.
  It does not certify human-stream origin or whole-entry eligibility.
- `20261031/review_index.json` — review execution metadata only: seat names,
  artifact hashes, response hashes and timestamps. Raw prompts, transcripts
  and private adjudication material remain internal.
- `20261031/audit_scorecard.json` — measured performance of the audit
  process itself: 21 journal entries split into system catches (15),
  human-caught misses (5) and resource notes (1), with explicit
  limitations. Evidence that the review trail catches real defects —
  including its own earlier state — while recording where it did not.

## Evidence boundary

A `PASS` in these files applies only to the named check. It never upgrades
diagnostic outputs to submission eligibility, a completed variant to a valid
recipe, or a numerical consistency check to permitted-input provenance.
Likewise, a receipted artifact is not proof of runtime or eligibility unless
that claim is separately evidenced.

The raw underlying artifacts remain in controlled internal evidence storage.
If a claim is omitted here, it is not being made.
