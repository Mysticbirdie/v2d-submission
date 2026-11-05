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

**Scan method (2026-11-04, observed):** submitted parquet bytes
(`~/v2d_stubv2/`, `~/track1_submit/`) and pack staging npz files were
classified by per-vertex coordinate variance across real frames
(sentinel frame 999999 excluded; row_id `t1_{ep}_{frame}_{mesh}_{vtx}`).
mean std < 0.001 ⇒ frozen/placeholder; > 0.001 ⇒ motion-carrying.
Motion observed ⇒ slot carries reconstructed content, but does **not**
by itself establish which lane produced it or its quality.

| Artifact | Board | Motion-carrying | Frozen/placeholder | Status |
|---|---|---|---|---|
| `staged_submission.parquet` (Oct-16) | acc_h, acc_o, pen | ep00 (0.175) | ep01–29 (29 frozen) | **observed** — matches "ep0 real + staged floor" claim |
| `track1_ext_v1.parquet` (Oct-22) | **cd_h** (selected) | 13: {00,01,03,05,06,11,12,16,17,24,26,27,29} | 17 frozen: {02,04,07,08,09,10,13,14,15,18,19,20,21,22,23,25,28} | **observed** — exact match to vast.ai-11 + ep03 + ep24 claim; vast.ai-11 still carry unresolved-*source* status |
| `v6_probe3.parquet` (Nov-4, probe) | probe fallback | 29 | ep04 only | **observed** — "29/30 artifact-valid (ep04 stub)" confirmed |
| `episodes_real30_v5/` staging (pack_v5 base) | — | 29 npz | ep04 only | **observed** at source level |
| `episodes_vSO_T/` staging (pack_vSO_T) | **cd_o** (selected) | 29 npz | ep04 only | **observed** roster; ep10 smoothing is a within-real-episode modification — receipt-level, not detectable by this scan |
| `track2_blitz30_official.csv` | T2 t1/t2 (selected) | n/a — rollouts, not reconstructions | n/a | uniform 30-episode fleet on released Tier-2 conditioning; own audit clean |
| `track2_tier3_learned30_v3.csv` | T2 t3 (selected) | 29/30 reconstructed conditioning (ep21 only `t3_canary` form) | ep21 non-recon | eligibility unresolved on human-input lineage |

**ep22 note:** frozen in ext_v1 (stub placeholder slot — consistent
with it not being among the 13 real slots) but motion-carrying in
real30_v5/vSO_T. Motion is observed; which recon lane produced the
ep22 slot remains unresolved per the ledger.

Stub-v4 = frozen static placeholder rows (human stream
`root_span=(0,0,0)`, poseAcc ~0.0002 vs real ~0.046 per §7c).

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
