# Preservation Record — 2026-11-05

Dated ops-inventory record for GCP teardown planning. This is not a
campaign-results document; it records what preservation evidence exists
at the time resource decisions are made, and what uncertainty is
explicitly accepted by each decision.

## Verified keep-set (Nov-2 extraction)

- `~/v2d_extract_20261102/` — ~29 GB local. File-count + byte verified
  against sources per the teardown receipt; sha256 manifests under
  `verify_atier/`, `verify_durable/`, `verify_pack/`.
- GCS mirror: `gs://airtrek-ai-de887-v2d-ops/teardown_20261102/`
  (`sprint/` + `durable/` exports + receipts). Retained copy is
  billable (~$0.40/mo at ~18 GB) and counts in any "zero-cost" claim.
- Scope: the identified keep-set only. It does not cover writes after
  the extraction or uninspected remainder on source disks.

## Local selected/probe artifacts (observed 2026-11-04)

- `~/v2d_stubv2/track1_ext_v1.parquet` — 15,177,194 bytes, sha256
  `6a85d2f105bb43cc36b1a9d94c1f928896452ad92137295a4d9c404408506e29`
- `~/track1_submit/staged_submission.parquet` — 4,994,557 bytes,
  sha256 `8ed31db48dd99f2303a2a60284bc7d299e87cccd1f1a371ead654ebc34ef4849`
- `~/track1_submit/v6_probe3.parquet` — sha256
  `6e5b35dc541223641fae1bbb98b14d94e89e6f7a92236431a5dbda81ff34a12b`
- `~/track1_submit/pack_vSO_T.parquet` (selected cd_o) — **recovered
  from the submission platform 2026-11-05**, sha256
  `a0d97d0a8929f362e5dce1cc0c221126b344e372707bb6ccc2ed9b5febf1d4aa`
  matching the recorded target. Platform retrieval verified;
  `episodes_vSO_T_srcidx` repacks to identical content except the
  artifact's recorded zero `code_commit_url` (see audit §5b).

## Unresolved disk-write window

- `v2d-archive` was attached to `t1pack-cpu` ~10:18–13:07 on 2026-11-04
  (operations log, observed). Actor/session unknown; no matching
  DevTrail record. Any writes in that window are NOT covered by the
  Nov-2 extraction or its GCS mirror.
- Smallest resolution paths: owner confirms what ran; a read-only
  mount inspection (~1 VM hour, ~$0.05); or the window is accepted as
  specified abandonment.

## Resource status (as of this date)

| Resource | ~Cost/mo | Verified coverage | Unknown / remainder | Deletion basis available |
|---|---|---|---|---|
| `v2d-archive` (disk) | $8 | Keep-set verified in local + GCS copies | Nov-4 write window (above) | Verified-redundant IF window resolved, else specified abandonment |
| `t1-sprint-disk-snap` | $13.4 | `t1_pack_stage/` pulled, 31/31 sha-identical | Uninspected remainder | Specified abandonment only |
| `t2-durable-b-snap` | $11.7 | None — source disk contents uninspected | Whole contents | Specified abandonment only |
| `t3-gate1-snap` | $11.4 | None — sole T3 recovery; no off-VM export located | Whole contents | None — hold |
| `v2d-t3-env-img` | $6.2 | None — broken env (can't `import v2d.cari4d`); sole copy of reeval6 dirs (31G pack_out, 16G v2d_data, weights) | reeval6 dir contents | Specified abandonment only (t3c1 shelve decision) |
| `v2d-track1` (bucket) | ~$11 | keep-set prefixes in extraction | `t1_finish` 285 GB intermediates; ~190 GB unclassified prefixes | Object-level essential check, not prefix deletion |
| `v2d-receipts` (bucket) | ~$4 | receipts in extraction | versioning ENABLED — deletes leave billable noncurrent versions | Preserve unique evidence; purge versions explicitly on delete |
| `v2d-ops`, `v2d-t2-export` | ~$2.3 | partial | t3 manifest deps (`t3_inputs`, `t3_bridge_proto_ep18`) not prunable while paused | Defer |
| All buckets | — | — | 7-day soft-delete: deleted objects bill for a week | Factor into stop-billing date |

## Deletion decisions log

| Date | Resource | Action | Basis (verified-redundant / specified abandonment) | Uncertainty accepted |
|---|---|---|---|---|
| — | — | — | — | — |

Rules for entries above: "verified-redundant" requires a named retained
copy with verification (hash/count/receipt). "Specified abandonment"
must name the unverified contents being given up — it is a decision,
not a verification result. Unknown contents are not approved for
deletion under the keep-set rule.
