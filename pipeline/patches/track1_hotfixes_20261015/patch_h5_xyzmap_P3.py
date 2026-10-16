#!/usr/bin/env python3
"""P3 — chunk h5_dataset.transform_depth_to_xyzmap by FP_XYZMAP_CHUNK (default 16).

The stock FoundationPose h5_dataset warps + unprojects the WHOLE pose batch in
one call per site (4 sites: xyz_mapAs/xyz_mapBs across PairH5Dataset and
TripletH5Dataset). At 64-hypothesis batch that materializes ~1.7 GiB fp32
transients inside depth2xyzmap_batch and OOMs a 24 GB card.

This rewriter converts each upstream block into a bounded loop; math is
identical (concat over chunks == single-shot), only peak memory changes.
Idempotent: exits 0 when FP_XYZMAP_CHUNK is already present; dies loudly when
neither the upstream pattern nor the marker exists (kit revision drift).
"""
import os
import sys

TARGET = (os.environ["V2D_KIT"] + "/video_to_data/reconstruction/modules/"
          "v2d_foundation_pose/lib/FoundationPose/learning/datasets/h5_dataset.py")

# Upstream block, once per As/Bs per class (4 occurrences expected).
OLD_TMPL = """      depth{s}_ori = kornia.geometry.transform.warp_perspective(batch.depth{s}.cuda().expand(bs,-1,-1,-1), crop_to_oris, dsize=(H_ori, W_ori), mode='nearest', align_corners=False)
      batch.xyz_map{s} = depth2xyzmap_batch(depth{s}_ori[:,0], batch.Ks, zfar=np.inf).permute(0,3,1,2)  #(B,3,H,W)
      batch.xyz_map{s} = kornia.geometry.transform.warp_perspective(batch.xyz_map{s}, tf_to_crops, dsize=(H,W), mode='nearest', align_corners=False)"""

NEW_TMPL = """      _fp_c = int(os.environ.get("FP_XYZMAP_CHUNK", "16"))
      _xs = []
      for _b0 in range(0, bs, _fp_c):
        _d = kornia.geometry.transform.warp_perspective(batch.depth{s}[_b0:_b0+_fp_c].cuda().expand(-1,-1,-1,-1), crop_to_oris[_b0:_b0+_fp_c], dsize=(H_ori, W_ori), mode='nearest', align_corners=False)
        _x = depth2xyzmap_batch(_d[:,0], batch.Ks[_b0:_b0+_fp_c], zfar=np.inf).permute(0,3,1,2)  #(b,3,H,W)
        _xs.append(kornia.geometry.transform.warp_perspective(_x, tf_to_crops[_b0:_b0+_fp_c], dsize=(H,W), mode='nearest', align_corners=False))
      batch.xyz_map{s} = torch.cat(_xs, dim=0)"""

src = open(TARGET).read()
if "FP_XYZMAP_CHUNK" in src:
    print("P3: already applied, skipping")
    sys.exit(0)

total = 0
for s in ("As", "Bs"):
    old = OLD_TMPL.format(s=s)
    n = src.count(old)
    if n == 0:
        sys.exit(f"P3: upstream pattern for xyz_map{s} not found — kit revision "
                 "drifted; inspect h5_dataset.py transform_depth_to_xyzmap by hand")
    src = src.replace(old, NEW_TMPL.format(s=s))
    total += n

open(TARGET, "w").write(src)
print(f"P3: chunked {total} xyzmap sites (chunk = $FP_XYZMAP_CHUNK, default 16)")
