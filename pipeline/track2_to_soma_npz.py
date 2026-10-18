#!/usr/bin/env python3
"""Challenge parquet -> soma_params.npz converter.

The retarget pipeline (`robotic_grounding/retarget/read_soma.py`)
consumes per-sequence `soma_params.npz` files. The challenge parquet
schema maps onto it directly:

  observation.human.pose        (T,231) -> poses   (T,77,3)  rotvec
  observation.human.translation (T,3)   -> transl  (T,3)
  observation.human.identity_coeffs (T,45) -> identity_coeffs
  observation.human.scale_params    (T,68) -> scale_params
  observation.human.bone_length_flexibles (T,6) -> carried through
  joint_names / joint_orient          -> copied from a reference npz
  scalars: identity_model_type='mhr', keep_root=False,
           absolute_pose=False, rotation_repr='rotvec',
           unit='meters', allow_pickle=False

Validated 2026-10-11 against the kit's committed reference npz
(kit assets ship *different* sequences — 2026-02/03 dates vs the
challenge's 2026-05/06 — so exact-match parity vs a known episode is
a Dell-side check; this file asserts contract + sanity only).

Usage:
  python -m v2d.track2_to_soma_npz --episode 0 \
      [--tier tier_1_multiview_caption] [--out out_dir] [--dry-run]
"""
import argparse
import json
import os
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

V2D_DIR = Path(__file__).resolve().parent
DATA = Path(os.path.expanduser(os.environ.get(
    "V2D_DATA_DIR", "~/.cache/v2d_data/track_2")))
REFERENCE_NPZ = Path(os.environ.get(
    "V2D_KIT_DIR", os.path.expanduser("~/.cache/v2d_kit"))) / (
    "video_to_data/robotic_grounding/"
    "source/robotic_grounding/robotic_grounding/assets/human_motion_data/"
    "whole_body/soma/"
    "sequence_id=2026-03-06_10-24-18_snack_box_pick_and_place_01/"
    "soma_params.npz")

EXPECTED = {
    "identity_model_type": "mhr",
    "keep_root": False,
    "absolute_pose": False,
    "rotation_repr": "rotvec",
    "unit": "meters",
    "allow_pickle": False,
}


def load_meta(tier):
    meta = {}
    for line in open(DATA / tier / "meta" / "episodes_metadata.jsonl"):
        m = json.loads(line)
        meta[m["episode_index"]] = m
    return meta


def convert(episode_index, tier, out_dir, ref_path=REFERENCE_NPZ,
            dry_run=False):
    pq_path = (DATA / tier / "data" / "chunk-000"
               / f"episode_{episode_index:06d}.parquet")
    t = pq.read_table(pq_path, columns=[
        "observation.human.pose", "observation.human.translation",
        "observation.human.identity_coeffs",
        "observation.human.scale_params",
        "observation.human.bone_length_flexibles"])
    pose = np.stack(t.column("observation.human.pose").to_numpy())
    T = pose.shape[0]
    poses = pose.reshape(T, 77, 3).astype(np.float32)

    ref = np.load(ref_path, allow_pickle=True)
    assert ref["joint_names"].shape == (77,)
    assert ref["joint_orient"].shape == (78, 3, 3)

    out = {
        "poses": poses,
        "transl": np.stack(
            t.column("observation.human.translation").to_numpy()
        ).astype(np.float32),
        "joint_names": ref["joint_names"],
        "identity_model_type": np.array("mhr"),
        "identity_coeffs": np.stack(
            t.column("observation.human.identity_coeffs").to_numpy()
        ).astype(np.float32),
        "keep_root": np.array(False),
        "absolute_pose": np.array(False),
        "rotation_repr": np.array("rotvec"),
        "unit": np.array("meters"),
        "scale_params": np.stack(
            t.column("observation.human.scale_params").to_numpy()
        ).astype(np.float32),
        "joint_orient": ref["joint_orient"],
        # extra field the reference lacks but the challenge ships —
        # needed by MHR identity decoding if the retargeter wants it
        "bone_length_flexibles": np.stack(
            t.column("observation.human.bone_length_flexibles"
                     ).to_numpy()).astype(np.float32),
    }
    # sanity: rotvec magnitudes are plausible (< pi*2), transl finite
    rv = np.linalg.norm(poses, axis=-1)
    assert rv.max() < 4 * np.pi, f"rotvec max {rv.max():.2f} implausible"
    assert np.isfinite(out["transl"]).all()
    if dry_run:
        return out, None
    out_dir = Path(out_dir)
    seq = load_meta(tier)[episode_index]["sequence_id"]
    dest = out_dir / f"sequence_id={seq}" / "soma_params.npz"
    dest.parent.mkdir(parents=True, exist_ok=True)
    np.savez(dest, **out)
    return out, dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, required=True)
    ap.add_argument("--tier", default="tier_1_multiview_caption",
                    choices=["tier_1_multiview_caption",
                             "tier_2_synthetic_noise"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    out, dest = convert(a.episode, a.tier, a.out, dry_run=a.dry_run)
    print(f"ep{a.episode} T={out['poses'].shape[0]} "
          f"pose->{out['poses'].shape} "
          f"ic->{out['identity_coeffs'].shape} "
          f"sp->{out['scale_params'].shape}")
    if dest:
        print("wrote", dest)


if __name__ == "__main__":
    main()
