<p align="center">
  <a href="https://ajoru.com"><img src="assets/ajoru-hero.jpg" alt="Ajoru — Intelligence. Taking shape." width="840"></a>
</p>

<p align="center"><b>NVIDIA Video-to-Robot Challenge — producing code and audit evidence</b><br>
Public audit-evidence release · producing code, receipts, and reproduction chain</p>

---

**One developer. No prior robotics experience. A 16 GB M1 in a
solar-powered cabin and ~$1,800 of campaign spend (mostly cloud
credits) — inside a field of specialist academic robotics teams.**
Work began October 7, after discovering the challenge through a
LinkedIn launch video, following the September 21 opening.

**Primary campaign: Track 1 and Track 2.** The campaign centered on
two competition entries: Track-1 video→3D reconstruction and Track-2
robot-policy evaluation, with submissions appearing on their respective
leaderboards. The work spanned reconstruction, retargeting,
policy/evaluation tooling, artifact conversion, and submission
validation — leaderboard presence, input-lineage findings, and category
eligibility are reported separately in the status section below.

For Track 1, the campaign progressed through successive reconstruction
submissions — selected human Chamfer improved 67.10→40.60 and object
Chamfer 422.22→88.62 versus the October-16 scored baseline
(−39.5%/−79.0%, within-campaign; receipts in
`docs/FINAL_SELECTIONS_20261104.md`), with the full 30-real-episode
candidate's audited rows missing the freeze window. Track 2 involved
substantial retargeting, policy-rollout, evaluation, and
provenance-audit work — not merely an exploratory pilot.

**What the campaign delivered (final selections, Nov-4 freeze):**

| Board | Selected artifact | Score | Note |
|---|---|---|---|
| T1 cd_h | `track1_ext_v1.parquet` | 40.598 | ref 57526835 |
| T1 cd_o | `pack_vSO_T.parquet` | 88.618 | ref 57961510 |
| T1 acc_h / acc_o / pen | `staged_submission.parquet` (Oct-16) | 0.180 / 0.084 / 0.000 | acc = acceleration error (↓ better) — the staged file is the *lowest*-scoring artifact; pen 0.0 is vacuous floor-separation (see selections page) |
| T2 tier-1 + tier-2 | `track2_blitz30_official.csv` | AUC 0.20048 | uniform 30-ckpt fleet, tier-2-conditioned (disclosed); own reproducibility audit clean — a different artifact set from the Oct-31 lineage finding below |
| T2 tier-3 | `track2_tier3_learned30_v3.csv` | 0.00000 | provisional — eligibility unresolved |
| Track 2, Tier 3 — displayed, not selected | ineligible T2-conditioned entry | ~11th/19 (AUC 0.2120) | not the selected submission |

Confirmed on the competition UI; aggregate displays lag ~24h. **Selected
and scored ≠ category-approved** — caveats and delivery status:
`docs/FINAL_SELECTIONS_20261104.md`.

Executing those tracks on rented, interruptible cloud resources
required documented engineering adaptations to the challenge reference
pipeline:

- **Six audited patch families** addressed memory limits and execution
  failures; the preserved changes are hash-pinned and disclosed under
  `pipeline/patches/`.
- **Resumable execution and artifact receipts** preserved stage
  outputs, checkpoint identities, and explicit REAL/STUB status — a
  floor score is never conflated with reconstruction quality.
- **Consumer-contract checks** examined input lineage, frame coverage,
  representation conventions, and artifact suitability — not merely
  whether output files exist. The ep04 saga — five distinct failure
  classes on a single episode, each caught by a different check — is
  the concrete case (`docs/INNOVATION_AWARD_REPORT.md` §2; historical
  findings below).

**Innovation evaluated alongside the competition entries.** Alongside
the Track-1/Track-2 work, the campaign evaluated **Stella** — a
persistent artifact-memory layer addressing questions such as "which
inputs produced this artifact?" and "what did we already try on this
failure?". The scored submission pipeline and the memory experiments
are separate evidence streams: this repository contains the producing
pipeline and curated audit evidence; Stella's standalone evaluator is
prepared for separate organizer delivery. Its measured contributions
and limitations are described in `docs/INNOVATION_AWARD_REPORT.md`.

**Additional exploration: Track 3.** In addition to the main
Track-1/Track-2 campaign, the developer investigated the separate
egocentric track — feasibility work, not a completed competition entry.
A mesh canary rejected the tested single-view mesh output as unsuitable
for the intended simulation path, and a bounded end-to-end pilot on one
episode cost approximately $4.3. Extrapolation from measured throughput
projected ~$1,500 and two serial weeks for the roster, with loader
limitations affecting 8 of 20 episodes — so Track 3 was deprioritized
to concentrate remaining resources on the primary entries. Supporting
receipts are under `receipts/20261028/`.

## Start here

- **`docs/FINAL_SELECTIONS_20261104.md`** — the freeze outcome:
  per-board selected artifacts, scores, submission refs, and what
  remains unsettled.
- **`docs/INNOVATION_AWARD_REPORT.md`** — the short award-facing
  argument: contributions, measured boundaries, evaluator context.
- **`docs/TECHNICAL_REPORT.pdf`** — the two-page extended abstract
  submitted via the organizer form (built from
  `docs/extended_abstract/main.tex` in the official template).
- **`docs/EXTENDED_TECH_REPORT.md`** — the chronological evidence archive
  (~312 KB) every claim in this repository resolves back to
  (companion PDF: `docs/EXTENDED_TECH_REPORT.pdf`).
- **`docs/STATUS_20261104.md`** — current audit state (supersedes the
  Oct-31 status where they conflict).

## Scope

- Track 1 reconstruction pipeline (`pipeline/track1_*`, kit hotfixes and
  `reproduce.sh`), preserved for provenance.
- Track 2 policy/evaluation tooling (`pipeline/track2_*`), including the
  independently hash-pinned `track2_donor_eval.py` adapter.
- Track 3 (egocentric) scoping work — reconstruction-selection canary,
  bounded end-to-end pilot, and roster cost/schedule evidence under
  `receipts/20261028/`. Feasibility investigation only; no producing
  Track-3 pipeline or submission ships in this repository.
- `docs/` and `receipts/` — current audit state, technical-report evidence
  summaries, and explicit validity caveats.
- `tests/` — regression guards for retired packaging paths and the curated
  evidence contract.

## Current status

**Update (2026-11-04):** the freeze passed — final per-board
selections are owner-confirmed on the UI and recorded in
`docs/FINAL_SELECTIONS_20261104.md` (aggregate board displays lag
~24h). Track-1 ep04 completed a clean rerun (574 frames, receipted)
but its audited replacement row missed the window — the scored v6
candidate shipped an ep04 placeholder instead; the remaining fit runs
post-cutoff. The enabling provisional was filed today (USPTO
64/191,372); release gates still apply. See `docs/STATUS_20261104.md`.

| Dimension | State (2026-11-04) |
|---|---|
| Artifact generation | Freeze selections recorded (`docs/FINAL_SELECTIONS_20261104.md`); per-episode composition audited on submitted bytes (`docs/ARTIFACT_COMPOSITION_AUDIT_20261104.md`); ep04 lane-graft reconciliation remains queued as engineering work |
| Local format validation | Selected artifacts packer-accepted and scored on boards; composition audit **closed** — inspected-artifact contents established; selected cd_o upload's staging-to-upload binding **unestablished** despite documented reconstruction attempts (audit §5a) |
| Platform submission | **Final per-board selections confirmed Nov-4 ~3PM MST** — Track-2 `blitz30_official` (AUC 0.20048) on tier-1+tier-2, `learned30_v3` on tier-3; Track-1 five-board table in the selections doc. Aggregate display lags ≤24h |
| Input-lineage verification | Qualified — documented finding on six Tier-2 episodes |
| Category eligibility | Awaiting organizer clarification on the exact configuration |
| Award reproduction access | Evaluator prepared for separate delivery — `stella_eval_repo/` (`./reproduce.sh`, NumPy-only); not yet handed off |
| Track-3 exploration | Scoped and costed; not entered — measured pilot throughput informed a roster-scale cost and schedule estimate |

A scored artifact is not automatically category-approved; an
unresolved category question is not a rejection. **No new
submission-ready package is claimed in this update.**

### Audit findings and resolution history

The Tier-2 evidence pass found 30 saved outputs; the unmodified
official packer rejected episodes 6, 7, 12, 13, 28 and 29. Independent
input hashes show those six consumed released Tier-1 inputs while
carrying Tier-2 manifests — a factual finding about specific
artifacts. Acceptance for the intended tier or a disclosed hybrid
configuration is not established; the applicable organizer ruling
(Oct-22: Tier-2-conditioned results ruled out on the Tier-3 board)
and any clarification must be recorded against the exact candidate.
See `docs/STATUS_20261031.md` and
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
- `docs/EXTENDED_TECH_REPORT.md` — full chronological evidence archive
  (`docs/TECHNICAL_REPORT.pdf` is the separate two-page form abstract).
- `docs/REPRODUCTION.md` — reproduction notes for each lane, with current
  Track-2 provenance corrected against evidence.
- `docs/METHODOLOGY.md` — the audit method and its limits.
- `docs/STATUS_20261104.md` — current validity state and blockers
  (`STATUS_20261031.md` retained for the Tier-2/Tier-3 findings).
- `assets/` — Ajoru brand marks used by this README.
- `receipts/README.md`, `receipts/20261031/` and `receipts/20261028/` —
  curated evidence subset, including the Track-3 scoping receipts.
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

The receipt tests and manifest check need only the standard library. The
guard test imports the retired emitter, whose module-level imports are
`numpy`, `pandas`, and `pyarrow` — `pip install numpy pandas pyarrow`
first, or the test fails at import time rather than at the RETIRED guard
it is asserting.

The verification container referenced by `docs/V3_CONTAINER_RECEIPT.md`
(~15 GiB docker image archive) is retained privately in cloud storage;
the receipt's sha256/generation/CRC32C pins are the integrity proof, and
bit-exact re-verification access is granted to diligence teams on
request.

Do not replace an entry, upload a package, alter a tier label, or stamp a
new code-commit URL onto an old artifact without an independently verified
replacement.

Producing code and reproduction instructions are available, subject to
documented dependencies and access (challenge kit, released datasets,
gated weights, configured environment). **Final clean-checkout
reproduction has not yet been demonstrated** — the tests above are
regression checks, not an end-to-end reconstruction result.
Byte-identical reproduction is demonstrated for `v6_probe3.parquet`
— rebuilt from its frozen per-episode staging with matching sha256
(`6e5b35dc…12b`). The selected cd_o `pack_vSO_T.parquet` is the
exception: reconstruction attempts did not reproduce its recorded
hash (`ARTIFACT_COMPOSITION_AUDIT_20261104.md` §5a). Regenerating
episodes from video is the separate chain documented in
`docs/REPRODUCTION.md`.

## License

**Original campaign code and documentation in this repository are
released under the MIT License** (see `LICENSE`), with one express
reservation: **no patent license is granted** — U.S. provisional patent
applications 64/078,750 and 64/191,372 are pending (see `NOTICE`). This
repository contains the producing pipeline and curated audit evidence
only: no AirTrek application code, no patent documents, and no Stella
substrate internals are present (the `OSS_BOUNDARY` scope statement in
`PROVENANCE.md`). The separately prepared Stella evaluator is not part
of this release.
Third-party components are
consumed at run time only (fetched by the operator/evaluator, never
redistributed here); their terms are listed in `THIRD_PARTY_NOTICES.md`
and remain with their owners. Organizer-distributed challenge data and
the evaluation kit are governed by the competition rules.
This repository was prepared privately for organizer verification
during the challenge and made public after the campaign as a durable,
timestamped audit artifact. Dated documents inside `docs/` are
historical evidence frozen at their dates — including frank internal
audit rulings — and are preserved unchanged by design.
