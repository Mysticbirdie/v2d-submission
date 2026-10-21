#!/usr/bin/env bash
# t2_blitz_driver.sh — Track-2 warm-start compliance blitz driver.
# Runs ON v2d-t3-canary (or reviewed successor). One tier per invocation.
# Track-2 warm-start blitz — reviewed mechanics:
#   * weights-only warm start via REBASED state safetensors (env_steps=0)
#     + checkpoint.load_optimizer=false + load_reward_normalizer=true
#     (resume restores environment_steps unconditionally — pitfall;
#      a naive --resume from a 2M ckpt exits instantly at a 200k budget)
#   * isolated docker run per episode (CUDA-context leak death ~ep8-12)
#   * idempotent: skips episodes already in the ledger
#
# Usage:  TIER=t2 bash t2_blitz_driver.sh
# Env:    TIER (t1|t2|t3)          — t1 seeds from oracle ckpt, t2/t3 from corrupt
#         WC=128 STEPS=200192 EP_TIMEOUT=1200 BLITZ_MAX_SECONDS=14400
#         DRY_RUN=1 prints planned work without touching GPU
set -u
KH="${V2D_HOME:-$HOME}"
KIT=$KH/v2d_kit/video_to_data/robotic_grounding/flash_chord
MAP=$KIT/blitz/t2_blitz_roster_map.json
TIER=${TIER:?required t1|t2|t3}
WC=${WC:-64}
STEPS=${STEPS:-100352}          # 128*784 — R10: 100k baseline; STEPS env tops up
EVAL_WC=${EVAL_WC:-64}          # w64 eval is non-negotiable (Gate-B stats)
EP_TIMEOUT=${EP_TIMEOUT:-1200}  # per-episode wall cap (s)
BLITZ_MAX_SECONDS=${BLITZ_MAX_SECONDS:-14400}
OUT=$KH/blitz_out/$TIER
LEDGER=$OUT/ledger.jsonl
MANIFEST=$OUT/manifest.jsonl
INIT=$KH/blitz_init
VM_ID=${VM_ID:-unknown}
mkdir -p "$OUT" "$INIT"

# --- tier-correct init checkpoint (cross-tier rule) ---------------
# Source state comes from the GCS-staged blitz_init dir (self-sufficient
# worker), falling back to on-image training outputs if present.
case $TIER in
  t1) SRC_NAME=ep16_quatfix_oracle_2m_wc128r ;;
  t2|t3) SRC_NAME=ep16_quatfix_2m_wc128r ;;
  *) echo "bad TIER"; exit 2 ;;
esac
SRC=$INIT/${TIER}_source_state.safetensors
[ -f "$SRC" ] || SRC=$KIT/outputs/$SRC_NAME/state_2048000.safetensors
# Asset-closure source: per-episode export trees carry the COMPLETE scene
# contract — data.parquet + object/textured_mesh.* + whole_body/
# reconstructed_stage/<seq>_g1_support.usda — which support_usda_for_parquet
# probes at sequence_dir.parent.parent. The parquet-only GCS roster lacks
# object/support assets (Gate-A canary catch 2026-10-22).
case $TIER in
  t1) TREE_ROOT=$KH/t2_export ;;        # oracle trees land here when staged
  t2|t3) TREE_ROOT=$KH/t2_export ;;
esac
[ -d "$TREE_ROOT" ] || { echo "export root missing: $TREE_ROOT"; exit 2; }

# --- rebase: zero environment_steps in a copied state safetensors --------
REBASED=$INIT/${TIER}_state0_w${WC}.safetensors
if [ ! -f "$REBASED" ]; then
  [ "${ALLOW_REBASE_FALLBACK:-0}" = "1" ] || { echo "canonical init missing: $REBASED (set ALLOW_REBASE_FALLBACK=1 to generate)"; exit 3; }
  echo "WARNING: canonical init absent — worker-generated init sha will differ fleet-wide"
  [ -f "$SRC" ] || { echo "init source missing: $SRC"; exit 3; }
  docker run --rm -v "$(dirname "$SRC"):/src:ro" -v "$INIT:/init" flash_chord:latest \
    python - "/src/$(basename "$SRC")" "/init/${TIER}_state0_w${WC}.safetensors" "$WC" <<'PY'
# Rebase = env_steps zeroed + world-dim leaves reshaped to WC + manifest/
# resolved_config updated. Restore is strict on EVERY leaf (delta:
# manifest entry["shape"] must change with the tensor or reshape() fails).
from safetensors import safe_open
from safetensors.numpy import save_file
import json, sys, numpy as np
src, dst, WC = sys.argv[1], sys.argv[2], int(sys.argv[3])
with safe_open(src, framework="numpy") as f:
    md = dict(f.metadata() or {})
    manifest = json.loads(md["manifest"])
    tensors = {e["key"]: f.get_tensor(e["key"]) for e in manifest}
env_steps = int(md["user.environment_steps"])
cand = manifest[-2]["key"]
val = int(tensors[cand].ravel()[0])
if val != env_steps:
    print(f"FATAL: {cand}={val} != metadata env_steps {env_steps}")
    sys.exit(3)
tensors[cand] = tensors[cand] * 0
md["user.environment_steps"] = "0"
donor_wc = int(json.loads(md["user.resolved_config_json"])["scene"]["world_count"])
hits = [e for e in manifest if e["shape"] and e["shape"][0] == donor_wc]
print(f"world-dim leaves at wc={donor_wc}: {[(e['key'], e['shape']) for e in hits]}")
assert {e["key"] for e in hits} == {"state.0174", "state.0179"}, f"unexpected world leaves: {hits}"
for e in hits:
    t = tensors[e["key"]]
    tensors[e["key"]] = (np.zeros((WC,) + t.shape[1:], dtype=t.dtype)
                         if t.shape == (donor_wc,) else np.ascontiguousarray(t[:WC]))
    e["shape"] = list(tensors[e["key"]].shape)
cfg = json.loads(md["user.resolved_config_json"])
cfg["scene"]["world_count"] = WC
cfg["training"]["world_count"] = WC
md["user.resolved_config_json"] = json.dumps(cfg)
md["manifest"] = json.dumps(manifest)
# NB: safetensors save_file writes __metadata__ via Rust HashMap — key order
# is nondeterministic, so this fallback output is NOT byte-identical across
# workers. Canonical byte-identical inits are pre-staged under state/blitz_init/.
save_file(tensors, dst, metadata=md)
print(f"rebased {cand} {val}->0, {len(hits)} world leaves -> wc{WC}")
PY
fi
[ -f "$REBASED" ] || { echo "rebase failed"; exit 3; }

EPISODES=$(python3 -c "import json;print(' '.join(json.load(open('$MAP')).values()))" 2>/dev/null)
[ -n "$EPISODES" ] || { echo "map unreadable"; exit 2; }
DOCKER_DIGEST=$(docker image inspect flash_chord:latest -f '{{.Id}}' 2>/dev/null | head -c 24 || true)

START=$(date +%s)
# done = rc==0 AND parquet present — failed/timed-out rows are RETRIED on
# resume, never skipped (2026-10-22: bare grep skip bug)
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
  # Pick the export tree whose parquet is byte-identical to the staged roster
  # spec. ep18's diagnostics_v1 parquet differs from the roster bytes — its
  # roster match is ep18_donor_runtime — so name-matching alone is wrong.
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
  # Support gate (2026-10-22 defect): upstream support_recon.py writes an
  # EMPTY stage for "object on ground or always held" — 18/30 episodes.
  # A found-but-shapeless usda ValueErrors in add_support_surfaces; a missing
  # one FileNotFoundErrors in setup.py. Either way scene.support=false is the
  # correct config (collision=physical has ground:true). Flag is also baked
  # into the trained ckpt's resolved_config, so eval inherits it.
  # Mirror the loader exactly: it stops at the FIRST candidate that exists
  # (registry.py support_usda_for_parquet), so check shapes on that file only.
  SUP=""
  for supp in "$TREE/reconstructed_stage/${seq}_g1_support.usda" \
              "$TREE/reconstructed_stage/${seq}_support.usda"; do
    [ -f "$supp" ] && { SUP=$supp; break; }
  done
  SUP_JSON=false; SUP_FLAG="scene.support=false"
  if [ -n "$SUP" ] && grep -qE 'def (Cylinder|Cube)' "$SUP"; then
    SUP_JSON=true; SUP_FLAG=""
  fi
  now=$(( $(date +%s) - START ))
  # don't start an episode that cannot finish before the driver limit —
  # VM fuse = BLITZ_MAX_SECONDS + sync margin ( fuse math)
  [ $(( now + EP_TIMEOUT )) -gt $BLITZ_MAX_SECONDS ] && \
    { echo "SPEND GUARD hit at ${now}s (+$EP_TIMEOUT ep) — stopping"; break; }
  [ "${DRY_RUN:-0}" = 1 ] && { echo "DRY $ep $seq"; continue; }

  echo "=== $ep $seq $(date +%H:%M:%S) ==="
  RUN=blitz_${TIER}_ep${ep##episode_0000}
  # clean prior-attempt debris — a timed-out run leaves partial
  # policy_*.safetensors that sort -V could select (blocker)
  rm -rf "$OUT/$ep" "$KIT/outputs/blitz_$TIER/$ep"
  mkdir -p "$OUT/$ep"
  EP_START=$(date +%s)
  # isolated container: train -> eval -> results land under $OUT/$ep
  timeout "$EP_TIMEOUT" docker run --rm --gpus all --name "blitz_$ep" \
    -v "$KIT:/workspace" -v "$OUT:/blitz" -v "$INIT:/init:ro" \
    -v "$TREE":/hive:ro \
    flash_chord:latest bash -c "
      set -e
      # Materialize the parquet-baked object dir at its stored path —
      # resolve_asset_path short-circuits on is_file() (registry.py:51),
      # and the baked prefix varies per episode (ep18_donor_runtime vs
      # _diagnostics_v1 vs _v2), so read it live, don't guess.
      export XLA_PYTHON_CLIENT_MEM_FRACTION=0.88
      # Baked object path must come from pyarrow, not strings/grep — parquet
      # compression can back-reference path bytes and strings mangles length
      # prefixes into the leading char (B2).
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
      python scripts/train_flash_sac.py experiment=g1_recon_body_flash_sac \
        task.parquet=\"'/hive/soma/sequence_id=$seq/robot_name=g1/data.parquet'\" \
        scene.world_count=$WC $SUP_FLAG \
        training.total_environment_steps=$STEPS \
        training.replay.minimum_size=25600 \
        training.replay.capacity=131072 \
        training.run_name=$RUN \
        training.experiment_name=blitz_$TIER \
        training.resume=true \
        training.checkpoint_path=/init/${TIER}_state0_w$WC.safetensors \
        training.checkpoint.load_optimizer=false \
        training.checkpoint.load_reward_normalizer=true \
        logging.mode=disabled logging.upload_checkpoints=false \
        output_dir=/workspace/outputs/blitz_$TIER/$ep
      CKPT=\$(ls /workspace/outputs/blitz_$TIER/$ep/policy_*.safetensors | sort -V | tail -1)
      # prove the budget actually ran: ckpt filename step >= STEPS
      # (init!=final sha is meaningless — different formats, reviewer blocker)
      CKPT_STEP=\$(basename \"\$CKPT\" | grep -oE '[0-9]+' | tail -1)
      [ \"\${CKPT_STEP:-0}\" -ge $STEPS ] || { echo \"FATAL: ckpt step \${CKPT_STEP:-0} < $STEPS\"; exit 4; }
      cp -f \"\$CKPT\" /blitz/$ep/final_policy.safetensors
      # atomic export: eval writes tmp; rename only on success (R10)
      python scripts/evaluate_policy.py \
        evaluation.checkpoint=\$CKPT \
        evaluation.world_count=$EVAL_WC evaluation.reset_mode=explicit \
        evaluation.metrics_output=/blitz/$ep/eval.json \
        evaluation.object_trajectories_output=/blitz/$ep/object_traj.tmp.parquet \
        logging.mode=disabled
      mv /blitz/$ep/object_traj.tmp.parquet /blitz/$ep/object_traj.parquet
    " > "$OUT/$ep.log" 2>&1
  rc=$?
  EP_WALL=$(( $(date +%s) - EP_START ))
  sha=""
  [ -f "$OUT/$ep/object_traj.parquet" ] && sha=$(sha256sum "$OUT/$ep/object_traj.parquet" | cut -d' ' -f1)
  echo "{\"tier\":\"$TIER\",\"episode\":\"$ep\",\"seq\":\"$seq\",\"rc\":$rc,\"parquet_sha256\":\"$sha\",\"wall_s\":$EP_WALL}" >> "$LEDGER"
  # --- Coverage Manifest row (R10 audit chain) ----------------------
  python3 - "$MANIFEST" <<PY
import json, re, sys, hashlib, os
def sha(p):
    try:
        h = hashlib.sha256()
        with open(p,'rb') as f:
            for b in iter(lambda: f.read(1<<20), b''): h.update(b)
        return h.hexdigest()
    except Exception: return None
log = open("$OUT/$ep.log", errors="replace").read() if os.path.exists("$OUT/$ep.log") else ""
losses = re.findall(r"loss[^0-9\-]*(-?[0-9]+(?:\.[0-9]+)?(?:[eE][+\-]?[0-9]+)?)", log)
ej = {}
try: ej = json.load(open("$OUT/$ep/eval.json"))
except Exception: pass
m = ej.get("metrics", ej)
# numeric sort — ASCII sorted() puts policy_9xxxx after policy_100352 and
# manifest would hash a DIFFERENT ckpt than the one evaluated (blocker)
ck = sorted(__import__("glob").glob("$KIT/outputs/blitz_$TIER/$ep/policy_*.safetensors"),
            key=lambda p: int(re.findall(r"(\d+)", os.path.basename(p))[-1]))
ckpt_step = int(re.findall(r"(\d+)", os.path.basename(ck[-1]))[-1]) if ck else None
# learner-state counters: read only the safetensors JSON header (8B len + json)
st = sorted(__import__("glob").glob("$KIT/outputs/blitz_$TIER/$ep/state_*.safetensors"),
            key=lambda p: int(re.findall(r"(\d+)", os.path.basename(p))[-1]))
counters, final_state_sha = {}, sha(st[-1]) if st else None
if st:
    try:
        import struct
        with open(st[-1], "rb") as f:
            hdr = json.loads(f.read(struct.unpack("<Q", f.read(8))[0]))
        umd = hdr.get("__metadata__", {})
        counters = {k: umd.get(f"user.{k}") for k in
                    ("global_update_step", "environment_steps", "global_env_steps")}
    except Exception: pass
row = {
 "episode_id": "$ep", "tier": "$TIER", "vm_id": "$VM_ID",
 "docker_digest": "$DOCKER_DIGEST",
 "init_source_sha256": sha("$SRC"),
 "init_ckpt_sha256": sha("$REBASED"),
 "data_parquet_sha256": sha("$pq"),
 "export_tree": "$TREE", "scene_support": $SUP_JSON,
 "steps_completed": ckpt_step if $rc == 0 else None,
 "init_loss": float(losses[0]) if losses else None,
 "final_loss": float(losses[-1]) if losses else None,
 "final_ckpt_sha256": sha("$OUT/$ep/final_policy.safetensors") or (sha(ck[-1]) if ck else None),
 "final_state_sha256": final_state_sha, "training_counters": counters,
 "eval_exit_code": $rc, "eval_worlds": $EVAL_WC,
 "add_auc": m.get("add_auc"), "mean_add_m": m.get("mean_add_m"),
 "chord_sr": m.get("chord_sr"),
 "grasp_contact_rate": m.get("grasp_contact_rate"),
 "parquet_sha256": "$sha" or None, "wall_s": $EP_WALL,
 "csv_sha256": None, "csv_rowcount": None, "validator_pass_ts": None}
open(sys.argv[1], "a").write(json.dumps(row) + "\n")
print("manifest row:", row["episode_id"], "auc=", row["add_auc"])
PY
  # CUDA-context hygiene — ONLY our own container (never touch other sessions')
  docker rm -f "blitz_$ep" >/dev/null 2>&1 || true
  sleep 2
done
# artifact hash manifest for post-rsync verification (R10)
( cd "$OUT" && find . -type f \( -name "*.parquet" -o -name "eval.json" \
    -o -name "final_policy.safetensors" \) \
    -exec sha256sum {} + ) > "$OUT/SHA256SUMS.txt" 2>/dev/null || true
echo "blitz $TIER pass complete — $(grep -c . "$LEDGER" 2>/dev/null || echo 0) ledger rows"
