# Track-3 sharpa_wave Retarget Smoke — Council Round 3 + First Real IK Output

2026-10-27/28 UTC (17:30–18:30 MST). VM `v2d-t3ego-canary` (a2-highgpu-1g, A100-40GB,
us-central1-c, on-demand, id 2330847749195253202, 6h STOP fuse ending ~01:28 UTC).

## What ran (observed)

Pilot = raw ep35 bundle (`t3_out/ep35/result/`, NO rescale — retraction stands).
Sequence `t3ego_ep35_raw_20261027b`, one-container orchestration in
`v2d_task_library_loader:latest` + grafted/PyPI deps (`/home/kellyhohman/v2d_env_sharpa_20261027_232827`).

| Stage | Result |
|---|---|
| load (`ego_recon_loader`) | PASS 5–12s. World-repose gate **1.12e-07 m** both hands, 421 frames @30fps, mesh asset installed (13,883 verts) |
| retarget (`ego_recon_to_sharpa`, pink-IK/daqp, `--mano_to_robot_scale 1.2`, no offsets) | PASS 51s. 421/421 frames IK'd |
| support (`reconstruct_support_surfaces`) | PASS-empty: **0 still frames / 0 disks** — "object on ground or always held"; empty stage written (expected for always-held ep35 — Perplexity-confirmed correct, not an error) |
| replay (`vis_retargeted --save_mp4`) | PASS — `t3ego_ep35_raw_20261027b.mp4` (421 frames @30fps), pulled off-VM to `~/v2d_data/t3_sharpa_smoke_20261028/`; visual stills show plausibly articulated hands tracking the spoon, correct scale, no exploded geometry |

## Scale A/B (Perplexity prescription, both real runs)

`--mano_to_robot_scale` on the same loaded parquet, same code path:

| scale | right mean/max | left mean/max |
|---|---|---|
| 1.2 (kit default) | 2.02 cm / 6.06 cm | 2.22 cm / 7.10 cm |
| **1.0** | **1.80 cm / 5.60 cm** | **1.84 cm / 6.54 cm** |

1.0 wins ~10% across the board — the wrist-relative 1.2 multiplier amplified
already-inflated MANO geometry, as Perplexity predicted. Recorded as the A/B
winner on IK-fidelity grounds; NOT proof that 1.0 is correct anatomy (third
scale axis still open per Perplexity). Candidate: retarget at 1.0 for the
physics canary.

## Retarget quality (observed, not assumed)

- right hand frame-task errors: mean **2.02 cm**, p95 4.3 cm, max **6.06 cm**
- left hand: mean **2.22 cm**, max **7.10 cm** (over the 6 cm reference bar —
  consistent with the documented L/R metric asymmetry residual, R/L bone 1.136)
- **No ep21B `torso_link` death signature** — errors are cm-scale task residuals,
  not the 100%-flagged/0.22-avg iteration-cap collapse. The coordinate-frame
  hypothesis is NOT reproducing on this path.

## Environment problem + resolution (why this took a council)

- `robotic-grounding:latest` kit python: has pink/pinocchio/pyrender but
  numpy 1.26 → pyarrow≥2 import fails → cannot read parquet.
- `v2d_task_library_loader:latest`: numpy 2.3/pyarrow/manotorch OK, no pink.
- Fix: run in loader image; graft pure-Python `pink 4.2.0`/`qpsolvers`/
  `loop_rate_limiters`/`viser`+deps; **PyPI-installed** osqp+clarabel+usd-core+
  imageio-ffmpeg (proper NumPy-2 wheels, reachable network); copied cmeel
  pinocchio tree (verified earlier); mounted kit `robotic_grounding` package
  first on PYTHONPATH for MJCF assets + HEAD provenance.

## Council verdicts

| Seat | Question | Verdict |
|---|---|---|
| Argon | blind wheel-graft GO? | CONDITIONAL GO for diagnostic smoke only; oracle = real-frame IK parity ≤1e-7 rad |
| Elorian | does parity clear his portability HOLD? | NO for all-paths; residual = single-solve can't prove every code path (accepted for diagnostic scope; production data needs a properly built image) |
| kimi-k3, glm-5.3 | graft compiled wheels? | NO-GO as specified — NumPy 2 loudly refuses 1.x C-extensions; import success IS the ABI oracle; pip-install preferred |
| deepseek-v4-pro, kimi-k2.7-code | | NO-GO blind graft; single solve insufficient alone |
| minimax-m3 | | budget-exhausted, no verdict |

## Gates actually passed

1. **Decode parity** (Elorian prong 1): all 12 mano/object arrays read through
   `ManoSharpaData` — identical SHA-256 fingerprints across containers.
2. **Solver parity** (Argon + Elorian prong 2): identical `run_frame_ik` call
   (production code path: `SharpaHandKinematics` → `solve_ik` → daqp) on real
   frame-0 MANO data, native kit env vs grafted env:
   **L∞ = 1.665e-15 rad (right), 1.776e-15 rad (left)** — last-ulp BLAS noise.
   Receipts: `parity_out_native.npz`, `parity_out_graft.npz` on VM.
   **Scope caveat (impact review)**: this covered ep35 *frame 0 only*, at
   `mano_to_robot_scale=1.2`. It does not establish all-frame parity or ep6
   scale-1.0 portability — those remain environment-risk residuals.
3. **ABI audit**: `scs`/`daqp` 1.x-built wheels refused/loud-failed as council
   predicted (daqp .so grafted separately and works — it imported + solved;
   PyPI wheels used where available). No silent-corruption regime observed.

## Perplexity adjudication (2026-10-28, owner-pasted)

Key load-bearing findings against our exact setup:

- **"Converged" ≠ small error**: pink's flag = error stopped changing, not
  error < tolerance. Our 1.12e-07 m repose gate and completed solves do NOT
  establish a usable grasp — `frame_task_errors` is positional norm only,
  orientation error unreported. **Next gate is contact, not lower IK error.**
- **Empty support stage is correct** for always-held object — verify mesh
  paths resolved (they did: 13,883 verts) and no stale stage picked up.
- **Gravity**: skipping `--no_ground_align` heuristic is fine; leaving the
  scene in a camera frame with unknown physical "down" is a physics hazard —
  the policy would bear a different gravitational wrench than demonstrated.
  Official E2E flow enables gravity alignment. For ep35: gravity currently
  **unobserved — record uncertainty, do not call it verified**.
- **Scale audit BEFORE normalization**: three distinct scales (world metric /
  MANO size / mano→robot 1.2 wrist-relative multiplier). Perplexity prescribes
  an A/B: current 1.2 vs `mano_to_robot_scale=1.0` vs fitted alternative;
  side-specific scaling only if a persistent unilateral problem survives.
- **Force-closure recipe**: both `env.rewards.*` AND
  `env.curriculum...params.*` must be zeroed — curriculum rewrites weights.
  Virtual-object-control decays 1.0→0 — **assisted tracking conceals failure**;
  eval must include unassisted full-episode rollout.
- **Timing**: physics 100 Hz, control 20 Hz, IK solver 200 Hz, source 30 fps —
  distinct clocks; `motion_end_frame` exclusive (421 = full clip).
- **Validity**: learned-policy trajectories on all 20 eps + reconstructed
  meshes + provenance hashes; floating hands expressly allowed; no published
  minimum checkpoint score — but smoke checkpoints are not evidence of
  meaningful learning.
- **Recommended order**: accept 0 disks → resolve gravity consistency → audit
  real robot–spoon COLLIDER geometry at init/contact frames (OBB proxy on a
  spoon is risky — bounding box mostly empty) → scale A/B → force-closure
  override audit → short assisted→unassisted physics rollout → then PPO.

## Open items

- [x] Visual replay MP4 — rendered + pulled off-VM (see table). USER GATE:
      stills show plausible hands/spoon at correct scale in a bare tilted scene;
      full-clip motion review remains with the owner.
- [x] `mano_to_robot_scale=1.0` A/B retarget — done (table above); 1.0 wins.
- [ ] Gravity estimator from permitted evidence (NOT applied yet — uncertainty
      recorded per Perplexity + our retraction discipline).
- [ ] Collider-geometry penetration audit at grasp frames (robot links vs
      spoon collider, not MANO-vs-mesh).
- [ ] Documented residual: production submission data must come from a
      properly built image, not grafted scratch env (Elorian's hold honored
      at production scope).
- [x] ep6 per-object ManoSharpaData loads — done (below); joint-scene
      composition now has a measured blocker (see ep6 frame audit).

## ep6 retarget (same session, scale=1.0, 243 frames each)

| bundle | right mean/max | left mean/max |
|---|---|---|
| `t3ego_ep6_spoon_b3` | 2.12 cm / 7.19 cm | 1.71 cm / 4.31 cm |
| `t3ego_ep6_pot_a` | identical (expected — B3 shares hand caches; same MANO trajectories → same IK errors; object identity separately proven disjoint, IoU 0.000) |

Right hand is again the weaker fit — consistent R/L asymmetry residual
(scale 1.405, bone ratio 1.136). Outputs preserved off-VM:
`~/v2d_data/t3_sharpa_smoke_20261028/ep6/ep6_retarget_out.tgz`
(sha256 4005c0d4…02d3c) + MP4 + parity npz trio.

## ep6 frame-consistency audit (CPU, frozen bytes)

[T3 ep6 CPU frame audit receipt](t3_ep6_cpu_frame_audit_20261027.json)

The loader translates EACH object independently (`_scene_align` centers the
object's own frame-0 mesh even with `--no_ground_align`), so the two retarget
outputs have world origins **29.84 cm apart** despite sharing raw camera
transforms. Direct composition displaces the relative object vector by
0.2984 m. Rebasing pot→spoon by the analytically recovered translation restores
raw relative positions to 8.9e-8 m/component and shared MANO joints to 1.5e-7 m.

**Verdict**: per-object outputs pass their frame checks; they are NOT a
joint scene. The earlier raw-scene joint gate (T3_CONTRACT_VERIFIED_20261027)
certifies the raw bundles only — it does not cover these independently
recentered Parquets. A common SE(3) contract is required before any joint
training/eval. No corrected Parquet emitted; original bytes unchanged.

## Full preservation (same session)

14,096,302-byte archive frozen on VM at 01:05 UTC, pulled off-VM, SHA-256
identical both sides (`2b2a731c…50653`). 50/50 files verified,
readability PASS on all NPZ/parquet/mesh/URDF/XML. Local:
`~/v2d_data/t3_sharpa_preserved_20261028_0105/` (archive +
`restored_20261028_010525/` + verify/readability/command receipts +
`ENV_RECEIPT.md` + kit sources at pinned HEAD). VM self-stopped on its
configured fuse at 18:28:31 MST; disk retained; nothing left only-on-VM.
