#!/usr/bin/env python3
"""Submit Track-1 episode SPOT L4 CustomJobs to Vertex AI.

One episode per job; episodes are claimed cooperatively via GCS locks, so
jobs can be submitted freely — an already-done or already-claimed episode
exits fast and cheap.

Usage:
  python3 submit_jobs.py --image <uri> --episodes 4,8,9,10,11 [--steps 300]
                        [--regions us-west1,us-central1] [--dry-run]
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

TEMPLATE = Path(__file__).with_name("customjob_template.yaml").read_text()
TEMPLATE_T4 = Path(__file__).with_name("customjob_t4_template.yaml").read_text()
PROJECT = os.environ.get("GCP_PROJECT", "")
BUCKET = os.environ.get("V2D_GCS_BUCKET", "")
SA = os.environ.get("VERTEX_SA", "")


def render(ep, image, region, steps, t4=False):
    tpl = TEMPLATE_T4 if t4 else TEMPLATE
    name = f"v2d-t1-ep{ep:02d}-{region}" + ("-t4" if t4 else "")
    return (tpl
            .replace("DISPLAY_NAME", name)
            .replace("IMAGE_URI", image)
            .replace('"EP_VALUE"', f'"{ep}"')
            .replace('"POSTOPT_STEPS"', f'"{steps}"')
            .replace('"GCS_BUCKET_VALUE"', f'"{BUCKET or "GCS_BUCKET_VALUE"}"')
            .replace('"SERVICE_ACCOUNT"', f'"{SA or "SERVICE_ACCOUNT"}"'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--episodes", required=True)
    ap.add_argument("--steps", type=int, default=300)
    ap.add_argument("--regions", default="us-west1,us-central1")
    ap.add_argument("--t4", action="store_true",
                    help="use the T4 (16GB, n1-standard-8) template")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not args.dry_run and not all((PROJECT, BUCKET, SA)):
        sys.exit('set GCP_PROJECT, V2D_GCS_BUCKET, VERTEX_SA')
    eps = [int(x) for x in args.episodes.split(",")]
    regions = args.regions.split(",")
    rc = 0
    for i, ep in enumerate(eps):
        region = regions[i % len(regions)]
        cfg = render(ep, args.image, region, args.steps, t4=args.t4)
        doc = yaml.safe_load(cfg)
        display_name = doc["displayName"]
        job_spec = yaml.safe_dump(doc["jobSpec"], sort_keys=False)
        if args.dry_run:
            print(f"--- ep{ep:02d} -> {region} ({display_name})\n{job_spec}")
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".yaml",
                                         delete=False) as f:
            f.write(job_spec)
            name = f.name
        p = subprocess.run(
            ["gcloud", "ai", "custom-jobs", "create", f"--region={region}",
             f"--project={PROJECT}", f"--config={name}",
             f"--display-name={display_name}"],
            capture_output=True, text=True)
        status = "OK" if p.returncode == 0 else "FAIL"
        print(f"ep{ep:02d} {region}: {status} "
              + (p.stdout.strip().splitlines() or ["no output"])[0])
        if p.returncode != 0:
            print(p.stderr[:500])
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
