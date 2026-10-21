# Track-1 Reproduction

One Track-1 artifact: CARI4D-style monocular human+object
reconstruction on the 30 scored episodes → packed Parquet → local eval
→ submission. Stage markers under `<out>/<episode>/.stages/` make every
stage independently resumable; unchanged reruns reuse validated stage
outputs.

## Inputs

- Track-1 corpus (`videos/chunk-000/observation.images.exo_camera/`,
  `meta/episodes_metadata.jsonl`, `meta/episodes.jsonl`)
- Submission kit (`v2d_submission_kit`, incl. `submit/v2d_submit.py`)
- Reconstruction stack (`video_to_data/reconstruction`)
- Weights: CARI4D (commercial), SAM-3D-body (dinov3), SAM2, Grounding
  DINO, MoGe — see `THIRD_PARTY_NOTICES.md` for sources/licenses/access.
  HF gated models require token access approved in advance.

## Stages

1. **Preflight** — GPU visible (`nvidia-smi`), torch+CUDA import, disk
   headroom, Kaggle entry check:
   `python submit/v2d_submit.py --track track_1 --check-entry`.
2. **Bootstrap** — `pipeline/track1_vast_bootstrap.sh`: editable
   installs of every kit module carrying a `pyproject.toml`; import
   gates must print no `*_FAIL` lines.
3. **Weights fetch** — per kit `download_weights` entry points:
   sam3d, cari4d (pulls cari4d + sam3d_body + moge2 + torch_home +
   foundationpose into one dir), grounding_dino, moge.
4. **Grounding DINO setup** — `pipeline/track1_gdino_setup.sh`:
   editable install for the detector used by auto-prompting.
4b. **Kit hotfixes** — `pipeline/patches/track1_hotfixes_20261015/apply_patches.sh`
   (`V2D_KIT` env var points at the kit root): nine semantics-preserving
   patches to the reconstruction stack — broadcast-matmul rewrite,
   chunked rendering/xyzmap/pose-batch loops, checkpoint cadence,
   `inf`→`nan` validator conformance at the persistence funnel, and
   geometry-failure diagnostics/fallback routing. Required: without
   them the unpatched kit OOMs or emits non-conforming values on
   long/dense episodes. Idempotent and re-runnable; see the patch
   `MANIFEST.md` for the per-file table. Output semantics are
   unchanged — these are memory-bounding and crash-hardening fixes.
5. **Auto-prompts (once, all episodes)** —
   `pipeline/track1_autoprompt.py`: deterministic GroundingDINO pass
   over `episodes_metadata.object_prompt` → frame-0 box →
   `Sam2Prompts` JSON (human=object_id 0, object=object_id 1).
   Emits per-episode `epNNNNNN_prompts.json` + `autoprompt_audit.json`
   (prompt text, candidate counts, chosen confidence, fallback flag).
   **Check the audit before the loop** — FAIL/ERROR episodes have no
   prompts.json and fall back to the kit's interactive annotate UI.
6. **Episode driver** — `pipeline/track1_run_episodes.py` (primary
   path): loops all 30 episodes through
   §4a SAM2 masks → CARI4D h5 pack;
   §4b per-object SAM-3D mesh → MoGe frame depth → FoundationPose
   `estimate_mesh_scale` → rescaled mesh (the rescaled mesh is what
   CARI4D consumes — raw SAM-3D output is uncalibrated);
   §4c CARI4D `run_inference` (8 stages). Skips finished outputs;
   receipts to `track1_receipts/episodes.jsonl`; per-episode failures
   recorded, not fatal.
7. **Pack adapter** — `pipeline/track1_pack_episodes.py`: reads each
   `episode_NNNNNN/inference/refined.pth` bundle, decodes MHR vertices
   from the refined `pr` parameters with the pipeline's own layer,
   converts them to the Track-1 frame (metres, y/z unflipped), and runs
   the kit's audited `tools/track1/mesh_to_mhr_params.py` LM fitter so
   `pose`/`scales`/`shape` land in the exact canonical
   `mhr_model_params` 136+68+45 convention the packer scores — no
   hand-rolled parameter assembly. The object Sim(3) is decomposed from
   `pr["pose_abs"]` with a per-frame scale-drift guard; the object mesh
   is the FoundationPose-autoscaled
   `export/*/object_mesh/output_aligned.glb`. Writes
   `episode_NNNNNN.npz` + `episode_NNNNNN_object.glb` under
   `$TRACK1_PACK` plus a `pack_receipts.jsonl` audit row carrying the
   per-frame vertex-error report. `--dry-run` inspects bundle schemas
   without decoding.
8. **Pack** — kit `tools/pack_reconstruction.py track1 --episodes
   $TRACK1_PACK --sample data/track_1_sample_submission.parquet
   --commit <this-repo commit URL> --out track1.parquet` (740,780-row
   artifact contract verified by the packer's own schema checks +
   `v2d_submit.py --dry-run`).
9. **Local eval + submit** — `submit/v2d_submit.py <parquet>
   --track track_1 --dry-run` validates without uploading; the real
   upload drops `--dry-run` and keeps the producing-commit URL.

`reproduce.sh` runs stages 4b–9 against the pinned corpus/weights in
one command; stage markers make every stage independently resumable.
`COMMIT_URL` must be set to the pushed producing-commit URL — the
packer stamps it into every row's `code_commit_url`, so a placeholder
or stale SHA is false provenance.

## Naming constraint (load-bearing)

`pack_masks` and `run_inference` require videos named `*.0.color.mp4`
— both call `_sequence_name()` which raises `ValueError` on
`episode_NNNNNN.mp4`. The driver hardlinks each source video to
`track1_in/episode_NNNNNN.0.color.mp4` (a symlink fails — the kit
resolves it back to the real name; cross-filesystem fallback is a
copy) and passes the link to every
CARI4D-facing call.

## Provenance

- The submission's `code_commit_url` points at the immutable commit of
  this repository that produced the artifact.
- Per-episode receipts (`episodes.jsonl`) record stage inputs,
  checkpoint/weight hashes, and timing for audit.

# Track-2 Learned-Policy Reproduction (Tier-2 blitz)

One Track-2 artifact: per-episode fine-tuned policy rollouts on all 30
scored episodes → `object_traj.parquet` per episode → official
`tools/pack_submission.py` → submission CSV (22,989 rows, one `w000`
row per released reference frame, 30 distinct `checkpoint_sha256` —
expected for per-sequence policies).

## Inputs

- Track-2 Tier-2 released dataset (per-episode task parquets +
  reconstructed stage trees)
- Submission kit (`v2d_submission_kit`, incl. `tools/pack_submission.py`)
- FlashCHORD runtime (`video_to_data/robotic_grounding/flash_chord`,
  NVIDIA released eval/train code — its `eval_script_sha256` and
  `eval_code_sha256` are stamped into every submission row)
- Donor policy checkpoint (prior large-run warm start) + canonical
  reshaped init `t2_state0_w64.safetensors`
- Per-VM payload: `t2_blitz_driver.sh`, `t2_blitz_worker.sh`,
  `t2_donor_eval.sh` (this repo, `pipeline/`)

## Stages

1. **Canonical init (once)** — the donor `state` checkpoint is
   rebased on-VM: `user.environment_steps` zeroed, the two
   world-shaped leaves (`state.0174` reward-normalizer discounted
   return, `state.0179` per-world exploration noise) reshaped 128→64
   worlds, manifest metadata updated in lockstep. Safetensors
   serialization order is nondeterministic, so one canonical file is
   generated, hashed, and staged; every worker consumes it byte-
   identically (`init_sha` pinned in each episode manifest).
2. **Worker bootstrap** — `t2_blitz_worker.sh`: SHA-pinned payload
   fetch, disjoint `EP_LIST` slice per shard, per-episode loop with
   ledger skip (`rc=0` + trajectory hash = done), wholesale
   `blitz_out/$TIER/` rsync to cloud state.
3. **Per-episode train + eval** — `t2_blitz_driver.sh`: support gate
   inspects the first-existing support USDA
   (`<seq>_g1_support.usda` then `<seq>_support.usda`, mirroring the
   loader's probe order); a missing or shapeless stage means the
   upstream semantic "no support disks needed" and sets
   `scene.support=false` (ground-plane collision stays on). Then one
   isolated docker run per episode: fine-tune 100,352 env steps at
   `scene.world_count=64` (`training.replay.capacity=131072` bounds
   the GPU-resident ring buffer), evaluate with
   `evaluation.reset_mode=explicit` at 64 worlds, emit
   `object_traj.parquet`, `final_policy.safetensors`,
   `SHA256SUMS.txt`, and a manifest row (init/final sha,
   `global_update_step`, `scene_support`).
4. **Donor zero-shot sweep** — `t2_donor_eval.sh` (analysis lane,
   not required for the submission): rewrites
   `task.parquet`/`scene.support` inside a per-episode donor
   checkpoint copy. Limited to episodes sharing the donor's
   observation-space structure.
5. **Pack** — official `tools/pack_submission.py --track
   track_2_tier2 --results <staged episode_NNNNNN parquets>
   --dataset-root <released dataset> --code-commit <this-repo commit
   URL> -o <csv>`; the packer performs frame conversion into the
   released Track-2 world frame, reference alignment checks, and
   metric cross-checks.
6. **Preflight + submit** — `tools/preflight.py` content checks, then
   `submit/v2d_submit.py <csv> --track track_2_tier2 -m "<msg>"`.

## Provenance

- `code_commit_url` points at the immutable commit of this repository
  containing the producing pipeline scripts.
- `checkpoint_sha256` varies per episode by design — each row records
  the sha of the per-sequence fine-tuned policy that generated it.
- Per-episode manifests record init-sha → final-sha chains, training
  counters (`global_update_step`, `environment_steps`), and the
  support-gate decision for audit.
