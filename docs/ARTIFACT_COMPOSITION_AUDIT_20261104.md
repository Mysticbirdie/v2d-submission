# Selected-artifact composition + metric-direction audit — 2026-11-04

Purpose: the reviewer's named audit — per-episode classification of
selected artifacts (reconstructed vs static/spawn/floor/placeholder)
and the scorer mechanics behind the physics-board outcomes.

## 1. Metric-direction finding (correction to the Nov-4 note)

**acc_h / acc_o are acceleration-error metrics vs the multi-view (MV)
reference — lower is better.** Evidence chain:

1. Official spec (challenge page): "acceleration **error** of joints /
   object compared to MV" — error semantics, physical-plausibility axis.
2. `TECHNICAL_REPORT.md` §7b header: "Scores are the official boards'
   returned values (**lower-better**, cm)" — declared at authoring.
3. `t1_ext_v1_result_20261022.md`: acc_h rising 0.442→0.534 labeled
   "**regressed**" — contemporaneous verdict, unambiguous.
4. Nov-4 probe lane (`SUBMISSION_LEDGER_20261102` §probe): V-SO-T
   acc_o 1.218→0.806 labeled "measured **win** (−34%)"; V-SH rising
   to 1.12666 labeled "**failed**"; V-SH note calls the quantity
   "reference-based acc **error**" verbatim.
5. Monotone signature: acc error grows with real-content fraction —
   staged 0.084 < stubv2 0.139 < stubv4 0.180 < real11 0.345 <
   real14 0.370 < real17 0.447 < pack_v5 1.218 (acc_o series).

The `↑` glyphs in the ledger table header and real20's "best acc-h
board score" side-note are **mislabeled annotations** — the only two
spots in the record inconsistent with the verdicts, the tech report,
and the official metric names. Ledger annotated accordingly.

**Consequence:** the Nov-4 selections-page note + README row claiming
"accuracy metrics are higher-is-better; real reconstructions scored far
higher" are inverted. Corrected this audit: the staged file's
0.180/0.084 are the *lowest recorded acc errors* — it is the
best-**scoring** artifact on those boards, not merely best-eligible.

## 2. Mechanical explanation (mechanism: inferred from evidence)

- **acc boards:** the metric measures |a_pred − a_mv|. Near-static
  stub/floor trajectories sit close to the smooth MV acceleration
  profile; real reconstructions inject per-episode acceleration noise
  (jitter, residual yaw winding per §7c). Reconstruction quality and
  acc score therefore moved in *opposite* directions on this roster —
  the same degenerate-metric family as the stub "statue" floor in §7c.
  V-SO-T's −34% acc_o was a *denoising* win (object-translation
  smoothing), the only measured physics-metric improvement — smoothing
  a noisy real trajectory, not better reconstruction.
- **pen board:** floor-separated/static poses trivially satisfy
  non-interpenetration — 0.000 is real but vacuous; real content
  carries ~0.016 measured interp.
- **cd boards:** genuine aggregate gains (67.10→40.60, 422.22→88.62)
  but §7c's decomposition bounds the reading: stub rows hold a
  ~35–41cm floor via the statue mechanism, and the per-episode CD-H
  worsening was yaw drift — Chamfer gains mean better aggregate
  surface distance, not uniformly better motion.

## 3. Per-episode composition of selected artifacts

| Artifact | Board | Real reconstructed | Stub/placeholder | Notes |
|---|---|---|---|---|
| `staged_submission.parquet` (Oct-16) | acc_h, acc_o, pen | ep00 only | 29 staged-floor rows | composition predates manifest audit; ledger-level claim |
| `track1_ext_v1.parquet` (Oct-22) | **cd_h** (selected) | 13: vast.ai-11 {00,01,05,06,11,12,16,17,26,27,29} + ep03 + ep24 | 17 stub-v4: derived complement {02,04,07,08,09,10,13,14,15,18,19,20,21,22,23,25,28} | only t1_000003_*/t1_000024_* rows differ from real11 — receipt-verified; vast.ai-11 carry unresolved-source status |
| `pack_vSO_T.parquet` (Nov-4) | **cd_o** (selected) | 29 real (all except ep04) | ep04 placeholder (upstream-done, missed pack window) | real30_v5 base + ep10 objT smoothing; 9 episodes fresh-recon {07,08,13,14,19,20,23,25,28}; ep22 in-pack w/ unresolved provenance; roster inferred from shared real30_v5 base + v6 sibling's "29/30 artifact-valid" |
| `track2_blitz30_official.csv` | T2 t1/t2 (selected) | n/a — rollouts, not reconstructions | n/a | uniform 30-episode fleet on released Tier-2 conditioning; own audit clean |
| `track2_tier3_learned30_v3.csv` | T2 t3 (selected) | 29/30 reconstructed conditioning (ep21 only `t3_canary` form) | ep21 non-recon | eligibility unresolved on human-input lineage |

Stub-v4 = frozen static placeholder rows (human stream
`root_span=(0,0,0)`, poseAcc ~0.0002 vs real ~0.046 per §7c).
Derived stub lists marked *derived*; receipt-verified facts marked
*verified*; roster inferences marked *inferred*.

## 4. Claims now corrected in-repo

- `FINAL_SELECTIONS_20261104.md` acc/pen note → rewritten to
  lower-better semantics (staged = lowest acc error; pen vacuous;
  ledger arrows mislabeled).
- `README.md` T1 acc/pen row → "real reconstructions scored up to
  1.12" (read as better under ↑) replaced with the error-metric
  reading.
- `SUBMISSION_LEDGER_20261102.md` table header → dated direction
  annotation appended (arrows mislabeled; verdicts + official names
  govern).
