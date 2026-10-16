#!/usr/bin/env bash
# Apply the Track-1 hotfix set to a clean organizer-kit checkout.
# Idempotent: patch(1) skips already-applied hunks; the python rewriters
# are marker-checked (they refuse to double-apply). Safe to re-run.
#
# Usage:  V2D_KIT=/path/to/v2d_kit ./apply_patches.sh
#         (V2D_KIT = dir containing video_to_data/)
set -euo pipefail

V2D_KIT="${V2D_KIT:?set V2D_KIT to the kit root (contains video_to_data/)}"
RECON="$V2D_KIT/video_to_data/reconstruction"
HERE="$(cd "$(dirname "$0")" && pwd)"

CARI4D="$RECON/modules/v2d_cari4d/lib/cari4d"
FP="$RECON/modules/v2d_foundation_pose/lib/FoundationPose"

for d in "$CARI4D" "$FP"; do
  [ -d "$d" ] || { echo "MISSING: $d — kit checkout incomplete"; exit 1; }
done

echo "== P1a: Utils.py broadcast-matmul memory fix"
patch --forward --silent "$CARI4D/Utils.py" < "$HERE/P1a_utils_matmul.patch" \
  || echo "  (already applied or diverged — verify by hand)"

echo "== P2: FoundationPose inf->nan sanitize at append_frame_record"
patch --forward --silent "$CARI4D/prep/run_foundationpose_mhr_export.py" \
  < "$HERE/P2_fp_inf_sanitize.patch" \
  || echo "  (already applied or diverged — verify by hand)"

echo "== P3: h5_dataset xyzmap chunking"
V2D_KIT="$V2D_KIT" python3 "$HERE/patch_h5_xyzmap_P3.py"

echo "== P1b/P4: refineout rewriters (take target path as argv)"
python3 "$HERE/patch_refineout_P1b.py" "$CARI4D/learning/training/mhr_opt_refineout.py"
python3 "$HERE/patch_refineout_P4_save_every.py" "$CARI4D/learning/training/mhr_opt_refineout.py"

echo "== P5/P6: env-var scoped rewriters via V2D_KIT"
for s in patch_geometry_crop_P5_diag.py patch_geometry_crop_P5_fallback.py \
         patch_wild_inference_frame_ctx.py patch_fp_render_bs_P6.py; do
  echo "   $s"
  V2D_KIT="$V2D_KIT" python3 "$HERE/$s"
done

echo "== layout reprovision (weight symlinks + output bind semantics)"
WEIGHTS_DIR="${V2D_WEIGHTS:-$V2D_KIT/../v2d_weights}" \
OUT_DIR="${TRACK1_OUT:-$HOME/track1_out}" HOME_LINK_DIR="$HOME" \
  bash "$HERE/reprovision_layout.sh" || true

echo "DONE — kit patched. Re-run is safe."
