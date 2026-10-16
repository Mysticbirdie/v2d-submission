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
