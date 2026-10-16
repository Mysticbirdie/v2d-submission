import ast
import os

p = os.environ["V2D_KIT"] + "/video_to_data/reconstruction/modules/v2d_cari4d/lib/cari4d/tools/run_mhr_wild_inference.py"
s = open(p).read()

if 'frame={frame_name} index={index}: {exc}' in s:
    print("wild-frame-ctx: already applied, skipping")
    raise SystemExit(0)

old = 'rgbm, xyz, K_roi, bbox, diagnostics = build_input_payload_from_modalities('
new = ('try:\n'
       '        rgbm, xyz, K_roi, bbox, diagnostics = build_input_payload_from_modalities(')
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)

# close the try block after the call and re-raise with frame context
anchor = 'human_pose_valid=True, object_pose_valid=True, timings=timings)\n'
assert anchor in s
s = s.replace(
    anchor,
    'human_pose_valid=True, object_pose_valid=True, timings=timings)\n'
    '    except ValueError as exc:\n'
    '        raise ValueError(f"frame={frame_name} index={index}: {exc}") from exc\n')

open(p, 'w').write(s)
ast.parse(s)
print('patched+parsed OK')
