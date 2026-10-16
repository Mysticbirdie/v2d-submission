import ast
import os

# P6 — FoundationPose pose-render batch chunking (ep16 estimate_mesh_scale
# cudaMalloc OOM on fresh dense sam3d mesh, dedicated L4 23GB).
#
# make_crop_data_batch renders B=252 pose hypotheses through nvdiffrast with
# bs=512 -> single 252-pose chunk: pos_clip/pts_cam O(B*V) torch tensors plus
# nvdiffrast internal O(B*F) raw cudaMalloc (bypasses the torch allocator;
# expandable_segments hoards freed slabs so the driver sees no free VRAM).
# Chunking poses is concat-identical — same renders, same order, same cat.
# Default 32: 252 poses -> 8 chunks, ~8x smaller rasterize peak; stage runs
# once per episode so the extra launches are negligible vs 11.5h refineout.
# torch.cuda.empty_cache() before the loop returns cached segments to the
# driver so nvdiffrast's raw cudaMalloc has headroom.

BASE = (os.environ["V2D_KIT"] + '/video_to_data/reconstruction/modules/'
        'v2d_foundation_pose/lib/FoundationPose/learning/training/')

NEW_BS = '  bs = int(os.environ.get("FP_POSE_RENDER_BS", "32"))'

edits = [
    (BASE + 'predict_pose_refine.py',
     '  bs = 512\n',
     NEW_BS + '\n',
     '  for b in range(0,len(poseA),bs):\n',
     '  torch.cuda.empty_cache()\n  for b in range(0,len(poseA),bs):\n'),
    (BASE + 'predict_score.py',
     '  bs = 512\n',
     NEW_BS + '\n',
     '  for b in range(0,len(ob_in_cams),bs):\n',
     '  torch.cuda.empty_cache()\n  for b in range(0,len(ob_in_cams),bs):\n'),
]

for path, old_bs, new_bs, old_loop, new_loop in edits:
    s = open(path).read()
    if "FP_POSE_RENDER_BS" in s:
        print(f"P6: already applied, skipping {path}")
        continue
    assert s.count(old_bs) == 1, f'{path}: bs site not unique ({s.count(old_bs)})'
    assert old_loop in s, f'{path}: render loop not found'
    s = s.replace(old_bs, new_bs, 1)
    s = s.replace(old_loop, new_loop, 1)
    open(path, 'w').write(s)
    ast.parse(s)
    print(f'patched+parsed OK: {path}')
