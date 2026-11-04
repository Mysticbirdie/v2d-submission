#!/usr/bin/env python3
"""t1_yaw_repair.py — nullspace drift repair, Track-1 npz (2026-10-22, v5).

Context: t1_drift_audit_20261022.md + three council rounds (Argon/Elorian).
- pose[:,3:6] is MHR root orientation as ZYX euler — the official MHR
  `global_rot` convention (roma.rotmat_to_euler "ZYX": mhr_layer.py:357,
  mhr_head.py:314, mv_optimize_mhr_params.py:175; kit contract
  mesh_to_mhr_params.py "root euler rotation"). v4 wrongly decoded 'xyz'
  and mislabeled the field axis-angle in this docstring — the upstream
  optimizer winds the euler without re-normalizing (raw yaw to ~355deg).
- W-space measurement: W(t)=cumsum(log(rel(t-1)^-1 rel(t))) never wraps.
  True accumulated drift reaches multiple turns (ep11 855deg, ep02 479deg).
- The path wanders orthogonally too — single-axis isotonic/projection leaves
  up to ~170deg residuals. v4 primitive (Argon spec, generalized to vector):
  3D TUBE PROJECTION on W — minimal-variation drift center delta(t) such that
  residual W'(t)=W(t)-delta(t) stays inside a +-15deg ball. Follows windup
  AND unwind, zero distortion inside the tube, kills all mid-window ~180deg
  mesh flips. Corrected rel synthesized directly as rel'(t)=exp(W'(t)) —
  valid because residuals are small-angle where path order barely matters.
- Object stream winds independently on its own symmetry axes (vertex-
  invisible for symmetric objects) — OBJECT STREAM NEVER TOUCHED.
- Legitimacy: stubs score well => GT rotates little inside scored windows
  => excursions >~25deg are artifact; this is a physical nullspace prior,
  not scorer tuning. Uniform gates; separate output dir; originals kept.

Gates (v4): has_drift = Wmax>35deg OR end>25deg; D_span>25 => translation
flag; |body_corr|>=0.45 => caseB_pinned (needs wrist FK+IK — root-only
repair would move pinned hands; skipped). mrl kept as diagnostic only.

Usage:
  python3 t1_yaw_repair.py --npz-dir ~/v2d_stubv2/episodes_real17 \
      --windows ~/v2d_stubv2/scored_windows.json \
      --out-dir ~/v2d_stubv2/episodes_yawfix [--dry-run]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

TUBE_RAD = np.radians(15.0)


def cumulative_w(rel: R) -> np.ndarray:
    """W(t) = cumsum of frame-to-frame increments; never wraps."""
    step = rel[:-1].inv() * rel[1:]
    return np.vstack([np.zeros(3), np.cumsum(step.as_rotvec(), axis=0)])


def tube3(W: np.ndarray, r: float = TUBE_RAD):
    """Vector play operator: residual W'=W-delta stays in ball radius r."""
    delta = np.zeros_like(W)
    cur = np.zeros(3)
    for t in range(len(W)):
        d = W[t] - cur
        n = np.linalg.norm(d)
        if n > r:
            cur = W[t] - d / n * r
        delta[t] = cur
    return W - delta, delta


def axis_metrics_W(W: np.ndarray):
    wnorm = np.linalg.norm(W, axis=1)
    geod = np.degrees(wnorm)
    big = wnorm > np.radians(20)
    if not big.any():
        return geod, 0.0, np.zeros(len(W))
    axes = W[big] / wnorm[big, None]
    ref = axes[-1]
    axes_h = axes * np.where(axes @ ref < 0, -1.0, 1.0)[:, None]
    mrl = float(np.linalg.norm(axes_h.mean(0)))
    return geod, mrl, np.zeros(len(W))


def audit_episode(pose, obj_rot, lo, hi):
    T = min(hi, pose.shape[0]); lo = min(lo, T - 2)
    seg = pose[lo:T]
    root_xyz = seg[:, :3]
    root = R.from_euler("ZYX", seg[:, 3:6].astype(np.float64))
    rel = root[0].inv() * root
    Wb = cumulative_w(rel)
    geod, mrl, _ = axis_metrics_W(Wb)
    D = np.linalg.norm(root_xyz - root_xyz[0], axis=1)
    D_span = float(np.max(D) - np.min(D))
    body_dev = np.linalg.norm(seg[:, 6:] - seg[0, 6:], axis=1)
    g = geod / geod.max() if geod.max() > 0 else geod
    b = body_dev / body_dev.max() if body_dev.max() > 1e-9 else body_dev * 0
    corr = float(np.corrcoef(b, g)[0, 1]) if (b.max() > 0 and g.max() > 0) \
        else 0.0
    return dict(rel=rel, W=Wb, mrl=mrl, D_span=D_span,
                max_deg=float(geod.max()), end_deg=float(geod[-1]),
                corr=corr if np.isfinite(corr) else 0.0, lo=lo, hi=hi)


def decide(m: dict) -> str:
    if not (m["max_deg"] > 35.0 or m["end_deg"] > 25.0):
        return "clean"
    if m["D_span"] > 25.0:
        return "flag:translation"
    if abs(m["corr"]) >= 0.45:
        return "flag:caseB_pinned"
    return "repairA"


def repair_drift(pose, lo, hi, W):
    """rel'(t)=exp(W'(t)) inside [lo,hi); tail chained from repaired T-1 so
    the boundary stays C0-continuous (Argon fix-2). decide() is the single
    gate — no redundant inner threshold (Argon fix-1: Linf!=L2 dead zone)."""
    out = pose.copy()
    T = min(hi, pose.shape[0]); lo = min(lo, T - 2)
    Wp, delta = tube3(W)
    anchor = R.from_euler("ZYX", pose[lo, 3:6].astype(np.float64))
    out[lo:T, 3:6] = (anchor * R.from_rotvec(Wp)).as_euler("ZYX")\
        .astype(pose.dtype)
    if T < pose.shape[0]:
        last_orig = R.from_euler("ZYX", pose[T - 1, 3:6].astype(np.float64))
        last_fixed = R.from_euler("ZYX", out[T - 1, 3:6].astype(np.float64))
        tail_step = last_orig.inv() * R.from_euler("ZYX",
            pose[T:, 3:6].astype(np.float64))
        out[T:, 3:6] = (last_fixed * tail_step).as_euler("ZYX")\
            .astype(pose.dtype)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz-dir", required=True)
    ap.add_argument("--windows", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    W = json.load(open(a.windows))
    npx = Path(a.npz_dir); outdir = Path(a.out_dir)
    receipt = []

    for f in sorted(npx.glob("episode_*.npz")):
        ep = int(f.stem.split("_")[1])
        key = f"{ep:02d}"
        if key not in W:
            continue
        z = np.load(f)
        pose, oR = z["pose"], z["object_rotation"]
        w = W[key]
        m = audit_episode(pose, oR, w["scored_lo"], w["scored_hi"])
        verdict = decide(m)
        row = {"ep": f"ep{key}", "Wmax_deg": round(m["max_deg"], 1),
               "end_deg": round(m["end_deg"], 1),
               "axis_mrl": round(m["mrl"], 2),
               "D_span": round(float(m["D_span"]), 1),
               "body_drift_corr": round(m["corr"], 2), "verdict": verdict}
        if verdict == "repairA":
            new = repair_drift(pose, m["lo"], m["hi"], m["W"])
            post = audit_episode(new, oR, w["scored_lo"], w["scored_hi"])
            row["post_Wmax_deg"] = round(post["max_deg"], 1)
            row["post_end_deg"] = round(post["end_deg"], 1)
            row["translation_unchanged"] = bool(
                np.allclose(new[:, :3], pose[:, :3]))
            row["body_unchanged"] = bool(np.array_equal(new[:, 6:],
                                                      pose[:, 6:]))
            if not a.dry_run:
                outdir.mkdir(parents=True, exist_ok=True)
                np.savez(outdir / f.name,
                         **{k: (new if k == "pose" else z[k])
                            for k in z.files})
        receipt.append(row)
        print(json.dumps(row), flush=True)

    rcpt = outdir / "yaw_repair_receipt.jsonl"
    if not a.dry_run:
        outdir.mkdir(parents=True, exist_ok=True)
        with open(rcpt, "w") as fh:
            fh.write("\n".join(json.dumps(r) for r in receipt) + "\n")
    print(f"receipt: {rcpt} ({len(receipt)} episodes)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
