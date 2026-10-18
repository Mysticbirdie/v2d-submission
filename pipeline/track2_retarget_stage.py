#!/usr/bin/env python3
"""Stage one Track-2 episode into soma_to_g1.py's data_folder contract.

The retargeter (robotic_grounding/scripts/retarget/soma_to_g1.py) reads:

    <data_folder>/soma_params.npz                     MHR/SOMA-X human stream
    <data_folder>/poses.npy                           (T,4,4) object poses, CV world
    <data_folder>/reconstructed_mesh/output_aligned.glb
    <data_folder>/ground_plane.json                   optional, CV coords

Challenge release -> contract mapping (frame conventions verified
2026-10-16 against kit reference npz + ep0 data — see
TRACK2_TIER2_PILOT_RUNBOOK.md "Stage A"):

    observation.human.*   -> soma_params.npz   via track2_to_soma_npz.convert()
    observation.object.pose (T,7 xyz+quat wxyz) -> poses.npy (T,4,4),
        reordered to scipy's xyzw before Rotation.from_quat
    mesh/<object>/<object>.glb                   -> reconstructed_mesh/
    ground_plane/<seq>.json                      -> ground_plane.json
    support_surface/<seq>_support.usda           -> carried as
        support.usda (moved next to the motion partition AFTER retarget
        per V2D_INTEGRATION naming <seq>_<robot>_support.usda)

CPU-only; runs on the Mac before any GPU box exists.

Usage:
  python -m v2d.track2_retarget_stage --episode 16 \
      --tier tier_2_synthetic_noise --out /root/t2_recon
  # -> <out>/<sequence_id>/{soma_params.npz, poses.npy,
  #     reconstructed_mesh/output_aligned.glb, ground_plane.json,
  #     support.usda}
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from scipy.spatial.transform import Rotation as Rot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from track2_to_soma_npz import DATA, load_meta, convert  # noqa: E402


def _poses_npy(parquet_path: Path) -> np.ndarray:
    """observation.object.pose (T,7 pos xyz + quat wxyz) -> (T,4,4) CV world."""
    t = pq.read_table(parquet_path, columns=["observation.object.pose"])
    p7 = np.stack(t.column("observation.object.pose").to_numpy())
    assert p7.ndim == 2 and p7.shape[1] == 7, f"object.pose {p7.shape}"
    pos, quat_wxyz = p7[:, :3].astype(np.float64), p7[:, 3:].astype(np.float64)
    quat = np.concatenate([quat_wxyz[:, 1:4], quat_wxyz[:, 0:1]], axis=1)
    n = np.linalg.norm(quat, axis=-1)
    # tier-2 corruption can blank a trailing frame entirely (pos+quat zeroed):
    # hold the previous valid pose so the assert stays meaningful.
    dead = ~np.isfinite(p7).all(axis=1) | (n < 0.5)
    if dead.any():
        bad = np.flatnonzero(dead)
        for i in bad:
            assert i > 0, "frame 0 pose is blank — no valid pose to hold"
            p7[i] = p7[i - 1]
        pos, quat_wxyz = p7[:, :3], p7[:, 3:]
        quat = np.concatenate([quat_wxyz[:, 1:4], quat_wxyz[:, 0:1]], axis=1)
        n = np.linalg.norm(quat, axis=-1)
        print(f"poses: repaired {len(bad)} blanked frame(s) {bad.tolist()} "
              f"via hold-last-valid", flush=True)
    assert np.allclose(n, 1.0, atol=1e-3), f"quat norm off: {n.min()}-{n.max()}"
    T = np.repeat(np.eye(4)[None], len(p7), axis=0)
    T[:, :3, :3] = Rot.from_quat(quat).as_matrix()
    T[:, :3, 3] = pos
    T = T.astype(np.float32)
    R = T[:, :3, :3].astype(np.float64)
    assert np.isfinite(T).all(), "NaN/Inf in object poses"
    assert np.allclose(R @ R.transpose(0, 2, 1), np.eye(3), atol=1e-4), \
        "object pose rotation block not orthonormal"
    return T


def stage(episode_index: int, tier: str, out_root: str) -> Path:
    meta = load_meta(tier)[episode_index]
    seq, obj = meta["sequence_id"], meta["object"]
    ep_dir = DATA / tier / "data" / "chunk-000" / f"episode_{episode_index:06d}.parquet"
    dest = Path(out_root) / seq

    # human stream — reuse the validated converter, then flatten the
    # hive-style sequence_id=<seq>/ layout into the flat <seq>/ the
    # retargeter expects.
    with tempfile.TemporaryDirectory() as tmp:
        _, produced = convert(episode_index, tier, tmp)
        assert produced is not None
        dest.mkdir(parents=True, exist_ok=True)
        shutil.move(str(produced), dest / "soma_params.npz")

    poses = _poses_npy(ep_dir)
    sp = np.load(dest / "soma_params.npz", allow_pickle=True)
    assert poses.shape[0] == sp["poses"].shape[0], (
        f"T mismatch: poses.npy {poses.shape[0]} vs soma {sp['poses'].shape[0]}")
    np.save(dest / "poses.npy", poses)

    mesh_src = DATA / tier / meta["mesh"]
    (dest / "reconstructed_mesh").mkdir(exist_ok=True)
    shutil.copy2(mesh_src, dest / "reconstructed_mesh" / "output_aligned.glb")

    gp = DATA / tier / meta["ground_plane"]
    if gp.is_file():
        shutil.copy2(gp, dest / "ground_plane.json")

    ss = DATA / tier / meta["support_surface"]
    if ss.is_file():
        shutil.copy2(ss, dest / "support.usda")

    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--episode", type=int, required=True)
    ap.add_argument("--tier", default="tier_2_synthetic_noise",
                    choices=["tier_1_multiview_caption",
                             "tier_2_synthetic_noise"])
    ap.add_argument("--out", required=True, help="RECON_DIR root")
    args = ap.parse_args()
    dest = stage(args.episode, args.tier, args.out)
    listing = sorted(str(p.relative_to(dest)) for p in dest.rglob("*"))
    print(json.dumps({"episode": args.episode, "tier": args.tier,
                      "staged": str(dest), "files": listing}, indent=2))


if __name__ == "__main__":
    main()
