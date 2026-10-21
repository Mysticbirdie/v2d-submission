# Methodology: Multi-Agent Review and Adjudication Gates

This repository was produced under a deliberate engineering methodology:
every load-bearing change is drafted by a builder, then adversarially
reviewed by independent agent reviewers, then gated by a council
ruling before launch. The intent is auditable episodic memory for
embodied-agent work — decisions are captured as durable, queryable
artifacts rather than conversation history, and every shipped artifact
carries provenance that can be traced back through those gates.

## Pipeline

1. **Draft** — the builder produces the change plus an explicit
   statement of assumptions, blast radius, and acceptance criteria.
2. **Adversarial review** — independent reviewers attempt to falsify
   the change: probe-order and semantic mismatches, scale/overflow
   analysis, eligibility and provenance traps. Verdicts are GO /
   NO-GO with named blockers, not advisory comments.
3. **Council gate** — conflicting reviewer verdicts are adjudicated
   against evidence; rulings are binding and recorded.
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
