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
| acc_h | `staged_submission.parquet` (Oct-16) | 0.17963 | 57281958 | insurance candidate |
| acc_o | `staged_submission.parquet` (Oct-16) | 0.08356 | 57281962 | insurance candidate |
| pen | `staged_submission.parquet` (Oct-16) | 0.00000 | 57281967 | insurance candidate |

Not selected: `v6_probe3.parquet` (sha256 `6e5b35dc…12b`, 740,780 rows)
was uploaded and scored on all five boards on Nov-4 —
cd_h 62.41 (57999543) · cd_o 88.74 (57999562) · acc_h 1.12 (57999582) ·
acc_o 1.78 (57999606) · pen 0.016 (57999521) — but dominated on cd_o by
0.12 and elsewhere. It remains the proven 29-real-episode fallback and
empirically settled that a placeholder-containing artifact can score.

Caveats retained: the cd_h selection stands unless a manual audit
disqualifies stub content; `staged_submission` is an October-16
insurance artifact whose per-episode composition predates the current
manifest audit. Selection ≠ category approval — see eligibility notes
below.

## Track 2 — per-board selections

| Board | Selected artifact | AUC | Note |
|---|---|---|---|
| tier-1 boards | `track2_blitz30_official.csv` | 0.20048 | audit-clean provenance fleet; oracle-selected diagnostics excluded |
| tier-2 boards | `track2_blitz30_official.csv` | 0.20048 | same file |
| tier-3 boards | `track2_tier3_learned30_v3.csv` | 0.00000 | only own-reconstruction entry; weak-but-legal |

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
- The unbridged fit died when `t1pack-cpu` was deleted by compute-SA
  automation (~1:4x PM); boot disk auto-deleted. **Zero artifact loss**
  — local sha256 parity held across all retained objects.
- ep04 remains simultaneously done and not-done across bucket prefixes;
  graft/reconciliation is queued for the pack audit
  (`STATUS_20261104.md`).

## Eligibility and disposition — what is and isn't settled

- **T3 board entry**: the organizers' stated treatment of
  Tier-2-conditioned rollouts was adverse as a class; our tier-3 entry
  is the only own-reconstruction candidate (weak-but-legal). Its
  released-T2 human-input stream is flagged at-risk in the ledger.
- **Tier-2 finding**: the Oct-31 input-lineage audit (six episodes
  hash to released Tier-1 inputs under Tier-2 manifests) stands as a
  documented finding on specific artifacts; acceptance for the
  intended tier or a disclosed hybrid category is not established.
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
| Producing commit for probe3 rows | `v2d-submission@102f16e` — present on `main` |

Full chronology and receipt paths: `docs/TECHNICAL_REPORT.md` (Nov-4
closeout) and `docs/STATUS_20261104.md`.
