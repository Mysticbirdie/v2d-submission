#!/bin/bash
# track1_spend_guard.sh — spend watchdog for the T1 final run.
# Chair bounds: soft stop ~4.1h left, hard stop ~2.0h left. Vast billing
# API is not reachable box-side, so this uses the wall-clock fallback the
# chair specified: T0 = queue start; SOFT at T0+24.9h, HARD at T0+26.9h.
# SOFT: writes /root/HALT_T1 (queue stops after current episode).
# HARD: SIGTERM then SIGKILL the active run_episodes child.
T0=$(date +%s)
SOFT=$((T0 + 24 * 3600 + 54 * 60))   # +24.9h
HARD=$((T0 + 26 * 3600 + 54 * 60))   # +26.9h
while :; do
  now=$(date +%s)
  if [ "$now" -ge "$HARD" ]; then
    echo "[guard] HARD stop $(date +%H:%M)" >> /root/track1_receipts/guard.log
    pkill -TERM -f track1_run_episodes.py; sleep 30
    pkill -KILL -f track1_run_episodes.py 2>/dev/null
    touch /root/HALT_T1
    break
  fi
  if [ "$now" -ge "$SOFT" ] && [ ! -f /root/HALT_T1 ]; then
    echo "[guard] SOFT stop $(date +%H:%M) — no new episodes" \
      >> /root/track1_receipts/guard.log
    touch /root/HALT_T1
  fi
  sleep 300
done
