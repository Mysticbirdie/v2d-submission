#!/usr/bin/env bash
# Roster retarget loop — tier_2_synthetic_noise, all 30 episodes.
# Stage (CPU) -> soma_to_g1 retarget (GPU) -> support.usda wire + sha manifest.
# Idempotent: skips episodes whose data.parquet already exists.
set -uo pipefail

HOME_DIR="${V2D_HOME:-$HOME}"
KIT=$HOME_DIR/v2d_kit/video_to_data/robotic_grounding
TOOLS=$HOME_DIR/t2_tools
export V2D_DATA_DIR=$HOME_DIR/v2d_data/video_to_data_challenge/track_2
export V2D_KIT_DIR=$HOME_DIR/v2d_kit
TIER=tier_2_synthetic_noise
STAGE_ROOT=$HOME_DIR/t2_stage_roster_t2
MOTION_ROOT=$HOME_DIR/t2_motion_tier2_roster
MANIFEST=$MOTION_ROOT/retarget_manifest.jsonl
VENV=$HOME_DIR/retarget_venv
PIN_DEPS=$HOME_DIR/.cache/robotic_grounding/pinocchio_deps

mkdir -p "$STAGE_ROOT" "$MOTION_ROOT"
source "$VENV/bin/activate"
export LD_LIBRARY_PATH="$PIN_DEPS/cmeel.prefix/lib:${LD_LIBRARY_PATH:-}"

for ep in $(seq 0 29); do
  epd=$ep
  seq=$(python3 -c "
import json
meta=[json.loads(l) for l in open('$V2D_DATA_DIR/$TIER/meta/episodes_metadata.jsonl')]
print(meta[$epd]['sequence_id'])" 2>/dev/null || true)
  if [ -z "$seq" ]; then
    echo "ep$ep META_FAIL"
    continue
  fi
  out="$MOTION_ROOT/whole_body/soma/sequence_id=$seq/robot_name=g1/data.parquet"
  if [ -f "$out" ]; then
    echo "ep$ep SKIP_DONE $seq"
    continue
  fi
  if ! python3 "$TOOLS/track2_retarget_stage.py" --episode $epd \
      --tier $TIER --out "$STAGE_ROOT" > "$STAGE_ROOT/ep$(printf %02d $epd)_stage.log" 2>&1; then
    echo "ep$ep STAGE_FAIL (log: $STAGE_ROOT/ep$(printf %02d $epd)_stage.log)"
    continue
  fi
  if [ ! -f "$STAGE_ROOT/$seq/soma_params.npz" ]; then
    echo "ep$ep STAGE_FAIL (no soma_params.npz in $STAGE_ROOT/$seq)"
    continue
  fi
  echo "ep$ep retarget $seq"
  (cd "$KIT" && python3 scripts/retarget/soma_to_g1.py "$STAGE_ROOT/$seq" \
      --save --robot-name g1 --fps 30 --identity-model-type mhr \
      --motion-root "$MOTION_ROOT" --diagnose-ik) \
      > "$STAGE_ROOT/ep$(printf %02d $epd)_retarget.log" 2>&1
  if [ -f "$out" ]; then
    cp "$STAGE_ROOT/$seq/support.usda" \
       "${out%data.parquet}${seq}_g1_support.usda" 2>/dev/null || true
    sha=$(sha256sum "$out" | cut -d' ' -f1)
    printf '{"episode":%d,"seq":"%s","parquet_sha256":"%s","tier":"%s"}\n' \
      $epd "$seq" "$sha" "$TIER" >> "$MANIFEST"
    echo "ep$ep OK $seq sha=${sha:0:12}"
  else
    echo "ep$ep RETARGET_FAIL (log: $STAGE_ROOT/ep$(printf %02d $epd)_retarget.log)"
  fi
done
echo "ROSTER_T2_DONE $(find $MOTION_ROOT -name data.parquet | wc -l) sequences"
