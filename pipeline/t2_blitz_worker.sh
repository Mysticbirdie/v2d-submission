#!/usr/bin/env bash
# t2_blitz_worker.sh — self-sufficient GCS pull-worker for the warm-start blitz.
# Runs AS the VM startup script (root). No SSH, no nohup, no eval.
# Pattern (2026-10-22): pull SHA-pinned
# payload -> verify -> serial execution -> per-item receipts -> self-stop.
#
#   1. restore prior state (ledger + artifacts + rebased init ckpt) from GCS
#   2. verify payload hashes against MANIFEST.sha256 — abort on mismatch
#   3. run t2_blitz_driver.sh for one TIER (its ledger makes items idempotent)
#   4. background-sync state -> GCS every SYNC_SECS (survives fuse/stockout)
#   5. write worker receipt, final sync, power off (TERMINATED: billing stops)
#
# Metadata supplied by the launcher:
#   BLITZ_BUCKET   — gs://... path prefix (no trailing slash)
#   TIER           — t1|t2|t3
#   SHARD          — lane identifier (default: only) — parallel VMs on the
#                    same tier MUST use distinct SHARDs; state lives under
#                    state/$TIER/$SHARD/ so lanes never clobber each other
#                    (R10: unsharded rsync races ledger.jsonl)
#   EP_LIST        — optional space-separated episode subset for this shard
#   BLITZ_MAX_SECONDS / EP_TIMEOUT / WC / STEPS — passed through to driver
#
# Idempotency contract: everything under state/ is safe to re-pull; the
# driver's ledger skips finished episodes; a VM replacement re-runs at most
# the in-flight episode.
set -u
exec > >(tee -a /var/log/blitz_worker.log) 2>&1
echo "=== t2_blitz_worker $(date -u +%FT%TZ) ==="

META="http://metadata.google.internal/computeMetadata/v1/instance/attributes"
get_meta() { curl -sf -H "Metadata-Flavor: Google" "$META/$1" || true; }
TIER=$(get_meta TIER); BLITZ_BUCKET=$(get_meta BLITZ_BUCKET)
SHARD=$(get_meta SHARD); EP_LIST=$(get_meta EP_LIST); DRIVER=$(get_meta DRIVER)
# tunables also arrive via metadata (startup-script env doesn't see them)
WC=$(get_meta WC); STEPS=$(get_meta STEPS); EVAL_WC=$(get_meta EVAL_WC)
EP_TIMEOUT=$(get_meta EP_TIMEOUT); BLITZ_MAX_SECONDS=$(get_meta BLITZ_MAX_SECONDS)
VM_ID=$(curl -sf -H "Metadata-Flavor: Google" \
  http://metadata.google.internal/computeMetadata/v1/instance/name || echo unknown)
[ -n "$TIER" ] && [ -n "$BLITZ_BUCKET" ] || { echo "FATAL: TIER/BLITZ_BUCKET metadata missing"; shutdown -h now; exit 1; }
SHARD=${SHARD:-only}
SYNC_SECS=${SYNC_SECS:-60}
KH="${V2D_HOME:-$HOME}"
STATE=$BLITZ_BUCKET/state/$TIER/$SHARD
PAYLOAD=$BLITZ_BUCKET/payload
mkdir -p "$KH/blitz_out/$TIER" "$KH/blitz_init" "$KH/bin"

echo "[1/5] restore state from $STATE"
gcloud storage rsync -r "$STATE/" "$KH/blitz_out/$TIER/" 2>/dev/null || true
gcloud storage cp -r "$BLITZ_BUCKET/state/blitz_init" "$KH/" 2>/dev/null || true
# roster lives in GCS state (self-sufficient worker; not dependent on image)
gcloud storage rsync -r "$BLITZ_BUCKET/state/roster/$TIER/" \
  "$KH/t2_motion_roster_$TIER/" 2>/dev/null || true
# export-tree delta (asset closure: object/ + reconstructed_stage/) — the
# machine image carries ep00-ep29 minus ep18; GCS tops up the missing tree
gcloud storage rsync -r "$BLITZ_BUCKET/state/t2_export/" \
  "$KH/t2_export/" 2>/dev/null || true

echo "[2/5] pull + verify payload"
rm -rf /tmp/blitz_payload && mkdir -p /tmp/blitz_payload && cd /tmp/blitz_payload
gcloud storage cp "$PAYLOAD/*" . 2>/dev/null \
  || gcloud storage rsync -r "$PAYLOAD/" /tmp/blitz_payload/ \
  || { echo "FATAL: payload pull failed"; shutdown -h now; exit 1; }
FAIL=0
while read -r sha file; do
  [ -f "$file" ] || { echo "MISSING payload file: $file"; FAIL=1; continue; }
  got=$(sha256sum "$file" | cut -d' ' -f1)
  [ "$got" = "$sha" ] || { echo "SHA MISMATCH $file (want $sha got $got)"; FAIL=1; }
done < MANIFEST.sha256
[ $FAIL -eq 0 ] || { echo "FATAL: payload verification failed"; shutdown -h now; exit 1; }
install -m 755 t2_blitz_driver.sh "$KH/bin/t2_blitz_driver.sh"
install -m 755 t2_donor_eval.sh "$KH/bin/t2_donor_eval.sh" 2>/dev/null || true
BLITZ_DIR="$KH/v2d_kit/video_to_data/robotic_grounding/flash_chord/blitz"
mkdir -p "$BLITZ_DIR"
install -m 644 t2_blitz_roster_map.json "$BLITZ_DIR/t2_blitz_roster_map.json"
# shard lane: slice the roster map to this worker's episodes (driver stays
# untouched — EPISODES comes from the map's values)
if [ -n "$EP_LIST" ]; then
  python3 - "$BLITZ_DIR/t2_blitz_roster_map.json" <<PY \
    || { echo "FATAL: EP_LIST slice empty/failed"; shutdown -h now; exit 1; }
import json, sys
m = json.load(open(sys.argv[1]))
raw = {e.strip() for e in "$EP_LIST".split()}
# accept full keys, bare "00", or "ep00" shorthand
keep = raw | {e.removeprefix("episode_").lstrip("0") for e in raw} \
         | {e.removeprefix("ep").zfill(2) for e in raw}
sub = {k: v for k, v in m.items() if k in keep or k.replace("episode_0000","") in keep}
assert sub, "EP_LIST matched 0 episodes in roster map: %r" % sorted(keep)
json.dump(sub, open(sys.argv[1], "w"), indent=1)
print("shard ${SHARD}: roster ->", sorted(sub))
PY
fi
echo "payload verified: $(wc -l < MANIFEST.sha256) files; shard=$SHARD"

echo "[3/5] start state sync watcher (every ${SYNC_SECS}s)"
( while :; do sleep "$SYNC_SECS"
    gcloud storage rsync -r "$KH/blitz_out/$TIER/" "$STATE/" 2>/dev/null
  done ) & WATCH=$!

DRIVER=${DRIVER:-t2_blitz_driver.sh}
case "$DRIVER" in
  t2_blitz_driver.sh|t2_donor_eval.sh) ;;
  *) echo "FATAL: unknown DRIVER=$DRIVER"; shutdown -h now; exit 1 ;;
esac
[ -f "$KH/bin/$DRIVER" ] || { echo "FATAL: DRIVER=$DRIVER not installed"; shutdown -h now; exit 1; }
echo "[4/5] run $DRIVER TIER=$TIER"
START=$(date +%s)
TIER=$TIER WC=${WC:-128} STEPS=${STEPS:-100352} EVAL_WC=${EVAL_WC:-64} \
  EP_TIMEOUT=${EP_TIMEOUT:-1200} BLITZ_MAX_SECONDS=${BLITZ_MAX_SECONDS:-14400} \
  VM_ID=$VM_ID \
  bash "$KH/bin/${DRIVER:-t2_blitz_driver.sh}"
DRC=$?
kill $WATCH 2>/dev/null || true

echo "[5/5] final sync + receipt"
gcloud storage rsync -r "$KH/blitz_out/$TIER/" "$STATE/" || true
RUN_ID=$(curl -sf -H "Metadata-Flavor: Google" \
  http://metadata.google.internal/computeMetadata/v1/instance/name || echo unknown)
DONE=$(cat "$KH/blitz_out/$TIER"/ledger*.jsonl 2>/dev/null | grep -c . || echo 0)
cat > /tmp/worker_receipt.json <<EOF
{"worker":"t2_blitz_worker","tier":"$TIER","shard":"$SHARD","vm":"$RUN_ID",
 "driver_rc":$DRC,"ledger_rows":$DONE,"wall_s":$(( $(date +%s) - START )),
 "ended_utc":"$(date -u +%FT%TZ)"}
EOF
gcloud storage cp /tmp/worker_receipt.json \
  "$BLITZ_BUCKET/receipts/$TIER/$SHARD/worker_${RUN_ID}_$(date +%s).json" || true
cat /tmp/worker_receipt.json
echo "=== worker done — powering off ==="
sync; shutdown -h now
