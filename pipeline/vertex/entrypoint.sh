#!/bin/bash
# Vertex SPOT CustomJob entrypoint — one Track-1 episode per job.
# Pulls exact venv + patched kit + weights + inputs from GCS, claims the
# episode lock, runs the standard driver, syncs outputs back continuously
# so a preempted run resumes from stage markers + refinement_checkpoint.
#
# Required env: EP (episode index). Optional: GCS_BUCKET, TRACK1_*,
# MHR_POSTOPT_SAVE_EVERY, FP_XYZMAP_CHUNK.
set -uo pipefail

EP="${EP:?EP (episode index) is required}"
EP_TAG=$(printf "episode_%06d" "$EP")
EP_LOCK=$(printf "ep%02d" "$EP")
EP_IN=$(printf "ep%06d" "$EP")
B="${GCS_BUCKET:?GCS_BUCKET required}"
JID="${VERTEX_JOB_ID:-manual}-${EP_LOCK}"
H=/home/v2d
export HOME="$H"

log(){ echo "[$(date -u +%H:%M:%S)] $*"; }
sync_ep(){ gcloud storage rsync -r "$H/track1_out/$EP_TAG" "$B/track1_out/$EP_TAG" 2>/dev/null || true
  gcloud storage rsync -r "$H/track1_in/$EP_IN" "$B/track1_in/$EP_IN" 2>/dev/null || true; }

flush_and_release(){
  log "SIGTERM/precheck: syncing $EP_TAG then releasing lock"
  sync_ep
  gcloud storage rm "$B/locks/${EP_LOCK}.lock" 2>/dev/null || true
  exit "${1:-0}"
}
trap 'flush_and_release 0' TERM INT

mkdir -p "$H" /mnt/v2d_data "$H/track1_out/$EP_TAG"

# --- done-gate + advisory lock (the driver also does this; belt+suspenders) ---
if gcloud storage ls "$B/done/${EP_LOCK}.done" >/dev/null 2>&1; then
  log "$EP_LOCK already done — exiting"; exit 0
fi

# --- 1. code stack: venv + patched kit at their ORIGINAL absolute paths ---
log "fetch+extract venv+kit"
gcloud storage cp "$B/kit/${KIT_TAR:-v2d_kit_20261016.tar.gz}" /tmp/kit.tgz || exit 1
pigz -dc /tmp/kit.tgz | tar -C "$H" -xf - && rm /tmp/kit.tgz
gcloud storage cp "$B/venv/${VENV_TAR:-track1_venv_20261015.tar.gz}" /tmp/venv.tgz || exit 1
pigz -dc /tmp/venv.tgz | tar -C /mnt/v2d_data -xf - && rm /tmp/venv.tgz

# --- 2. data: weights + shared inputs + this ep's prior outputs (resume) ---
log "fetch weights (24G) + inputs + prior outputs"
mkdir -p /mnt/v2d_data/weights "$H/track1_in" \
  /mnt/v2d_data/video_to_data_challenge/track_1
gcloud storage rsync -r "$B/weights" /mnt/v2d_data/weights || exit 1
gcloud storage rsync -r "$B/track1_in" "$H/track1_in" || exit 1
gcloud storage rsync -r "$B/corpus/track_1" /mnt/v2d_data/video_to_data_challenge/track_1 || exit 1
gcloud storage rsync -r "$B/track1_out/$EP_TAG" "$H/track1_out/$EP_TAG" 2>/dev/null || true

# --- 3. layout: symlinks + bind-mount equivalent ---
ln -sfn /mnt/v2d_data/weights "$H/v2d_weights"
ln -sfn /mnt/v2d_data/track1_venv "$H/track1_venv"
mkdir -p "$H/v2d_data"
# rm -rf first: ln -sfn onto an EXISTING real dir nests the link inside
# it ($H/v2d_data/track_1/track_1) instead of replacing it.
rm -rf "$H/v2d_data/track_1"
ln -s /mnt/v2d_data/video_to_data_challenge/track_1 "$H/v2d_data/track_1"
WEIGHTS_DIR=/mnt/v2d_data/weights OUT_DIR="$H/track1_out" HOME_LINK_DIR="$H" \
  bash /opt/reprovision_layout.sh || true
# HF token for gated weights — object path comes from HF_TOKEN_OBJECT
# (a bucket-relative path chosen by the submitter; never hardcoded here).
if [ -n "${HF_TOKEN_OBJECT:-}" ]; then
  mkdir -p "$H/.cache/huggingface"
  gcloud storage cp "$B/$HF_TOKEN_OBJECT" "$H/.cache/huggingface/token" 2>/dev/null || true
  chmod 600 "$H/.cache/huggingface/token" 2>/dev/null || true
fi
ln -sfn /opt/track1_run_episodes.py "$H/track1_run_episodes.py"

# --- 4. env + periodic output syncer ---
cp /opt/track1_gcp_env.sh "$H/track1_gcp_env.sh"
source "$H/track1_gcp_env.sh"
export TRACK1_GCS_BUCKET="$B"
export TRACK1_WORKER_ID="$JID"
export TRACK1_OUT="$H/track1_out"
export TRACK1_RECEIPTS="$H/track1_receipts"
export MHR_POSTOPT_SAVE_EVERY="${MHR_POSTOPT_SAVE_EVERY:-50}"
mkdir -p "$TRACK1_RECEIPTS"

( while sleep 600; do sync_ep
  gcloud storage rsync -r "$H/track1_in/objects" "$B/track1_in/objects" 2>/dev/null || true
done ) & SYNCER=$!

# --- 5. run the standard driver for this one episode ---
log "driver start $EP_TAG jid=$JID"
ls -la "$H/v2d_data" "$H/v2d_data/track_1" "$H/v2d_data/track_1/meta" \
  /mnt/v2d_data/video_to_data_challenge/track_1/meta || true
df -h /dev/shm || true
export PATH="$H/track1_venv/bin:$PATH"
"$H/track1_venv/bin/python" "$H/track1_run_episodes.py" --episodes "$EP"
RC=$?
kill $SYNCER 2>/dev/null || true
sync_ep
gcloud storage cp "$H/track1_receipts/episodes.jsonl" \
  "$B/receipts/${JID}-episodes.jsonl" 2>/dev/null || true
log "driver rc=$RC (lock/done handled by driver)"
exit $RC
