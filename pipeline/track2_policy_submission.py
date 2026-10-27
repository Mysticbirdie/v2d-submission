#!/usr/bin/env python3
"""track2_policy_submission.py — competitive Track-2 submission from trained
policy eval trajectories.

Same row schema + provenance columns as track2_floor_submission.py, but the
object poses come from REAL trained-policy evaluations:
`<coverage_dir>/ep{NN}_coverage_w64/episode_{EEEEEE}.parquet` (achieved object
pose per step in world/environment_id 0) + `evaluation.json` (metrics +
checkpoint_sha256 of the trained checkpoint that produced them).

Row mapping (verified against the kit scorer sample, 2026-10):
  row_id  track_2/e{ep:06d}/w000/f{frame:06d}/o0
    e  -> episode id         (0..29)
    f  -> parquet `step`     (== reference_frame; 0..S-1)
    o0 -> object_id 0        (single scored object)
  scored world is w000 == environment_id 0 in the eval parquet.

Episodes missing coverage: honest FLOOR fallback (spawn pose held constant,
checkpoint_sha256 = 64 zeros on those rows — so a mixed file self-documents
which episodes are learned-policy vs degenerate). The manifest printed to
stderr makes the split explicit; the FAQ's learned-policy requirement is only
fully satisfied when all 30 rows carry real checkpoint shas.

Tier note: the eval trajectories are generated once per episode and reused for
all tiers (the eval env is the contract simulator; tier choice affects the
input contract, not the produced trajectory). Emit per-tier files for the
uploader fan-out, identical content.

Usage:
  python pipeline/track2_policy_submission.py \
      --coverage /path/to/t2_coverage_YYYYMMDD [--floor-on-missing] \
      --tier all --outdir out/
"""
from __future__ import annotations

import argparse
import hashlib
import json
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
EVAL_CODE_DIR = Path("~/.cache/v2d_kit/video_to_data/robotic_grounding/"
                     "flash_chord/src/flash_chord/evaluation").expanduser()
_EVALUATION_CODE_MODULES = ("__init__.py", "harness.py", "metrics.py",
                            "rollout.py")
FLOOR_SOURCE = "tier_2_synthetic_noise"

ROW_RE = re.compile(r"track_2/e(\d{6})/w(\d{3})/f(\d{6})/o(\d+)$")
POSE_COLUMNS = ["pos_x", "pos_y", "pos_z", "quat_x", "quat_y", "quat_z", "quat_w"]
PROV_KEYS = ["eval_script_sha256", "eval_code_sha256", "checkpoint_sha256",
             "packer_script_sha256", "uploader_script_sha256",
             "code_commit_url"]
ZERO = "0" * 64


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eval_code_sha256() -> str:
    if not EVAL_CODE_DIR.is_dir():
        raise SystemExit(f"evaluation code dir not found: {EVAL_CODE_DIR}")
    h = hashlib.sha256()
    for name in sorted(_EVALUATION_CODE_MODULES):
        h.update(name.encode()); h.update(b"\0")
        h.update((EVAL_CODE_DIR / name).read_bytes())
    return h.hexdigest()


def commit_url() -> str:
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
    remote = subprocess.run(["git", "remote", "get-url", "origin"],
                            capture_output=True, text=True).stdout.strip()
    repo = remote.removesuffix(".git").split(":")[-1].split("github.com/")[-1]
    return f"https://github.com/{repo}/commit/{head}"


def spawn_pose(ep: int) -> np.ndarray:
    path = DATA / FLOOR_SOURCE / "data" / "chunk-000" / f"episode_{ep:06d}.parquet"
    t = pq.read_table(path, columns=["observation.object.pose",
                                     "observation.object.visible",
                                     "frame_index"])
    pose = np.array(t["observation.object.pose"].to_pylist(), dtype=np.float64)
    vis = np.array(t["observation.object.visible"].to_pylist(), dtype=bool)
    fi = np.array(t["frame_index"].to_pylist())
    order = np.argsort(fi)
    pose, vis = pose[order], vis[order]
    p0 = pose[np.where(vis)[0][0]]
    return np.concatenate([p0[:3], p0[[4, 5, 6, 3]]])


def episode_traj(cov_dir: Path, ep: int):
    """Return (S,7) achieved pos+quat(xyzw) for world 0, plus checkpoint sha,
    or (None, ZERO) if coverage absent."""
    ep_dir = cov_dir / f"ep{ep:02d}_coverage_w64"
    pq_path = ep_dir / f"episode_{ep:06d}.parquet"
    eval_path = ep_dir / "evaluation.json"
    if not pq_path.is_file():
        return None, ZERO, None
    t = pq.read_table(pq_path)
    df = t.to_pandas()
    w0 = df[(df.environment_id == 0) & (df.object_id == 0)]
    w0 = w0.set_index("step").sort_index()
    cols = ["achieved_position_x", "achieved_position_y", "achieved_position_z",
            "achieved_quaternion_x", "achieved_quaternion_y",
            "achieved_quaternion_z", "achieved_quaternion_w"]
    traj = w0[cols].to_numpy(dtype=np.float64)
    ckpt = ZERO
    metrics = None
    if eval_path.is_file():
        ev = json.loads(eval_path.read_text())
        ckpt = ev.get("checkpoint_sha256") or ZERO
        metrics = ev.get("metrics", {})
    return traj, ckpt, metrics


def build(coverage: Path, floor_on_missing: bool, out_path: Path,
          prov: dict) -> dict:
    sample = pd.read_csv(SAMPLE, usecols=["row_id"], dtype=str)["row_id"]
    episodes = sorted({int(ROW_RE.match(r).group(1)) for r in sample})
    manifest = {}
    trajs, shas = {}, {}
    for ep in episodes:
        traj, ckpt, metrics = episode_traj(coverage, ep)
        if traj is None:
            if not floor_on_missing:
                raise SystemExit(f"ep{ep:02d}: no coverage under {coverage} "
                                 "(pass --floor-on-missing for honest fallback)")
            pos_quat = spawn_pose(ep)
            trajs[ep] = lambda fi, pq_=pos_quat: pq_
            shas[ep] = ZERO
            manifest[ep] = {"source": "floor_fallback",
                            "checkpoint_sha256": ZERO}
        else:
            trajs[ep] = lambda fi, t_=traj: (
                t_[min(fi, len(t_) - 1)] if fi < len(t_) else t_[-1])
            shas[ep] = ckpt
            manifest[ep] = {"source": "trained_eval",
                            "checkpoint_sha256": ckpt,
                            "steps": int(len(traj)),
                            "add_auc": (metrics or {}).get("add_auc")}

    rows, ckpts = np.zeros((len(sample), 7)), []
    for i, rid in enumerate(sample):
        m = ROW_RE.match(rid)
        ep, fr = int(m.group(1)), int(m.group(3))
        rows[i] = trajs[ep](fr)
        ckpts.append(shas[ep])

    df = pd.DataFrame(rows, columns=POSE_COLUMNS)
    df.insert(0, "row_id", sample)
    for k, v in prov.items():
        if k == "checkpoint_sha256":
            df[k] = ckpts                    # per-row (per-episode) value
        else:
            df[k] = v
    df.to_csv(out_path, index=False)
    n_trained = sum(1 for v in manifest.values()
                    if v["source"] == "trained_eval")
    return {"rows": len(df), "episodes": len(episodes),
            "trained": n_trained, "floor": len(episodes) - n_trained,
            "manifest": manifest, "out": str(out_path)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--coverage", type=Path, required=True,
                    help="dir containing ep{NN}_coverage_w64/ eval outputs")
    ap.add_argument("--floor-on-missing", action="store_true",
                    help="emit spawn-pose + zero-checkpoint rows for episodes "
                         "lacking coverage (honest hybrid manifest)")
    ap.add_argument("--tier", choices=["tier1", "tier2", "tier3", "all"],
                    default="all")
    ap.add_argument("--outdir", type=Path, default=Path("."))
    args = ap.parse_args()

    raise SystemExit(
        "RETIRED: track2_policy_submission.py is disabled. Its `--tier all` "
        "path emitted byte-identical CSVs by building all three tiers from ONE "
        "coverage directory; the resulting files carried tier_2_synthetic_noise "
        "manifests onto the tier-1 and tier-3 boards (Oct-27 wrong-tier "
        "incident). Build per-tier entries with the official kit packer "
        "(tools/pack_submission.py --track track_2_tierN) driven by "
        "independently verified per-tier rollouts only.")

    prov = {
        "eval_script_sha256": sha256_file(
            KIT / "flash_chord" / "scripts" / "evaluate_policy.py"),
        "eval_code_sha256": eval_code_sha256(),
        "checkpoint_sha256": None,  # per-row (per-episode) value, set in build()
        "packer_script_sha256": sha256_file(Path(__file__).resolve()),
        "uploader_script_sha256": sha256_file(KIT / "submit" / "v2d_submit.py"),
        "code_commit_url": commit_url(),
    }
    args.outdir.mkdir(parents=True, exist_ok=True)
    tiers = ["tier1", "tier2", "tier3"] if args.tier == "all" else [args.tier]
    for tier in tiers:
        out = args.outdir / f"track2_policy_{tier}.csv"
        rec = build(args.coverage, args.floor_on_missing, out, prov)
        print(f"[{tier}] {rec['rows']} rows, {rec['trained']} trained / "
              f"{rec['floor']} floor eps -> {out}", file=sys.stderr)
        for ep, m in sorted(rec["manifest"].items()):
            print(f"  ep{ep:02d}: {m['source']:15} ckpt={m['checkpoint_sha256'][:12]}"
                  + (f" auc={m['add_auc']:.4f}" if m.get('add_auc') is not None else ""),
                  file=sys.stderr)


if __name__ == "__main__":
    main()
