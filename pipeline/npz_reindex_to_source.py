#!/usr/bin/env python3
"""Reindex a crop-local npz to source timeline — replicates packer's own
_pad() semantics exactly: hold-boundary outside crop, PAD prov outside,
repair_blocks lo/hi shifted +crop_lo. Non-time fields preserved verbatim.
Usage: npz_reindex.py <in.npz> <crop.json> <out.npz>
"""
import sys, json, numpy as np

npz_in, crop_path, npz_out = sys.argv[1:4]
cj = json.load(open(crop_path))
crop_lo = int(cj["crop_lo"]); out_len = int(cj["source_video_frames"])

d = np.load(npz_in, allow_pickle=True)
frames = len(d["pose"])
assert frames == int(cj["crop_len"]), (frames, cj["crop_len"])
assert out_len >= crop_lo + frames, "crop+frames exceed source"

names = [str(x) for x in d["provenance_tier_names"]]
PROV_PAD = names.index("padded_outside_crop")

def _pad(a):
    full = np.empty((out_len,) + a.shape[1:], a.dtype)
    full[:crop_lo] = a[0]
    full[crop_lo:crop_lo + frames] = a
    full[crop_lo + frames:] = a[-1]
    return full

out = {k: d[k] for k in d.keys()}
for k in ("pose", "object_rotation", "object_translation"):
    out[k] = _pad(d[k])
prov = np.full(out_len, PROV_PAD, np.int8)
prov[crop_lo:crop_lo + frames] = d["frame_provenance"].astype(np.int8)
out["frame_provenance"] = prov
if len(d["repair_blocks"]):
    out["repair_blocks"] = d["repair_blocks"].astype(np.int32) + np.array([crop_lo, crop_lo, 0], np.int32)
else:
    out["repair_blocks"] = d["repair_blocks"]

np.savez_compressed(npz_out, **out)
tiers = {names[t]: int((prov == t).sum()) for t in np.unique(prov)}
print(f"{npz_out}: T {frames}->{out_len} pad<{crop_lo} tail>{crop_lo+frames} prov={tiers}")
