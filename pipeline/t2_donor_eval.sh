#!/usr/bin/env bash
# t2_donor_eval.sh — donor zero-shot eval driver (Gate-B L3 baseline).
# Evaluates the 2M-step donor POLICY on every roster episode at w64 with the
# exact same evaluate_policy.py protocol the fine-tuned blitz uses, so L3
# metric comparisons are apples-to-apples.
#
# Mechanism: evaluate_checkpoint rebuilds task/scene from the checkpoint's
# resolved_config_json — there is NO task override (harness.py:391 only
# remaps source_root). So per episode we emit a donor-ckpt VARIANT whose
# resolved_config_json.task.parquet points at that episode's /hive parquet
# and whose scene/training world_count = EVAL_WC. Policy ckpts carry no
# world-shaped leaves (no reward_normalizer/obs) — pure metadata rewrite,
# safetensors header JSON only, data section byte-identical => donor sha in
# manifests stays the source policy's, variant sha recorded separately.
#
# Runs ON the worker VM. Mirrors t2_blitz_driver.sh conventions exactly:
# ledger/done_set, SHA-picked export trees, baked-URDF symlink, /hive mount,
# atomic object_traj export, manifest rows tagged variant=donor_zero_shot.
set -u
KH="${V2D_HOME:-$HOME}"
KIT=$KH/v2d_kit/video_to_data/robotic_grounding/flash_chord
MAP=$KIT/blitz/t2_blitz_roster_map.json
TIER=${TIER:?required t1|t2|t3}
EVAL_WC=${EVAL_WC:-64}
EP_TIMEOUT=${EP_TIMEOUT:-1800}
BLITZ_MAX_SECONDS=${BLITZ_MAX_SECONDS:-14400}
OUT=$KH/blitz_out/$TIER
LEDGER=$OUT/ledger_donor.jsonl
MANIFEST=$OUT/manifest_donor.jsonl
VM_ID=${VM_ID:-unknown}
DONOR=$KH/blitz_init/donor_policy.safetensors
mkdir -p "$OUT"

case "$TIER" in
  t1) TREE_ROOT=$KH/t2_export ;;
  t2|t3) TREE_ROOT=$KH/t2_export ;;
esac
[ -d "$TREE_ROOT" ] || { echo "export root missing: $TREE_ROOT"; exit 2; }
[ -f "$DONOR" ] || { echo "donor policy missing: $DONOR (stage it under blitz_init)"; exit 2; }

EPISODES=$(python3 -c "import json;print(' '.join(json.load(open('$MAP')).values()))" 2>/dev/null)
[ -n "$EPISODES" ] || { echo "map unreadable"; exit 2; }
DOCKER_DIGEST=$(docker image inspect flash_chord:latest -f '{{.Id}}' 2>/dev/null | head -c 24 || true)
DONOR_SHA=$(sha256sum "$DONOR" | cut -d' ' -f1)

START=$(date +%s)
done_set=$(python3 - "$LEDGER" <<'PY' 2>/dev/null
import json, sys, os
if not os.path.exists(sys.argv[1]): sys.exit(0)
for line in open(sys.argv[1]):
    try: r = json.loads(line)
    except Exception: continue
    if r.get("rc") == 0 and r.get("parquet_sha256"):
        print(r["episode"])
PY
)
for seq in $EPISODES; do
  ep=$(python3 -c "import json;m=json.load(open('$MAP'));print([k for k,v in m.items() if v=='$seq'][0])")
  echo "$done_set" | grep -qx "$ep" && { echo "skip $ep (done)"; continue; }
  NN=$(echo "$ep" | grep -oE '[0-9]{2}$')
  case "$NN" in [0-9][0-9]) ;; *) echo "FATAL: bad episode key $ep"; continue;; esac
  roster_pq=$KH/t2_motion_roster_$TIER/whole_body/soma/sequence_id=$seq/robot_name=g1/data.parquet
  roster_sha=$(sha256sum "$roster_pq" 2>/dev/null | cut -d' ' -f1)
  TREE="" FIRST="" V1=""
  for cand in $TREE_ROOT/ep${NN}_*; do
    pq_c="$cand/whole_body/soma/sequence_id=$seq/robot_name=g1/data.parquet"
    [ -f "$pq_c" ] || continue
    [ -z "$FIRST" ] && FIRST=$cand
    case "$cand" in *diagnostics_v1) [ -z "$V1" ] && V1=$cand;; esac
    [ -n "$roster_sha" ] && [ "$(sha256sum "$pq_c" | cut -d' ' -f1)" = "$roster_sha" ] \
      && { TREE=$cand; break; }
  done
  [ -z "$TREE" ] && TREE=${V1:-$FIRST}
  [ -n "$TREE" ] || { echo "MISSING $ep $seq (no tree under $TREE_ROOT/ep${NN}_*)"; continue; }
  TREE="$TREE/whole_body"
  pq="$TREE/soma/sequence_id=$seq/robot_name=g1/data.parquet"
  # Same support gate as t2_blitz_driver.sh: empty/missing reconstructed_stage
  # usda = "object on ground or always held" (upstream semantics) -> scene.
  # support=false must be written INTO the donor variant's resolved_config —
  # evaluate_checkpoint rebuilds scene config from the ckpt, not CLI.
  SUP=""
  for supp in "$TREE/reconstructed_stage/${seq}_g1_support.usda" \
              "$TREE/reconstructed_stage/${seq}_support.usda"; do
    [ -f "$supp" ] && { SUP=$supp; break; }
  done
  SUP_JSON=false; SUP_OK=""
  [ -n "$SUP" ] && grep -qE 'def (Cylinder|Cube)' "$SUP" && { SUP_JSON=true; SUP_OK=1; }
  now=$(( $(date +%s) - START ))
  [ $(( now + EP_TIMEOUT )) -gt $BLITZ_MAX_SECONDS ] && \
    { echo "SPEND GUARD hit at ${now}s (+$EP_TIMEOUT ep) — stopping"; break; }
  [ "${DRY_RUN:-0}" = 1 ] && { echo "DRY $ep $seq"; continue; }

  echo "=== donor-eval $ep $seq $(date +%H:%M:%S) ==="
  EDIR=$OUT/donor_$ep; rm -rf "$EDIR"; mkdir -p "$EDIR"
  EP_START=$(date +%s)

  # per-episode donor ckpt variant: resolved_config_json.task.parquet ->
  # this episode's /hive parquet; world_count -> EVAL_WC. safetensors header
  # rewrite only — [8B len][JSON][data], data section copied verbatim.
  python3 - "$DONOR" "$EDIR/donor_ckpt.safetensors" "/hive/soma/sequence_id=$seq/robot_name=g1/data.parquet" "$EVAL_WC" "${SUP_OK:-0}" <<'PY'
import json, struct, sys
src, dst, parquet, wc, sup_ok = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
raw = open(src, "rb").read()
hlen = struct.unpack("<Q", raw[:8])[0]
hdr = json.loads(raw[8:8+hlen])
md = hdr["__metadata__"]
cfg = json.loads(md["user.resolved_config_json"])
cfg["task"]["parquet"] = parquet
cfg["scene"]["world_count"] = wc
cfg["training"]["world_count"] = wc
if sup_ok != "1":
    cfg["scene"]["support"] = False
    # floor is the only surface these episodes have; keep ground collision on
    if isinstance(cfg.get("collision"), dict):
        cfg["collision"]["ground"] = True
md["user.resolved_config_json"] = json.dumps(cfg)
out_hdr = json.dumps(hdr, separators=(",", ":")).encode()
pad = (8 - (len(out_hdr) % 8)) % 8
out_hdr += b" " * pad
open(dst, "wb").write(struct.pack("<Q", len(out_hdr)) + out_hdr + raw[8+hlen:])
print("donor variant:", dst)
PY
  [ -s "$EDIR/donor_ckpt.safetensors" ] || { echo "FATAL: variant write failed"; continue; }

  timeout "$EP_TIMEOUT" docker run --rm --gpus all --name "donor_$ep" \
    -v "$KIT:/workspace" -v "$OUT:/blitz" \
    -v "$TREE":/hive:ro \
    -v "$EDIR/donor_ckpt.safetensors":/donor.safetensors:ro \
    flash_chord:latest bash -c "
      set -e
      export XLA_PYTHON_CLIENT_MEM_FRACTION=0.88
      OBJURDF=\$(python - \"/hive/soma/sequence_id=$seq/robot_name=g1/data.parquet\" <<'PY'
import sys, re, pyarrow.parquet as pq
t = pq.read_table(sys.argv[1])
for col in t.column_names:
    for v in t[col].to_pylist():
        for s in (v if isinstance(v, list) else [v]):
            if isinstance(s, str) and 'textured_mesh.urdf' in s:
                m = re.search(r'(/[A-Za-z0-9_./=-]+textured_mesh\.urdf)', s)
                if m:
                    print(m.group(1)); sys.exit(0)
sys.exit(1)
PY
)
      [ -n \"\$OBJURDF\" ] || { echo \"FATAL: no baked object path in parquet\"; exit 5; }
      OBJDIR=\$(dirname \"\$OBJURDF\")
      mkdir -p \"\$(dirname \"\$OBJDIR\")\"
      ln -sfn /hive/soma/sequence_id=$seq/object \"\$OBJDIR\"
      python scripts/evaluate_policy.py \
        evaluation.checkpoint=/donor.safetensors \
        evaluation.world_count=$EVAL_WC evaluation.reset_mode=explicit \
        evaluation.metrics_output=/blitz/donor_$ep/eval.json \
        evaluation.object_trajectories_output=/blitz/donor_$ep/object_traj.tmp.parquet \
        logging.mode=disabled
      mv /blitz/donor_$ep/object_traj.tmp.parquet /blitz/donor_$ep/object_traj.parquet
    " > "$EDIR.log" 2>&1
  rc=$?
  EP_WALL=$(( $(date +%s) - EP_START ))
  sha=""
  [ -f "$EDIR/object_traj.parquet" ] && sha=$(sha256sum "$EDIR/object_traj.parquet" | cut -d' ' -f1)
  echo "{\"tier\":\"$TIER\",\"episode\":\"$ep\",\"variant\":\"donor_zero_shot\",\"seq\":\"$seq\",\"rc\":$rc,\"parquet_sha256\":\"$sha\",\"wall_s\":$EP_WALL}" >> "$LEDGER"
  python3 - "$MANIFEST" <<PY
import json, re, sys, hashlib, os
def sha(p):
    try:
        h = hashlib.sha256()
        with open(p,'rb') as f:
            for b in iter(lambda: f.read(1<<20), b''): h.update(b)
        return h.hexdigest()
    except Exception: return None
ej = {}
try: ej = json.load(open("$EDIR/eval.json"))
except Exception: pass
m = ej.get("metrics", ej)
row = {
 "episode_id": "$ep", "tier": "$TIER", "variant": "donor_zero_shot",
 "vm_id": "$VM_ID", "docker_digest": "$DOCKER_DIGEST",
 "donor_policy_sha256": "$DONOR_SHA",
 "donor_variant_sha256": sha("$EDIR/donor_ckpt.safetensors"),
 "data_parquet_sha256": sha("$pq"),
 "export_tree": "$TREE", "scene_support": $SUP_JSON,
 "eval_exit_code": $rc, "eval_worlds": $EVAL_WC,
 "add_auc": m.get("add_auc"), "mean_add_m": m.get("mean_add_m"),
 "chord_sr": m.get("chord_sr"),
 "grasp_contact_rate": m.get("grasp_contact_rate"),
 "parquet_sha256": "$sha" or None, "wall_s": $EP_WALL}
open(sys.argv[1], "a").write(json.dumps(row) + "\n")
print("donor row:", row["episode_id"], "auc=", row["add_auc"], "chord=", row["chord_sr"])
PY
  rm -f "$EDIR/donor_ckpt.safetensors"  # 5MB/ep GCS savings; variant sha already in manifest
  docker rm -f "donor_$ep" >/dev/null 2>&1 || true
  sleep 2
done
( cd "$OUT" && find . -type f \( -name "*.parquet" -o -name "eval.json" \) \
    -exec sha256sum {} + ) > "$OUT/SHA256SUMS.txt" 2>/dev/null || true
echo "donor-eval $TIER complete — $(grep -c . "$LEDGER" 2>/dev/null || echo 0) ledger rows"
