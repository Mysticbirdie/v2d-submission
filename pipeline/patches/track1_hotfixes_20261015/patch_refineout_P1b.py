"""Patch mhr_opt_refineout.py: chunk the silhouette render over frames.
Numerically identical: per-frame squared sums accumulated, / len(indices)
== original .mean() over the batch dim. Chunk size env-tunable via
MHR_POSTOPT_RENDER_CHUNK (default 64)."""
import sys

path = sys.argv[1]
src = open(path).read()

if "MHR_POSTOPT_RENDER_CHUNK" in src:
    print("P1b: already applied, skipping")
    sys.exit(0)

OLD = """        color, _depth, _xyz = Utils.nvdiff_color_depth_render(K, self.glctx, self.object_silhouette_tensors, (height, width), object_vertices_world, depth_only=False)
        rendered = color.mean(dim=-1) * keep.to(dtype=color.dtype)
        return (rendered - target).square().sum(dim=(1, 2)).mean()"""

NEW = """        total = _zero_like_tensor(object_vertices_world)
        chunk = int(os.environ.get("MHR_POSTOPT_RENDER_CHUNK", "64"))
        for s in range(0, len(indices), chunk):
            sub = indices[s:s + chunk]
            K_sub = _to_numpy(self.postopt_K_rois.index_select(0, sub))
            color, _depth, _xyz = Utils.nvdiff_color_depth_render(K_sub, self.glctx, self.object_silhouette_tensors, (height, width), object_vertices_world[s:s + chunk], depth_only=False)
            rendered = color.mean(dim=-1) * keep[s:s + chunk].to(dtype=color.dtype)
            total = total + (rendered - target[s:s + chunk]).square().sum(dim=(1, 2)).sum()
        return total / len(indices)"""

assert src.count(OLD) == 1, f"anchor count={src.count(OLD)}"
src = src.replace(OLD, NEW)

# drop the now-unused full-batch K selection two lines above? No — keep it,
# it is only a small CPU-side gather; leave K computed (harmless) or remove?
# Remove to avoid confusion:
OLD2 = "        K = _to_numpy(self.postopt_K_rois.index_select(0, indices))\n"
assert src.count(OLD2) == 1
src = src.replace(OLD2, "")

# ensure `import os` exists
if "\nimport os\n" not in src:
    src = src.replace("import json\n", "import json\nimport os\n", 1)
    assert "import os" in src

open(path, "w").write(src)
print("PATCHED", path)
