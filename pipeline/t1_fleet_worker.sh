#!/bin/bash
# T1-finish fleet worker — runs ON each fleet VM (not on the Mac).
# Loop: atomically claim an episode -> pull inputs -> CARI4D docker inference
# -> upload outputs -> mark done -> repeat. Self-deletes when the queue is
# exhausted or the VM has been idle too long.
#
# Queue layout under $B:
#   todo/epNN          intent; removed only on terminal outcome (done/failed)
#   claimed/epNN       atomic lock (create --no-clobber); content=hostname+ts
#   done/epNN          JSON receipt incl. mask_source + sha256
#   failed/epNN        per-episode failure (log in body)
#   checkpoints/epNN/  in-flight output_dir rsync every 5min (resume support)
#   out/epNN/          full output_dir upload on success
#   inputs/epNN/       video + masks + object.glb + meta
#   weights/           (bucket root) shared weight bundle
#
# Argon review 2026-10-19 fixes baked in:
#   - NO worker-side claim stealing (race) — supervisor reaps dead-owner claims
#   - shuffled todo order (stampede prevention)
#   - SIGTERM trap -> release own claim on spot preemption
#   - timeout on inference + flock on checkpoint rsync (no infinite hang)
#   - hard shutdown fuse 6h set at startup
set -uo pipefail

B=${T1_BUCKET:?set T1_BUCKET (e.g. gs://<bucket>/t1_finish)}
IN_B=${T1_IN_BUCKET:-$B}   # input prefix override: t1_crop = scored-window-cropped inputs
WB=${T1_WBUCKET:?set T1_WBUCKET (track-1 artifact bucket)}
EPHEMERAL=${T1_EPHEMERAL:-1}   # 1=fleet VM (fuse+self-delete+retire); 0=warm serial VM (stop only)
EMPTY_LIMIT=${T1_EMPTY_LIMIT:-3}  # consecutive empty scans (~15min) -> self-delete
EMPTY_SLEEP=300
CKPT_SYNC_S=300
INFER_TIMEOUT_S=${T1_INFER_TIMEOUT_S:-14400}    # 4h wall per episode — 980f windowed postopt needs headroom; override via env for slower GPUs
LOG=/var/log/t1_worker.log
touch "$LOG" 2>/dev/null || LOG=$HOME/t1_worker.log

WORKER_VERSION=15

log(){ echo "$(date -Is) $*" | tee -a "$LOG"; }

# v7: ship the REAL log before the VM disappears — failed/ markers only ever
# carried `tail -20 /tmp/ep_run.log` (the thin outer rc), while the python
# tracebacks and CARI4D_STAGE_* lines live in $LOG and die with the VM
# (ep08 burns 3-4 lost their inner error this way). Upload on every terminal
# path: episode failure, TERM/spot preemption, die, and self_delete.
ship_logs(){
  local stamp="logs/${ME:-unknown}_$(date -u +%Y%m%d-%H%M%S)_${CUR_EP:-none}"
  { echo "worker=${ME:-unknown} zone=${ZONE:-unknown} version=$WORKER_VERSION cur_ep=${CUR_EP:-none} rc_hint=$?";
    dmesg -T 2>/dev/null | tail -40;
    nvidia-smi 2>/dev/null | tail -20; } \
    | gcloud storage cp - "$B/$stamp/meta.log" 2>/dev/null
  [ -f "$LOG" ] && gcloud storage cp "$LOG" "$B/$stamp/worker.log" 2>/dev/null
  [ -f /tmp/ep_run.log ] && gcloud storage cp /tmp/ep_run.log "$B/$stamp/ep_run.log" 2>/dev/null
  return 0
}

die(){ log "FATAL $*"; ship_logs; exit 1; }

# singleton: a snapshot double-launch (rc.local + metadata script, agent
# restart) would run two workers on one GPU — same class of silent
# contention as the ep24 zombie. fd 9 held for process life.
exec 9>/var/lock/t1_worker.lock 2>/dev/null || exec 9>"$HOME/t1_worker.lock"
flock -n 9 || die "another t1_fleet_worker instance is already running"

# release a claim ONLY if we still own it: a reaped+reclaimed episode's
# marker names the new worker — deleting it blind reopens the episode for a
# third worker and corrupts checkpoints/ (double execution race).
release_claim(){
  gcloud storage cat "$B/claimed/$1" 2>/dev/null | grep -q "^$ME " \
    && gcloud storage rm "$B/claimed/$1" >/dev/null 2>&1
}

ME=$(hostname)
ZONE=$(curl -sf -H 'Metadata-Flavor: Google' \
  http://metadata.google.internal/computeMetadata/v1/instance/zone \
  | rev | cut -d/ -f1 | rev || true)
HOME_W=$HOME/v2d_weights
DATA=${T1_DATA:-/data}
CUR_EP=""
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export MHR_POSTOPT_SAVE_EVERY=${MHR_POSTOPT_SAVE_EVERY:-50}
export FP_XYZMAP_CHUNK=16
export HF_HUB_DISABLE_XET=1
export LIDRA_SKIP_INIT=1
export PYOPENGL_PLATFORM=egl
command -v gcloud >/dev/null || die "no gcloud"

# version gate (v7): operators raise $B/config/min_worker_version to retire a
# bad worker release fleet-wide — a stale-script VM fetched by snapshot or
# metadata must refuse work, not burn episodes on the old code path.
min_v=$(gcloud storage cat "$B/config/min_worker_version" 2>/dev/null | tr -dc '0-9')
if [ -n "$min_v" ] && [ "$WORKER_VERSION" -lt "$min_v" ]; then
  log "worker v$WORKER_VERSION < min_worker_version=$min_v — refusing work"
  ship_logs
  [ "$EPHEMERAL" -eq 1 ] && gcloud compute instances delete "$ME" --zone="$ZONE" --quiet || sudo shutdown -h now
  exit 0
fi

# hard fuse (ephemeral fleet VMs only): whatever hangs, the VM stops billing
# compute after 6h. Non-ephemeral serial runs (t3-canary) rely on the
# per-episode INFER_TIMEOUT + the VM's idle guard instead — a 6h fuse would
# kill the VM mid-episode-3 of a ~45h serial run.
[ "$EPHEMERAL" -eq 1 ] && sudo shutdown -h +330 >/dev/null 2>&1 &

TERM_SIGNALED=0
on_term(){  # spot preemption / SIGTERM: release claim so supervisor reschedules fast
  TERM_SIGNALED=1
  [ -n "$CUR_EP" ] && release_claim "$CUR_EP"
  log "SIGTERM — released claim on ${CUR_EP:-none}"
  ship_logs
  exit 143
}
trap on_term TERM

self_delete(){
  log "worker exit: queue empty or terminal (ephemeral=$EPHEMERAL)"
  ship_logs
  if [ "$EPHEMERAL" -eq 1 ] && [ -n "${ZONE:-}" ]; then
    gcloud compute instances delete "$ME" --zone="$ZONE" --quiet \
      && { log "deleted self"; sleep 30; }
  fi
  # non-ephemeral (or delete-failed): stop the VM — compute billing halts,
  # disk/env retained for the next serial batch. Never DELETE a warm VM.
  sudo shutdown -h now
  exit 0  # never return — shutdown grace is not claimable time
}

claim(){  # atomic create; supervisor reaps stale claims (dead-owner), never us
  local ep=$1
  gcloud storage ls "$B/done/$ep"   >/dev/null 2>&1 && return 1
  gcloud storage ls "$B/failed/$ep" >/dev/null 2>&1 && return 1
  gcloud storage ls "$B/claimed/$ep" >/dev/null 2>&1 && return 1
  # operator hold: supervisor gates retry/orphan on todo_hold, but the ep's
  # todo/ marker may still exist — skip here or held eps burn compute on
  # old-script workers anyway (hold = "wait for verified batched run")
  gcloud storage ls "$B/todo_hold/$ep" >/dev/null 2>&1 && return 1
  # input-readiness gate: skip episodes whose staging upload hasn't landed yet
  # (don't burn a claim -> 'failed' on inputs still in transit). IN_B lets a
  # crop-prefix fleet claim only episodes whose cropped inputs exist.
  gcloud storage ls "$IN_B/inputs/$ep/object.glb" >/dev/null 2>&1 || return 1
  { gcloud storage ls "$IN_B/inputs/$ep/masks_k0.h5" \
    || gcloud storage ls "$IN_B/inputs/$ep/masks_k0_own.h5"; } >/dev/null 2>&1 || return 1
  gcloud storage ls "$IN_B/inputs/$ep/*.color.mp4" >/dev/null 2>&1 \
    || gcloud storage ls "$IN_B/inputs/$ep/video.mp4" >/dev/null 2>&1 || return 1
  echo "$ME $(date -Is)" | gcloud storage cp -n - "$B/claimed/$ep" >/dev/null 2>&1 \
    || return 1
  gcloud storage cat "$B/claimed/$ep" 2>/dev/null | grep -q "^$ME " 
}

run_episode(){
  local ep=$1
  local in_dir=$HOME/t1_in/$ep out_dir=$HOME/t1_out/$ep
  mkdir -p "$in_dir" "$out_dir"
  log "$ep pulling inputs"
  gcloud storage rsync -r -q "$IN_B/inputs/$ep" "$in_dir/" \
    || { echo "input pull failed"; return 2; }
  # crop-aware: cropped inputs carry crop.json -> run stage-07 FULL-CLIP
  # (postopt_batch_size=0); uncropped inputs keep the VRAM windowed 512.
  local postopt_bs=512
  if [ -f "$in_dir/crop.json" ]; then
    postopt_bs=0
    cp "$in_dir/crop.json" "$out_dir/crop.json"   # pack adapter needs crop_lo
    log "$ep cropped input: full-clip postopt (batch_size=0)"
  fi
  local video mask msrc
  video=$(ls "$in_dir"/*.color.mp4 2>/dev/null | head -1); [ -z "$video" ] && video=$in_dir/video.mp4
  if [ -f "$in_dir/masks_k0.h5" ]; then mask=$in_dir/masks_k0.h5; msrc=masks_k0.h5
  elif [ -f "$in_dir/masks_k0_own.h5" ]; then mask=$in_dir/masks_k0_own.h5; msrc=masks_k0_own.h5
  else echo "missing masks"; return 2; fi
  [ -f "$video" ] && [ -f "$in_dir/object.glb" ] || { echo "missing video/object"; return 2; }
  local frames
  frames=$(python3 -c "import json;print(json.load(open('$in_dir/meta.json'))['expected_frames'])" 2>/dev/null || echo "")
  # cropped inputs: staged video is the crop_len segment — meta's expected_frames
  # describes the uncropped source and fails the stage-01 declared-frame guard
  if [ -f "$in_dir/crop.json" ]; then
    frames=$(python3 -c "import json;print(json.load(open('$in_dir/crop.json'))['crop_len'])" 2>/dev/null || echo "$frames")
    # local meta still describes the uncropped source (803f) and in_dir is
    # container-mounted — rewrite expected_frames to crop_len so no in-image
    # stage or verifier can re-read the stale count (Argon rev2 item 1)
    python3 - "$in_dir/meta.json" "$frames" <<'PYEOF' 2>/dev/null || true
import json, sys
p, n = sys.argv[1], int(sys.argv[2])
m = json.load(open(p))
if m.get("expected_frames") != n:
    m.setdefault("expected_frames_uncropped", m.get("expected_frames"))
    m["expected_frames"] = n
    json.dump(m, open(p, "w"), indent=2, sort_keys=True)
PYEOF
  fi
  # resume: pull whatever a preempted worker left (stages markers + checkpoints)
  gcloud storage rsync -r -q "$B/checkpoints/$ep/" "$out_dir/" 2>/dev/null || true
  # stage-06 integrity guard (v7 — replaces the falsified v6 lock test):
  # stage-07 loads inference/coconet.pth, NOT the h5 input cache. A stale
  # .materialized_inputs.h5.lock is NORMAL filelock residue (ep02's passing
  # run has one). The real resume risk is a truncated coconet.pth from an
  # interrupted ckpt push — validate it as a torch zip; on failure purge
  # stage-06 outputs locally so the pipeline rematerializes (GCS-side
  # objects get overwritten by the next checkpoint push).
  if [ -f "$out_dir/inference/coconet.pth" ] && ! python3 -c \
    "import sys,zipfile;sys.exit(0 if zipfile.is_zipfile('$out_dir/inference/coconet.pth') else 1)"; then
    log "$ep torn checkpoint: coconet.pth failed zip check — discarding stage-06 state (local+remote)"
    find "$out_dir" \( -name ".materialized_inputs.h5.lock" -o -name "materialized_inputs.h5" \
      -o -name "coconet.pth" -o -name "06_coconet.json" \) -delete 2>/dev/null
    # remote purge too — a local-only delete just re-pulls the same corrupt
    # objects on the next resume (Argon catch, v7 review). CASCADE: a re-run
    # 06 changes coconet.pth's identity -> 07 (and 08) markers go stale the
    # same way (outputs-exist + signature-mismatch -> instant ValueError at
    # the boundary). Drop downstream markers+outputs, local AND remote.
    ckpt_seq=$(gcloud storage ls "$B/checkpoints/$ep/" 2>/dev/null | grep '/$' | head -1)
    [ -n "$ckpt_seq" ] && gcloud storage rm \
      "${ckpt_seq}inference/coconet.pth" \
      "${ckpt_seq}inference/materialized_inputs.h5" \
      "${ckpt_seq}inference/.materialized_inputs.h5.lock" \
      "${ckpt_seq}inference/refined.pth" \
      "${ckpt_seq}inference/refinement_checkpoint.pth" \
      "${ckpt_seq}inference/"'*_step200000_*.mp4*' \
      "${ckpt_seq}.stages/06_coconet.json" \
      "${ckpt_seq}.stages/07_refinement.json" \
      "${ckpt_seq}.stages/08_render.json" >/dev/null 2>&1
    find "$out_dir" -path "*/.stages/07_refinement.json" -o -path "*/.stages/08_render.json" \
      | xargs rm -f 2>/dev/null
    find "$out_dir" \( -name "refined.pth" -o -name "*_step200000_*.mp4*" \) -delete 2>/dev/null
  fi
  # schema-epoch gate (v15): pre-cutover trees carry file-level staleness
  # gates BELOW the marker layer — Oct-20's mhr_init pkl detonated ep07's
  # v14 resume inside stage-03's subprocess on missing refit metadata
  # (2026-10-23). Partial marker purges create split-brain state (markers
  # gone, stale files live). A tree with no .pipeline_epoch stamp, a wrong
  # epoch, or a timestamp inversion is wiped ENTIRELY — local + remote —
  # and the ep runs clean (ep15's proven resumed=0 path). Argon ruling:
  # full-wipe-on-any-inversion; October trees are schema-incompatible.
  PIPELINE_EPOCH=1   # bump when worker/pipeline changes invalidate old trees
  epoch_file="$out_dir/.pipeline_epoch"
  if [ -n "$(find "$out_dir" -type f -path "*/.stages/*.json" -print -quit 2>/dev/null)" ]; then
    _wipe=""
    if [ ! -f "$epoch_file" ] || [ "$(cat "$epoch_file" 2>/dev/null)" != "$PIPELINE_EPOCH" ]; then
      _wipe="legacy checkpoint tree (epoch=$(cat "$epoch_file" 2>/dev/null || echo none))"
    else
      for sdir in $(find "$out_dir" -type d -name .stages); do
        prev=""
        for mkr in $(ls -1 "$sdir"/*.json 2>/dev/null | sort); do
          [ -n "$prev" ] && [ "$prev" -nt "$mkr" ] \
            && { _wipe="stale lineage: $(basename "$mkr") predates upstream"; break; }
          prev="$mkr"
        done
        [ -n "$_wipe" ] && break
      done
    fi
    if [ -n "$_wipe" ]; then
      log "$ep $_wipe — wiping checkpoint tree local+remote; clean re-run"
      find "$out_dir" -mindepth 1 -delete 2>/dev/null
      gcloud storage rm -r "$B/checkpoints/$ep/" >/dev/null 2>&1 || true
    fi
  fi
  echo "$PIPELINE_EPOCH" > "$epoch_file"
  local resumed=0
  [ -n "$(find "$out_dir" -mindepth 1 ! -name .pipeline_epoch -print -quit 2>/dev/null)" ] \
    && resumed=1
  # batch-layout + lineage guard (v14): refinement_checkpoint.pth is BOTH a
  # stage-07 output AND a mid-stage resume artifact whose batch_start_order
  # must match this run's postopt_batch_size. An UNCONDITIONAL delete is
  # broken (v12/v13 deleted ep07's compatible bs=512 ckpt → forced a 100min
  # recompute whose fresh refined.pth then detonated the stale 08 marker:
  # ValueError 3s after the 07 marker, 2026-10-23). Decide from evidence:
  # .ckpt_layout sidecar (stamped by the latest writer) > 07 marker's
  # recorded --batch-size > unknown → keep matching layouts, purge foreign.
  # On purge, drop the WHOLE 07+08 chain (a crashed rewrite can leave a
  # foreign refined.pth under a matching marker).
  while IFS= read -r ckpt_file; do
    [ -z "$ckpt_file" ] && continue
    ck_dir=$(dirname "$ckpt_file"); seqdir=$(dirname "$ck_dir")
    ckpt_bs=""
    [ -f "$ck_dir/.ckpt_layout" ] && ckpt_bs=$(cat "$ck_dir/.ckpt_layout" 2>/dev/null)
    if [ -z "$ckpt_bs" ] && [ -f "$seqdir/.stages/07_refinement.json" ]; then
      ckpt_bs=$(python3 - "$seqdir/.stages/07_refinement.json" <<'PY'
import json, sys
try:
    c = json.load(open(sys.argv[1]))["signature"]["command"]
    print(c[c.index("--batch-size") + 1])
except Exception:
    pass
PY
)
    fi
    [ "$ckpt_bs" = "$postopt_bs" ] && continue
    rm -f "$ckpt_file" "$ck_dir/.ckpt_layout" "$ck_dir/refined.pth" \
      "$seqdir/.stages/07_refinement.json" "$seqdir/.stages/08_render.json"
    find "$ck_dir" -name "*.mp4*" -delete 2>/dev/null
    ckpt_seq=$(gcloud storage ls "$B/checkpoints/$ep/" 2>/dev/null | grep '/$' | head -1)
    [ -n "$ckpt_seq" ] && gcloud storage rm \
      "${ckpt_seq}.stages/07_refinement.json" \
      "${ckpt_seq}.stages/08_render.json" \
      "${ckpt_seq}inference/refined.pth" \
      "${ckpt_seq}inference/refinement_checkpoint.pth" \
      "${ckpt_seq}inference/.ckpt_layout" \
      "${ckpt_seq}inference/"'*.mp4*' >/dev/null 2>&1 || true
    log "$ep stage-07 ckpt layout=${ckpt_bs:-legacy} != planned $postopt_bs — purged 07+08 local+remote"
  done < <(find "$out_dir" -name refinement_checkpoint.pth)

  # weights: sentinel-gated completeness (same three files the preflight
  # gate checks) — mid-run loss triggers a full bundle re-pull
  if ! weights_ready; then
    log "$ep weights incomplete — pulling bucket bundle"
    mkdir -p "$HOME_W"
    flock /tmp/wt.lock timeout 1800 gcloud storage rsync -r -q "$WB/weights/" "$HOME_W/" \
      || log "$ep WARN weights pull failed"
    weights_ready || {
      # env-side incompleteness must not burn the episode (ep20 died this way
      # 2026-10-20: mid-pull MoGe2 gap slipped the old non-blocking gate).
      # Release the claim so the ep requeues, then retire this VM — never
      # hot-potato a broken env across the queue.
      log "$ep weights still incomplete after pull — releasing claim, retiring"
      gcloud storage rm "$B/claimed/$ep" >/dev/null 2>&1
      self_delete
    }
  fi
  # stage-signature repair (v8 — runs late, after weights+symlinks exist):
  # marker identities are {path,size,mtime_ns} and _file_identity resolves
  # paths, so pre-flatten markers (recorded under the nested cari4d/cari4d/
  # layout) can NEVER validate — resolve() yields the canonical path, not
  # the recorded one (ep07/ep08 burns: stage-01 ValueError ~instant).
  # Restore recorded mtimes AND re-sign markers with canonical paths so
  # {command,inputs} sha matches the current computation.
  [ -d "$out_dir" ] && python3 - "$out_dir" "$in_dir" "$HOME_W" <<'PYEOF'
import json, glob, os, sys, hashlib
out_dir, in_dir, w_dir = sys.argv[1:4]
# marker paths are /data/output_dir/<ep>/... but out_dir already ends in <ep>
# — map to its PARENT or every output path double-counts the episode dir
# (v8 burn: stage-01 outputs RESIGN-WARN'd unresolved -> identity mismatch)
maps = {"/data/output_dir": os.path.dirname(out_dir), "/data/video_path": in_dir, "/data/weights_path": w_dir}
def canon(p):
    return p.replace("/cari4d/cari4d/", "/cari4d/")
def local(p):
    for pre, root in maps.items():
        if p.startswith(pre + "/"):
            return root + p[len(pre):]
    return None
fixed = resigned = 0
for mk in sorted(glob.glob(out_dir + "/**/.stages/*.json", recursive=True)):
    try: rec = json.load(open(mk))
    except Exception: continue
    ents = rec.get("signature", {}).get("inputs", []) + rec.get("outputs", [])
    changed = False
    for ent in ents:
        p = ent.get("path", "")
        cp = canon(p)
        lp = local(cp)
        if lp and os.path.exists(lp):
            if ent.get("mtime_ns"):
                os.utime(lp, ns=(ent["mtime_ns"], ent["mtime_ns"]))
                fixed += 1
        else:
            print(f"RESIGN-WARN unresolved: {p}", file=sys.stderr)
        if cp != p:
            ent["path"] = cp
            changed = True
    if changed and "signature" in rec:
        sig = rec["signature"]
        payload = {"command": sig.get("command", []), "inputs": sig.get("inputs", [])}
        sig["sha256"] = hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        json.dump(rec, open(mk, "w"), indent=2, sort_keys=True)
        resigned += 1
print(f"RESIGN: utime={fixed} markers-resigned={resigned}", file=sys.stderr)
PYEOF
  ( while sleep $CKPT_SYNC_S; do
      # stamp the layout of the attempt currently writing the ckpt — the
      # .ckpt_layout sidecar lets a crash-partial resume survive the
      # batch-layout guard next boot (sidecar wins over the 07 marker, which
      # only records completed runs)
      # stamp the layout of the attempt currently writing the ckpt — the
      # .ckpt_layout sidecar lets a crash-partial resume survive the
      # batch-layout guard next boot (sidecar wins over the 07 marker, which
      # only records completed runs). Only stamp a ckpt THIS attempt wrote —
      # otherwise a sync tick could label an inherited ckpt with the new bs
      # and blind the guard.
      _bs=$(cat /tmp/t1_postopt_bs 2>/dev/null)
      _ck=$(find "$out_dir" -name refinement_checkpoint.pth 2>/dev/null | head -1)
      [ -n "$_ck" ] && [ -n "$_bs" ] && [ "$_ck" -nt /tmp/t1_attempt_start ] \
        && echo "$_bs" > "$(dirname "$_ck")/.ckpt_layout"
      flock -n /tmp/ckpt.lock timeout 240 gcloud storage rsync -r -q \
        "$out_dir/" "$B/checkpoints/$ep/" 2>/dev/null
    done ) </dev/null >/dev/null 2>&1 & local syncpid=$!
  local t0=$SECONDS
  log "$ep inference start frames=$frames video=$(basename "$video") mask=$msrc resumed=$resumed"
  cd "$HOME/v2d_kit/video_to_data/reconstruction" || die "kit missing"
  python3 -c "import v2d.cari4d" 2>/dev/null \
    || python3 -m pip install -e modules/v2d_docker -e modules/v2d_common -e modules/v2d_cari4d/docker >>"$LOG" 2>&1
  # pre-clean: only the failure path docker-kills — a container that survived
  # ANY other exit (or a reboot-restarted daemon) would share the GPU with
  # this run (ep09 OOM'd at postopt beside the ep24 zombie for exactly this)
  docker ps -aq 2>/dev/null | xargs -r docker rm -f >/dev/null 2>&1 || true
  # per-episode fp/postopt flags for the v12 wrong-lock patch (consumed by
  # the patched run_inference.py inside the container via output_dir files):
  # T1_SYMMETRIC_EPS="ep04 ep19" marks cylindrical/partially-symmetric objects
  # for stage-07 --symmetric-object; T1_FP_SEQMODE overrides the new default
  # register-every-frame per-box if a mixed roster ever needs it.
  for se in ${T1_SYMMETRIC_EPS:-}; do
    [ "$se" = "$ep" ] && touch "$out_dir/symmetric_object.flag"
  done
  [ -n "${T1_FP_SEQMODE:-}" ] && printf '%s' "$T1_FP_SEQMODE" > "$out_dir/fp_sequence_mode.txt"
  run_infer(){
    echo "$1" > /tmp/t1_postopt_bs   # stamp attempt layout before any ckpt write
    touch /tmp/t1_attempt_start    # sidecar freshness reference (see sync loop)
    timeout --kill-after=60s $INFER_TIMEOUT_S \
      env PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1 \
      python3 -m v2d.cari4d.docker.run_inference \
        --video_path "$video" --mask_h5_path "$mask" \
        --object_mesh_path "$in_dir/object.glb" \
        --weights_path "$HOME_W/cari4d" --output_dir "$out_dir" \
        --postopt_batch_size "$1" \
        ${frames:+--expected_frames "$frames"} --skip_weight_download \
        >> "$LOG" 2>&1
  }
  run_infer "$postopt_bs"
  local rc=$?
  # OOM fallback (R0 fix): cropped full-clip postopt may exceed the L4's
  # proven ~512-frame VRAM ceiling (ep04=574f, ep07=646f, ep08=503f).
  # Stage markers make the retry skip to stage-07 with the windowed batch.
  if [ $rc -ne 0 ] && [ "$postopt_bs" = "0" ]; then
    log "$ep full-clip postopt failed (rc=$rc) — retrying windowed 512"
    docker ps -aq 2>/dev/null | xargs -r docker rm -f >/dev/null 2>&1 || true
    # the failed attempt's ckpt is bs=0 layout — foreign to the 512 retry,
    # and its partial 07 run may have touched refined.pth: purge the whole
    # 07+08 chain so nothing 0-layout survives under a matching marker.
    find "$out_dir" \( -name refinement_checkpoint.pth -o -name .ckpt_layout \
      -o -name refined.pth -o -name "07_refinement.json" \
      -o -name "08_render.json" -o -name "*.mp4*" \) -delete 2>/dev/null
    postopt_bs=512
    run_infer 512
    rc=$?
  fi
  kill $syncpid 2>/dev/null
  # refined.pth lives under <seq>/ not out_dir root — the root-path check
  # silently skipped done/upload on a PASS and burned ep07 2026-10-21
  local refined; refined=$(ls "$out_dir"/*/inference/refined.pth 2>/dev/null | head -1)
  if [ $rc -eq 0 ] && [ -n "$refined" ]; then
    # guard: a torn checkpoint restore can leave a truncated refined.pth that
    # still passes stage-signature checks (sha alone proves a hash, not a
    # valid artifact) — verify it's a non-empty torch zip before done/
    python3 - "$refined" <<'PYEOF' || { echo "refined.pth failed integrity check"; return 3; }
import sys, zipfile, os
p = sys.argv[1]
ok = os.path.getsize(p) > 100_000_000 and zipfile.is_zipfile(p) \
     and len(zipfile.ZipFile(p).namelist()) > 0
sys.exit(0 if ok else 1)
PYEOF
    local sha; sha=$(shasum -a 256 "$refined" | awk '{print $1}')
    log "$ep uploading outputs"
    gcloud storage rsync -r -q "$out_dir/" "$B/out/$ep/" || { echo "output upload failed"; return 2; }
    printf '{"worker":"%s","zone":"%s","episode":"%s","mask_source":"%s","frames":%s,"resumed":%s,"refined_sha256":"%s","wall_s":%d,"ts":"%s"}' \
      "$ME" "$ZONE" "$ep" "$msrc" "${frames:-0}" "$resumed" "$sha" $((SECONDS-t0)) "$(date -Is)" \
      | gcloud storage cp - "$B/done/$ep"
    gcloud storage rm "$B/todo/$ep" "$B/claimed/$ep" >/dev/null 2>&1
    rm -rf "$out_dir" "$in_dir"
    log "$ep DONE sha=${sha:0:12} wall=$((SECONDS-t0))s"
    return 0
  fi
  gcloud storage rsync -r -q "$out_dir/" "$B/checkpoints/$ep/" 2>/dev/null
  # timeout kills the wrapper, not the docker child — kill leftover containers
  # or they keep burning GPU past the episode boundary (ep24 zombie, 3h+)
  docker ps -aq 2>/dev/null | xargs -r docker rm -f 2>/dev/null || true
  # free local disk on failure too — ~10GB/ep of in+out otherwise accumulates
  # across sequential failures and the 200GB disk becomes the next failure
  rm -rf "$out_dir" "$in_dir"
  echo "inference rc=$rc"; return ${rc:-1}
}

# seed shared weights bundle once (first worker to find disk weights)
if [ -n "$(ls -A $HOME_W/cari4d 2>/dev/null | head -1)" ]; then
  gcloud storage ls "$WB/weights/cari4d/" >/dev/null 2>&1 || {
    log "seeding bucket weights"; \
    flock -n /tmp/wtseed.lock gcloud storage rsync -r -q "$HOME_W/" "$WB/weights/" \
      && log "weights seeded" || log "seed failed (non-fatal)"; }
fi

log "worker start me=$ME zone=$ZONE bucket=$B"
# release claims orphaned by a prior incarnation of THIS instance (reset/reboot
# keeps the same hostname, so the supervisor's dead-owner check never fires)
for c in $(gcloud storage ls "$B/claimed/" 2>/dev/null); do
  gcloud storage cat "$c" 2>/dev/null | grep -q "^$ME " \
    && gcloud storage rm "$c" >/dev/null 2>&1 \
    && log "released stale self-claim $(basename "$c")"
done
# black-hole guard: never claim on a broken env — a worker without docker/weights
# would drain todo/ -> failed/ in seconds
command -v docker >/dev/null || die "no docker"
docker image inspect v2d_cari4d >/dev/null 2>&1 || die "docker image missing — env bootstrap failed"

# stage-04 occlusion-coast patch (v10): frames below 100 human-correspondence
# pixels inherit the last trusted depth scale instead of aborting the episode
# (ep10 died on 52px at frame 326 with every corrupted-pose frame already
# cleared). Applied as a docker-commit layer over the loaded image — the GCS
# image tarball stays pristine; the local tag is per-VM and dies with it.
# Non-fatal on failure: an unpatched run degrades to the old behavior (stage-04
# may still abort), never to a wrong-image state.
PATCH_SRC=/tmp/align_depth_to_mhr_wild.py
if gcloud storage cp "$WB/scripts/patches/align_depth_to_mhr_wild.py" "$PATCH_SRC" 2>/dev/null \
   && python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "$PATCH_SRC"; then
  cid=$(docker create v2d_cari4d:latest 2>/dev/null)
  if [ -n "$cid" ] \
     && docker cp "$PATCH_SRC" "$cid":/workspace/v2d_cari4d/lib/cari4d/prep/align_depth_to_mhr_wild.py \
     && docker commit "$cid" v2d_cari4d:latest >/dev/null; then
    log "stage-04 occlusion-coast patch committed into v2d_cari4d:latest"
  else
    log "WARN: stage-04 patch commit failed — running unpatched image"
  fi
  [ -n "$cid" ] && docker rm "$cid" >/dev/null 2>&1
else
  log "stage-04 patch payload missing/invalid — running unpatched image"
fi

# stage-06 human-crop coast patch (v11): when the geometry gate empties
# crop_h but the 2D mask is non-empty (pose-vs-observation conflict),
# fall back to the raw human mask with a human_crop_support_source
# provenance flag — mirrors the existing object-side fallback. ep09 died
# at frame 11 on "geometry-guided human crop support is empty" where the
# root pose was kinematically clean but geometrically off-mask.
PATCH_SRC2=/tmp/mhr_geometry_crop.py
if gcloud storage cp "$WB/scripts/patches/mhr_geometry_crop.py" "$PATCH_SRC2" 2>/dev/null \
   && python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "$PATCH_SRC2"; then
  cid=$(docker create v2d_cari4d:latest 2>/dev/null)
  if [ -n "$cid" ] \
     && docker cp "$PATCH_SRC2" "$cid":/workspace/v2d_cari4d/lib/cari4d/prep/mhr_geometry_crop.py \
     && docker commit "$cid" v2d_cari4d:latest >/dev/null; then
    log "stage-06 human-crop coast patch committed into v2d_cari4d:latest"
  else
    log "WARN: stage-06 crop patch commit failed — running unpatched image"
  fi
  [ -n "$cid" ] && docker rm "$cid" >/dev/null 2>&1
else
  log "stage-06 crop patch payload missing/invalid — running unpatched image"
fi

# stage-05 wrong-lock patch (v12): the hardcoded --register-first-then-track
# takes candidate[0] at the first usable frame then tracks forever; a wrong
# initial lock never triggers the selection-failure retry. ep02/ep04/ep13
# locked IoU=0.0 from frame 0 (ep19 weak-lock 0.045). This payload swaps the
# mode to register-every-frame (per-frame registration scored by observed
# silhouette IoU — GT-free; no poses.npy exists on wild inputs so the GT
# oracle is structurally impossible) and reads per-episode overrides from
# output_dir/fp_sequence_mode.txt + output_dir/symmetric_object.flag
# (symmetric→stage-07 --symmetric-object, for ep04 bat / ep19 cane).
PATCH_SRC3=/tmp/run_inference_fp_seqmode.py
if gcloud storage cp "$WB/scripts/patches/run_inference_fp_seqmode.py" "$PATCH_SRC3" 2>/dev/null \
   && python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "$PATCH_SRC3"; then
  cid=$(docker create v2d_cari4d:latest 2>/dev/null)
  if [ -n "$cid" ] \
     && docker cp "$PATCH_SRC3" "$cid":/workspace/v2d_cari4d/lib/run_inference.py \
     && docker commit "$cid" v2d_cari4d:latest >/dev/null; then
    log "stage-05 wrong-lock seqmode patch committed into v2d_cari4d:latest"
  else
    log "WARN: stage-05 seqmode patch commit failed — running unpatched image"
  fi
  [ -n "$cid" ] && docker rm "$cid" >/dev/null 2>&1
else
  log "stage-05 seqmode patch payload missing/invalid — running unpatched image"
fi

# weights-complete gate: never claim while the ~6.5GB bundle is still
# streaming — mid-pull claims burned ep03/ep23/ep08 on 2026-10-19 (three
# different "missing" files). Gate on the exact sentinels _required_weights
# checks (cari4d ckpt, sam3d body, moge2 hub cache).
weights_ready(){
  # moge2 needs a SIZE floor, not just existence: a mid-upload model.pt
  # glob-matches while still partial (ep22 burned 2026-10-20 on a 76-byte
  # in-flight copy — gate passed, container's local_files_only lookup failed)
  local msz
  msz=$(stat -c%s "$HOME_W"/cari4d/hf_home/hub/models--Ruicheng--moge-2-vitl-normal/snapshots/*/model.pt 2>/dev/null | head -1)
  [ -f "$HOME_W/cari4d/2026-08-25-09-35-57/step200000.pth" ] \
    && [ -f "$HOME_W/cari4d/sam3d_body/checkpoints/sam-3d-body-dinov3/model.ckpt" ] \
    && [ "${msz:-0}" -ge 1000000000 ]
}
weights_ready || {
  log "weights incomplete — pulling bundle before first claim"
  mkdir -p "$HOME_W"
  flock -n /tmp/wt.lock timeout 1800 gcloud storage rsync -r -q "$WB/weights/" "$HOME_W/" \
    || log "WARN weights rsync rc nonzero"
  weights_ready || die "weights pull incomplete — refusing to claim"
}
# container resolves weights_path/cari4d/<dated>/step200000.pth — a nested
# cari4d/ level the flattened bucket no longer provides. Compat symlink for
# every dated run dir found (not hardcoded — Argon review 2026-10-20):
mkdir -p "$HOME_W/cari4d/cari4d"
for d in "$HOME_W"/cari4d/2*/; do
  [ -d "$d" ] || continue
  ln -sfn "../$(basename "$d")" "$HOME_W/cari4d/cari4d/$(basename "$d")"
done
empty=0; envfails=0
while :; do
  # retire before the 6h fuse can kill an in-flight episode (ephemeral only):
  # stop claiming once past 2.5h worker-uptime (~3.5h fuse headroom)
  [ "$EPHEMERAL" -eq 1 ] && [ $SECONDS -gt 9000 ] \
    && { log "uptime ${SECONDS}s — retiring, no new claims"; self_delete; }
  progressed=0
  while read -r todo; do
    ep=$(basename "$todo" | tr -d '/'); [ -z "$ep" ] && continue
    claim "$ep" || continue
    CUR_EP=$ep; log "$ep claimed"
    # NOT $(run_episode ...) — command substitution holds fd1 open for the
    # whole 1-3h run: the TERM trap defers until it returns (preemption would
    # never release the claim inside the 30s grace) and a leaked background
    # fd keeps the pipe open past `timeout`. Log to a file instead.
    run_episode "$ep" > /tmp/ep_run.log 2>&1; rc=$?
    msg=$(tail -20 /tmp/ep_run.log 2>/dev/null)
    CUR_EP=""
    if [ $rc -eq 0 ]; then progressed=1; empty=0; envfails=0; continue; fi
    log "$ep FAILED rc=$rc: $(echo "$msg" | tail -2 | tr '\n' ' ')"
    if [ $TERM_SIGNALED -eq 1 ] || [ $rc -eq 130 ] || [ $rc -eq 143 ]; then
      # signal death (preemption/shutdown): release claim only — todo/ stays
      # so the episode retries clean. Never write failed/ for a signal;
      # rc 124 (timeout hang) and 137 (SIGKILL/OOM) DO fail — those are real.
      release_claim "$ep"
    elif [ $rc -eq 2 ]; then
      # env-side failure (input pull, missing inputs, output upload): a GCS
      # blip must not spend the episode's one retry — release, don't fail.
      release_claim "$ep"
      envfails=$((envfails+1))
      [ $envfails -ge 3 ] && { log "3 consecutive env failures — retiring VM"; self_delete; }
    else
      { echo "me=$ME zone=$ZONE ts=$(date -Is) rc=$rc v=$WORKER_VERSION"; echo "$msg"; } \
        | gcloud storage cp - "$B/failed/$ep"
      ship_logs
      gcloud storage rm "$B/todo/$ep" >/dev/null 2>&1
      release_claim "$ep"
    fi
    progressed=1
    # one-shot worker (council 2026-10-20): a second claim on an aging Spot VM
    # invites mid-job preemption near the hard fuse. Retire after every real
    # inference attempt; rc=2 env blips may re-scan until envfails hits 3.
    [ $rc -ne 2 ] && [ "$EPHEMERAL" -eq 1 ] \
      && { log "one-shot: episode done — retiring VM"; self_delete; }
  done < <(gcloud storage ls "$B/todo/" 2>/dev/null | shuf)
  [ $progressed -eq 1 ] && continue
  empty=$((empty+1)); log "empty scan $empty/$EMPTY_LIMIT"
  [ $empty -ge $EMPTY_LIMIT ] && self_delete
  sleep $EMPTY_SLEEP
done
