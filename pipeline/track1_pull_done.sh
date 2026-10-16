#!/bin/bash
# track1_pull_done.sh — pull pack inputs for GCS-completed episodes to this host.
#
# Spot workers rsync their whole track1_out/<ep> to GCS; for packing we only
# need two artifacts per done episode (~460MB total, not multi-GB stage dirs):
#   inference/refined.pth                          (pack adapter input)
#   export/*/object_mesh/output_aligned.glb        (find_object_mesh input)
# Idempotent: skips episodes whose refined.pth already exists locally.
# Usage: ./track1_pull_done.sh [out_root]   (default ~/track1_out)
set -uo pipefail
B="${V2D_GCS_BUCKET:?set V2D_GCS_BUCKET}"
OUT="${1:-$HOME/track1_out}"

for done_uri in $(gcloud storage ls "$B/done/" 2>/dev/null); do
  tag=$(basename "$done_uri" .done)                    # e.g. ep05
  ep_dir="episode_0000${tag#ep}"
  [ -f "$OUT/$ep_dir/inference/refined.pth" ] && { echo "$ep_dir refined.pth local — skip"; continue; }
  echo "pulling $ep_dir"
  mkdir -p "$OUT/$ep_dir/inference"
  gcloud storage cp "$B/track1_out/$ep_dir/inference/refined.pth" \
    "$OUT/$ep_dir/inference/refined.pth" 2>/dev/null \
    || { echo "  $ep_dir: no refined.pth in GCS"; continue; }
  glb=$(gcloud storage ls "$B/track1_out/$ep_dir/export/*/object_mesh/output_aligned.glb" 2>/dev/null | head -1)
  if [ -n "$glb" ]; then
    rel="${glb#$B/track1_out/$ep_dir/}"
    mkdir -p "$OUT/$ep_dir/$(dirname "$rel")"
    gcloud storage cp "$glb" "$OUT/$ep_dir/$rel" 2>/dev/null \
      && echo "  $ep_dir: refined.pth + mesh pulled" \
      || echo "  $ep_dir: refined.pth pulled, mesh cp failed"
  else
    echo "  $ep_dir: refined.pth pulled, no object mesh in GCS"
  fi
done
