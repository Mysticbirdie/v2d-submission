#!/usr/bin/env python3
"""Artifact composition scan — 2026-11-04.

Three-tier per-episode classifier for V2D Track-1 submission parquets:
  1. motion-carrying : mean per-vertex std across real frames > 0.001
     (submission coordinate units)
  2. exact-placeholder-match : frozen AND identical row-ID set AND all
     x/y/z coordinate values equal (np.isclose) to track1_stubv4.parquet
  3. frozen-nonmatching : frozen but not stubv4-identical

Sentinel frame 999999 is excluded from motion stats.
Reference baseline: ~/v2d_stubv2/track1_stubv4.parquet (all-stub pack).
Inputs are the actual submitted parquet bytes / pack staging npz.
Run: python3 artifact_scan_20261104.py
"""
import pandas as pd
import numpy as np
import glob, os

STUB = "/Users/kellyhohman/v2d_stubv2/track1_stubv4.parquet"
MOTION_THRESHOLD = 0.001  # mean per-vertex std, submission coord units


def load(path):
    df = pd.read_parquet(path, columns=["row_id", "x", "y", "z"])
    p = df["row_id"].str.extract(r"t1_(\d+)_(\d+)_(\d+)_(\d+)")
    df["ep"], df["frame"], df["mesh"], df["vtx"] = (
        p[0], p[1].astype(int), p[2], p[3])
    return df


def motion_by_ep(df):
    d = df[df.frame != 999999]
    out = {}
    for ep, g in d.groupby("ep"):
        out[ep] = float(
            g.groupby(["mesh", "vtx"])[["x", "y", "z"]].std().mean().mean())
    return out


def exact_match(a_idx, b_idx, ep):
    """True iff identical row-ID set, no dup keys, all coords equal."""
    ea, sb = a_idx[a_idx.ep == ep], b_idx[b_idx.ep == ep]
    if set(ea.index) != set(sb.index) or not ea.index.is_unique \
            or not sb.index.is_unique or not len(ea):
        return False
    r = ea.loc[sb.index]
    return bool(np.isclose(r["x"], sb["x"]).all()
                and np.isclose(r["y"], sb["y"]).all()
                and np.isclose(r["z"], sb["z"]).all())


def classify_parquet(path, stub_idx):
    df = load(path)
    idx = df.set_index("row_id")
    mot = motion_by_ep(df)
    res = {}
    for ep, v in mot.items():
        if v >= MOTION_THRESHOLD:
            res[ep] = ("motion", round(v, 3))
        else:
            res[ep] = ("exact-stubv4" if exact_match(idx, stub_idx, ep)
                       else "frozen-nonmatching", round(v, 4))
    return res


if __name__ == "__main__":
    stub = load(STUB)
    stub_idx = stub.set_index("row_id")
    for name, path in [
        ("staged_submission", "~/track1_submit/staged_submission.parquet"),
        ("ext_v1", "~/v2d_stubv2/track1_ext_v1.parquet"),
        ("v6_probe3", "~/track1_submit/v6_probe3.parquet"),
    ]:
        r = classify_parquet(os.path.expanduser(path), stub_idx)
        tiers = {}
        for ep, (t, v) in sorted(r.items()):
            tiers.setdefault(t, []).append(ep)
        print(f"=== {name} ===")
        for t, eps in tiers.items():
            print(f"  {t}: {len(eps)} eps {eps}")
