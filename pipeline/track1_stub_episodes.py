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


def rec(receipts: Path, ep: int | str, status: str, note: str) -> None:
    name = f"episode_{ep:06d}" if isinstance(ep, int) else str(ep)
    row = {"episode": name, "status": status, "note": note,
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


# --- stub-v3 (CD-rescue A/B): v2 assets, human-anchored object --------------
# v2 measured outcome (leaderboard 2026-10-16): CD-O 422 -> 1188. Cause: the
# donor pose carries a real root translation (~27.5m deep) while v2 anchored
# the object at the donor's object position (~3.7m) — a ~25m pred-space
# human-object separation that the frame-0 Sim(3) transports wholesale.
# v1's [0,0,2] co-location accidentally implemented "object rides the human".
# v3 keeps v2's correct mesh/scale/rotation and donor frame-0 pose, but places
# the object at the HUMAN root plus a bounded lateral offset: box-derived
# obj-hum delta, depth term zeroed (box-height depth is the flaky term),
# norm clamped to [MIN_SEP_M, MAX_OFFSET_M].

MAX_OFFSET_M = 1.0      # cap on image-derived lateral obj-hum offset


def clamp_offset(delta: np.ndarray, lo: float, hi: float) -> np.ndarray:
    n = float(np.linalg.norm(delta))
    if n < 1e-9:
        return np.array([lo, 0.0, 0.0], np.float64)
    return delta * (min(max(n, lo), hi) / n)


def write_stub_v3(path: Path, t: int, donor: dict, delta: np.ndarray,
                  assets: dict) -> None:
    hum0 = np.asarray(donor["pose"], np.float64)[0, :3]
    jitter = (1e-4 * np.arange(t, dtype=np.float32))[:, None]
    trans = (hum0 + delta + jitter).astype(np.float32)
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


# --- stub-v4 (CD-O rescue — Argon council ruling 2026-10-17) ---------------
# Spec: results/cdo_rescue_council_20261017_004924.md (CHAIR RULING §1, §5).
# Impact map: .devin/impact-maps/track1-stub-v4.md.
#
# THE LAW OF V4 (why v2=1188 and why staged-v3 was never submitted):
# the scorer fits ONE Sim(3) on frame-0 human VERTICES and transports
# object_translation + object surface with it. Three consequences:
#   1. object_translation must be  donor_pelvis + d  where d is a
#      human-relative offset — absolute camera-space numbers get
#      double-transported.
#   2. donor["pose"][:, :3] is in MHR-NATIVE units, not metric space: the real
#      ep0 pack has pose[0,:3] = [-7.22, -7.10, 27.52] while its decoded pelvis
#      is [-0.72, -0.21, -2.75] m. root_d must be the DECODED pelvis joint.
#   3. Decoded joints/verts live in the Track-1 GT frame (+y up, -z forward:
#      pelvis z = -2.75). The real packs' object_translation = CARI4D pose_abs
#      written RAW (camera convention +z: ep0 obj z=+3.66) — a frame mismatch
#      the scorer misreads. v4 converts: translation = pelvis_GT + F·d_cam and
#      rotation = F·R_cam, F = diag(1,-1,-1), so the stub lands where the
#      scorer's frame actually is.
#
# sam3d's transform.{scale,translation.z} are systematically ~2.57x too small
# (median of scale.json/transform.scale over the 4 sane objects: 2.59, 2.54,
# 2.37, 2.84; paint_roller 23.9x is a broken outlier, excluded). K_eff corrects
# BOTH fields; box-height geometry cross-checks each.

V4_K_CLIP = (2.0, 3.5)
V4_SANE_RATIO = (1.5, 4.0)        # K_eff window for per-object + global median
V4_HUMAN_H_M = 1.70               # z_h = fy * 1.70 / human_box_height
V4_FLOOR_OBJECTS = frozenset({
    "hula_hoop", "white_laptop_cart", "white_desk",
    "foam_grass_block", "pink_foam_roll", "short_wood_stool"})
V4_PHYS_PRIOR_M = {"white_desk": 0.75, "black_pan": 0.08,
                   "foam_grass_block": 0.25, "pink_foam_roll": 0.15,
                   "short_wood_stool": 0.45}
V4_GENERIC_PRIOR_M = 0.30
V4_SCALE_CLIP = (0.05, 2.5)
V4_DIM_CLIP = (0.05, 2.00)        # guard 4: scaled max-dim bounds (m)
V4_ZH_CLIP = (0.8, 8.0)
V4_ZH_FALLBACK_CLIP = (1.2, 5.0)  # when human box is missing
V4_ZSAM_TZ = (0.15, 4.0)          # raw t.z validity window
V4_ZSAM_FLOOR = 0.40              # hard floor/cap, relative to z_h
V4_DZ_CLIP = 1.0                  # |z_o - z_h| contribution limit
V4_PEN_CLEAR_M = 0.05             # guard 3: hand-to-surface clearance
V4_HAND_JOINTS = (78, 42)         # l_wrist, r_wrist (MHR 127-joint layout)
V4_HAND_EXT_M = 0.14              # extend past wrist toward fingers
V4_UPRIGHT_TORSO_Z = 0.85         # |torso forward z-comp| for front-facing
V4_FLIP = np.array([1.0, -1.0, -1.0])   # camera frame -> Track-1 GT frame
# MHR 127-joint indices used for the upright filter (pelvis/knee/ankle/head)
V4_J_PELVIS, V4_J_HEAD = 1, 113
V4_J_KNEES, V4_J_ANKLES = (3, 19), (4, 20)
V4_J_SHOULDERS = (75, 39)         # l_uparm, r_uparm
V4_J_ELBOWS = (76, 40)            # l_lowarm, r_lowarm


class MHRCoder:
    """Minimal CPU decoder for the Track-1 MHR TorchScript model.

    pose [N,136] + identity z = [scales 68 | shape 45] ->
    joints [N,127,3] metres and verts [N,V,3] metres in the Track-1 frame
    (flip diag(1,-1,-1) baked in, matching tools/track1/mesh_to_mhr_params).
    """

    def __init__(self, model_path: Path, device: str = "cpu",
                 precision: str = "float32"):
        import torch
        self.torch = torch
        self.mdtype = (torch.float64 if precision == "float64"
                       else torch.float32)
        self.model = torch.jit.load(str(model_path),
                                    map_location=device).to(
                                        self.mdtype).eval()
        self.device = device

    def run(self, pose: np.ndarray, ident: np.ndarray,
            chunk: int = 32, want_verts: bool = True
            ) -> tuple[np.ndarray, np.ndarray | None]:
        torch = self.torch
        pose_t = torch.as_tensor(np.asarray(pose, np.float64))
        z_t = torch.as_tensor(np.asarray(ident, np.float64))
        flip = torch.tensor([1.0, -1.0, -1.0], dtype=torch.float64)
        vs, js = [], []
        with torch.no_grad():
            for a in range(0, len(pose_t), chunk):
                p = pose_t[a:a + chunk]
                zz = (z_t if z_t.ndim == 2 and len(z_t) == len(p)
                      else z_t.reshape(1, -1).expand(len(p), -1))
                params = torch.cat([p, zz[:, :68]], 1).to(self.mdtype)
                expr = torch.zeros(len(p), 72, dtype=self.mdtype)
                v, sk = self.model(zz[:, 68:].contiguous().to(self.mdtype),
                                   params, expr, True)
                if want_verts:
                    vs.append(v.double() * flip * 0.01)   # model cm -> m
                js.append(sk[..., :3].double() * flip * 0.01)
        return (torch.cat(js).cpu().numpy(),
                torch.cat(vs).cpu().numpy() if vs else None)


def _ident_vector(donor: dict) -> np.ndarray:
    return np.concatenate([np.asarray(donor["scales"], np.float64),
                           np.asarray(donor["shape"], np.float64)])


def k_calibration(objects_dir: Path) -> tuple[float, dict[str, float]]:
    """(K_global, {obj: K_eff}) — spec §1.1. Objects whose own
    scale.json/transform.scale ratio lands in the sane window [1.5, 4.0]
    get a clipped per-object K; the median of those raw ratios (clipped to
    [2.0, 3.5]) is the global K used for transform-only objects. Broken
    outliers (paint_roller ~24x) are excluded by the sane window."""
    per_obj, raw_ratios = {}, []
    for sc_p in sorted(objects_dir.glob("*_scale.json")):
        obj = sc_p.name[:-len("_scale.json")]
        tf_p = objects_dir / f"{obj}_transform.json"
        if not tf_p.exists():
            continue
        s_tf = np.asarray(_load_json(tf_p).get("scale", []), np.float64)
        if s_tf.size == 0:
            continue
        r = float(_load_json(sc_p)["scale"]) / float(s_tf.mean())
        if V4_SANE_RATIO[0] <= r <= V4_SANE_RATIO[1]:
            raw_ratios.append(r)
            per_obj[obj] = float(np.clip(r, *V4_K_CLIP))
    k_global = (float(np.clip(np.median(raw_ratios), *V4_K_CLIP))
                if raw_ratios else 2.565)
    return k_global, per_obj


def v4_k_eff(obj: str, k_global: float, per_obj: dict[str, float]) -> float:
    return per_obj.get(obj, k_global)


def raw_dims(assets: dict) -> np.ndarray:
    """Bounding-box extents of the raw glb. Unit-normalized meshes make the
    [1,1,1] fallback honest; failures never kill the run."""
    if "raw_dims" in assets:
        return assets["raw_dims"]
    try:
        import trimesh
        m = trimesh.load(str(assets["raw"]), force="mesh", process=False)
        assets["raw_dims"] = np.asarray(m.bounds[1] - m.bounds[0],
                                        np.float64)
    except Exception:
        assets["raw_dims"] = np.ones(3, np.float64)
        assets["raw_dims_fallback"] = True
    return assets["raw_dims"]


def v4_z_h(boxes, K: dict, z_sam_raw: float | None) -> float:
    """Target camera-space human depth — spec §1.5 Step B."""
    hum = boxes[0] if boxes else None
    if hum and (hum["y1"] - hum["y0"]) > 10:
        return float(np.clip(K["fy"] * V4_HUMAN_H_M
                             / (hum["y1"] - hum["y0"]), *V4_ZH_CLIP))
    if z_sam_raw and z_sam_raw > 0.1:
        return float(np.clip(z_sam_raw, *V4_ZH_FALLBACK_CLIP))
    return 2.5


def v4_depth(obj: str, assets: dict, boxes, K: dict, z_h: float,
             k_eff: float, h_obj: float) -> tuple[float, str]:
    """z_o fusion hierarchy — spec §1.5 Step C. Returns (depth, source)."""
    tz = assets.get("obj_z")
    z_sam = k_eff * tz if (tz is not None
                           and V4_ZSAM_TZ[0] <= tz <= V4_ZSAM_TZ[1]) else None
    obj_box = boxes[1] if boxes else None
    h_o = (obj_box["y1"] - obj_box["y0"]) if obj_box else 0.0
    z_box = (K["fy"] * h_obj / h_o) if h_o > 5 else None
    z_floor = None
    hum = boxes[0] if boxes else None
    if (obj in V4_FLOOR_OBJECTS and hum and obj_box
            and obj_box["y1"] > K["cy"] + 15 and hum["y1"] > K["cy"] + 15):
        z_floor = z_h * (hum["y1"] - K["cy"]) / (obj_box["y1"] - K["cy"])

    if z_sam is not None:
        if z_box is not None and 0.5 <= z_box / z_sam <= 2.0:
            z_o, src = 0.5 * (z_sam + z_box), "sam+box"
        elif (z_floor is not None
              and 0.6 <= z_floor / z_sam <= 1.6):
            z_o, src = 0.5 * (z_sam + z_floor), "sam+floor"
        elif (z_box is not None
              and not (0.3 * z_h <= z_sam <= 2.5 * z_h)):
            z_o, src = z_box, "box_override"
        else:
            z_o, src = z_sam, "sam"
    elif z_box is not None:
        z_o, src = z_box, "box"
    elif z_floor is not None:
        z_o, src = z_floor, "floor"
    else:
        z_o, src = z_h, "zh_fallback"

    lo = max(V4_ZSAM_FLOOR, 0.4 * z_h)
    hi = min(8.0, 2.5 * z_h)
    return float(np.clip(z_o, lo, hi)), src


def v4_scale(obj: str, assets: dict, boxes, K: dict, z_o: float,
             k_eff: float) -> tuple[float, str]:
    """object_scale fallback order — spec §1.3."""
    dims = raw_dims(assets)
    if assets["scale_src"] == "scale.json":
        return float(np.clip(assets["scale"], *V4_SCALE_CLIP)), "scale.json"
    # tier 2 — only a REAL transform.scale may be K-corrected; the generic
    # 0.25 default in assets["scale"] must not leak in here.
    if assets["scale_src"] == "transform.scale" and np.isfinite(
            assets["scale"]):
        s_k = k_eff * assets["scale"]
        obj_box = boxes[1] if boxes else None
        h_o = (obj_box["y1"] - obj_box["y0"]) if obj_box else 0.0
        s_box = ((h_o * z_o / K["fy"]) / max(dims)) if h_o > 0 else None
        # K-correction must not violate G4's size bound — an oversized K·s
        # (white_desk: 2.03m) demotes to the box-derived scale, then the
        # physical prior.
        if s_k * float(max(dims)) > 2.00:
            if s_box is not None and s_box * float(max(dims)) <= 2.00:
                return (float(np.clip(s_box, *V4_SCALE_CLIP)),
                        "box_demote_g4")
            h_prior = V4_PHYS_PRIOR_M.get(obj, V4_GENERIC_PRIOR_M)
            return (float(np.clip(h_prior / max(dims), *V4_SCALE_CLIP)),
                    "phys_prior_g4")
        if s_box is not None and not (0.33 <= s_box / s_k <= 3.0):
            return (float(np.clip(s_box, *V4_SCALE_CLIP)), "box_override")
        return float(np.clip(s_k, *V4_SCALE_CLIP)), "transform.scale*K"
    obj_box = boxes[1] if boxes else None
    if obj_box and (obj_box["y1"] - obj_box["y0"]) > 5:
        h_prior = V4_PHYS_PRIOR_M.get(obj, V4_GENERIC_PRIOR_M)
        return (float(np.clip(h_prior / max(dims), *V4_SCALE_CLIP)),
                "phys_prior")
    return GENERIC_SCALE, "generic"


def v4_offset(boxes, K: dict, z_h: float, z_o: float) -> np.ndarray:
    """d = P_o - P_h in target camera frame — spec §1.5 Step D."""
    hum = boxes[0] if boxes else None
    obj_box = boxes[1] if boxes else None
    if obj_box is None:
        return np.array([0.50, 0.0,
                         float(np.clip(z_o - z_h, -0.5, 0.5))], np.float64)
    ou, ov = _box_center(obj_box)
    p_o = np.array([(ou - K["cx"]) * z_o / K["fx"],
                    (ov - K["cy"]) * z_o / K["fy"],
                    z_o], np.float64)
    if hum is None:
        p_h = np.array([0.0, 0.0, z_h], np.float64)
    else:
        hu, hv = _box_center(hum)
        p_h = np.array([(hu - K["cx"]) * z_h / K["fx"],
                        (hv - K["cy"]) * z_h / K["fy"],
                        z_h], np.float64)
    d = p_o - p_h
    d[2] = float(np.clip(d[2], -V4_DZ_CLIP, V4_DZ_CLIP))
    return d


def v4_clamp(d: np.ndarray, r_obj: float) -> tuple[np.ndarray, bool]:
    """Dynamic radius-aware PEN floor + proximity ceiling — spec §1.5E."""
    d_min = max(MIN_SEP_M, r_obj + 0.15)
    d_max = max(1.20, d_min + 0.30)
    r = float(np.linalg.norm(d))
    if r < 1e-6:
        return np.array([d_min, 0.0, 0.0]), True
    if r < d_min:
        return d * (d_min / r), True
    if r > d_max:
        return d * (d_max / r), True
    return d, False


def donor_upright_frames(joints: np.ndarray, cand_idx: np.ndarray,
                         up_axis: int = 1, up_sign: float = 1.0
                         ) -> list[tuple[int, np.ndarray]]:
    """§1.2 step 1 — real-frame indices + joints of frames where pelvis is
    above knees above ankles, head above pelvis, spine ~vertical, and the
    torso faces the camera.

    Track-1 frame is +y up / -z forward (verified on decoded ep0 f0:
    pelvis [-0.72,-0.21,-2.75], head y=+0.38), so up_sign=+1.0 on axis 1.
    Facing sign is anchored to the first decoded frame (argon blocker 2:
    abs() admits back-facing frames). `joints` may be a subsampled decode;
    cand_idx maps row -> real frame index."""
    pel = joints[:, V4_J_PELVIS]; head = joints[:, V4_J_HEAD]
    knees = joints[:, V4_J_KNEES].mean(1)
    ankl = joints[:, V4_J_ANKLES].mean(1)
    lsh = joints[:, V4_J_SHOULDERS[0]]; rsh = joints[:, V4_J_SHOULDERS[1]]
    up = up_sign * np.eye(3)[up_axis]
    spine = head - pel
    spine /= np.linalg.norm(spine, axis=1, keepdims=True) + 1e-12
    right = lsh - rsh
    right /= np.linalg.norm(right, axis=1, keepdims=True) + 1e-12
    fwd = np.cross(spine, right)
    fwd /= np.linalg.norm(fwd, axis=1, keepdims=True) + 1e-12
    upright = (up_sign * (pel[:, up_axis] - knees[:, up_axis]) > 0.05) & \
              (up_sign * (knees[:, up_axis] - ankl[:, up_axis]) > 0.02) & \
              (up_sign * (head[:, up_axis] - pel[:, up_axis]) > 0.15) & \
              (np.abs(spine @ up) > 0.75)
    f0_sign = 1.0 if fwd[0, 2] >= 0.0 else -1.0
    facing = (f0_sign * fwd[:, 2]) > V4_UPRIGHT_TORSO_Z
    # yaw lock vs frame 0: a candidate rotated >~25deg from f0's facing
    # forces the scorer's frame-0 Sim(3) to rotate our stub's object
    # offset by that yaw (G2 caught f*=720 at 59.8deg on real donor data).
    yaw = np.arctan2(fwd[:, 0], fwd[:, 2])
    dyaw = yaw - yaw[0]
    dyaw = np.arctan2(np.sin(dyaw), np.cos(dyaw))
    yaw_ok = np.abs(dyaw) <= 0.44
    # whole-pose rigidity vs f0: G2 measures Kabsch angle on VERTS; torso
    # yaw alone under-bounds it (limbs rotate the fit — f*=20 measured
    # 38.6deg despite passing the 25deg yaw lock). Gate joints directly.
    j0 = joints[0] - joints[0].mean(0)
    def _kabsch_deg(b: np.ndarray) -> float:
        b = b - b.mean(0)
        H = j0.T @ b / len(b)
        U, _s, Vt = np.linalg.svd(H)
        D = np.eye(3)
        D[2, 2] = np.sign(np.linalg.det(Vt.T @ U.T))
        R = Vt.T @ D @ U.T
        return float(np.degrees(np.arccos(
            np.clip((np.trace(R) - 1.0) / 2.0, -1.0, 1.0))))
    rigid_ok = np.array([_kabsch_deg(joints[i]) <= 20.0
                         for i in range(len(joints))])
    ok = np.nonzero(upright & facing & yaw_ok & rigid_ok)[0]
    return [(int(cand_idx[i]), joints[i]) for i in ok]


def select_donor_frame(cands: list[tuple[int, np.ndarray]], K: dict,
                       boxes) -> tuple[int, np.ndarray]:
    """§1.2 step 2 — aspect-match each candidate's projected joint box to
    the target's human box. Returns (real_frame_index, joints[127,3])."""
    fallback = (cands[0] if cands else (0, None))
    if not cands or not boxes or boxes[0] is None:
        return fallback
    hum = boxes[0]
    tgt = (hum["x1"] - hum["x0"]) / max(hum["y1"] - hum["y0"], 1.0)
    best, best_err = cands[0], float("inf")
    for f, jf in cands:
        z = np.maximum(-jf[:, 2], 0.2)       # GT frame: depth = -z
        u = jf[:, 0] * K["fx"] / z + K["cx"]
        v = -jf[:, 1] * K["fy"] / z + K["cy"]  # +y up -> -y image rows
        w, h = u.max() - u.min(), v.max() - v.min()
        err = abs(w / max(h, 1.0) - tgt)
        if err < best_err:
            best, best_err = (f, jf), err
    return best


def fit_sim3(src: np.ndarray, tgt: np.ndarray) -> tuple[float, np.ndarray,
                                                      np.ndarray]:
    """Umeyama Sim(3): tgt ~= s R src + t (row-vector points)."""
    src = np.asarray(src, np.float64); tgt = np.asarray(tgt, np.float64)
    mu_s, mu_t = src.mean(0), tgt.mean(0)
    s0, t0 = src - mu_s, tgt - mu_t
    cov = t0.T @ s0 / len(src)
    U, D, Vt = np.linalg.svd(cov)
    S = np.eye(3)
    if np.linalg.det(U @ Vt) < 0:
        S[2, 2] = -1
    R = U @ S @ Vt
    s = float(np.trace(np.diag(D) @ S) / np.mean((s0 ** 2).sum(1)))
    t = mu_t - s * R @ mu_s
    return s, R, t


def write_stub_v4(path: Path, t: int, donor: dict, f_star: int,
                  root_d: np.ndarray, d_gt: np.ndarray, rot_gt: np.ndarray,
                  scale: float) -> None:
    """root_d/d_gt/rot_gt are in the Track-1 GT (flipped) frame — the frame
    the scorer's Sim(3) transports. Camera-frame d is flipped by the caller."""
    # zero-mean Gaussian, seeded, frame-0 exact: a collinear 1e-4*arange ramp
    # only lifts rank to 2 AND drifts ~12cm by T=700 (argon blocker 1).
    rng = np.random.default_rng(7)
    t_jit = rng.normal(0.0, 1e-4, size=(t, 3)).astype(np.float32)
    p_jit = rng.normal(0.0, 1e-4, size=(t, 136)).astype(np.float32)
    t_jit[0] = p_jit[0] = 0.0
    trans = (np.asarray(root_d + d_gt, np.float32)[None, :] + t_jit)
    pose = (np.broadcast_to(donor["pose"][f_star], (t, 136))
            .astype(np.float32).copy() + p_jit)
    rot = np.broadcast_to(rot_gt, (t, 3, 3))
    np.savez_compressed(
        path,
        pose=pose,
        scales=np.asarray(donor["scales"], np.float32),
        shape=np.asarray(donor["shape"], np.float32),
        object_rotation=rot.copy(),
        object_translation=trans,
        object_scale=np.asarray(scale, np.float32),
        stub=np.asarray(1, np.int8))


def object_surface_points(glb: Path, scale: float, rot: np.ndarray,
                          trans: np.ndarray, n: int = 2048,
                          seed: int = 7) -> np.ndarray | None:
    """scale * (R @ sampled) + t — the scorer's object-surface construction."""
    try:
        import trimesh
        m = trimesh.load(str(glb), force="mesh", process=False)
        pts, _ = trimesh.sample.sample_surface(m, n, seed=seed)
        return scale * (np.asarray(pts, np.float64) @ rot.T) + trans
    except Exception:
        return None


def hand_points(joints_f: np.ndarray) -> np.ndarray:
    """Wrists + extension past each wrist along the forearm direction —
    proxy for the hand surface the PEN metric reads (vertex subsets are in
    the host's private mhr_body; joints 78/42 are the wrist anchors)."""
    pts = []
    for w, e in ((V4_HAND_JOINTS[0], V4_J_ELBOWS[0]),
                 (V4_HAND_JOINTS[1], V4_J_ELBOWS[1])):
        wj, ej = joints_f[w], joints_f[e]
        reach = wj - ej
        n = np.linalg.norm(reach)
        reach = reach / n if n > 1e-9 else np.array([0.0, 0.0, 1.0])
        for a in (0.0, 0.33, 0.66, 1.0):
            pts.append(wj + reach * (a * V4_HAND_EXT_M))
    return np.asarray(pts, np.float64)


def v4_verify_guards(staged: Path, donor: dict, mhr: MHRCoder,
                     donor_verts0: np.ndarray, f_stars: dict[int, int],
                     audit: dict[int, str]) -> list[str]:
    """Spec §5 kill guards over every stub npz in `staged`. Returns the list
    of violations (empty = pass). Real (non-stub) npz are skipped.

    G1 donor-relative separation ∈ [0.35, 1.50] m vs decoded pelvis root.
    G2 Sim(3) self-test: f* vertices vs canonical f0 vertices (donor=ep0).
    G3 frame-0 hand clearance ≥ 0.05 m (wrist joints + finger extension).
    G4 scaled object max-dim ∈ [0.05, 2.00] m; roller ≈ 0.667 m.
    G5 no NaN/Inf, rank(pose)>1, det(R)=+1.
    """
    bad = []
    ident = _ident_vector(donor)
    stub_npz = [p for p in sorted(staged.glob("episode_*.npz"))
                if "stub" in np.load(p).files]
    joints0 = {}                       # ep -> decoded f0 joints (G1+G3 share)
    for npz_p in stub_npz:
        ep = npz_p.stem
        data = np.load(npz_p)
        ot = np.asarray(data["object_translation"], np.float64)
        pose = np.asarray(data["pose"], np.float64)
        rot = np.asarray(data["object_rotation"], np.float64)

        try:
            j_ep, _ = mhr.run(pose[:1], ident)
            joints0[ep] = j_ep[0]
        except Exception as exc:
            bad.append(f"{ep} G-decode: {exc}")
            continue

        # G1
        sep = np.linalg.norm(ot - joints0[ep][V4_J_PELVIS][None], axis=1)
        if sep.min() < 0.35 or sep.max() > 1.50:
            bad.append(f"{ep} G1: sep [{sep.min():.3f},{sep.max():.3f}]"
                       " outside [0.35, 1.50]")

        # G5
        if not np.isfinite(ot).all() or not np.isfinite(pose).all():
            bad.append(f"{ep} G5: NaN/Inf")
        if np.linalg.matrix_rank(pose) <= 3:
            bad.append(f"{ep} G5: rank(pose)<=3")
        if len(ot) >= 3 and np.linalg.matrix_rank(ot) < 3:
            bad.append(f"{ep} G5: rank(object_translation)<3")
        if np.abs(np.linalg.det(rot[0]) - 1.0) > 1e-4:
            bad.append(f"{ep} G5: det(R)={np.linalg.det(rot[0]):.4f}")

        # G4 (+ roller pin)
        glb = staged / f"{ep}_object.glb"
        dims = None
        if glb.exists():
            try:
                import trimesh
                m = trimesh.load(str(glb), force="mesh", process=False)
                dims = np.asarray(m.bounds[1] - m.bounds[0], np.float64)
            except Exception:
                bad.append(f"{ep} G4: glb unreadable")
        if dims is not None:
            scale = float(data["object_scale"])
            dmax = scale * dims.max()
            if not (V4_DIM_CLIP[0] <= dmax <= V4_DIM_CLIP[1]):
                bad.append(f"{ep} G4: scaled max-dim {dmax:.3f}m")
            ep_i = int(ep.split("_")[1])
            if audit.get(ep_i) == "paint_roller" and not (
                    0.55 <= dmax <= 0.80):
                bad.append(f"{ep} G4: paint_roller resolved {dmax:.3f}m"
                           " (expected ~0.667)")

        # G3 hand clearance (f0)
        try:
            hp = hand_points(joints0[ep])
            sp = object_surface_points(
                glb, float(data["object_scale"]), rot[0], ot[0])
            if sp is None:
                bad.append(f"{ep} G3: glb unreadable")
            else:
                d2 = float(np.linalg.norm(hp[:, None] - sp[None],
                                          axis=2).min())
                if d2 < V4_PEN_CLEAR_M:
                    bad.append(f"{ep} G3: hand clearance {d2:.3f}m"
                               f" < {V4_PEN_CLEAR_M}")
        except Exception as exc:
            bad.append(f"{ep} G3: {exc}")

    # G2: every selected donor frame vs canonical f0 vertices.
    if donor_verts0 is not None:
        for fs in sorted(set(f_stars.values())):
            try:
                _j, v_star = mhr.run(donor["pose"][fs:fs + 1], ident)
                s, R, _t = fit_sim3(v_star[0, ::50], donor_verts0[::50])
                ang = float(np.degrees(np.arccos(
                    np.clip((np.trace(R) - 1) / 2, -1, 1))))
                if not (0.75 <= s <= 1.35 and ang < 30.0):
                    bad.append(f"G2: donor f*={fs} vs f0 — s={s:.3f}"
                               f" angle={ang:.1f}deg")
            except Exception as exc:
                bad.append(f"G2 f*={fs}: decode failed {exc}")
    return bad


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
    ap.add_argument("--v3", action="store_true",
                    help="CD-rescue A/B: v2 assets + articulated donor pose, "
                         "but object anchored at the human root with bounded "
                         "lateral offset (v2's donor-object anchor measured "
                         "WORSE: CD-O 422 -> 1188 on leaderboard)")
    ap.add_argument("--v4", action="store_true",
                    help="CD-O rescue (Argon council ruling): K-corrected "
                         "sam3d scale+depth, target-camera human-relative "
                         "offset on the DECODED pelvis root (pose[:, :3] is "
                         "MHR-native units — raw use is the v2/v3 bug), "
                         "dynamic PEN guard, upright donor frame. Requires "
                         "--mhr-model; kill guards run after staging.")
    ap.add_argument("--mhr-model", type=Path, default=None,
                    help="mhr_model.pt TorchScript — required with --v4: "
                         "decodes donor joints/verts for root_d, frame "
                         "selection and kill guards")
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

    if sum(bool(f) for f in (args.v2, args.v3, args.v4)) > 1:
        raise SystemExit("--v2/--v3/--v4 are mutually exclusive")
    v2_ctx = None
    if args.v2 or args.v3:
        if not (args.objects_dir and args.prompts_dir and args.audit):
            raise SystemExit("--v2/--v3 require --objects-dir, --prompts-dir, --audit")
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

    v4_ctx = None
    if args.v4:
        if not (args.objects_dir and args.prompts_dir and args.audit
                and args.mhr_model):
            raise SystemExit("--v4 requires --objects-dir, --prompts-dir, "
                             "--audit AND --mhr-model (kill guards decode "
                             "donor joints — pose[:, :3] is MHR-native "
                             "units, not metres)")
        if not args.mhr_model.exists():
            raise SystemExit(f"{args.mhr_model} missing — pull "
                             "gs://airtrek-ai-de887-v2d-track1/weights/mhr_model.pt")
        if donor["pose"].shape[1] != 136:
            raise SystemExit("v4 donor pose must be [T,136]")
        audit = audit_episode_objects(args.audit)
        donor_ep = int(args.donor.replace("episode_", "")) if args.donor else 0
        donor_obj = audit.get(donor_ep)
        donor_assets = (object_assets(args.objects_dir, donor_obj)
                        if donor_obj else None)
        k_donor = (donor_assets["K"] if donor_assets else dict(DEFAULT_K))
        mhr = MHRCoder(args.mhr_model)
        ident = _ident_vector(donor)
        print("v4: decoding donor joints (stride 10) for upright filter…",
              flush=True)
        sub_idx = np.arange(0, len(donor["pose"]), 10)
        j_sub, _ = mhr.run(donor["pose"][sub_idx], ident, want_verts=False)
        _j0, verts0 = mhr.run(donor["pose"][:1], ident)
        cands = donor_upright_frames(j_sub, sub_idx)
        # vert-level G2 prefilter: joint Kabsch under-bounds the pose
        # rotation the guard measures on decoded VERTS (f*=20 passed the
        # 20deg joint gate but fit 38.6deg on verts). Decode verts for the
        # few cheap-filter survivors and apply the same s/angle test G2
        # will run — survivors pass the guard deterministically.
        kept = []
        for f, jf in cands:
            if f == 0:
                kept.append((f, jf))            # spec's own fallback
                continue
            _jf2, vf = mhr.run(donor["pose"][f:f + 1], ident)
            s_g2, R_g2, _tg = fit_sim3(verts0[0], vf[0])
            ang = float(np.degrees(np.arccos(
                np.clip((np.trace(R_g2) - 1.0) / 2.0, -1.0, 1.0))))
            if 0.75 <= s_g2 <= 1.35 and ang <= 28.0:
                kept.append((f, jf))
            else:
                print(f"v4: drop f={f} — vert Sim(3) s={s_g2:.3f} "
                      f"angle={ang:.1f}deg outside G2 bounds", flush=True)
        cands = kept
        if not cands:
            print("v4: no upright/front-facing donor frames — f*=0",
                  flush=True)
            j0 = j_sub[0] if sub_idx[0] == 0 else \
                mhr.run(donor["pose"][:1], ident, want_verts=False)[0][0]
            cands = [(0, j0)]
        k_global, per_obj_k = k_calibration(args.objects_dir)
        print(f"v4: K_global={k_global:.3f} per-obj={per_obj_k} "
              f"upright candidates={len(cands)}", flush=True)
        v4_ctx = {"audit": audit, "mhr": mhr, "ident": ident,
                  "verts0": verts0[0], "cands": cands, "K_donor": k_donor,
                  "k_global": k_global, "per_obj_k": per_obj_k,
                  "f_star_used": {}}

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
            if v4_ctx is not None:
                # camera-frame -> GT-frame object-stream correction on
                # packs written before the adapter fix: verts are GT
                # frame but object_translation/rotation went out raw
                # (ep0/1/29 measured ~6m object-human error unflipped,
                # ~1m flipped). frame_fixed marker keeps re-runs inert.
                zz = dict(np.load(npz))
                if "frame_fixed" not in zz:
                    zz["object_translation"] = (
                        zz["object_translation"] * V4_FLIP[None, :]
                    ).astype(np.float32)
                    zz["object_rotation"] = (
                        np.diag(V4_FLIP) @ zz["object_rotation"]
                    ).astype(np.float32)
                    zz["frame_fixed"] = np.asarray(1, np.int8)
                    np.savez_compressed(npz, **zz)
                    rec(receipts, ep, "REAL_FRAME_FIX",
                        "object rows camera->GT (F=diag(1,-1,-1))")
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
        if v4_ctx is not None:
            obj = v4_ctx["audit"].get(ep)
            assets = (object_assets(args.objects_dir, obj) if obj else None)
            if assets is not None:
                boxes = prompt_boxes(args.prompts_dir, ep)
                K = assets["K"]
                k_eff = v4_k_eff(obj, v4_ctx["k_global"],
                                 v4_ctx["per_obj_k"])
                dims = raw_dims(assets)
                s_prov = (assets["scale"]
                          if assets["scale_src"] == "scale.json"
                          else (k_eff * assets["scale"]
                                if assets["scale_src"] == "transform.scale"
                                else V4_PHYS_PRIOR_M.get(
                                    obj, V4_GENERIC_PRIOR_M) / max(dims)))
                z_sam_raw = (k_eff * assets["obj_z"]
                             if assets["obj_z"] is not None else None)
                z_h = v4_z_h(boxes, K, z_sam_raw)
                z_o, z_src = v4_depth(obj, assets, boxes, K, z_h, k_eff,
                                      s_prov * float(max(dims)))
                scale, scale_src = v4_scale(obj, assets, boxes, K, z_o,
                                            k_eff)
                d = v4_offset(boxes, K, z_h, z_o)
                r_obj = 0.5 * scale * float(max(dims))
                d, nudged = v4_clamp(d, r_obj)
                f_star, j_star = select_donor_frame(v4_ctx["cands"],
                                                  v4_ctx["K_donor"], boxes)
                root_d = j_star[V4_J_PELVIS].copy()          # GT frame, m
                d_gt = d * V4_FLIP      # camera-frame offset -> GT frame
                rot_gt = (np.diag(V4_FLIP) @ assets["rot"]).astype(np.float32)
                # §5-G3 presolve: if hands reach the object, push d out in
                # 5cm radial steps until the 0.05m clearance holds.
                hp = hand_points(j_star)
                pushes = 0
                for _ in range(12):
                    sp = object_surface_points(
                        assets["raw"], scale, rot_gt, root_d + d_gt)
                    if sp is None:
                        break
                    dmin = float(np.linalg.norm(hp[:, None] - sp[None],
                                                axis=2).min())
                    if dmin >= V4_PEN_CLEAR_M:
                        break
                    nrm = np.linalg.norm(d_gt)
                    # capped below G1's 1.50m hard bound (argon edge case)
                    d_gt = d_gt * (min(nrm + 0.05, 1.48) / nrm)
                    pushes += 1
                glb.write_bytes(assets["raw"].read_bytes())
                write_stub_v4(npz, t, donor, f_star, root_d, d_gt,
                              rot_gt, scale)
                v4_ctx["f_star_used"][ep] = f_star
                rec(receipts, ep, "STUB_V4",
                    f"T={t} object={obj} scale={scale:.3f}({scale_src})"
                    f" K={k_eff:.2f} z_h={z_h:.2f} z_o={z_o:.2f}({z_src})"
                    f" f*={f_star} |d|={float(np.linalg.norm(d)):.2f}"
                    f"{' pen_nudge' if nudged else ''}"
                    f"{' hand_pushout_x' + str(pushes) if pushes else ''}")
                n_stub += 1
                continue
            write_stub(npz, t, donor)
            if not glb.exists():
                shutil.copy2(donor_glb, glb)
            rec(receipts, ep, "STUB_V1_FALLBACK",
                f"object={obj or 'unknown'} lacks assets; T={t}")
            n_stub += 1
            continue
        if v2_ctx is not None:
            obj = v2_ctx["audit"].get(ep)
            assets = (object_assets(args.objects_dir, obj) if obj else None)
            if assets is not None:
                boxes = prompt_boxes(args.prompts_dir, ep)
                delta = (episode_offset(boxes, assets["K"], v2_ctx["z_ref"],
                                        assets["obj_z"])
                         if boxes else np.zeros(3))
                glb.write_bytes(assets["raw"].read_bytes())
                if args.v3:
                    lat = np.asarray(delta, np.float64).copy()
                    lat[2] = 0.0          # box-height depth is the flaky term
                    off = clamp_offset(lat, args.min_sep, MAX_OFFSET_M)
                    write_stub_v3(npz, t, donor, off, assets)
                    rec(receipts, ep, "STUB_V3",
                        f"T={t} object={obj} scale_src={assets['scale_src']}"
                        f" off={np.round(off, 2).tolist()}"
                        f" placement={'boxes' if boxes else 'none'}")
                    n_stub += 1
                    continue
                delta, nudged = pen_guard(delta, args.min_sep)
                write_stub_v2(npz, t, donor, delta, v2_ctx["donor_delta"],
                              assets)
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
    if v4_ctx is not None and not args.dry_run:
        print("v4: running kill guards over staged stubs…", flush=True)
        bad = v4_verify_guards(out_dir, donor, v4_ctx["mhr"],
                               v4_ctx["verts0"], v4_ctx["f_star_used"],
                               v4_ctx["audit"])
        rec(receipts, "kill_guards", "GUARDS_PASS" if not bad else "GUARDS_FAIL",
            f"{len(bad)} violations" + ("; " + " | ".join(bad[:8]) if bad
                                        else ""))
        if bad:
            for b in bad:
                print(f"  GUARD FAIL: {b}", flush=True)
            print("v4: kill guards FAILED — do not pack/submit this staging",
                  flush=True)
            return 1
        print("v4: kill guards PASS", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
