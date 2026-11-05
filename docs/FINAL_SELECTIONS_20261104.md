# Final selections and freeze outcome — 2026-11-04 ~3PM MST

Owner-confirmed on the competition UI and recorded in the campaign
submission ledger (`SUBMISSION_LEDGER_20261102` §2026-11-04). Aggregate
leaderboard displays lag submissions by up to ~24 hours — board
timestamps captured before ~2:40 PM MST on Nov-4 predate the last
uploads and are not a reliable final standing.

## Track 1 — per-board selections

| Board | Selected artifact | Score | Submission ref | Composition |
|---|---|---|---|---|
| cd_h | `track1_ext_v1.parquet` | 40.59809 | 57526835 | 11 reals + ep03/ep24 audit-clean + stub-v4 remainder |
| cd_o | `pack_vSO_T.parquet` | 88.61777 | 57961510 | real30_v5 + ep10 object-translation smoothing |
| acc_h | `staged_submission.parquet` (Oct-16) | 0.17963 ↓ | 57281958 | lowest recorded acc_h error — see note |
| acc_o | `staged_submission.parquet` (Oct-16) | 0.08356 ↓ | 57281962 | lowest recorded acc_o error — see note |
| pen | `staged_submission.parquet` (Oct-16) | 0.00000 ↓ | 57281967 | insurance candidate — vacuous zero |

`pack_vSO_T.parquet` carries sha256 prefix `a0d97d0a` and five-board
refs 57961494/57961510/57961524/57961537/57961548.

**acc/pen selection note.** acc_h/acc_o are acceleration-**error**
metrics vs the multi-view reference — lower is better (official spec:
"acceleration error … compared to MV"; the campaign's own verdicts
treated increases as regressions — `docs/ARTIFACT_COMPOSITION_
AUDIT_20261104.md`). The staged file's 0.180/0.084 are the *lowest*
recorded acc errors: near-static stub/floor trajectories sit closer to
the smooth MV acceleration profile than noisy reconstructed motion —
acc error grows monotonically with real-content fraction (staged 0.08
→ pack_v5 1.22). It is the best-scoring artifact on those boards, not
merely best-eligible; V-SO-T's acc_o −34% was a denoising (smoothing)
win, the only measured physics-metric improvement. Its pen 0.000 is
genuine but vacuous — floor-separated poses do not interpenetrate,
while real-content artifacts carry ~0.016 measured interp. The honest
read: real content won the Chamfer boards; a degenerate-metric
advantage (static ≈ smooth reference) won the physics boards — not
recovered interaction quality.

**Measured campaign outcomes.** The human-directed, agent-assisted
campaign improved selected Track-1 human Chamfer from 67.09885 to
40.59809 and object Chamfer from 422.22380 to 88.61777 relative to the
October-16 scored submission (receipt
`track1_insurance_submit_receipt_20261016.json`) — approximately 39.5%
and 79.0% reductions. Newer candidates regressed on the physics boards,
so the final selections retained the October-16 artifact on
acc_h/acc_o/pen. These are within-campaign submission improvements —
not evidence of state-of-the-art performance or of a causal memory-layer
effect; the producing changes behind each row are dated in the campaign
ledger. Falsifier: receipt review showing non-comparable evaluation
conditions or ineligible better-scoring configurations.

Not selected: `v6_probe3.parquet` (sha256 `6e5b35dc…12b`, 740,780 rows)
was uploaded and scored on all five boards on Nov-4 —
cd_h 62.41 (57999543) · cd_o 88.74 (57999562) · acc_h 1.12 (57999582) ·
acc_o 1.78 (57999606) · pen 0.016 (57999621) — but dominated on cd_o by
0.12 and elsewhere. It remains the proven 29-real-episode fallback and
empirically settled that a placeholder-containing artifact can score.

Caveats retained: the cd_h selection stands unless a manual audit
disqualifies stub content; `staged_submission` is an October-16
insurance artifact whose per-episode composition predates the current
manifest audit (it is also the baseline of the improvement table
above). Selection ≠ category approval — see eligibility notes
below.

## Track 2 — per-board selections

| Board | Selected artifact | AUC | Refs / evidence |
|---|---|---|---|
| tier-1 boards | `track2_blitz30_official.csv` | 0.20048 | resubmit receipts `upload_receipt_tier1_probe_20261022` (+resubmit after board reset; ledger §31/40) |
| tier-2 boards | `track2_blitz30_official.csv` | 0.20048 | auc 57505039 · sp-sr 57505058 · mp-sr 57505071 · mppe 57505083 |

The selected file is a uniform 30-episode fleet trained and rolled
under released Tier-2 conditioning — disclosed in its own submission
message and recorded reproducibility-audit-clean in the ledger. The
Oct-31 six-episode input-lineage finding below applies to a different
audited output set, not to this selected file.
| tier-3 boards | `track2_tier3_learned30_v3.csv` | 0.00000 | sha `90221966…`; auc 57715449 · sp-sr 57715468 · mp-sr 57715497 · mppe 57715525 — only own-reconstruction entry; scored provisional candidate, eligibility unresolved on the disclosed human-input lineage question |

A Nov-3 provisional selection record (clean-input candidates
`submission_t1_tier1.csv` / `submission_t2_tier2_c6d1.csv`) was
superseded by these final UI selections. GT-argmin-derived variants
(bestof/mix30) were retained as diagnostics only, not candidates.

## ep04 — upstream complete, downstream fit missed the window

- The clean reconstruction completed and receipted (574 crop-aware
  frames, sha256 `e454dbf0…`, spot A100 ~$3–5) — but the audited
  T=803 replacement row never landed inside the freeze window, so the
  v6 candidate shipped an ep04 placeholder instead.
- The surviving downstream fit (ep04-bridged f64) was still running on
  `t1pack-cpu2` at ~211 min / ~260% CPU at 2:55 PM — non-preemptible,
  left running for post-cutoff value only.
- The unbridged fit died when `t1pack-cpu` was deleted (~1:4x PM;
  audit log shows `compute.instances.deferredDelete` by system@google
  ~4h post-creation — consistent with a `scheduling.maxRunDuration`
  fuse set at creation; the earlier "SA automation" attribution was
  corrected in the ledger); boot disk auto-deleted. Retained campaign
  files were locally preserved
  (sha256 parity); the unfinished unbridged computation was lost with
  the VM.
- ep04 remains simultaneously done and not-done across bucket prefixes;
  graft/reconciliation is queued for the pack audit
  (`STATUS_20261104.md`).

## Eligibility and disposition — what is and isn't settled

- **T3 board entry**: the organizers' stated treatment of
  Tier-2-conditioned rollouts was adverse as a class; our tier-3 entry
  is the only own-reconstruction candidate — a scored provisional
  entry whose eligibility is unresolved on the disclosed human-input
  lineage question (flagged at-risk in the ledger).
- **Displayed-vs-selected (observed Nov-4 board, ~21:3x UTC):** the
  Track-2 Tier-3 leaderboard displays our *best-scoring* entry at
  ~11th of 19 teams (AUC 0.2120, last entry Nov-2) — that entry is a
  Tier-2-conditioned artifact, ineligible on this board and **not**
  our selected submission. The selected own-reconstruction entry
  scored 0.00000. The displayed and selected candidates differ by
  ~0.212 AUC — a between-candidate comparison, not an isolated
  measurement of the effect of conditioning. The displayed rank is
  not claimed as an eligible final result.
- **Tier-2 finding**: the Oct-31 input-lineage audit (six episodes
  hash to released Tier-1 inputs under Tier-2 manifests) stands as a
  documented finding on specific artifacts; acceptance for the
  intended tier or a disclosed hybrid category is not established.
- **Reading the standings**: scored ≠ verified-eligible, and
  ineligible ≠ disqualified — a packaging failure, an eligibility
  failure, and a disqualification are three different outcomes, the
  last being an organizer decision rather than an automatic
  consequence of an invalid artifact. Our own audit showed how
  difficult lineage is to establish even with full access to our
  files and receipts; that supports caution about displayed
  standings without establishing that other teams made similar
  mistakes. Final position may change in either direction after
  organizer review.
- **ep22**: passed original kinematic checks; historical
  source-checkpoint binding unresolved (no NPZ→checkpoint hash-binding
  receipt located; explicit risk decision preserved).
- **v6 candidate**: 30/30 structural, 29/30 artifact-valid (ep04 stub
  only); ep10 fp32↔f64 cross-check incomplete.
- No organizer ruling on the exact selected configurations is on file
  beyond the noted board-state rulings; scoring is not approval.

## Delivery status

| Obligation | State |
|---|---|
| Selected artifacts on boards | Confirmed on UI (Nov-4 ~3PM MST) |
| Reproduction container for selected submissions | **Open obligation** — no dedicated organizer container built yet (`pipeline/vertex/` is the internal worker image) |
| Stella evaluator handoff | Prepared for separate delivery — not yet handed off |
| Repository access for organizers | Invite target identified (`Nvidia-V2D-Challenge`); delivery to be confirmed |
| Producing commit for probe3 rows | `v2d-submission@102f16e` — present on `main`. Older selected artifacts predate per-file commit locking; their producing chains resolve through the ledger and receipt names above, not this commit |

Full chronology and receipt paths: `docs/TECHNICAL_REPORT.md` (Nov-4
closeout) and `docs/STATUS_20261104.md`.
