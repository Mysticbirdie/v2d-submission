#!/usr/bin/env bash
# Track-1 one-command reproduction driver.
#
# Runs the producing pipeline end-to-end against the pinned corpus and
# weights (see pins.yaml + THIRD_PARTY_NOTICES.md). Fails fast with a
# clear message when an input is absent — there is no silent fallback.
#
# Usage (on the GPU host, kit + corpus + weights already fetched):
#   V2D_ROOT=/path/to/workdir COMMIT_URL=https://github.com/<owner>/<repo>/commit/<sha> \
#       bash reproduce.sh [--episodes N]
#
# Layout expected under V2D_ROOT (override with env vars):
#   $V2D_DATA/track_1/            corpus (videos + meta)
#   $V2D_KIT/v2d_submission_kit/  organizer submission kit (packer + submitter)
#   $V2D_KIT/video_to_data/       reconstruction stack (editable installs)
#   $V2D_WEIGHTS/                 cari4d sam3d_body sam2 grounding_dino moge
#   $V2D_IN/                      stage inputs (prompts, masks, objects)
#   $V2D_OUT/                     per-episode outputs + .stages markers
#   $V2D_RECEIPTS/                episodes.jsonl receipt rows
set -euo pipefail

V2D_ROOT="${V2D_ROOT:?Set V2D_ROOT to the run workspace}"
V2D_KIT="${V2D_KIT:-$V2D_ROOT/v2d_kit}"
export TRACK1_DATA="${TRACK1_DATA:-$V2D_ROOT/v2d_data/track_1}"
export TRACK1_IN="${TRACK1_IN:-$V2D_ROOT/track1_in}"
export TRACK1_OUT="${TRACK1_OUT:-$V2D_ROOT/track1_out}"
export TRACK1_RECEIPTS="${TRACK1_RECEIPTS:-$V2D_ROOT/track1_receipts}"
export V2D_WEIGHTS="${V2D_WEIGHTS:-$V2D_ROOT/v2d_weights}"
TRACK1_PACK="${TRACK1_PACK:-$V2D_ROOT/track1_pack}"
SUBMISSION_KIT="$V2D_KIT/v2d_submission_kit"
SAMPLE="${TRACK1_SAMPLE:-$SUBMISSION_KIT/data/track_1_sample_submission.parquet}"
OUT_PARQUET="${TRACK1_PARQUET:-$V2D_ROOT/track1_submission/track1.parquet}"

HERE="$(cd "$(dirname "$0")" && pwd)"
EPISODES="${*:-}"

# Runtime environment — the values the producing run used (see
# pipeline/patches/track1_hotfixes_20261015/MANIFEST.md for what each is for).
export LIDRA_SKIP_INIT=1
export TORCH_CUDA_ARCH_LIST="8.0 8.6 8.9 9.0"
export PYOPENGL_PLATFORM=egl
export OPENCV_IO_ENABLE_OPENEXR=1
export HYDRA_FULL_ERROR=1
export HF_HUB_DISABLE_XET=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export CUDA_MODULE_LOADING=LAZY
export FP_XYZMAP_CHUNK=16
export FP_POSE_RENDER_BS=32
export MHR_POSTOPT_RENDER_CHUNK=64
export MHR_POSTOPT_SAVE_EVERY=50
export V2D_KIT

echo "=== preflight ==="
nvidia-smi >/dev/null
python -c "import torch; assert torch.cuda.is_available(), torch.__version__"
for d in "$TRACK1_DATA" "$SUBMISSION_KIT" \
         "$V2D_KIT/video_to_data/reconstruction" \
         "$V2D_WEIGHTS/cari4d" "$V2D_WEIGHTS/grounding_dino" \
         "$V2D_WEIGHTS/sam3d_body"; do
  [ -d "$d" ] || { echo "MISSING: $d (fetch per docs/REPRODUCTION.md §inputs)"; exit 1; }
done
for f in "$SUBMISSION_KIT/tools/pack_reconstruction.py" \
         "$SUBMISSION_KIT/tools/track1/mesh_to_mhr_params.py" \
         "$SUBMISSION_KIT/submit/v2d_submit.py" \
         "$SUBMISSION_KIT/data/track_1_sample_submission.parquet" \
         "$V2D_WEIGHTS/mhr_model.pt"; do
  [ -f "$f" ] || { echo "MISSING: $f (mhr_model.pt ships under the Apache-2.0 MHR release — place it at \$V2D_WEIGHTS/mhr_model.pt, not inside sam3d_body)"; exit 1; }
done

echo "=== stage: apply kit hotfixes (idempotent) ==="
V2D_KIT="$V2D_KIT" bash "$HERE/pipeline/patches/track1_hotfixes_20261015/apply_patches.sh"

echo "=== stage: deterministic auto-prompts (all episodes) ==="
python "$HERE/pipeline/track1_autoprompt.py" \
    --model_dir "$V2D_WEIGHTS/grounding_dino"

echo "=== stage: episode driver (masks -> mesh -> inference) ==="
# shellcheck disable=SC2086
python "$HERE/pipeline/track1_run_episodes.py" $EPISODES

echo "=== stage: pack adapter (refined.pth -> episode npz contract) ==="
python "$HERE/pipeline/track1_pack_episodes.py" \
    --results-root "$TRACK1_OUT" --episodes-dir "$TRACK1_PACK" \
    --weights "$V2D_WEIGHTS" --kit "$V2D_KIT"

echo "=== stage: pack ==="
# COMMIT_URL must be the pushed producing-commit URL — the packer stamps it
# into every row's code_commit_url (false provenance voids §2.9.b).
COMMIT_URL="${COMMIT_URL:?Set COMMIT_URL=https://github.com/<owner>/<repo>/commit/<sha> of the pushed producing commit}"
python "$SUBMISSION_KIT/tools/pack_reconstruction.py" track1 \
    --episodes "$TRACK1_PACK" --sample "$SAMPLE" \
    --commit "$COMMIT_URL" --out "$OUT_PARQUET"

echo "=== stage: local eval (validate only — no upload) ==="
python "$SUBMISSION_KIT/submit/v2d_submit.py" "$OUT_PARQUET" \
    --track track_1 --dry-run -m "local reproduction validation"

echo "DONE — artifact: $OUT_PARQUET"
echo "Receipts: $V2D_RECEIPTS/episodes.jsonl + $TRACK1_PACK/pack_receipts.jsonl"
