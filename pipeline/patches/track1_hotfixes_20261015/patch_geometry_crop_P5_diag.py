import ast
import os

p = os.environ["V2D_KIT"] + "/video_to_data/reconstruction/modules/v2d_cari4d/lib/cari4d/prep/mhr_geometry_crop.py"
s = open(p).read()

if "K00={K[0,0]:.4g} shape={image_shape}" in s:
    print("P5-diag: already applied, skipping")
    raise SystemExit(0)
_before = s

s = s.replace(
    'raise ValueError("mesh has no triangles fully in front of the camera")',
    'raise ValueError(f"mesh has no triangles fully in front of the camera (z=[{vertices_camera[:, 2].min():.3g},{vertices_camera[:, 2].max():.3g}])")')
s = s.replace(
    'raise ValueError("mesh geometry projects entirely outside the image")',
    'raise ValueError(f"mesh geometry projects entirely outside the image (z=[{vertices_camera[:, 2].min():.3g},{vertices_camera[:, 2].max():.3g}], K00={K[0,0]:.4g}, shape={image_shape})")')
s = s.replace(
    'raise ValueError("mesh geometry produced an empty image silhouette")',
    'diag = (f" ntri={len(triangles)} z=[{vertices_camera[:, 2].min():.3g},{vertices_camera[:, 2].max():.3g}]"\n'
    '            f" extent_px=[{triangles[:,:,0].min():.3g},{triangles[:,:,0].max():.3g}]x[{triangles[:,:,1].min():.3g},{triangles[:,:,1].max():.3g}]"\n'
    '            f" K00={K[0,0]:.4g} shape={image_shape}")\n'
    '        raise ValueError("mesh geometry produced an empty image silhouette" + diag)')

assert s != _before, "P5-diag: no upstream raise-site found — kit revision drifted"
open(p, 'w').write(s)
ast.parse(s)
print('patched+parsed OK')
