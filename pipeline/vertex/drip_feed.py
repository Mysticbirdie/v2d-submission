#!/usr/bin/env python3
"""drip_feed.py — keep ~N v2d Vertex jobs pending.

preemptible_cpus quota is effectively capped (~8 vCPU) — large pending
pools can't exist; this tops up whenever jobs schedule or fail out.
Skips episodes that are done (GCS done/), locked (GCS locks/), or
already have a pending/queued/running job. Cron-safe: idempotent.
Usage: drip_feed.py [max_pending]
"""
import json, os, subprocess, sys

PROJECT = os.environ.get("GCP_PROJECT", "")
BUCKET = os.environ.get("V2D_GCS_BUCKET", "")
IMAGE = os.environ.get("V2D_RUNNER_IMAGE", "")
HERE = __file__.rsplit("/", 1)[0]
SUBMIT = f"{HERE}/submit_jobs.py"
LOG = f"{HERE}/drip_feed.log"
REGIONS = ["us-west1", "us-central1"]
EPS = ["02","04","07","08","09","10","12","13","14","15","16","17","18",
       "19","20","21","22","23","24","25","26","27","28","29"]

def sh(args):
    return subprocess.run(args, capture_output=True, text=True).stdout

def epnum(name):
    import re
    m = re.search(r"ep(\d+)", name)
    return m.group(1) if m else None

maxpend = int(sys.argv[1]) if len(sys.argv) > 1 else 2
covered, pend = set(), 0
for r in REGIONS:
    out = sh(["gcloud", "ai", "custom-jobs", "list", f"--region={r}",
              f"--project={PROJECT}",
              "--filter=state=JOB_STATE_PENDING OR state=JOB_STATE_QUEUED OR state=JOB_STATE_RUNNING",
              "--format=value(displayName,state)"])
    for line in out.splitlines():
        parts = line.split()
        if not parts:
            continue
        ep = epnum(parts[0])
        if ep:
            covered.add(ep)
            if "PENDING" in line:
                pend += 1

done = {epnum(p) for p in sh(["gcloud", "storage", "ls", f"{BUCKET}/done/"]).splitlines()}
locked = {epnum(p) for p in sh(["gcloud", "storage", "ls", f"{BUCKET}/locks/"]).splitlines()}
done.discard(None); locked.discard(None)

import time
def log(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M ") + msg + "\n")

log(f"pend={pend} max={maxpend} covered={len(covered)} done={len(done)} locked={len(locked)}")
i = 0
for ep in EPS:
    if pend >= maxpend:
        break
    if ep in covered or ep in done or ep in locked:
        continue
    if not all((PROJECT, BUCKET, IMAGE)):
        sys.exit("set GCP_PROJECT, V2D_GCS_BUCKET, V2D_RUNNER_IMAGE")
    region = REGIONS[i % 2]
    r = subprocess.run(["python3", SUBMIT, "--image", IMAGE,
                        "--episodes", str(int(ep)), "--regions", region],
                       capture_output=True, text=True)
    ok = r.returncode == 0
    log(f"{'submitted' if ok else 'failed'} ep{ep} -> {region}"
        + ("" if ok else f" rc={r.returncode}"))
    if ok:
        pend += 1; i += 1
