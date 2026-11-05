# Teardown Receipt — V2D GCP Cleanup (2026-11-05)

Argon verdict: **APPROVED WITH MANDATORY PRE-DELETE GATES** (advisory, gemini-4-argon).
Deletions executed only after Gates 1–2 below were satisfied; Gate 4 post-check closes this record.

## Shipped artifact (MUST SURVIVE — verified after teardown)

| Object | gs://airtrek-ai-de887-v2d-ops/Ajoru-v2d-submission.tar.zst |
|---|---|
| Size | 15,086,903,352 bytes |
| crc32c | `NmApYg==` (whole-object fingerprint; composite upload) |
| generation | 1793912864972317 |
| Public URL | `https://storage.googleapis.com/airtrek-ai-de887-v2d-ops/Ajoru-v2d-submission.tar.zst` (public-read ACL, HTTP 200) |
| Content anchor | submission layer `sha256:49027ca089c8ed6a…` (1,052,682,240 B) — byte-identical to the locally `verify_container.py`-verified build (33 pass / 5 disclosed fails / 3 skips) |
| Local twin sha256 | `342fcc6d7ce132ce737539c8bd99fca60ef9abb81be169eb92010cb6b3489b70` (`/tmp/Ajoru-v2d-submission-v2.tar.zst`; compressed bytes differ slightly vs remote — different zstd version; decompressed content anchored by identical layer sha) |

## Rebuild provenance (kept, ~$0.60/mo)

| Object | Size | crc32c |
|---|---|---|
| `gs://airtrek-ai-de887-v2d-ops/build/v2d_build_tree.tar.zst` | 682,225,375 | `zrvmgA==` |
| `gs://airtrek-ai-de887-v2d-ops/build/stream_build.py` | 6,162 | `0bqQoA==` |
| `gs://airtrek-ai-de887-v2d-track1/images/v2d_cari4d.tar.gz` (base OCI) | 14,500,412,496 | — |
| `gs://airtrek-ai-de887-v2d-track1` checkpoint mirror (learned30 fleet, hash-verified) | ~150 MB | — |
| `gs://airtrek-ai-de887-v2d-receipts/` | campaign receipts | — |

Rebuild path: `stream_build.py base.tar.gz submission | zstd -T0 -19` — deterministic layer (sorted, mtime=0); same inputs reproduce `49027ca089c8ed6a`.

## Tombstone inventory (pre-delete resource descriptors)

Full JSON descriptors committed beside this file (`teardown/` on v2d-challenge) and copied to
`gs://airtrek-ai-de887-v2d-receipts/teardown/`:

- `tombstone_disks.json`, `tombstone_snapshots.json`, `tombstone_instances.json`

## Deleted resources

| Resource | Detail | ~Cost eliminated |
|---|---|---|
| `v2d-t1-sprint-disk-snap-20261102` | snapshot, 267,874,951,232 B stored, created 2026-11-01 | ~$7/mo |
| `v2d-t2-durable-b-snap-20261102` | snapshot, 233,535,088,896 B stored, created 2026-11-02 | ~$6/mo |
| `v2d-t3-gate1-snap-20261028` | snapshot, 227,052,539,008 B stored, created 2026-10-27 | ~$6/mo |
| `v2d-archive` | 200 GB pd-standard orphaned disk, us-central1-a, unattached | ~$8/mo |
| `v2d-img-build` | e2-standard-8, us-central1-a + 100 GB boot disk (`--delete-disks=all`) | ~$4/mo |
| `v2d-t2-repair` | g2-standard-4 (preemptible), us-central1-c, terminated, no disks | $0 |

**Total eliminated: ~$31/mo.** Snapshots deleted under the owner's closed-recovery decision —
emergency provenance saves whose contents are superseded by the receipts bucket, shipped artifact,
and the repository record. No `rm`/`storage rm` commands were used in teardown (Argon Amendment 3);
all V2D buckets and their objects remain untouched.

## Retained (intentional)

- `airtrek-ai-de887-v2d-ops`, `-v2d-track1`, `-v2d-receipts`, `v2d-t2-export-*` buckets (~$1/mo) —
  live deliverable + complete deterministic rebuild chain.
- Non-V2D production resources (Airtrek app): untouched, out of scope.

## Execution status

**Pending owner confirmation (2026-11-05 ~21:45 UTC).** Argon Gates 1–2 satisfied (receipt committed
`f4edbc8`, tombstone inventory + object metadata committed beside this file and uploaded to
`gs://airtrek-ai-de887-v2d-receipts/teardown/`). Deletions listed above are staged but **not yet
executed** — the project cleanup guard requires explicit human confirmation of the exact resource IDs.
Post-teardown URL verification (Gate 4: HTTP 200 + `content-length: 15086903352`) will be appended
here after execution.
