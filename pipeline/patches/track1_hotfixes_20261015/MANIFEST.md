# Track-1 kit hotfixes — applied to the organizer reconstruction stack

Patches applied to the CARI4D kit under
`$V2D_KIT/video_to_data/reconstruction/`. Apply with `apply_patches.sh`
(idempotent; `V2D_KIT` env var required). Every change preserves emitted
output semantics — they are memory-bounding or crash-hardening fixes, not
algorithm changes.

| Patch | Target file | Change | Reason |
|---|---|---|---|
| `P1a_utils_matmul.patch` | `modules/v2d_cari4d/lib/cari4d/Utils.py` | `(mtx[:,None] @ pos_homo[...,None])[...,0]` → `pos_homo @ mtx.transpose(-1,-2)` | Broadcast materialized a `(B,N,4,4)` intermediate (~15 GiB on long dense meshes); row-vector form is bit-identical at ~4 GiB. |
| `patch_refineout_P1b.py` | `modules/v2d_cari4d/lib/cari4d/learning/training/mhr_opt_refineout.py` | Single full-batch `dr.rasterize` → 64-frame chunks (`MHR_POSTOPT_RENDER_CHUNK`); per-chunk sums then divide — same mean semantics. | Full-clip render buffers OOM'd a 24 GB card; chunking bounds the transient peak. |
| `P2_fp_inf_sanitize.patch` | `modules/v2d_cari4d/lib/cari4d/prep/run_foundationpose_mhr_export.py` | `fp_centroid_distance` `inf` → `nan` at the storage site + audit print. | `centroid_distance` is initialized `inf` and overwritten only when the object renders ≥1 pixel; occluded tracked frames emitted `inf` and the kit validator rejects `inf` (it permits `nan`). Ranking internals unchanged; emitted poses bit-identical. |
| `patch_h5_xyzmap_P3.py` | `modules/v2d_foundation_pose/lib/FoundationPose/learning/datasets/h5_dataset.py` | Single-shot `warp_perspective`+`depth2xyzmap_batch` → `FP_XYZMAP_CHUNK`-bounded loops (default 16) at all 4 As/Bs sites. | Upstream processed the whole pose hypothesis batch in one call → ~1.7 GiB fp32 transients → OOM on 24 GB. |
| `patch_refineout_P4_save_every.py` | `modules/v2d_cari4d/lib/cari4d/learning/training/mhr_opt_refineout.py` | `--save-every` arg + `MHR_POSTOPT_SAVE_EVERY` env (default 500 = upstream). | Upstream wrote only the final checkpoint; with a 300-step run a preemption lost ~9 h. 50-step saves bound resume loss to ~1.7 h. |
| `patch_geometry_crop_P5_diag.py` | `modules/v2d_cari4d/lib/cari4d/prep/mhr_geometry_crop.py` | `rasterize_mesh_silhouette` raises now carry geometry diagnostics (z-range, triangle count, projected extent, K00, image_shape). | Bare `ValueError: empty image silhouette` gave no failing-input detail. |
| `patch_geometry_crop_P5_fallback.py` | same | Wrap object-silhouette rasterize+gate in try/except → routes to the designed depth-tested fallback. | Sub-pixel posed objects (thin tube cross-sections) raised before the existing fallback ladder ran; the fallback path is the stock intended behavior. |
| `patch_wild_inference_frame_ctx.py` | `modules/v2d_cari4d/lib/cari4d/tools/run_mhr_wild_inference.py` | Re-raise `ValueError` with `frame=`/`index=` context in `_build_wild_crop_payload`. | Same diagnostic class as the crop patch. |
| `patch_fp_render_bs_P6.py` | `modules/v2d_foundation_pose/lib/FoundationPose/learning/training/predict_pose_refine.py` + `predict_score.py` | `bs = 512` → `bs = int(os.environ.get("FP_POSE_RENDER_BS","32"))` + `torch.cuda.empty_cache()` before each pose loop. | `make_crop_data_batch` renders ~252 pose hypotheses through nvdiffrast; raw `cudaMalloc` bypasses the torch allocator and `expandable_segments` hoards freed slabs. Concat-identical output. |

## `reprovision_layout.sh`

Recreates the weight-path symlinks (`sam3d_body`, `hf_home` at the
weights root; the nested `cari4d/<timestamp>` link) and the output-dir
bind semantics. Required after restoring weights from object storage,
which does not preserve symlinks.
