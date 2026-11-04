<p align="center">
  <a href="https://ajoru.com"><img src="assets/ajoru-logo-mark.png" alt="Ajoru" width="170"></a>
</p>

<h1 align="center">AJORU</h1>

<p align="center"><i>Intelligence. Taking shape.</i><br>
<a href="https://ajoru.com">ajoru.com</a></p>

<p align="center"><b>NVIDIA Video-to-Robot Challenge — producing code and audit evidence</b><br>
Private organizer-verification repository · not a public release</p>

---

**One developer. No prior robotics experience. A 16 GB M1 in a
solar-powered cabin and ~$1,800 of campaign spend (mostly cloud
credits) — inside a field of specialist academic robotics teams.**

This repository is the producing-artifact side of that campaign. Three
things make it unusual:

- **The released pipeline needed six audited patch families** to
  produce a valid artifact at all — every deviation from stock is
  hash-pinned and disclosed under `pipeline/patches/`.
- **Receipts are first-class artifacts.** Every episode carries REAL
  vs STUB status, checkpoint hashes and stage markers — a floor score
  is never conflated with reconstruction quality.
- **The audit caught what surface checks missed.** A directed
  provenance pass found six episodes consuming released Tier-1 inputs
  under Tier-2 manifests; a checkpoint inventory read 0/30
  ancestry-verified.

Alongside the scored pipeline, the campaign trialed **Stella** — a
persistent artifact-memory layer designed around exactly these failure
classes ("which inputs produced this artifact", "what did we already
try on this failure"). It is named here for context only: no Stella
code or mechanism detail ships in this repository; its standalone
evaluator is provided to organizers through the award channel —
documented in `docs/INNOVATION_AWARD_REPORT.md`.

## Start here

- **`docs/INNOVATION_AWARD_REPORT.md`** — the short award-facing
  argument: contributions, measured boundaries, evaluator context.
- **`docs/TECHNICAL_REPORT.md`** — the chronological evidence archive
  (~312 KB) every claim in this repository resolves back to.
- **`docs/STATUS_20261104.md`** — current audit state (supersedes the
  Oct-31 status where they conflict).

## Scope

- Track 1 reconstruction pipeline (`pipeline/track1_*`, kit hotfixes and
  `reproduce.sh`), preserved for provenance.
- Track 2 policy/evaluation tooling (`pipeline/track2_*`), including the
  independently hash-pinned `track2_donor_eval.py` adapter.
- `docs/` and `receipts/` — current audit state, technical-report evidence
  summaries, and explicit validity caveats.
- `tests/` — regression guards for retired packaging paths and the curated
  evidence contract.

## Current status

**Update (2026-11-04):** Track-1 ep04 completed a clean rerun (574
frames, receipted); the real30 repack is in flight on CPU workers. The
enabling provisional was filed today (USPTO 64/191,372); release gates
still apply. See `docs/STATUS_20261104.md`.

**No new submission-ready package is claimed in this update.**

The latest Tier-2 evidence pass found 30 saved outputs, but the unmodified
official packer rejected episodes 6, 7, 12, 13, 28 and 29. Independent input
hashes show those six consumed released Tier-1 inputs while carrying Tier-2
manifests. See `docs/STATUS_20261031.md` and
`receipts/20261031/tier2_evidence_summary.json`.

The retained ep18 3.072M-step variant completed and failed its prescribed
world-0 stability/object targets. Its configuration differs from the
selected fresh-residual recipe; it is failure evidence for that variant,
not a valid Tier-3 entry or a clean test of that recipe. See
`receipts/20261031/ep18_variant_summary.json`.

## Repository contents

- `pipeline/` — reconstruction, retarget and policy/evaluation glue. The
  Track-2 adapter digest is
  `a84ecbec84b37ea38fb4cb511524ff619eecbbd60b18900836d6af92e578a338`.
- `pipeline/patches/track1_hotfixes_20261015/` — exact producing hotfixes
  for the preserved Track-1 run.
- `docs/INNOVATION_AWARD_REPORT.md` — award-facing report (evaluator
  context, measured contributions, boundaries).
- `docs/TECHNICAL_REPORT.md` — full chronological evidence archive.
- `docs/REPRODUCTION.md` — reproduction notes for each lane, with current
  Track-2 provenance corrected against evidence.
- `docs/METHODOLOGY.md` — the audit method and its limits.
- `docs/STATUS_20261104.md` — current validity state and blockers
  (`STATUS_20261031.md` retained for the Tier-2/Tier-3 findings).
- `assets/` — Ajoru brand marks used by this README.
- `receipts/README.md` and `receipts/20261031/` — curated evidence subset.
  Raw transcripts, datasets, weights and private audit internals are
  intentionally omitted.
- `RELEASE_MANIFEST.yaml` — regenerated shipped-file inventory. The file is
  intentionally self-excluded from its own hash table.
- `pins.yaml` — known artifact/tool pins and the unresolved historical pins.

## Verification

```bash
python3 -m unittest tests/test_20261031_receipts.py
python3 -m unittest tests/test_track2_policy_submission_guard.py
python3 tools/generate_release_manifest.py
```

Do not replace an entry, upload a package, alter a tier label, or stamp a
new code-commit URL onto an old artifact without an independently verified
replacement.

## License

Private — all rights reserved. Shared with the V2D organizers for
evaluation and verification only; no license to use, copy, or
redistribute is granted by this repository. Third-party components are
consumed at run time only (fetched by the operator/evaluator, never
redistributed here); their terms are listed in `THIRD_PARTY_NOTICES.md`
and remain with their owners. Organizer-distributed challenge data and
the evaluation kit are governed by the competition rules.
