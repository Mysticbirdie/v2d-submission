#!/usr/bin/env python3
"""Track-1 stub episode writer — format-valid floor rows for unfinished episodes.

The kit packer (tools/pack_reconstruction.py track1) refuses to emit a parquet
unless every episode present in the competition's sample submission has an
``episode_XXXXXX.npz`` + object mesh in the episodes dir. This writer fills the
gaps so a partial run still yields a *submittable* artifact: real packed
episodes always win, stubs only cover episodes with no real npz.

Stub content is an honest floor, not synthetic scoring:

    pose               zeros[T,136]   — degenerate MHR params (identity root
                                        rotation, origin translation, neutral
                                        body); valid finite values, near-zero
                                        episode score
    scales / shape     copied from the donor npz — real fitted human
                        proportions so per-episode arrays stay plausible
    object_rotation    identity [T,3,3] — passes ms._rotations(tol=1e-3)
    object_translation zeros [T,3]
    object_scale       1.0 (must be > 0)
    object mesh        donor glb copied (any budgetable mesh validates)

T is sized from the SAMPLE submission: max scored frame + 1 (the packer checks
``frames[-1] < len(pose)`` — only scored frames need coverage).

Every emitted file is receipted STUB vs REAL in ``stub_receipts.jsonl`` so the
submission's provenance stays auditable — the report never counts stubbed
episodes as reconstructed.

Layout: stubs MUST NOT live in the real pack dir — the pack adapter treats an
existing npz+glb as SKIP_DONE and would silently keep stubs over newly packed
episodes. This script writes a STAGING dir that copies real artifacts first,
then fills the gaps. Submit packs from the staging dir, never the real dir.

    real dir    ~/track1_pack           (pack adapter output — stays stub-free)
    staging     ~/track1_pack_staged    (copies of real npz/glb + stubs)

Usage:

    python3 track1_stub_episodes.py \
        --sample track_1_sample_submission.parquet \
        --episodes-dir ~/track1_pack \
        --out-dir ~/track1_pack_staged --donor episode_000000
"""
import argparse
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

NEEDED = ("pose", "scales", "shape", "object_rotation",
          "object_translation", "object_scale")


def scored_frames_per_episode(sample: Path) -> dict[int, int]:
    """episode index -> required array length (max scored frame + 1)."""
    df = pd.read_parquet(sample, columns=["row_id"])
    parts = df["row_id"].str.split("_", expand=True)
    if parts.shape[1] != 5 or not (parts[0] == "t1").all():
        raise SystemExit(f"{sample}: not a track-1 sample (row ids must start t1_)")
    ep = parts[1].astype(int)
    frame = parts[2].astype(int)
    scored = frame[frame < 999999]                 # 999999 = episode-level sentinel
    return (scored.groupby(ep.loc[frame < 999999]).max() + 1).to_dict()


def rec(receipts: Path, ep: int, status: str, note: str) -> None:
    row = {"episode": f"episode_{ep:06d}", "status": status, "note": note,
           "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with receipts.open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"[{row['episode']}] {status} {note}", flush=True)


def find_donor(episodes_dir: Path, donor_name: str | None) -> tuple[dict, Path]:
    """A real packed episode supplies scales/shape + mesh. --donor picks it;
    otherwise any episode_*.npz with the full key set."""
    def load(npz: Path) -> dict:
        data = dict(np.load(npz))
        absent = [k for k in NEEDED if k not in data]
        if absent:
            raise ValueError(f"donor {npz.name} lacks {absent}")
        return data
    if donor_name:
        npz = episodes_dir / f"{donor_name}.npz"
        return load(npz), episodes_dir / f"{donor_name}_object.glb"
    for npz in sorted(episodes_dir.glob("episode_*.npz")):
        try:
            data = load(npz)
            if data.get("stub") is not None:
                continue                                   # never donor a stub
        except Exception:
            continue
        glb = npz.with_name(npz.stem + "_object.glb")
        if glb.exists():
            return data, glb
    raise SystemExit(f"{episodes_dir}: no usable donor npz + object.glb found")


STUB_SAFE_T = np.array([0.0, 0.0, 2.0], np.float32)   # in front of the camera;
# zero-depth placements risk SVD/rank-deficient alignment on the eval server


def write_stub(path: Path, t: int, donor: dict) -> None:
    ident = np.broadcast_to(np.eye(3, dtype=np.float32), (t, 3, 3))
    jitter = (1e-4 * np.arange(t, dtype=np.float32))[:, None]
    trans = (STUB_SAFE_T + jitter).astype(np.float32)          # [T,3] full-rank
    pose = np.zeros((t, 136), np.float32)
    pose[:, :3] = trans                                        # root translation
    np.savez_compressed(
        path,
        pose=pose,
        scales=np.asarray(donor["scales"], np.float32),
        shape=np.asarray(donor["shape"], np.float32),
        object_rotation=ident.copy(),
        object_translation=trans,
        object_scale=np.asarray(1.0, np.float32),
        stub=np.asarray(1, np.int8))                           # marker: donor never picks these


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", type=Path, required=True,
                    help="track_1_sample_submission.parquet")
    ap.add_argument("--episodes-dir", type=Path, required=True,
                    help="pack dir holding real episode_*.npz (read-only here)")
    ap.add_argument("--out-dir", type=Path, required=True,
                    help="staging dir for submission — real copies + stubs")
    ap.add_argument("--donor", default=None,
                    help="donor episode name e.g. episode_000000 (default: first usable)")
    ap.add_argument("--episodes", default=None,
                    help="comma list of episode indices to stub (default: all missing)")
    ap.add_argument("--dry-run", action="store_true",
                    help="report what would be stubbed; write nothing")
    args = ap.parse_args()

    episodes_dir: Path = args.episodes_dir
    out_dir: Path = args.out_dir
    if not episodes_dir.is_dir():
        raise SystemExit(f"{episodes_dir} does not exist — run the pack adapter first")
    if out_dir == episodes_dir:
        raise SystemExit("--out-dir must differ from --episodes-dir: stubs in the "
                         "real pack dir make the pack adapter SKIP_DONE real episodes")
    out_dir.mkdir(parents=True, exist_ok=True)
    donor, donor_glb = find_donor(episodes_dir, args.donor)
    need_t = scored_frames_per_episode(args.sample)
    if args.episodes:
        want = {int(x) for x in args.episodes.split(",")}
        need_t = {k: v for k, v in need_t.items() if k in want}

    receipts = out_dir / "stub_receipts.jsonl"
    n_stub = n_real = 0
    for ep, t in sorted(need_t.items()):
        real_npz = episodes_dir / f"episode_{ep:06d}.npz"
        real_glb = episodes_dir / f"episode_{ep:06d}_object.glb"
        npz = out_dir / f"episode_{ep:06d}.npz"
        glb = out_dir / f"episode_{ep:06d}_object.glb"
        if real_npz.exists() and real_glb.exists():
            if not npz.exists():
                shutil.copy2(real_npz, npz)
            if not glb.exists():
                shutil.copy2(real_glb, glb)
            rec(receipts, ep, "REAL", f"copied real npz+glb (T required {t})")
            n_real += 1
            continue
        if args.dry_run:
            rec(receipts, ep, "DRY_STUB", f"would write T={t}")
            continue
        write_stub(npz, t, donor)
        if not glb.exists():
            shutil.copy2(donor_glb, glb)
        rec(receipts, ep, "STUB", f"T={t} donor={donor_glb.name}")
        n_stub += 1
    print(f"stub writer done: {n_real} real copied, {n_stub} stubs written"
          + (" (dry-run)" if args.dry_run else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
