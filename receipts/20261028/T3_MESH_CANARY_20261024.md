# T3 Mesh Canary — TripoSR single-view vs GT (2026-10-24)

Gate from T3_COUNCIL_AUDIT_20261023: the T2-equivalent kill for T3 is
reconstructed-mesh frame/scale mismatch or t=0 interpenetration → PhysX
impulse explosion. Ran the canary locally on real public T3 data, $0.

## Method

`v2d_data/track3_hf/track_3/public/`: frame-0 of episode ego video →
crop → (rembg optional) → TripoSR `stabilityai/TripoSR` → mesh →
similarity-align (scale + 24-rotation search + ICP) → symmetric Chamfer +
support-plane penetration proxy vs GT `mesh/<obj>/*.glb`.

Tool: `t3_mesh_canary.py` (this dir). TripoSR cloned to `tools/TripoSR` with
a skimage marching-cubes fallback (torchmcubes won't build on py3.14) and a
transformers-5.x checkpoint-key remap (`/tmp/triposr_local/model.ckpt`).

## Results

| Object | Ep | Input | Chamfer (abs/rel) | Support penetration | Silhouette |
|---|---|---|---|---|---|
| wooden_piece_1 | 23 | raw crop | 2.0 cm / 8.7% | 0 | ellipsoid vs thin plate |
| wooden_piece_1 | 23 | rembg | 2.5 cm / 11.0% | 0 | same ellipsoid |
| water_pitcher | 21 | rembg | 2.9 cm / 6.9% | 6.2 cm (15% rel) | vase-blob vs angular can |

Overlays: recon is a rounded mass enveloping GT gross-extent — plate becomes
an ellipsoid ~10× GT thickness; pitcher keeps the spout stub but loses the
handle/body angular structure.

## Verdict

**TripoSR single-view = FAIL as sim-grade object recon.** Chamfer ~7–11% of
max extent with a systematic ellipsoidal bias — contact geometry is wrong by
an order of magnitude on thin objects, and water_pitcher shows genuine
support-plane penetration (the council's predicted PhysX-kill mechanism).
This is a model-prior failure, not an input artifact (rembg isolation did
not help).

## Consequence for T3

- Do NOT build T3 object insertion on single-image TripoSR-class recon.
- Viable alternatives already in-house: (a) the T1 CARI4D multi-view
  ego-recon producing `object_mesh/output_aligned.glb` (ep18 local export
  exists), (b) provided GT meshes for scored eval objects (the public
  bundle ships them — eval insertion is legal-GT, our recon quality only
  gates the *conditioning/ego-recon arm*).
- Next canary in the chain: scorer smoke (`wooden_spoon` gate per council
  schedule) — but recon-path selection is now decided: multi-view CARI4D,
  not single-view feed-forward.

## Repro

```
.venv-test/bin/python benchmarks/v2d_repair/v2d/t3_mesh_canary.py \
  --episode 23 --object wooden_piece_1 --bbox 700 400 280 280 --device cpu
```

Recon glbs: `/tmp/t3_canary_ep23*/`, `/tmp/t3_canary_ep21/` (tmp — not
preserved; rerun is ~35s + 16s inference on CPU).
