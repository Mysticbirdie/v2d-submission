#!/usr/bin/env python3
"""Track-1 pack adapter — CARI4D refined.pth -> packer episode npz contract.

The kit packer (tools/pack_reconstruction.py track1) expects, per episode:

    episode_000003.npz  ->  pose[T,136] (mhr_model_params[:, :136]: root trans,
                            root euler rot, body pose), scales[68]
                            (mhr_model_params[:, 136:204]), shape[45],
                            object_rotation[T,3,3], object_translation[T,3],
                            object_scale()
    episode_000003_object.{glb,obj,ply,stl,off}

refined.pth holds the post-optimization bundle: decomposed MHR params under
"pr" (mhr_trans, mhr_global_rot6d, mhr_body_pose_cont, mhr_hand, mhr_shape,
mhr_scale, mhr_face) plus the object pose pr["pose_abs"] [T,4,4]. There is no
canonical mhr_model_params array inside, so rather than hand-assemble the
204-vector we go through vertices: a child process running with the kit's
cari4d lib on PYTHONPATH decodes MHR vertices from the refined parameters,
converts them to the Track-1 frame (metres, y/z unflipped), and the kit's
audited LM fitter (tools/track1/mesh_to_mhr_params.py) re-emits the exact
npz parameterization. Per-frame vertex-error values are written into the
receipts JSONL so the fit quality is auditable.

Human params come from refined.pth (post-optimization); the object mesh is the
foundationpose-autoscaled export/*/object_mesh/output_aligned.glb written by
the same pipeline run.

Usage (GPU host; the decode/fit children need torch + the kit's cari4d env):

    python track1_pack_episodes.py \
        --results-root /root/track1_out --episodes-dir /root/track1_pack \
        --weights /root/v2d_weights --kit /root/v2d_kit --device cuda

Env overrides: TRACK1_OUT / TRACK1_PACK / V2D_WEIGHTS / V2D_KIT.
--dry-run decodes each bundle and reports the schema; it skips the LM fit
and artifact writes.
"""
import argparse
import json
import os
import pickle
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

OUT = os.environ.get("TRACK1_OUT", "/root/track1_out")
PACK = os.environ.get("TRACK1_PACK", "/root/track1_pack")
WEIGHTS = os.environ.get("V2D_WEIGHTS", "/root/v2d_weights")
KIT = os.environ.get("V2D_KIT", "/root/v2d_kit")

MHR_PARAM_KEYS = ("mhr_global_rot6d", "mhr_trans", "mhr_body_pose_cont",
                  "mhr_hand", "mhr_shape", "mhr_scale", "mhr_face")
POSE_ABS_RTOL = 1e-4          # per-frame object scale drift tolerance
EP_RE = "episode_"
PACKER_VERSION = 2            # v2: provenance + npz bridge

# provenance tiers — Argon storm adjudication 2026-10-23, shared schema with
# Lane-B (object-side fp coast = coasted_high_conf). Integer codes ride in
# npz as frame_provenance[T]; names ride as provenance_tier_names.
PROV_OBSERVED = 0
PROV_COASTED = 1              # coasted_high_conf   (<=15f coast)
PROV_BRIDGED = 2              # bridged_low_conf    (interior bridge)
PROV_TAIL = 3                 # unrecoverable_tail  (zero-order hold)
PROV_PAD = 4                  # padded_outside_crop (crop remap fill rows)
PROV_TIER_NAMES = ["observed", "coasted_high_conf", "bridged_low_conf",
                   "unrecoverable_tail", "padded_outside_crop"]
_TIER_CODE = {n: i for i, n in enumerate(PROV_TIER_NAMES)}


def _mat_to_quat(R: np.ndarray) -> np.ndarray:
    """R[...,3,3] -> quat[...,4] (w,x,y,z). Shepperd's method, branch-free
    per-matrix selection; input must be proper rotations."""
    R = np.asarray(R, dtype=np.float64)
    q = np.empty(R.shape[:-2] + (4,), dtype=np.float64)
    for i in np.ndindex(R.shape[:-2]):
        r = R[i]
        t = np.trace(r)
        if t > 0:
            s = 0.5 / np.sqrt(t + 1.0)
            q[i] = [0.25 / s, (r[2, 1] - r[1, 2]) * s,
                    (r[0, 2] - r[2, 0]) * s, (r[1, 0] - r[0, 1]) * s]
        else:
            k = int(np.argmax([r[0, 0], r[1, 1], r[2, 2]]))
            if k == 0:
                s = 2 * np.sqrt(1 + r[0, 0] - r[1, 1] - r[2, 2])
                q[i] = [(r[2, 1] - r[1, 2]) / s, 0.25 * s,
                        (r[0, 1] + r[1, 0]) / s, (r[0, 2] + r[2, 0]) / s]
            elif k == 1:
                s = 2 * np.sqrt(1 + r[1, 1] - r[0, 0] - r[2, 2])
                q[i] = [(r[0, 2] - r[2, 0]) / s, (r[0, 1] + r[1, 0]) / s,
                        0.25 * s, (r[1, 2] + r[2, 1]) / s]
            else:
                s = 2 * np.sqrt(1 + r[2, 2] - r[0, 0] - r[1, 1])
                q[i] = [(r[1, 0] - r[0, 1]) / s, (r[0, 2] + r[2, 0]) / s,
                        (r[1, 2] + r[2, 1]) / s, 0.25 * s]
    n = np.linalg.norm(q, axis=-1, keepdims=True)
    return q / np.where(n == 0, 1.0, n)


def _quat_to_mat(q: np.ndarray) -> np.ndarray:
    """quat[...,4] (w,x,y,z) -> R[...,3,3]."""
    q = np.asarray(q, dtype=np.float64)
    w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    R = np.empty(q.shape[:-1] + (3, 3), dtype=np.float64)
    R[..., 0, 0] = 1 - 2 * (y * y + z * z)
    R[..., 0, 1] = 2 * (x * y - z * w)
    R[..., 0, 2] = 2 * (x * z + y * w)
    R[..., 1, 0] = 2 * (x * y + z * w)
    R[..., 1, 1] = 1 - 2 * (x * x + z * z)
    R[..., 1, 2] = 2 * (y * z - x * w)
    R[..., 2, 0] = 2 * (x * z - y * w)
    R[..., 2, 1] = 2 * (y * z + x * w)
    R[..., 2, 2] = 1 - 2 * (x * x + y * y)
    return R


def _hermite(p0, p1, m0, m1, w):
    """Cubic Hermite — same basis as mhr_patch_v3."""
    w = np.asarray(w, dtype=np.float64)
    while w.ndim < p0.ndim:
        w = w[..., None]
    return ((2 * w**3 - 3 * w**2 + 1) * p0 + (w**3 - 2 * w**2 + w) * m0
            + (-2 * w**3 + 3 * w**2) * p1 + (w**3 - w**2) * m1)


def _runs(flags):
    """sorted unique flag positions -> contiguous [lo,hi] inclusive runs."""
    idx = sorted(set(int(f) for f in flags))
    if not idx:
        return []
    runs, lo = [], idx[0]
    for a, b in zip(idx, idx[1:] + [idx[-1] + 2]):
        if b != a + 1:
            runs.append((lo, a)); lo = b
    return runs


def bridge_runs(flags, n):
    """Classify flagged runs: interior -> bridged_low_conf; boundary-touching
    -> unrecoverable_tail (hold, mirrors mhr_patch_v3 adjudication)."""
    out = []
    for lo, hi in _runs(flags):
        tier = PROV_BRIDGED if (lo > 0 and hi < n - 1) else PROV_TAIL
        out.append((lo, hi, tier))
    return out


def _anchors(lo, hi, clean):
    """nearest clean positions outside [lo,hi]; None when missing on a side."""
    a0 = max((c for c in clean if c < lo), default=None)
    a1 = min((c for c in clean if c > hi), default=None)
    return a0, a1


def bridge_array(a: np.ndarray, runs, n: int) -> np.ndarray:
    """Hermite-bridge interior runs; zero-order-hold boundary runs.
    a: [n, ...] any per-frame array (verts flattened, trans, quat)."""
    a = a.astype(np.float64).copy()
    clean = sorted(set(range(n)) - {i for lo, hi, _ in runs
                                    for i in range(lo, hi + 1)})
    for lo, hi, tier in runs:
        a0, a1 = _anchors(lo, hi, clean)
        for b in range(lo, hi + 1):
            if tier == PROV_TAIL or a0 is None or a1 is None:
                ref = a0 if a0 is not None else a1
                a[b] = a[ref]
                continue
            w = (b - a0) / (a1 - a0)
            dt = a1 - a0
            p0 = clean[clean.index(a0) - 1] if clean.index(a0) > 0 else a0
            p1 = clean[clean.index(a1) + 1] if clean.index(a1) < len(clean) - 1 else a1
            m0 = (a[a0] - a[p0]) / max(a0 - p0, 1) * dt
            m1 = (a[p1] - a[a1]) / max(p1 - a1, 1) * dt
            a[b] = _hermite(a[a0], a[a1], m0, m1, w)
    return a


def bridge_quats(q: np.ndarray, runs, n: int) -> np.ndarray:
    """Quaternion Hermite + renorm with hemisphere unroll (mhr_patch_v3).
    Hermite output leaves the unit sphere — renormalize before use."""
    q = np.asarray(q, dtype=np.float64).copy()
    for i in range(1, n):
        if np.dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    q = bridge_array(q, runs, n)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def load_init_repair_history(ep_dir: Path, n: int):
    """mhr_init/*.pkl repair_history (v3 patcher) -> [(lo,hi,tier_code), ...]
    in pre-pad frame space. v2-patched pkls carry no history -> []."""
    runs = []
    for pkl in sorted(ep_dir.glob("mhr_init/*.pkl")):
        try:
            with pkl.open("rb") as f:
                mhr = pickle.load(f)
        except Exception as e:
            raise ValueError(f"{pkl.name}: unreadable mhr_init pkl ({e})")
        hist = mhr.get("repair_history") if isinstance(mhr, dict) else None
        if not hist:
            continue
        for blk in hist.get("blocks", []):
            lo, hi = (int(x) for x in blk["range"])
            tier = _TIER_CODE.get(blk.get("tier"), PROV_BRIDGED)
            if lo < 0 or hi >= n:
                raise ValueError(f"{pkl.name}: repair block [{lo},{hi}] "
                                 f"outside decoded frame range 0..{n - 1}")
            runs.append((lo, hi, tier))
    return runs


def load_npz_flags(path: Path):
    """adjudicated flags file -> ({ep_idx: [pos]}, quarantined set)."""
    if not path or not Path(path).is_file():
        return {}, set()
    spec = json.loads(Path(path).read_text())
    flags = {int(k): v["flags"] for k, v in spec.get("episodes", {}).items()}
    quarantined = {int(k) for k in spec.get("quarantined", {})}
    return flags, quarantined


def rec(ep_dir: Path, status: str, note: str = "", receipts_dir: Path = PACK) -> None:
    row = {"episode_dir": ep_dir.name, "status": status, "note": note,
           "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    receipts = Path(receipts_dir) / "pack_receipts.jsonl"
    receipts.parent.mkdir(parents=True, exist_ok=True)
    with receipts.open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"[{ep_dir.name}] {status} {note}", flush=True)


def episode_index(ep_dir: Path) -> int:
    return int(ep_dir.name.replace(EP_RE, ""))


# --- decode child: runs under PYTHONPATH=<cari4d_lib>/cari4d -----------------
# The kit's own modules are imported only inside this subprocess — the parent
# adapter stays dependency-free (numpy + subprocess) and carries no private
# imports.


def _decode_child(bundle_path: Path, weights: Path, work_dir: Path) -> None:
    import torch
    from lib_mhr import MHRLayer, decode_mhr_vertices_numpy

    bundle = torch.load(bundle_path, map_location="cpu", weights_only=False)
    if not isinstance(bundle, dict) or "pr" not in bundle or "frames" not in bundle:
        keys = sorted(bundle)[:12] if isinstance(bundle, dict) else type(bundle)
        raise ValueError(f"{bundle_path}: expected bundle dict with 'pr'/'frames', got {keys}")
    pr = bundle["pr"]
    missing = [k for k in MHR_PARAM_KEYS[:6] if k not in pr]
    if missing:
        raise ValueError(f"{bundle_path}: 'pr' lacks MHR params {missing}")
    params = {key: np.asarray(pr[key], dtype=np.float32) for key in MHR_PARAM_KEYS
              if key in pr}
    layer = MHRLayer.from_mhr_assets(mhr_assets_root=weights / "sam3d_body")
    verts = decode_mhr_vertices_numpy(layer, params)
    work_dir.mkdir(parents=True, exist_ok=True)
    np.save(work_dir / "verts_native.npy", np.asarray(verts, np.float64))
    with (work_dir / "bundle_extract.pkl").open("wb") as f:
        pickle.dump({"frames": [str(x) for x in bundle["frames"]],
                     "pose_abs": np.asarray(pr["pose_abs"], dtype=np.float64),
                     "mhr_shape0": np.asarray(params["mhr_shape"], dtype=np.float32)[0]},
                    f)


def run_decode_child(bundle_path: Path, weights: Path, cari4d_lib: Path,
                     sam3d_lib: Path, work_dir: Path, device: str) -> None:
    env = dict(os.environ)
    # cari4d source root gives lib_mhr; sam3d_body lib gives the MHRHead
    # that MHRLayer._ensure_head imports (sam_3d_body.models.heads.mhr_head)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(cari4d_lib / "cari4d"), str(sam3d_lib),
         env.get("PYTHONPATH", "")])
    if device == "cpu":
        env["CUDA_VISIBLE_DEVICES"] = ""
    cmd = [sys.executable, os.path.abspath(__file__), "--_decode-child",
           "--bundle", str(bundle_path), "--weights", str(weights),
           "--work-dir", str(work_dir)]
    p = subprocess.run(cmd, env=env)
    if p.returncode != 0:
        raise RuntimeError(f"decode child exit={p.returncode} for {bundle_path}")


def object_pose(pose_abs: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """pose_abs [T,4,4] -> (R [T,3,3], t [T,3], s). Scale = column norm of the
    rotation block; the autoscaled mesh means s should be ~1, but we decompose
    honestly and fail if it drifts per frame."""
    pose = np.asarray(pose_abs, dtype=np.float64)
    if pose.ndim != 3 or pose.shape[1:] != (4, 4):
        raise ValueError(f"pose_abs shape {pose.shape}, expected [T,4,4]")
    rot = pose[:, :3, :3]
    s = np.linalg.norm(rot[..., 0], axis=-1)          # per-frame scale
    if not (s > 0).all():
        raise ValueError("pose_abs has a degenerate rotation block")
    drift = float(np.abs(s - s.mean()).max() / s.mean())
    if drift > POSE_ABS_RTOL:
        raise ValueError(f"object scale drifts per frame (rel max {drift:.2e}); "
                         "the packer wants one scalar per episode — inspect bundle")
    scale = float(s.mean())
    return (rot / s[:, None, None]).astype(np.float32), \
        pose[:, :3, 3].astype(np.float32), scale


def convert_verts(mesh_to_mhr: Path, model: Path, verts_m: np.ndarray,
                  tmp_dir: Path, device: str, precision: str) -> dict:
    """verts [T,V,3] metres (Track-1 frame) -> kit LM fit -> params npz."""
    tmp_dir.mkdir(parents=True, exist_ok=True)
    verts_npy = tmp_dir / "verts.npy"
    conv_npz = tmp_dir / "params.npz"
    np.save(verts_npy, verts_m.astype(np.float64))
    cmd = [sys.executable, str(mesh_to_mhr), "--model", str(model),
           "--input", str(verts_npy), "--output", str(conv_npz),
           "--device", device, "--precision", precision]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0 and device != "cpu" and "no kernel image" in (p.stderr or ""):
        print(f"[convert_verts] sm_75 kernel-image gap on {device} — retrying on cpu")
        cmd[-3] = "cpu"
        p = subprocess.run(cmd)
    if p.returncode != 0:
        raise RuntimeError(f"mesh_to_mhr_params exit={p.returncode}")
    return dict(np.load(conv_npz))


def find_object_mesh(ep_dir: Path) -> Path:
    hits = sorted(ep_dir.glob("export/*/object_mesh/output_aligned.glb"))
    if not hits:
        raise FileNotFoundError(f"{ep_dir}: no export/*/object_mesh/output_aligned.glb")
    return hits[0]


def process_episode(ep_dir: Path, args) -> None:
    refined = ep_dir / "inference" / "refined.pth"
    if not refined.is_file():
        return rec(ep_dir, "REFINED_MISSING", "run_inference has not completed",
                   args.episodes_dir)
    ep = episode_index(ep_dir)
    if ep in args.quarantined:
        return rec(ep_dir, "QUARANTINED",
                   "episode is quarantined in t1_npz_bridge_flags.json — "
                   "refusing to pack (audit garbage verdict)",
                   args.episodes_dir)
    npz_out = Path(args.episodes_dir) / f"episode_{ep:06d}.npz"
    mesh_out = Path(args.episodes_dir) / f"episode_{ep:06d}_object.glb"
    if npz_out.exists() and mesh_out.exists() and not args.overwrite:
        return rec(ep_dir, "SKIP_DONE", "npz + mesh exist", args.episodes_dir)

    tmp = Path(args.episodes_dir) / f".tmp_{ep_dir.name}"
    run_decode_child(refined, Path(args.weights), Path(args.cari4d_lib),
                     Path(args.sam3d_lib), tmp, args.device)
    with (tmp / "bundle_extract.pkl").open("rb") as f:
        extract = pickle.load(f)
    verts_native = np.load(tmp / "verts_native.npy")
    frames = extract["frames"]
    if verts_native.shape[0] != len(frames):
        raise ValueError(f"decoded {verts_native.shape[0]} frames, expected {len(frames)}")
    rotation, translation, scale = object_pose(extract["pose_abs"])
    # pose_abs is camera-convention (+z into scene); the verts below are
    # emitted in the Track-1 GT frame via diag(1,-1,-1). The object stream
    # must match — the scorer's frame-0 Sim(3) transports both together.
    # Measured on ep0/1/29: unflipped object sits ~6m from the human,
    # flipped ~1m.
    _F = np.array([1.0, -1.0, -1.0])
    translation = (translation * _F[None, :]).astype(np.float32)
    rotation = (np.diag(_F) @ rotation).astype(np.float32)

    if args.dry_run:
        return rec(ep_dir, "DRY_RUN",
                   f"T={len(frames)} object_scale={scale:.6f} "
                   f"mesh={'yes' if (ep_dir / 'export').exists() else 'MISSING'}",
                   args.episodes_dir)

    # Track-1 frame per tools/track1/MESH_TO_MHR_PARAMS.md:
    #   verts = diag(1,-1,-1) @ MHR(...) / 100  (metres)
    # Decode output units depend on where the head applies mhr_trans: it is
    # metric (compose_mhr_output denormalizes translations), so decoded verts
    # may already be metres. Choose the divisor empirically — a human's
    # y-extent is ~1-3 m in metres but ~170 in centimetres. diag(1,-1,-1) is
    # a proper rotation (det +1), so the flip is Sim(3)-safe either way.
    verts_flip = verts_native * np.array([1.0, -1.0, -1.0], np.float64)
    extent = float(np.ptp(verts_flip[0, :, 1]))
    if not np.isfinite(extent) or extent <= 0:
        raise ValueError(f"decoded verts degenerate (y extent {extent})")
    verts_m = verts_flip / 100.0 if extent > 10.0 else verts_flip

    # --- provenance + npz bridge (Argon adjudication 2026-10-23) -----------
    # Two repair sources merge into one per-frame tier array:
    #   1. mhr_init repair_history — init-level v3 patches (ep10/22 etc.)
    #   2. npz flags — adjudicated post-opt census; bridged HERE, at pack.
    # Frame space for both = position in `frames` = pre-crop-pad npz row.
    n = len(frames)
    npz_flags = sorted(set(args.npz_flags.get(ep, [])))
    if npz_flags and (min(npz_flags) < 0 or max(npz_flags) >= n):
        raise ValueError(f"{ep_dir.name}: npz flags outside decoded range "
                         f"0..{n - 1}: {npz_flags}")
    npz_runs = bridge_runs(npz_flags, n)
    if npz_runs and not args.dry_run:
        verts_m = bridge_array(
            verts_m.reshape(n, -1), npz_runs, n).reshape(verts_m.shape)
        q = bridge_quats(_mat_to_quat(rotation), npz_runs, n)
        rotation = _quat_to_mat(q).astype(np.float32)
        translation = bridge_array(translation, npz_runs, n).astype(np.float32)
    init_runs = load_init_repair_history(ep_dir, n)
    prov_n = np.full(n, PROV_OBSERVED, np.int8)
    for lo, hi, tier in init_runs + npz_runs:
        prov_n[lo:hi + 1] = np.maximum(prov_n[lo:hi + 1], tier)
    repair_blocks = np.asarray(
        [[lo, hi, tier] for lo, hi, tier in sorted(init_runs + npz_runs)],
        np.int32).reshape(-1, 3)
    sources = [s for s, r in (("mhr_init_repair_history", init_runs),
                              ("npz_bridge", npz_runs)) if r]

    conv = convert_verts(Path(args.mesh_to_mhr), Path(args.mhr_model), verts_m,
                         tmp, args.device, args.precision)
    pose = np.asarray(conv["pose"], np.float32)
    scales = np.asarray(conv["scales"], np.float32)
    shape = np.asarray(conv["shape"], np.float32)
    err = np.asarray(conv["per_frame_vertex_error_mm"], np.float64) \
        if "per_frame_vertex_error_mm" in conv else np.full(len(frames), np.nan)
    if pose.shape != (len(frames), 136) or scales.shape != (68,) or shape.shape != (45,):
        raise ValueError(f"converter returned pose{pose.shape} scales{scales.shape} "
                         f"shape{shape.shape}; expected [{len(frames)},136]/[68]/[45]")

    # crop-offset remap: cropped runs emit local indices [0,crop_len); the
    # scored-frame contract indexes SOURCE frames, so shift rows into place
    # and pad head+tail to full source length. Rows outside the crop are
    # never scored (scored = [crop_lo+25, crop_hi-25]).
    crop_p = ep_dir / "crop.json"
    if crop_p.is_file():
        import json as _json
        cj = _json.loads(crop_p.read_text())
        crop_lo = int(cj["crop_lo"])
        out_len = int(cj.get("source_video_frames", crop_lo + len(frames)))
        if out_len < crop_lo + len(frames):
            raise ValueError(f"{ep_dir.name}: crop declares {out_len} source "
                             f"frames but decoded {crop_lo + len(frames)}")
        def _pad(a):
            full = np.empty((out_len,) + a.shape[1:], a.dtype)
            full[:crop_lo] = a[0]
            full[crop_lo:crop_lo + len(frames)] = a
            full[crop_lo + len(frames):] = a[-1]
            return full
        pose, rotation, translation = _pad(pose), _pad(rotation), _pad(translation)
        prov = np.full(out_len, PROV_PAD, np.int8)
        prov[crop_lo:crop_lo + n] = prov_n
        repair_blocks = repair_blocks + np.asarray([crop_lo, crop_lo, 0],
                                                   np.int32)
        print(f"  {ep_dir.name}: crop remap +{crop_lo} -> len {out_len}",
              file=sys.stderr)
    else:
        prov = prov_n

    Path(args.episodes_dir).mkdir(parents=True, exist_ok=True)
    np.savez_compressed(npz_out, pose=pose, scales=scales, shape=shape,
                        object_rotation=rotation, object_translation=translation,
                        object_scale=np.asarray(scale, np.float32),
                        frame_fixed=np.asarray(1, np.int8),
                        frame_provenance=prov,
                        provenance_tier_names=np.asarray(PROV_TIER_NAMES),
                        repair_blocks=repair_blocks,
                        repair_sources=np.asarray(sources),
                        packer_version=np.asarray(PACKER_VERSION, np.int32))
    shutil.copy2(find_object_mesh(ep_dir), mesh_out)
    shutil.rmtree(tmp, ignore_errors=True)   # verts_native+verts ~300-600MB/ep
    counts = {PROV_TIER_NAMES[t]: int((prov == t).sum())
              for t in np.unique(prov)}
    rec(ep_dir, "ok",
        f"T={len(frames)} vert_err_mm_mean={np.nanmean(err):.4f} "
        f"max={np.nanmax(err):.4f} object_scale={scale:.6f} "
        f"precision={args.precision} prov={counts}", args.episodes_dir)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--_decode-child", action="store_true",
                    help=argparse.SUPPRESS)
    ap.add_argument("--bundle", default=None)
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--results-root", default=OUT,
                    help="track1_out root holding episode_XXXXXX/ dirs")
    ap.add_argument("--episodes-dir", default=PACK,
                    help="output dir for episode_XXXXXX.npz + _object.glb")
    ap.add_argument("--weights", default=WEIGHTS)
    ap.add_argument("--kit", default=KIT,
                    help="v2d kit checkout root (video_to_data parent)")
    ap.add_argument("--cari4d-lib", default=None,
                    help="default: <kit>/video_to_data/reconstruction/modules/v2d_cari4d/lib")
    ap.add_argument("--sam3d-lib", default=None,
                    help="default: <kit>/video_to_data/reconstruction/modules/v2d_sam3d_body/lib")
    ap.add_argument("--mesh-to-mhr", default=None,
                    help="default: <kit>/v2d_submission_kit/tools/track1/mesh_to_mhr_params.py")
    ap.add_argument("--mhr-model", default=None,
                    help="Apache-2.0 MHR release model; default: <weights>/mhr_model.pt. "
                         "Do NOT point at the sam3d_body bundled copy — the kit doc "
                         "notes it ships under a different licence")
    ap.add_argument("--episodes", default=None, help="comma list of episode indices")
    ap.add_argument("--npz-flags",
                    default=str(Path(__file__).parent / "t1_npz_bridge_flags.json"),
                    help="adjudicated post-opt flag set for npz-level bridging "
                         "(t1_npz_bridge_flags.json); missing file = no npz repairs")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--precision", default="float64",
                    choices=["float64", "float32"],
                    help="LM solver model dtype; float32 is ~2x faster at "
                         "0.0003mm vs 0.0002mm vertex error (kit doc)")
    ap.add_argument("--dry-run", action="store_true",
                    help="decode bundles and report; no LM fit / pack")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    if args._decode_child:
        # child mode: PYTHONPATH supplies the kit's cari4d lib
        _decode_child(Path(args.bundle), Path(args.weights), Path(args.work_dir))
        return 0

    kit = Path(args.kit)
    if args.cari4d_lib is None:
        args.cari4d_lib = kit / "video_to_data/reconstruction/modules/v2d_cari4d/lib"
    if args.sam3d_lib is None:
        args.sam3d_lib = kit / "video_to_data/reconstruction/modules/v2d_sam3d_body/lib"
    if args.mesh_to_mhr is None:
        args.mesh_to_mhr = kit / "v2d_submission_kit/tools/track1/mesh_to_mhr_params.py"
    if args.mhr_model is None:
        args.mhr_model = Path(args.weights) / "mhr_model.pt"
    for path, what in ((args.cari4d_lib, "cari4d lib"), (args.sam3d_lib, "sam3d_body lib"),
                       (args.mesh_to_mhr, "mesh_to_mhr_params.py"),
                       (args.mhr_model, "mhr_model.pt")):
        if not Path(path).exists():
            print(f"missing {what}: {path}", file=sys.stderr)
            return 2

    args.npz_flags, args.quarantined = load_npz_flags(Path(args.npz_flags))
    if args.quarantined:
        print(f"quarantine list active: {sorted(args.quarantined)}",
              file=sys.stderr)

    ep_dirs = sorted(p for p in Path(args.results_root).glob(f"{EP_RE}*") if p.is_dir())
    if args.episodes:
        want = {int(x) for x in args.episodes.split(",")}
        ep_dirs = [p for p in ep_dirs if episode_index(p) in want]
    if not ep_dirs:
        print(f"no {EP_RE}* episode dirs under {args.results_root}", file=sys.stderr)
        return 2

    fails = 0
    for ep_dir in ep_dirs:
        try:
            process_episode(ep_dir, args)
        except Exception as e:
            fails += 1
            rec(ep_dir, "FAIL", f"{type(e).__name__}: {e}", args.episodes_dir)
    print(f"pack adapter done: {len(ep_dirs) - fails}/{len(ep_dirs)} ok")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
