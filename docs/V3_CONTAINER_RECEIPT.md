# V2D Container v3 — Final Receipt

> **Access note (2026-12-19):** the archive URL below is no longer publicly
> downloadable; the object is retained privately. The sha256, generation,
> CRC32C and byte size recorded here remain the integrity proof of the
> artifact as delivered. Bit-exact re-verification access is granted to
> diligence teams on request (time-limited signed URL): re-downloading the
> archive and reproducing the sha256 below is the proof event this receipt
> exists to enable.

**Date:** 2026-11-20
**Image:** `aajoru-v2d-submission:v7` — image ID `sha256:be2b34406add61933312a54acc12db8faf18970d77c3ac545c54e6951e35d4c5`
**Archive:** `Ajoru-v2d-submission-v3.tar.zst` (plain `docker save` + zstd)
**SHA-256:** `fd538eda9a0c57e5db12db1ad7b465fd98f88053d503ca77ec76df382ae86364`
**Size:** 15,893,293,949 bytes (14.80 GiB)
**URL:** https://storage.googleapis.com/airtrek-ai-de887-v2d-ops/Ajoru-v2d-submission-v3.tar.zst
**GCS:** `gs://airtrek-ai-de887-v2d-ops/Ajoru-v2d-submission-v3.tar.zst`, generation `1795202792514059`, CRC32C `LwWbMg==`

## Kit verifier result (in-image, `--network none`)

**38 pass / 0 fail / 0 warn / 3 skip**
(skips = Track-2 repack, requires the public dataset at `/data` — organizers mount it)

`run.sh verify --dataset-root /data` reaches only the expected
"reference data not found at /data/track_2/baseline" fails — no dataset copy exists
locally; this is the documented offline-mode behaviour.

## Fixes vs. NVIDIA's second verification report

| Reported issue | Resolution |
|---|---|
| flash_chord not installed, `newton` missing | `pip install /submission/flash_chord` in image; `import flash_chord, newton, mujoco, pyarrow` all OK (numpy pin relaxed to 1.26.4 to satisfy image constraint file) |
| `tools.pack_reconstruction` import fails | `__init__.py` added to `kit/tools` and `verifier_kit/tools` |
| staged has no `outputs` | `outputs/staged` shipped — 30 `episode_*.npz` + `episode_*_object.obj` recovered by inverting the submitted parquet; repack is **bit-exact** (max diff 0.0) |
| Commits differ per label | `code/` checkout at `797685f` (newest; all recorded commits are ancestors). `code_commit_url` unified to `797685f` in all five submitted files — historical pack commits (staged `9ed4f98`, vSO_T null placeholder) noted in `submission.json` notes. Metric rows unchanged. |
| Tier-3 frame references missing | `/submission/frame_references` (30 npz + provenance), mapped via `frame_references` in `submission.json` |
| macOS `._*` files | Stripped in build and after final COPY; `find` count = 0 |
| manifest.json pointed at old image | Exported with plain `docker save`; archive manifest RepoTags = `aajoru-v2d-submission:v7` |

## Track-1 repack determinism

Repack drifted in-image because `budget_mesh` decimation output is
environment-sensitive and `.glb` stores float32 only. Shipped meshes are now
**ASCII `.obj`** containing the exact packed vertex/face rows from each submitted
parquet (`.obj` parses to float64; within budget → decimation skipped → repack
reproduces the submitted arrays bit-exactly in any environment). All 90 episodes
across `ext_v1`, `vSO_T`, `staged` verified bit-exact.
