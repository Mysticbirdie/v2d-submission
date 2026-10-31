# Methodology: Multi-Agent Review and Adjudication Gates

This repository was produced under a deliberate engineering methodology:
every load-bearing change is drafted by a builder, then adversarially
reviewed by independent agent reviewers, then gated by a council
ruling before launch. The intent is auditable engineering evidence for
embodied-agent work — decisions are captured as durable artifacts rather
than conversation history. Review output is advisory; official tools,
hashes, retained receipts and measured results are primary evidence.

## Pipeline

1. **Draft** — the builder produces the change plus an explicit
   statement of assumptions, blast radius, and acceptance criteria.
2. **Adversarial review** — independent reviewers attempt to falsify
   the change: probe-order and semantic mismatches, scale/overflow
   analysis, eligibility and provenance traps. Verdicts are GO /
   NO-GO with named blockers, not advisory comments.
3. **Council gate** — reviewer verdicts are adjudicated against primary
   evidence. A council ruling is a decision aid, not an eligibility or
   organizer ruling.
4. **Ship** — the change lands only after gate clearance, with the
   ruling and evidence preserved alongside the artifacts it produced.

## Examples of gates catching real defects

- **Support-asset probe order.** A scene-support gate initially
  enabled support geometry if *any* candidate file carried collision
  shapes. Review caught that the asset loader short-circuits at the
  first *existing* candidate — a shapeless robot-specific file would
  mask a shaped generic fallback and still crash the scene build.
  The gate was rewritten to mirror the loader's exact probe order
  before the fleet relaunched.
- **Hidden memory-bound allocation.** Early runs OOM'd identically at
  reduced world counts. Review of the config surface isolated a
  GPU-resident replay buffer sized at ten million transitions —
  independent of world count — and the override that bounded it to
  the run's actual transition volume.
- **Nondeterministic provenance.** Per-worker regeneration of the
  warm-start checkpoint produced byte-divergent files (unordered
  metadata serialization). The fix stages one canonical init
  checkpoint with a pinned hash that every worker consumes —
  provenance is verifiable rather than assumed.

## Why it matters for audit

The submission's `code_commit_url` points at this repository's
immutable commit. The producing pipeline (`pipeline/t2_blitz_*.sh`),
the per-episode manifest chain (init-hash → final-checkpoint-hash →
trajectory-hash), and this document together let an auditor answer
"what produced this artifact, and who verified it" without trusting
the submitter's word — the review trail is the evidence.


## Measured audit-system performance

The gate methodology is itself measured, not just asserted. An append-only
internal journal records each check, what it caught, and what would have
happened without it. The curated snapshot (`receipts/20261031/audit_scorecard.json`)
covers the 2026-10-29 → 2026-10-31 window: **15 system catches, 5
human-caught misses, 1 resource note** across 21 entries.

Representative catches: a stale ledger claiming nine evaluations were
missing (would have duplicated GPU spend); six Tier-1-conditioned inputs
carrying Tier-2 labels (would have shipped as a complete entry); a
completed 3.072M-step variant whose saved config deviated from the
selected recipe (would have been reported as the recipe's result); a
verifier flag that recorded a rotation source without loading it (would
have read as numerical verification); a throughput measurement showing
the campaign plan was infeasible by ~2 orders of magnitude (would have
been a silent under-trained campaign).

The misses matter as much as the catches. Five defects were caught by
the human owner after the gates passed: an under-trained recipe
embedded in a runbook, a clean-GT threshold used as an operational gate
(a subtle ground-truth leak), a Tier-2 donor result mislabeled as
Tier-3 evidence, a council brief that asked about a pilot configuration
absent from the work order, and an untargeted review invocation that
reached an unrelated draft on a production worktree. Recording them is
deliberate: a scorecard that shows zero misses is evidence of
laundering, not of quality. The current honest claim is **catches
exceed misses and misses are recorded** — not flawlessness, and not a
rate guarantee beyond this window.


## Evidence boundary

A green review, saved artifact, schema pass or package-generation success
does not by itself establish tier-correct input provenance, GPU-runtime
attestation, learned-policy coverage, official metrics or submission
eligibility. Each boundary must be separately evidenced. Current failures
and limitations are preserved in `docs/STATUS_20261031.md` and the curated
`receipts/` directory rather than silently removed.
