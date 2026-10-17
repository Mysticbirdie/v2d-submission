#!/usr/bin/env python3
"""Track-1 episode driver — vast.ai native path.

Loops all 30 episodes through runbook §4a (sam2 masks -> cari4d h5 pack),
§4b (per-object sam3d mesh + moge depth + foundationpose autoscale) and
§4c (cari4d run_inference). One JSONL receipt row per episode at
/root/track1_receipts/episodes.jsonl; existing outputs are reused
(resume-safe). Per-episode failures are recorded, not fatal.

Requires: bootstrap + gdino setup done, corpus + weights fetched,
track1_autoprompt.py already run (prompts JSONs present).

Usage on vast host (credentials loaded from the host env file):
    python /root/track1_run_episodes.py            # all 30
    python /root/track1_run_episodes.py --episodes 0   # smoke single
Paths default to /root/... and are overridable via TRACK1_DATA /
TRACK1_IN / TRACK1_OUT / TRACK1_RECEIPTS / V2D_WEIGHTS env vars.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

DATA = os.environ.get("TRACK1_DATA", "/root/v2d_data/track_1")
VID = f"{DATA}/videos/chunk-000/observation.images.exo_camera"
META = f"{DATA}/meta/episodes_metadata.jsonl"
LENS = f"{DATA}/meta/episodes.jsonl"
IN = os.environ.get("TRACK1_IN", "/root/track1_in")
OUT = os.environ.get("TRACK1_OUT", "/root/track1_out")
RCPT = os.environ.get("TRACK1_RECEIPTS", "/root/track1_receipts")
W = os.environ.get("V2D_WEIGHTS", "/root/v2d_weights")
# Budget disclosure: CARI4D's default is 300 postopt steps; the observed
# A6000 rate (~4 steps/min on a 790-frame clip) prices the 30-episode run
# past the vast credit, so the driver can run fewer. The value lands in
# each episode's pipeline_report.defaults.postopt_steps — never silent.
POSTOPT_STEPS = int(os.environ.get("TRACK1_POSTOPT_STEPS", "300"))

# NOTE: PYTORCH_CUDA_ALLOC_CONF=expandable_segments was tried and REVERTED
# (2026-10-14): postopt step rate collapsed ~10x and GPU memory ballooned to
# 44/47 GiB. The earlier OOM was pack-adapter concurrency, not fragmentation —
# serialization is the fix, not allocator tuning.

# Windowed postopt fallback: batch_size=0 (upstream default) optimizes the
# full clip in one forward — OOMs on long clips on 24GB cards. >0 slides a
# contiguous-frame window per optimizer step (NVIDIA's own sampler with
# checkpoint/resume). Per-episode disclosure is automatic:
# pipeline_report.defaults.postopt_frames records "full_clip" or the window
# size — never silent.
POSTOPT_BATCH = int(os.environ.get("TRACK1_POSTOPT_BATCH", "0"))
ENV = dict(os.environ,
           PYOPENGL_PLATFORM="egl", OPENCV_IO_ENABLE_OPENEXR="1",
           HYDRA_FULL_ERROR="1", LIDRA_SKIP_INIT="1",
           CUDA_HOME="/usr/local/cuda", PYTHONUNBUFFERED="1")

# GCS work coordination (Vertex spot sharding, 2026-10-15). When
# TRACK1_GCS_BUCKET is set, each episode consults two bucket markers before
# running: done/ep%02d.done (any worker finished it -> skip) and
# locks/ep%02d.lock (a live worker owns it -> skip while fresh). Workers
# claim their episode, release on FAIL, and write the done marker on ok.
# Unset = pure local mode (original behavior).
GCS = os.environ.get("TRACK1_GCS_BUCKET", "").rstrip("/")
LOCK_TTL_S = float(os.environ.get("TRACK1_LOCK_TTL_S", "108000"))  # 30h
WORKER = os.environ.get(
    "TRACK1_WORKER_ID", f"local-{os.uname().nodename}-{os.getpid()}")


def gcs(*args, stdin=None):
    if not GCS:
        return None
    try:
        p = subprocess.run(["gcloud", "storage", *args], input=stdin,
                           capture_output=True, text=True, timeout=120)
        return p if p.returncode == 0 else None
    except Exception:
        return None


def remote_done(ep):
    return gcs("ls", f"{GCS}/done/ep{ep:02d}.done") is not None


def remote_lock_age(ep):
    """Seconds since the lock was written; None if absent/unreadable."""
    p = gcs("cat", f"{GCS}/locks/ep{ep:02d}.lock")
    if not p:
        return None
    try:
        return time.time() - float(p.stdout.strip().split()[-1])
    except Exception:
        return 0.0  # unparsable lock -> treat as fresh (conservative skip)


def claim_remote_lock(ep):
    """Atomic create-if-absent (generation-match=0); if the object exists,
    CAS-overwrite only when the lock is stale (crashed worker past TTL),
    else refuse. Closes the check-then-write TOCTOU race. Local mode
    (GCS unset) always claims."""
    if not GCS:
        return True
    uri = f"{GCS}/locks/ep{ep:02d}.lock"
    mine = f"{WORKER} {time.time():.0f}"
    if gcs("cp", "--if-generation-match=0", "-", uri, stdin=mine):
        return True
    # lock exists — is it ours already, or stale enough to reclaim?
    age = remote_lock_age(ep)
    if age is None:
        return False
    q = gcs("cat", uri)
    if q and q.stdout.split()[0] == WORKER:
        return True
    if age < LOCK_TTL_S:
        return False
    d = gcs("describe", uri)
    if not d:
        return False
    gen = next((ln.split(":")[1].strip() for ln in d.stdout.splitlines()
                if ln.strip().startswith("generation:")), None)
    if gen is None:
        return False
    if gcs("cp", f"--if-generation-match={gen}", "-", uri, stdin=mine):
        return True
    # lost the CAS race — whoever won owns the lock unless it is us
    q = gcs("cat", uri)
    return bool(q) and q.stdout.split()[0] == WORKER


def release_remote_lock(ep):
    gcs("rm", f"{GCS}/locks/ep{ep:02d}.lock")


def mark_remote_done(ep):
    gcs("cp", "-", f"{GCS}/done/ep{ep:02d}.done",
        stdin=f"{WORKER} {time.time():.0f}")
    release_remote_lock(ep)


def rec(ep, status, note=""):
    row = {"episode_index": ep, "status": status, "note": note,
           "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with open(f"{RCPT}/episodes.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"[ep{ep:06d}] {status} {note}", flush=True)


def run(ep, stage, cmd):
    t0 = time.time()
    p = subprocess.run(cmd, env=ENV)
    dt = time.time() - t0
    if p.returncode != 0:
        raise RuntimeError(f"{stage} exit={p.returncode} after {dt:.0f}s")
    return dt


def field(path, key, ep):
    for l in open(path):
        r = json.loads(l)
        if r["episode_index"] == ep:
            return r.get(key)
    return None


def nonempty_dir(d):
    return os.path.isdir(d) and any(f.endswith(".png") for f in os.listdir(d))


def process_episode(ep, meta_obj):
    tag = f"ep{ep:06d}"
    src = f"{VID}/episode_{ep:06d}.mp4"
    # cari4d hard-requires *.0.color.mp4 names (pack_masks + run_inference)
    # NB: a symlink fails — pack_masks Path.resolve()s back to the real name.
    # Hardlink keeps the .0.color.mp4 name; cross-fs fallback is a copy.
    video = f"{IN}/episode_{ep:06d}.0.color.mp4"
    if not os.path.exists(video):
        try:
            os.link(src, video)
        except OSError:
            shutil.copy2(src, video)
    refined = f"{OUT}/{tag.replace('ep', 'episode_')}/inference/refined.pth"
    # materialized_inputs.h5 is stage-06's persistent cache — read only by
    # run_mhr_wild_inference itself; downstream stages use coconet.pth /
    # refined.pth. ~2.9 GB/ep; prune once refined.pth exists so 30 eps fit
    # on disk. h5_freed_gb lands in the receipt either way.
    h5cache = f"{OUT}/episode_{ep:06d}/inference/materialized_inputs.h5"
    freed = 0
    if os.path.exists(refined):
        if os.path.exists(h5cache):
            freed = os.path.getsize(h5cache)
            os.remove(h5cache)
        return rec(ep, "SKIP_DONE",
                   f"refined.pth exists h5_freed_gb={freed / 1e9:.2f}")

    if remote_done(ep):
        return rec(ep, "SKIP_REMOTE_DONE", "done marker in GCS")
    age = remote_lock_age(ep)
    if age is not None and age < LOCK_TTL_S:
        return rec(ep, "SKIP_REMOTE_LOCK", f"lock age={age:.0f}s")
    if not claim_remote_lock(ep):
        return rec(ep, "SKIP_REMOTE_LOCK", "lost claim race")

    prompts = f"{IN}/{tag}_prompts.json"
    if not os.path.exists(prompts):
        return rec(ep, "PROMPTS_MISSING", "run track1_autoprompt.py first")

    n = field(LENS, "length", ep)
    obj = (meta_obj or "object").strip()

    masks = f"{IN}/{tag}_masks"
    h5 = f"{IN}/{tag}_masks_k0.h5"

    # 4a — masks + pack. When the packed h5 already exists (e.g. restored
    # from a prior host's sync), the per-frame mask PNGs are dead inputs —
    # pack_masks is the only consumer and its output is already present.
    if not os.path.exists(h5) and not (nonempty_dir(f"{masks}/0")
                                       and nonempty_dir(f"{masks}/1")):
        run(ep, "video_to_masks",
            ["python", "-m", "v2d.sam2.lib.video_to_masks",
             "--video_path", video, "--prompts_path", prompts,
             "--masks_dir", masks, "--weights_dir", f"{W}/sam2"])
    if not os.path.exists(h5):
        run(ep, "pack_masks",
            ["python", "-m", "v2d.cari4d.lib.pack_masks",
             "--video_path", video,
             "--human_masks_path", f"{masks}/0",
             "--object_masks_path", f"{masks}/1",
             "--output_path", h5])

    # 4b — per-object mesh (reused across episodes sharing the object).
    # Each sub-step is gated on its own output so a partially-restored
    # objects/ dir only runs what's missing (GCS restore carries raw glb +
    # depth + intrinsics but may lack the rescaled mesh).
    mesh_glb = f"{IN}/objects/{obj}.glb"
    if not os.path.exists(mesh_glb):
        f100 = f"{IN}/{tag}_f100.png"
        objmask = f"{masks}/1/000100.png"
        raw_glb = f"{IN}/objects/{obj}_raw.glb"
        depth = f"{IN}/objects/{obj}_depth.png"
        intr = f"{IN}/objects/{obj}_intrinsics.json"
        scale = f"{IN}/objects/{obj}_scale.json"
        if not os.path.exists(f100):
            run(ep, "extract_frame",
                ["ffmpeg", "-y", "-noautorotate", "-i", video,
                 "-vf", "select=eq(n\\,100)", "-frames:v", "1", f100])
        if not os.path.exists(raw_glb):
            run(ep, "image_to_mesh",
            ["python", "-m", "v2d.sam3d.lib.image_to_mesh",
             "--image_path", f100, "--mask_path", objmask,
             "--mesh_path", raw_glb,
             "--transform_path", f"{IN}/objects/{obj}_transform.json",
             "--intrinsics_path", f"{IN}/objects/{obj}_sam3d_intrinsics.json",
             "--weights_dir", f"{W}/sam3d"])
        if not os.path.exists(depth):
            # metric autoscale: moge frame depth -> foundationpose grid
            run(ep, "image_to_depth",
                ["python", "-m", "v2d.moge.lib.image_to_depth",
                 "--image_path", f100, "--depth_path", depth,
                 "--intrinsics_path", intr,
                 "--weights_path", f"{W}/moge"])
        run(ep, "estimate_mesh_scale",
            ["python", "-m", "v2d.foundation_pose.lib.run_estimate_mesh_scale",
             "--mesh_path", raw_glb, "--rgb_path", f100,
             "--depth_path", depth, "--mask_path", objmask,
             "--intrinsics_path", intr,
             "--weights_dir", f"{W}/foundationpose/nvlabs_pytorch",
             "--backend", "nvlabs_pytorch",
             "--scale_path", scale, "--rescaled_mesh_path", mesh_glb])

    # 4c — the reconstruction
    cmd = ["python", "-m", "v2d.cari4d.lib.run_inference",
           "--video_path", video, "--mask_h5_path", h5,
           "--object_mesh_path", mesh_glb,
           "--weights_path", W,
           "--output_dir", OUT, "--skip_weight_download"]
    if n:
        cmd += ["--expected_frames", str(n)]
    if POSTOPT_STEPS != 300:
        # disclosed deviation: postopt step count is recorded in the
        # pipeline_report defaults block and in this driver's receipt
        cmd += ["--postopt_num_steps", str(POSTOPT_STEPS)]
    if POSTOPT_BATCH:
        # disclosed deviation: windowed postopt; pipeline_report
        # defaults.postopt_frames records the window size
        cmd += ["--postopt_batch_size", str(POSTOPT_BATCH)]
    run(ep, "run_inference", cmd)

    if os.path.exists(h5cache):
        freed = os.path.getsize(h5cache)
        os.remove(h5cache)

    mark_remote_done(ep)
    rec(ep, "ok", f"object={obj} frames={n}"
                  + (f" postopt_steps={POSTOPT_STEPS}" if POSTOPT_STEPS != 300
                     else "")
                  + (f" postopt_batch={POSTOPT_BATCH}" if POSTOPT_BATCH else "")
                  + f" h5_freed_gb={freed / 1e9:.2f}")
    return


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", default=None,
                    help="comma list of episode indices; default all in meta")
    args = ap.parse_args()

    os.makedirs(f"{IN}/objects", exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(RCPT, exist_ok=True)

    meta = [json.loads(l) for l in open(META)]
    if args.episodes:
        want = {int(x) for x in args.episodes.split(",")}
        meta = [m for m in meta if m["episode_index"] in want]

    fails = 0
    for m in meta:
        ep = m["episode_index"]
        try:
            process_episode(ep, m.get("object"))
        except Exception as e:
            fails += 1
            rec(ep, "FAIL", f"{type(e).__name__}: {e}")
            release_remote_lock(ep)
    print(f"driver done: {len(meta) - fails}/{len(meta)} ok")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
