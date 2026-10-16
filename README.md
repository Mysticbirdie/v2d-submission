# V2D Challenge — Track 1 Submission (Team: Ajoru)

Producing code and reproduction documentation for the NVIDIA
Video-to-Data Challenge, Track 1 (monocular human+object
reconstruction on the 30 scored episodes → packed Parquet → local
eval → submission).

## What this repository is

- `pipeline/` — the glue that drives the public NVIDIA reconstruction
  stack on the Track-1 corpus: deterministic SAM2 auto-prompting
  (GroundingDINO boxes → `Sam2Prompts` JSON), host bootstrap, Grounding
  DINO setup, and the per-episode driver (SAM2 masks → CARI4D h5 pack →
  SAM-3D mesh + MoGe depth + FoundationPose autoscale → CARI4D
  inference). One JSONL receipt row per episode; stage markers make
  every stage independently resumable. `track1_pack_episodes.py` adapts
  the refined bundles to the packer's npz contract;
  `track1_pull_done.sh` pulls packed inputs for episodes completed in
  object storage; `track1_stub_episodes.py` writes format-valid
  placeholder episodes (used only for pipeline-validation submissions,
  receipt-marked STUB vs REAL).
- `pipeline/vertex/` — the parallel-lane orchestration used for part of
  the run: a Vertex AI CustomJob image (`Dockerfile` + `entrypoint.sh`)
  that pulls the venv/kit/weights payloads from object storage, claims
  episodes via object-lock CAS, and syncs per-episode outputs back.
  `submit_jobs.py` renders the job templates; `build.sh` builds the
  image via Cloud Build; `drip_feed.py` tops up the pending-job pool.
  Infra identifiers are environment variables (`GCP_PROJECT`,
  `V2D_GCS_BUCKET`, `VERTEX_SA`, `GCS_BUCKET`, `V2D_RUNNER_IMAGE`) —
  nothing project-specific is hardcoded.
- `pipeline/patches/track1_hotfixes_20261015/` — the exact patch set
  applied to NVIDIA's reconstruction code for this run (refinement
  checkpointing, FoundationPose pose-render chunking, geometry-crop
  fallback, layout reprovision). These mutate producing code, so they
  are part of the submission's provenance.
- `reproduce.sh` — one-command reproduction driver (preflight →
  auto-prompts → episode driver → pack → local eval); fails fast on
  missing inputs, no silent fallback.
- `pins.yaml` — reproducibility pins: kit revision, corpus version,
  weight hashes, artifact hash (filled at run time, frozen before the
  submission commit).
- `docs/REPRODUCTION.md` — stage-by-stage reproduction guide.
- `RELEASE_MANIFEST.yaml` — file/provenance inventory with patent-class
  and license tags per artifact.
- `THIRD_PARTY_NOTICES.md` — third-party license inventory and pins.

Run receipts and per-episode audit artifacts are generated at run time
under `$TRACK1_RECEIPTS/` — they are run artifacts, not repository
contents.

## Scope

This repository is the complete producing code for the submission:
the organizer kit (referenced, not vendored), the pipeline glue in
`pipeline/`, and the kit hotfixes in `pipeline/patches/`. Everything
needed to reproduce the packed artifact from the released corpus and
weights is here.

## Status

Pre-submission. This repository is private during the competition
period; access is granted to the V2D organizers for verification
purposes.
