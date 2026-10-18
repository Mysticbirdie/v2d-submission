#!/usr/bin/env python3
"""track2_floor_submission.py — do-no-harm floor submission for Track-2 tiers.

A floor artifact: the object holds its input-stream spawn pose (first visible
frame of the tier's released input) for every scored frame. No learned policy,
no evaluator rollout — deterministic trajectory construction. Expected public
score ~= the measured untouched floor (AUC 0.266 on tiers 1/2, receipted
2026-10-18 in the private arm).

Tier input mapping:
  tier1 -> tier_1_multiview_caption  (clean stream is tier-1's contract input)
  tier2 -> tier_2_synthetic_noise    (corrupted stream is tier-2's contract input)
  tier3 -> tier_2_synthetic_noise    (degenerate participant input: the observed
           stream's spawn pose, held constant; no released tier-3 input exists —
           documented in the private receipt as an insurance artifact, not a
           reconstruction claim)

Provenance is honest by construction:
  eval_script_sha256   = sha256(flash_chord/scripts/evaluate_policy.py)
  eval_code_sha256     = the real evaluator digest — sha256 over the four
                        named modules (__init__.py, harness.py, metrics.py,
                        rollout.py) exactly as
                        evaluation/harness.py::evaluation_code_sha256()
                        computes it
  checkpoint_sha256    = 64 zeros — no learned checkpoint exists (per-episode
                        column, constant within episode)
  packer_script_sha256 = sha256(this file) — this script IS the packer
  uploader_script_sha256 = sha256(submit/v2d_submit.py)
  code_commit_url      = this repo's remote + current HEAD

Usage:
  python pipeline/track2_floor_submission.py --tier tier2 -o floor_tier2.csv
  python pipeline/track2_floor_submission.py --tier all   # writes all three
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

KIT = Path("~/.cache/v2d_kit/v2d_submission_kit").expanduser()
DATA = Path("~/.cache/v2d_data/track_2").expanduser()
SAMPLE = KIT / "data" / "track_2_sample_submission.csv"
EVAL_CODE_DIR = Path(os.environ.get(
    "V2D_EVAL_CODE_DIR",
    "~/.cache/v2d_kit/video_to_data/robotic_grounding/flash_chord/"
    "src/flash_chord/evaluation")).expanduser()
#: The exact module list the evaluator hashes (harness.py:124).
_EVALUATION_CODE_MODULES = ("__init__.py", "harness.py", "metrics.py",
                            "rollout.py")

SOURCE = {
    "tier1": "tier_1_multiview_caption",
    "tier2": "tier_2_synthetic_noise",
    "tier3": "tier_2_synthetic_noise",
}

TIER_TRACK = {t: f"track_2_{t}" for t in SOURCE}
ROW_RE = re.compile(r"track_2/e(\d{6})/w(\d{3})/f(\d{6})/o(\d+)$")

POSE_COLUMNS = ["pos_x", "pos_y", "pos_z", "quat_x", "quat_y", "quat_z", "quat_w"]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eval_code_sha256() -> str:
    """Byte-for-byte replica of evaluation/harness.py::evaluation_code_sha256 —
    sha256 over the four module names + contents. Requires the full clone's
    evaluation package (the submission kit ships scripts only)."""
    if not EVAL_CODE_DIR.is_dir():
        raise SystemExit(f"evaluation code dir not found: {EVAL_CODE_DIR} "
                         "(set V2D_EVAL_CODE_DIR)")
    h = hashlib.sha256()
    for name in sorted(_EVALUATION_CODE_MODULES):
        h.update(name.encode())
        h.update(b"\0")
        h.update((EVAL_CODE_DIR / name).read_bytes())
    return h.hexdigest()


def commit_url() -> str:
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True,
        cwd=Path(__file__).resolve().parent).stdout.strip()
    remote = subprocess.run(
        ["git", "remote", "get-url", "origin"], capture_output=True, text=True,
        cwd=Path(__file__).resolve().parent).stdout.strip()
    repo = remote.removesuffix(".git").split(":")[-1].split("github.com/")[-1]
    return f"https://github.com/{repo}/commit/{head}"


def spawn_pose(ep: int, source_dir: str) -> np.ndarray:
    """Pose at the first VISIBLE frame of the episode's input stream — the same
    quantity the measured floor scorer used. Parquet stores [x,y,z,qw,qx,qy,qz];
    returns (3,) pos and (4,) quat in xyzw."""
    path = DATA / source_dir / "data" / "chunk-000" / f"episode_{ep:06d}.parquet"
    t = pq.read_table(path, columns=["observation.object.pose",
                                     "observation.object.visible",
                                     "frame_index"])
    pose = np.array(t["observation.object.pose"].to_pylist(), dtype=np.float64)
    vis = np.array(t["observation.object.visible"].to_pylist(), dtype=bool)
    fi = np.array(t["frame_index"].to_pylist())
    order = np.argsort(fi)
    pose, vis = pose[order], vis[order]
    vis_idx = np.where(vis)[0]
    if len(vis_idx) == 0:
        raise SystemExit(f"episode {ep}: no visible frames in {path}")
    p0 = pose[vis_idx[0]]
    if np.linalg.norm(p0[3:7]) < 1e-6:
        raise SystemExit(f"episode {ep}: zero-norm quaternion at spawn")
    return p0[:3], p0[[4, 5, 6, 3]]   # pos, quat xyzw


def build(tier: str, out_path: Path, prov: dict) -> dict:
    sample = pd.read_csv(SAMPLE, usecols=["row_id"], dtype=str)["row_id"]
    spawns = {}
    episodes = sorted({int(ROW_RE.match(r).group(1)) for r in sample})
    for ep in episodes:
        spawns[ep] = spawn_pose(ep, SOURCE[tier])

    rows = np.zeros((len(sample), 7))
    n_bad = 0
    for i, rid in enumerate(sample):
        m = ROW_RE.match(rid)
        if not m or m.group(2) != "000" or m.group(4) != "0":
            n_bad += 1
            continue
        pos, quat = spawns[int(m.group(1))]
        rows[i] = [*pos, *quat]
    if n_bad:
        raise SystemExit(f"{n_bad} unexpected row_id shapes in sample")

    df = pd.DataFrame(rows, columns=POSE_COLUMNS)
    df.insert(0, "row_id", sample)
    for k, v in prov.items():
        df[k] = v
    df.to_csv(out_path, index=False)
    return {"tier": tier, "rows": len(df), "episodes": len(episodes),
            "out": str(out_path)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", choices=[*SOURCE, "all"], required=True)
    ap.add_argument("-o", "--out", type=Path,
                  help="single-tier output path; ignored for --tier all")
    ap.add_argument("--outdir", type=Path, default=Path("."))
    ap.add_argument("--code-commit-url", default=None,
                    help="override auto-detected repo commit URL")
    args = ap.parse_args()

    url = args.code_commit_url or commit_url()
    prov = {
        "eval_script_sha256": sha256_file(
            KIT / "flash_chord" / "scripts" / "evaluate_policy.py"),
        "eval_code_sha256": eval_code_sha256(),
        "checkpoint_sha256": "0" * 64,
        "packer_script_sha256": sha256_file(Path(__file__).resolve()),
        "uploader_script_sha256": sha256_file(KIT / "submit" / "v2d_submit.py"),
        "code_commit_url": url,
    }

    tiers = list(SOURCE) if args.tier == "all" else [args.tier]
    receipts = []
    for tier in tiers:
        out = args.out if len(tiers) == 1 and args.out else (
            args.outdir / f"track2_floor_{tier}.csv")
        receipts.append(build(tier, out, prov))
        print(f"[{tier}] wrote {receipts[-1]['rows']} rows "
              f"({receipts[-1]['episodes']} eps) -> {out}")
    print("commit_url:", url)


if __name__ == "__main__":
    main()
