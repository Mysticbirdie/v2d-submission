# Container verification results — 2026-11-05

Results from running the current kit's `tools/verify_container.py`
against the assembled `/submission` trees. Local filesystem-tree runs;
final-container (in-image) results are recorded separately when the
image build completes.

Environment: macOS arm64 host, system python3 + a venv carrying
`fast_simplification` for the Track-1 repack (`kit/eval_reconstruction.py`
requires it). Dataset root: `~/.cache/v2d_data`.

## Track 2 — combined manifest, HEAD `aea8442` — 20/20 PASS

Command:
```
python3 verifier_kit/tools/verify_container.py \
    --manifest submission/submission.json --dataset-root ~/.cache/v2d_data
```

Per tier (tier1, tier2): submitted CSV present (`9de519a8`), provenance
columns present, `code_commit_url` = container HEAD, and all recorded
hashes match the container byte-for-byte:

- `packer_script_sha256` `49b13052` — `kit/tools/pack_submission.py`
- `uploader_script_sha256` `d31d4a7c` — `kit/submit/v2d_submit.py`
- `eval_script_sha256` `160d24f5` — `kit/flash_chord/scripts/evaluate_policy.py`
- `eval_code_sha256` `b1b3ebe3` — the `flash_chord/evaluation` package
  (4 modules: `__init__.py`, `harness.py`, `metrics.py`, `rollout.py`)
- `checkpoint_sha256` — all 30 `final_policy.safetensors`
- **re-packed stored outputs == submitted file** — PASS on both tiers.

### Tier-1 `frame_references` — what it means (eligibility-relevant)

The manifest's tier1 entry sets
`frame_references: /data/track_2/tier_2_synthetic_noise`. This field
tells the packer which *released policy input* the stored rollouts were
generated against; the packer requires the rollout's embedded frame-0
object arrangement to match that input within one rigid transform.

Evidence the rollouts were evaluated against the **tier-2
synthetic-noise input**, not tier-1's clean multiview input:

- `outputs/blitz30/rollouts/episode_*_eval.json` records
  `checkpoint: /workspace/outputs/blitz_t2/episode_XXXXXX/…` — the eval
  fleet was named for tier 2.
- tier-2 repack passes all 30 episodes against
  `tier_2_synthetic_noise`; tier-1 repack fails on `episode_000029`
  with max residual 0.032 m / 0.517 rad — a real arrangement
  difference, not a coordinate-frame offset. (For the other 29
  episodes the two released inputs' object arrangements agree within
  tolerance, so geometry alone cannot distinguish which input those
  evals used; the fleet naming + ep29 together support tier-2 input
  for the whole fleet.)

Consequence: the same `track2_blitz30_official.csv` was submitted to
both tier boards and both scores are real (all tiers score the same
clean reference), but the tier-1 rows represent performance under the
tier-2 corrupted-input condition — disclosed, not normalized. Whether
that satisfies tier-1's input condition is an organizer decision.

## Track 1 — single manifest, HEAD `aea8442` — per-artifact results

| submission | binary | code_commit check | repack content |
|---|---|---|---|
| `ext_v1` (cd_h `57526835`) | sha256 `6a85d2f1` ✓ | PASS `aea8442` | **PASS — content identical** (staged_real11 + episodes_real17 ep03/24) |
| `pack_vSO_T` (cd_o `57961510`) | sha256 `a0d97d0a` ✓ (recovered from platform) | FAIL — recorded `…/commit/000…000` | content identical; **only `code_commit_url` column differs** |
| `staged` (acc_h `57281958`, acc_o `57281962`, pen `57281967`) | sha256 `8ed31db4` ✓ | FAIL — recorded `9ed4f98` ≠ `aea8442` | FAIL — producing npz set unrecovered (Oct-16 14:06 build precedes all retained staging dirs) |

### Structural limitations (disclosed, not fixed by rewriting artifacts)

- **Single-HEAD constraint.** `submission.json` carries one
  `code.commit_url`; `verify_container.py` requires each submitted
  file's recorded commit to equal that one checkout. The three counted
  Track-1 files record three different commits (`aea8442`, `000…000`,
  `9ed4f98`), so no single checkout can satisfy all three. Whether
  separate per-artifact containers are acceptable is asked of the
  organizers.
- **`pack_vSO_T` zero commit stamp** — the artifact itself was packed
  without a real commit URL; unfixable without rewriting the submitted
  file.
- **`staged` producing reconstructions unrecovered** — the submitted
  binary is retained and hash-verified; its Oct-16 npz inputs are not
  among the retained episode directories.

## Track 2 tier-3

**Addendum (later 2026-11-05, owner decision):** `track2_tier3_learned30_v3.csv`
(refs `57715449/…/57715525`) **was added to the container** — owner ruled that
a declared counted submission must be covered regardless of the pending
eligibility question. Local verify of the entry: all PASS except the
disclosed `code_commit_url` stamp mismatch (`797685f8` ≠ container HEAD
`aea8442`); all 30 per-episode checkpoint hashes match the recorded values.
Its producing pipeline remains disclosed as eligibility-flagged
(`t3_all30_driver.sh`: released Tier-2 `soma_params` + roster-pose
injection); organizer ruling not assumed. The 30 checkpoints +
rollouts were recovered from the GCS mirror
`…/blitz30_v2_pull_20261027/v2d_t2_all30_fresh/` (the tier-3 fleet's pull —
confirmed by checkpoint-hash match, not by directory naming).

Earlier note (superseded): the entry was initially excluded pending an
exclusion request; container v2 includes it.

## Package contents

`/submission/` tree (837 MB): `submission.json` (5 entries),
`code/` (clean checkout `aea8442`), `kit/` (the Oct-16 kit that packed
the counted files — hashes verified), `verifier_kit/` (current kit),
`submitted/` (3 T1 parquets + blitz30 CSV + receipts), `weights/blitz30/`
(30 checkpoints), `outputs/` (ext_v1 + vSO_T reconstructions, blitz30
rollouts), `eval_package/` (recorded-matching evaluation modules),
`run.sh`, Dockerfile built on the CARI4D environment image.
