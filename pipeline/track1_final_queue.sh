#!/bin/bash
# track1_final_queue.sh — T1 final-pass episode queue (A100 final run)
# Order per final-pass review:
#   stage-6 resume trio -> complete their object groups -> stage-4 resume ->
#   groups by ascending missing-frame sum -> ep2 strictly last (mask canary
#   gate before its coconet attempt is handled by the caller, not here).
# Each ep: driver call under a 110-min wall-clock timeout (chair bound).
# HALT flag /root/HALT_T1 stops between episodes (spend watchdog writes it).
set -u
export M=/root/v2d_kit/video_to_data/reconstruction/modules
export PYOPENGL_PLATFORM=egl OPENCV_IO_ENABLE_OPENEXR=1 HYDRA_FULL_ERROR=1
export LIDRA_SKIP_INIT=1 CUDA_HOME=/usr/local/cuda
set -a; . "${V2D_ENV_FILE:?set V2D_ENV_FILE}"; set +a
mkdir -p /root/track1_receipts

QUEUE="3 5 6 4 28 27 14 13 12 25 24 26 16 17 15 8 7 19 20 18 21 23 22 9 10 11"
DONE=/root/track1_receipts/queue_done.txt
FAIL=/root/track1_receipts/queue_fail.txt
touch "$DONE" "$FAIL"

for ep in $QUEUE; do
  [ -f /root/HALT_T1 ] && { echo "HALT flag — stopping before ep$ep"; break; }
  d=$(printf 'episode_%06d' "$ep")
  grep -qx "$d" "$DONE" && { echo "[$d] already done — skip"; continue; }
  if [ -f "/root/track1_out/$d/inference/refined.pth" ]; then
    sz=$(stat -c%s "/root/track1_out/$d/inference/refined.pth" 2>/dev/null || echo 0)
    if [ "$sz" -gt 1048576 ]; then
      echo "$d" >> "$DONE"; echo "[$d] refined.pth exists (${sz}B) — skip"; continue
    fi
  fi
  echo "[$(date +%H:%M)] $d start"
  timeout 6600 python /root/track1_run_episodes.py --episodes "$ep" \
    > "/root/track1_receipts/${d}.log" 2>&1
  rc=$?
  sz=$(stat -c%s "/root/track1_out/$d/inference/refined.pth" 2>/dev/null || echo 0)
  if [ "$sz" -gt 1048576 ]; then
    echo "$d" >> "$DONE"; echo "[$(date +%H:%M)] $d DONE refined=${sz}B"
  else
    echo "$d rc=$rc" >> "$FAIL"; echo "[$(date +%H:%M)] $d FAIL rc=$rc refined=${sz}B"
  fi
done
echo "QUEUE_EXIT $(date +%H:%M) done=$(wc -l < "$DONE") fail=$(wc -l < "$FAIL")"
