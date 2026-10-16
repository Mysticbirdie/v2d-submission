import ast
import os

p = os.environ["V2D_KIT"] + "/video_to_data/reconstruction/modules/v2d_cari4d/lib/cari4d/prep/mhr_geometry_crop.py"
s = open(p).read()

if "except ValueError as _sil_err" in s:
    print("P5-fallback: already applied, skipping")
    raise SystemExit(0)

old = '''        object_silhouette = rasterize_mesh_silhouette(object_vertices_camera, object_faces, K, image_shape)
        object_gate, _object_radius = _dilated_geometry_gate(object_silhouette, min_dilation_px, relative_dilation, "object")
        needs_fallback = bool(np.any(np.asarray(mask_o) > 127) and not np.any((np.asarray(mask_o) > 127) & object_gate))'''
new = '''        try:
            object_silhouette = rasterize_mesh_silhouette(object_vertices_camera, object_faces, K, image_shape)
            object_gate, _object_radius = _dilated_geometry_gate(object_silhouette, min_dilation_px, relative_dilation, "object")
            needs_fallback = bool(np.any(np.asarray(mask_o) > 127) and not np.any((np.asarray(mask_o) > 127) & object_gate))
        except ValueError as _sil_err:
            # sub-pixel/occluded object pose: rasterizer cannot emit a
            # silhouette — route to the designed depth-tested fallback
            # (visible-silhouette render), provenance lands in
            # object_crop_support_source downstream.
            object_silhouette = np.zeros(image_shape, dtype=bool)
            object_gate = np.zeros(image_shape, dtype=bool)
            needs_fallback = bool(np.any(np.asarray(mask_o) > 127))
            _sil_err_str = str(_sil_err)'''
assert old in s
s = s.replace(old, new)

open(p, 'w').write(s)
ast.parse(s)
print('patched+parsed OK')
