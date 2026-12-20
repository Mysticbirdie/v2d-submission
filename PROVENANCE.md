# V2D Submission Provenance

Provenance and lane-classification record for all V2D Challenge submission CSVs
that stamp commits in this repository (`code_commit_url`) and record packer
source hashes (`packer_script_sha256`).

This repository (`v2d-submission`) is now **public** as an audit-evidence
artifact. `Mysticbirdie/Birdhouse` remains private; `code_commit_url` links
stamped to Birdhouse commits will not resolve for the public, but every
stamped hash is recorded below and the packer scripts are byte-identical
copies committed here (see the sha256 table), so the provenance chain is
verifiable from this repository alone. NVIDIA was granted collaborator access
during the campaign.

## Stamped commits

| Submission CSV | `code_commit_url` commit | Repository |
|---|---|---|
| `track2_mix30_official.csv` | `aea8442cb7dac92884d1090e3a52db334210871c` | Mysticbirdie/v2d-submission |
| `submission_t1_tier1.csv` | `d390c4a6d5ed9fc3e598a13d24666a74f873dc8e` | Mysticbirdie/v2d-submission (`v2d-challenge`) |
| `track2_bestof_160d24f5.csv` | `22129c8c6244efc4ea1c5b10933c847e171e87b6` | Mysticbirdie/Birdhouse (`v2d-challenge`) |

All stamped commits resolve on their respective remotes.

## Packer source (`packer_script_sha256`)

The packer scripts stamped in the submission CSVs are committed in this
repository under `benchmarks/v2d_repair/v2d/` and are byte-identical to the
source copies in `Mysticbirdie/Birdhouse` (commit `3f170bbd`, branch
`v2d-challenge`):

| File | sha256 |
|---|---|
| `benchmarks/v2d_repair/v2d/pack_t2_bestof.py` | `61c8e8e1ca891585d901f060f3131cbd348ea661ab3336c486303c8f6fc770c3` |
| `benchmarks/v2d_repair/v2d/pack_t2_srwin.py` | `bf24b7b459ada4568e8541547bba5fd9a27e1e104ffbf06cd34b6147fcdb82de` |

## Lane classification

- **blitz30** (64.20 MPPE local) — the **only end-to-end-clean lane**.
  `track2_blitz30_ep16donor_swap.csv` and its Kaggle receipts are committed in
  Birdhouse under `benchmarks/v2d_repair/v2d/data/blitz30/`.
- **bestof** (58.07 MPPE local / evaluator `160d24f5`, on 12 boards) —
  **post-hoc** class: `argmin(local clean-GT MPPE)` selection.
- **mix30** (61.63 MPPE local) — **post-hoc** class: `argmin(local clean-GT
  MPPE)` selection.
- **pol_t2v2 / c6d1 rows** — sourced from runs marked
  `evaluation_mode=cross_episode_donor_diagnostic` /
  `self_task_control_diagnostic`, `diagnostic_only=true`. Trajectory-valid but
  lane-provenance polluted; not clean-lane submissions.

## Audit ruling

**Argon ruling, 2026-11-02:** the bestof/mix30 GT-argmin selection is an
"audit/upper-bound diagnostic artifact, not a legal blind-test submission."

## Checkpoint hashes

| Checkpoint | sha256 |
|---|---|
| 71c0 | `71c098f812e6ad71115d66d55aa32bc530e7b473c3d6ecae05da4a9bd67fe2ca` |
| c6d1 | `c6d10b97caa3418f0501dddc95af0a8b6b7c1c6298c3f0b6c92275d03632e7b2` |

## Scope boundary

This repository contains only `benchmarks/v2d_repair` submission tooling and
the track-1 reproduction pipeline. No AirTrek app code, patent documents, or
Stella internals are present or intended here.
