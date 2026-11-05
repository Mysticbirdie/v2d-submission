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

## 2. Mechanical explanation (labeled interpretation)

*Interpretation — consistent with the observed scores and trend, but
not isolated by controlled comparison:*

- **acc boards:** the metric measures |a_pred − a_mv|. *We interpret*
  the staged win as near-static trajectories sitting close to the
  smooth MV acceleration profile while real reconstructions inject
  per-episode acceleration noise (jitter, residual yaw winding per
  §7c). Reconstruction quality and acc score moved in *opposite*
  directions on this roster — the same degenerate-metric family as
  the stub "statue" floor in §7c — but the scores alone do not
  isolate this mechanism.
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
(`~/v2d_stubv2/`, `~/track1_submit/`) and pack staging npz classified
by per-vertex coordinate variance across real frames (sentinel
999999 excluded; row_id `t1_{ep}_{frame}_{mesh}_{vtx}`). mean std
< 0.001 ⇒ frozen; > 0.001 ⇒ motion-carrying. Frozen episodes were
then compared coordinate-for-coordinate against `track1_stubv4.parquet`
(the known all-stub baseline) for **exact placeholder match**.

**Three-tier classification** (comparison script preserved at
`artifact_scan_20261104.py` alongside this doc):
- **exact-placeholder-match**: frozen AND identical row-ID set AND
  all x/y/z coordinate values equal to stubv4 (verified: zero
  duplicate keys, empty symmetric difference on all 17 ext_v1
  episodes — coordinate-identical on complete episodes, not merely
  the common-row intersection)
- **frozen-nonmatching**: frozen signature, not stubv4-identical —
  establishes frozen content differing from the stub baseline;
  generator origin must come from receipts, not the comparison
- **motion-carrying**: reconstructed content present; does *not*
  establish which lane produced it or its quality
- **unknown**: insufficient evidence (none remaining in this roster)

**Classifier bound:** no episode among those inspected was real yet
frozen — minimum observed motion on known-real episodes was 0.057
(mean per-vertex std across frames, submission coordinate units)
against the 0.001 threshold. That bounds the falsifier class to the
inspected corpus only; it does not prove a stationary real
reconstruction could never occur elsewhere.

| Artifact | Board | Motion-carrying | Frozen | Tier |
|---|---|---|---|---|
| `staged_submission.parquet` (Oct-16) | acc_h, acc_o, pen | ep00 (0.175) | ep01–29 | **frozen, nonmatching to stubv4** (0–48% coord-match) — staged-floor origin documented by the historical receipt, not by this comparison |
| `track1_ext_v1.parquet` (Oct-22) | **cd_h** (selected) | 13: {00,01,03,05,06,11,12,16,17,24,26,27,29} | 17: {02,04,07,08,09,10,13,14,15,18,19,20,21,22,23,25,28} | **exact-placeholder-match** — all 17 coordinate-identical to stubv4 over identical row-ID sets; moving set = vast.ai-11 + ep03 + ep24 exactly; vast.ai-11 still carry unresolved-*source* provenance |
| `v6_probe3.parquet` (Nov-4, probe) | probe fallback | 29 | ep04 | **exact-placeholder-match** — ep04 coordinate-identical to stubv4; "29/30 artifact-valid" confirmed on submitted bytes |
| `episodes_real30_v5/` staging (pack_v5 base) | — | 29 npz | ep04 npz | **staging roster observed** — npz-level frozen/motion scan only; v6_probe3 (submitted sibling on same base) corroborates but does not bind |
| `episodes_vSO_T/` staging (pack_vSO_T) | **cd_o** (selected) | 29 npz | ep04 npz | **staging roster observed — binding tested, not recovered** — see §5 rebuild record |
| `track2_blitz30_official.csv` | T2 t1/t2 (selected) | n/a — rollouts, not reconstructions | n/a | uniform 30-episode fleet on released Tier-2 conditioning; own audit clean |
| `track2_tier3_learned30_v3.csv` | T2 t3 (selected) | 29/30 reconstructed conditioning (ep21 only `t3_canary` form) | ep21 non-recon | eligibility unresolved on human-input lineage |

Submitted-byte sha256 (local copies, observed 2026-11-04):
`track1_ext_v1.parquet` `6a85d2f105bb43cc36b1a9d94c1f928896452ad92137295a4d9c404408506e29` ·
`staged_submission.parquet` `8ed31db48dd99f2303a2a60284bc7d299e87cccd1f1a371ead654ebc34ef4849` ·
`v6_probe3.parquet` `6e5b35dc541223641fae1bbb98b14d94e89e6f7a92236431a5dbda81ff34a12b`.

**ep22 note:** frozen in ext_v1 (stub placeholder slot — consistent
with it not being among the 13 real slots) but motion-carrying in
real30_v5/vSO_T. Motion is observed; which recon lane produced the
ep22 slot remains unresolved per the ledger.

**Provenance bound:** exact-match establishes *what* the frozen slots
contain (stubv4 generator output); the moving slots' *which-lane*
bindings stay at receipt level (vast.ai-11 unresolved-source; ep22
lane unresolved). Motion thresholds alone cannot distinguish a still
real subject from a placeholder — the exact-match tier is what
carries the placeholder claim here.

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

## 5. Audit closed — 2026-11-04 (reviewer-accepted)

Frozen. Standing conclusion: the inspected artifacts contain the
reported mixtures of motion-carrying and frozen content; the ext_v1
and probe3 placeholder episodes exactly match the known stubv4
baseline (identical row-ID sets, no duplicate keys, all coordinates).

**Retained distinction:** the cd_o staging-to-upload check was closed
by *documenting an unavailable binding, not recovering it* — the
submitted `pack_vSO_T.parquet` composition remains unverified;
the selected uploaded binary has not been recovered from the
local and bucket locations checked. Platform-side retention
and retrieval remain unverified.
Reopen only if new evidence (the uploaded bytes, or a verified
staging-to-upload hash chain) materializes.

The comparison script `artifact_scan_20261104.py` is preserved
alongside this doc for independent reruns against the same inputs.

### 5a. Binding attempt record — 2026-11-04 (post-close addendum)

A rebuild attempt was run against the recorded chain
`episodes_vSO_T → episodes_vSO_T_srcidx → pack a0d97d0a8929f362`
(SPRINT_BOARD:217/354) using the kit packer
(`v2d_submission_kit/tools/pack_reconstruction.py`, pyarrow 26.0.1):

- **Process validation:** rebuilding `episodes_real30_v6` reproduces
  the submitted `v6_probe3.parquet` **byte-for-byte** —
  sha256 `6e5b35dc…12b` (matches the recorded prefix). The pack
  pipeline is byte-deterministic across this environment.
- **Direct-route check:** packing `episodes_vSO_T` directly fails
  under the tested packer (ep13 arrays 344 < scored 370). The
  remapped staging is a viable candidate input, but its identity
  with the historical pack input is unverified.
- **Result:** `episodes_vSO_T_srcidx` rebuild produces
  `666745ad…`, and **no commit stamp among all 281 commits in either
  repo (Oct-30→Nov-6)** yields the recorded `a0d97d0a8929f362`.
- **Conclusion:** rebuilds from the available vSO_T remapped staging
  did not match the recorded target hash under the attempted
  configurations. Without the original selected file, the location
  and cause of the mismatch — coordinates, row order, metadata,
  other serialized fields, historical packing code/options/
  dependencies, an uncommitted working-tree difference (not a
  different commit stamp), or an incorrectly associated target-hash
  record — cannot be determined. The staging-to-upload binding
  remains unestablished, now with documented unsuccessful
  reconstruction attempts. Roster observations stand for the
  *staging* artifact only.

### 5b. Resolution — 2026-11-05 (binding established at content level)

The selected uploaded binary **was retrieved from the submission
platform** and now sits at `~/track1_submit/pack_vSO_T.parquet`,
sha256 `a0d97d0a8929f362e5dce1cc0c221126b344e372707bb6ccc2ed9b5febf1d4aa`
— matching the recorded target hash. Platform-side retention and
retrieval are therefore verified for this artifact, superseding the
"not recovered / unverified" language above.

Running the current kit's `verify_container.py` repack check
(`kit/eval_reconstruction.py` over `episodes_vSO_T_srcidx`) produces
content **identical** to the recovered submitted file — same row set
and all value columns — **except the `code_commit_url` column**: the
submitted artifact records
`…/commit/0000000000000000000000000000000000000000`. The §5a byte
mismatch is explained by that column alone: the file was packed
without a real commit stamp, so any rebuild stamped with an actual
commit differs by exactly that column. The staging-to-upload binding
(`episodes_vSO_T_srcidx` → `a0d97d0a`) is established at the content
level; the residual defect is the artifact's zeroed commit-URL
provenance field, which is recorded and disclosed rather than
rewritten.
