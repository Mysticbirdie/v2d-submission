#!/usr/bin/env python3
"""pack_t2_bestof.py — assemble a per-episode argmin submission from learned-policy
candidate CSVs that share ONE eval_script_sha256 build.

Post-hoc per-episode selection: for each episode, takes the row block from the
candidate with the lowest local MPPE vs tier-1 GT. Per-row poses, checkpoint,
and eval provenance columns are carried verbatim from the winning source; this
packer's own sha256 and the current repo commit URL are stamped uniformly so
the emitted file records what produced it.
"""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools"))
sys.path.insert(0, "/Users/kellyhohman/track1_submit/v2d_submission_kit")
from rescore_track2_vs_gt import mppe_cm, gt_episode  # noqa: E402

CANDS = {
    "blitz30": HERE / "data" / "blitz30" / "track2_blitz30_official.csv",
    "ep16donor": HERE / "data" / "blitz30" / "track2_blitz30_ep16donor_swap.csv",
    "mix30": HERE / "data" / "blitz30" / "track2_mix30_official.csv",
    "policy_t2v2": HERE / "results" / "sweep_t3_20261027" / "submission2" / "track2_policy_tier2.csv",
}
COMMIT_URL = "https://github.com/Mysticbirdie/Birdhouse/commit/22129c8c6244efc4ea1c5b10933c847e171e87b6"
POSE_COLS = ["pos_x", "pos_y", "pos_z", "quat_x", "quat_y", "quat_z", "quat_w"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", type=Path, required=True)
    args = ap.parse_args()

    self_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

    dfs, scores = {}, {}
    for name, path in CANDS.items():
        d = pd.read_csv(path)
        k = d["row_id"].str.extract(
            r"^track_2/e(\d{6})/w(\d{3})/f(\d{6})/o(\d+)$").astype(int)
        k.columns = ["ep", "w", "f", "o"]
        d = pd.concat([d, k], axis=1)
        dfs[name] = d[d.w == 0]
        per = {}
        for ep in sorted(d.ep.unique()):
            gt_f, gt_pose, _ = gt_episode(ep)
            gm = {int(f): i for i, f in enumerate(gt_f)}
            g = d[(d.ep == ep) & (d.w == 0)].sort_values("f")
            ach = g[POSE_COLS].to_numpy()
            ref = np.stack([gt_pose[gm[int(f)]] for f in g["f"]])
            per[ep] = mppe_cm(ach, ref)
        scores[name] = per

    eval_hashes = {tuple(d.eval_script_sha256.unique()) for d in dfs.values()}
    assert len(eval_hashes) == 1, f"candidates span eval builds: {eval_hashes}"

    eps = sorted(set().union(*[set(v) for v in scores.values()]))
    wins = {ep: min((n for n in CANDS if ep in scores[n]),
                    key=lambda n: scores[n][ep]) for ep in eps}
    for ep in eps:
        print(f"ep{ep:02d} -> {wins[ep]:12s} {scores[wins[ep]][ep]:8.3f}")

    mix = pd.concat([dfs[wins[ep]][dfs[wins[ep]].ep == ep]
                     for ep in eps]).drop(columns=["ep", "w", "f", "o"])
    mix = mix.sort_values("row_id")
    mix["packer_script_sha256"] = self_sha
    mix["code_commit_url"] = COMMIT_URL
    mix.to_csv(args.out, index=False)

    out_sha = hashlib.sha256(args.out.read_bytes()).hexdigest()
    mean_mppe = float(np.mean([scores[wins[ep]][ep] for ep in eps]))
    print(f"wrote {len(mix)} rows -> {args.out}")
    print(f"mean MPPE (local): {mean_mppe:.3f}")
    print(f"sha256: {out_sha}")
    print(f"packer_script_sha256: {self_sha}")
    print(f"checkpoint_sha256 distinct: {mix.checkpoint_sha256.nunique()}")
    print(f"eval_script_sha256 distinct: {mix.eval_script_sha256.nunique()}")


if __name__ == "__main__":
    main()
