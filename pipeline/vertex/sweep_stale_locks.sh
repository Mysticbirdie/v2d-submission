#!/usr/bin/env bash
# sweep_stale_locks.sh — delete GCS episode locks whose owner is provably
# dead. A Vertex job that dies hard (replica exit, preemption without a
# TERM trap) leaves locks/epNN.lock behind; the driver's CAS claim only
# reclaims it after TRACK1_LOCK_TTL_S (30h) — blocking resubmits. This
# sweeps locks whose episode has NO running custom job in either region.
# Safe: a lock is only removed when no RUNNING job exists for that ep.
# Usage: sweep_stale_locks.sh [--dry]
set -euo pipefail
PROJECT="${GCP_PROJECT:?set GCP_PROJECT}"
BUCKET="${V2D_GCS_BUCKET:?set V2D_GCS_BUCKET}"
DRY="${1:-}"

LOCKS=$(gcloud storage ls "$BUCKET/locks/" 2>/dev/null \
  | grep -oE 'ep[0-9]+\.lock' | sort -u || true)
[[ -z "$LOCKS" ]] && { echo "no locks"; exit 0; }

# RUNNING episode numbers across both regions, once (" ep09 ep18 ").
RUNNING=" "
for region in us-west1 us-central1; do
  for name in $(gcloud ai custom-jobs list --region="$region" \
    --project="$PROJECT" --filter="state=JOB_STATE_RUNNING" \
    --format="value(displayName)" 2>/dev/null); do
    ep=$(echo "$name" | grep -oE 'ep[0-9]+' | head -1)
    [[ -n "$ep" ]] && RUNNING="$RUNNING$ep "
  done
done

for lf in $LOCKS; do
  ep=$(echo "$lf" | grep -oE 'ep[0-9]+' | head -1)
  if [[ "$RUNNING" == *" $ep "* ]]; then
    echo "KEEP $lf ($ep has a RUNNING job)"
  else
    echo "${DRY:+[dry] }DELETE $lf (no running $ep job)"
    [[ -z "$DRY" ]] && gcloud storage rm "$BUCKET/locks/$lf" || true
  fi
done
