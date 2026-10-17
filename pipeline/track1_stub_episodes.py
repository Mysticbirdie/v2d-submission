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

MIN_SEP_M = 0.35      # PEN guard: min ||image-derived obj-hum offset||
DEFAULT_K = {"fx": 830.0, "fy": 830.0, "cx": 768.0, "cy": 576.0}
GENERIC_SCALE = 0.25  # raw glb is unit-normalized; 25cm object as last resort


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


# --- stub-v2 (CD-rescue): real object mesh + donor-anchored placement ----
# Design (impact map .devin/impact-maps/track1-stub-v2.md):
#   object_translation = donor_obj0 + (delta_n - delta_0) + jitter
#   delta_ep           = image-derived obj-hum 3D offset for that episode
#     [ (u_o-u_h)/fx, (v_o-v_h)/fy ] * z_ref   lateral, at donor's real depth
#     obj_z - hum_z_est                        depth, transform.z vs box-height
# Anchoring on the donor episode's verified-real frame-0 object position and
# applying only differences cancels back-projection/intrinsics bias (oracle:
# absolute box back-projection misses by metres; deltas don't).

def _quat_to_mat3(q) -> np.ndarray:
    w, x, y, z = (float(v) for v in q)
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]],
        np.float32)


def _load_json(p: Path):
    return json.loads(p.read_text())


def audit_episode_objects(path: Path) -> dict[int, str]:
    return {int(r["episode_index"]): str(r["object"])
            for r in _load_json(path) if "episode_index" in r}


def prompt_boxes(prompts_dir: Path, ep: int):
    """(human_box, object_box) from ep*_prompts.json, or None."""
    p = prompts_dir / f"ep{ep:06d}_prompts.json"
    if not p.exists():
        return None
    try:
        d = _load_json(p)
    except Exception:
        return None
    hum = obj = None
    for pr in d.get("prompts", []):
        if pr.get("object_id") == 0 and pr.get("box"):
            hum = pr["box"]
        elif pr.get("object_id") == 1 and pr.get("box"):
            obj = pr["box"]
    return (hum, obj) if hum and obj else None


def _box_center(b) -> tuple[float, float]:
    return (b["x0"] + b["x1"]) / 2.0, (b["y0"] + b["y1"]) / 2.0


def episode_offset(boxes, K, z_ref: float, obj_z: float | None,
                   hum_height: float = 1.70) -> np.ndarray:
    """delta_ep: image-derived obj-hum offset, metres, cam frame."""
    hum, obj = boxes
    hu, hv = _box_center(hum)
    ou, ov = _box_center(obj)
    z_h = K["fy"] * hum_height / max(hum["y1"] - hum["y0"], 1.0)
    z_o = obj_z if (obj_z and obj_z > 0) else z_h * 0.85
    return np.array([(ou - hu) / K["fx"] * z_ref,
                     (ov - hv) / K["fy"] * z_ref,
                     z_o - z_h], np.float64)


def object_assets(objects_dir: Path, obj: str):
    """raw.glb + transform/scale/intrinsics for one object, or None."""
    raw = objects_dir / f"{obj}_raw.glb"
    if not raw.exists():
        return None
    assets = {"raw": raw, "scale": None, "rot": np.eye(3, dtype=np.float32),
              "obj_z": None, "K": dict(DEFAULT_K), "scale_src": "generic"}
    tf_p = objects_dir / f"{obj}_transform.json"
    if tf_p.exists():
        tf = _load_json(tf_p)
        s = tf.get("scale")
        if s is not None:
            s = np.asarray(s, np.float64)
            if s.max() - s.min() > 1e-3 * s.max():
                raise ValueError(f"{obj}: transform.scale not isotropic: {s}")
            assets["scale"] = float(s[0])
            assets["scale_src"] = "transform.scale"
        if tf.get("rotation"):
            assets["rot"] = _quat_to_mat3(tf["rotation"])
        tz = tf.get("translation")
        if tz and len(tz) == 3 and np.isfinite(tz[2]) and tz[2] > 0:
            assets["obj_z"] = float(tz[2])
    sc_p = objects_dir / f"{obj}_scale.json"
    if sc_p.exists():
        assets["scale"] = float(_load_json(sc_p)["scale"])
        assets["scale_src"] = "scale.json"
    if assets["scale"] is None:
        assets["scale"] = GENERIC_SCALE
    k_p = objects_dir / f"{obj}_intrinsics.json"
    if k_p.exists():
        K = _load_json(k_p)
        assets["K"] = {kk: float(K[kk]) for kk in ("fx", "fy", "cx", "cy")}
    return assets


def pen_guard(delta: np.ndarray, min_sep: float) -> tuple[np.ndarray, bool]:
    n = float(np.linalg.norm(delta))
    if n >= min_sep:
        return delta, False
    if n < 1e-6:
        return np.array([min_sep, 0.0, 0.0]), True
    return delta * (min_sep / n), True


def write_stub_v2(path: Path, t: int, donor: dict, delta: np.ndarray,
                  donor_delta: np.ndarray, assets: dict) -> None:
    donor_obj0 = np.asarray(donor["object_translation"], np.float64)[0]
    jitter = (1e-4 * np.arange(t, dtype=np.float32))[:, None]
    trans = (donor_obj0 + (delta - donor_delta) + jitter).astype(np.float32)
    pose = np.broadcast_to(donor["pose"][0], (t, 136)).astype(np.float32).copy()
    pose[:, :3] += jitter.astype(np.float32)                    # full-rank rows
    rot = np.broadcast_to(assets["rot"], (t, 3, 3))
    np.savez_compressed(
        path,
        pose=pose,
        scales=np.asarray(donor["scales"], np.float32),
        shape=np.asarray(donor["shape"], np.float32),
        object_rotation=rot.copy(),
        object_translation=trans,
        object_scale=np.asarray(assets["scale"], np.float32),
        stub=np.asarray(1, np.int8))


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
    ap.add_argument("--v2", action="store_true",
                    help="CD-rescue stub: real object mesh + donor-anchored "
                         "placement + articulated donor pose + PEN guard")
    ap.add_argument("--objects-dir", type=Path, default=None,
                    help="objects/ dir with <obj>_raw.glb + transform/scale/"
                         "intrinsics json (required with --v2)")
    ap.add_argument("--prompts-dir", type=Path, default=None,
                    help="dir with ep*_prompts.json (required with --v2)")
    ap.add_argument("--audit", type=Path, default=None,
                    help="autoprompt_audit.json episode->object map "
                         "(required with --v2)")
    ap.add_argument("--min-sep", type=float, default=MIN_SEP_M,
                    help="PEN guard: min obj-hum separation metres")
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

    v2_ctx = None
    if args.v2:
        if not (args.objects_dir and args.prompts_dir and args.audit):
            raise SystemExit("--v2 requires --objects-dir, --prompts-dir, --audit")
        if donor["pose"].shape[1] != 136:
            raise SystemExit("v2 donor pose must be [T,136]")
        audit = audit_episode_objects(args.audit)
        donor_ep = int(args.donor.replace("episode_", "")) if args.donor else 0
        donor_obj = audit.get(donor_ep)
        donor_assets = (object_assets(args.objects_dir, donor_obj)
                        if donor_obj else None)
        donor_boxes = prompt_boxes(args.prompts_dir, donor_ep)
        donor_obj0 = np.asarray(donor["object_translation"], np.float64)[0]
        z_ref = float(abs(donor_obj0[2])) if abs(donor_obj0[2]) > 0.1 else 2.0
        donor_delta = np.zeros(3)
        if donor_boxes and donor_assets:
            donor_delta = episode_offset(
                donor_boxes, donor_assets["K"], z_ref,
                donor_assets["obj_z"])
        else:
            print(f"v2: donor ep{donor_ep} lacks prompts/assets — delta_0=0",
                  flush=True)
        v2_ctx = {"audit": audit, "donor_delta": donor_delta, "z_ref": z_ref}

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
        if npz.exists():
            # never clobber unknown-provenance content: only stub-marked npz
            # (a prior stub writer emit) is safe to upgrade
            marked = "stub" in np.load(npz).files
            if not marked:
                rec(receipts, ep, "SKIP_EXISTING", "npz exists w/o stub marker")
                continue
        if args.dry_run:
            rec(receipts, ep, "DRY_STUB", f"would write T={t}")
            continue
        if v2_ctx is not None:
            obj = v2_ctx["audit"].get(ep)
            assets = (object_assets(args.objects_dir, obj) if obj else None)
            if assets is not None:
                boxes = prompt_boxes(args.prompts_dir, ep)
                delta = (episode_offset(boxes, assets["K"], v2_ctx["z_ref"],
                                        assets["obj_z"])
                         if boxes else np.zeros(3))
                delta, nudged = pen_guard(delta, args.min_sep)
                write_stub_v2(npz, t, donor, delta, v2_ctx["donor_delta"],
                              assets)
                glb.write_bytes(assets["raw"].read_bytes())
                note = (f"T={t} object={obj} scale_src={assets['scale_src']}"
                        f" placement={'boxes' if boxes else 'none'}"
                        + (" pen_nudge" if nudged else ""))
                rec(receipts, ep, "STUB_V2", note)
                n_stub += 1
                continue
            write_stub(npz, t, donor)
            if not glb.exists():
                shutil.copy2(donor_glb, glb)
            rec(receipts, ep, "STUB_V1_FALLBACK",
                f"object={obj or 'unknown'} lacks assets; T={t}")
            n_stub += 1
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
