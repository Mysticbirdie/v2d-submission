# V2D Preservation Export Manifest — 2026-11-06

Status: **EXPORT COMPLETE — NOT A DELETION APPROVAL.**
All 15 approved units are exported, hashed, and readability-verified at
`gs://airtrek-ai-de887-v2d-receipts/preserve/`. Source disks, snapshots, and VMs
remain intact pending a separate, explicit deletion approval.

## Scope

Export of all campaign working data judged unique (not duplicated in retained
buckets, the repository, the container image, or the build tree) from:

- `v2d-t1-sprint` snapshot disk (`/mnt/t1s`) — richest surviving home tree
- `v2d-t2-durable-b` snapshot disk (`/mnt/t2d`) — delta files only
- `v2d-t3-gate1` snapshot disk (`/mnt/t3g1`) — extras + the one differing
  `t2_export/track2_donor_eval.py`
- `v2d-archive` persistent disk (`/mnt/archive`) — extras not held elsewhere

Excluded by policy and **not exported**: `.env*` (incl. `.env_v2d`),
`.config/gcloud`, `.ssh`, `.gsutil`, `.docker`, `.aws`, `.gnupg`, `.nv`,
`.cache`, `.conda`, `.local`, `snap`, plus re-provisionable infra trees
(`v2d_kit`, `v2d_data`, `v2d_weights`, `retarget_venv`, conda envs).
Credential files remain on their source disks for owner-private handling.

## Method

Per unit: `tar` (exclusions applied) | `zstd -3` → `gs://…-receipts/preserve/`
with (a) a file-level source manifest (`size path` per file), (b) a receipt
recording `sha256` of the exact archive bytes, server-side `crc32c`, byte size,
and member count obtained by decompressing the shipped archive end-to-end
(`zstd -dc | tar -t`) — the readability test. Object names were canonicalized
(`t1s__t2_export`, `t1s__kaggle_export` were first uploaded under `u_*`
temporary names and server-renamed; no `u_*` objects remain).

## Export units — all 15 landed, 79.1 GiB

| Unit | Source (disk → path) | Bytes | SHA-256 | CRC32C | Members |
|---|---|---|---|---|---|
| t1s__v2d_t3 | t1s `v2d_t3/` | 23,905,804,147 | 13d85823d6123fb09d188cfe522d681b0f9eeb2e7fcb5ec6754b0daca057fe22 | asTbGg== | 45,573 |
| t1s__t2_export | t1s `t2_export/` | 20,353,644,079 | 798e4ec7cee68c37b9692b8edf211e6e028d98d49b3891d1346c4e8d43be9a0d | BBVQ9g== | 5,323 |
| t1s__t1_upgrade | t1s `t1_upgrade/` | 9,404,310,759 | 3f6b855bd5ee195efc9c1cce7b2b9b1fafdd64f3fbdec18f911816707f81a908 | 5nskzQ== | 285 |
| t1s__kaggle_export | t1s `kaggle_export/` | 8,661,956,497 | 26fe3b95c5efc8de43359b9be962ad02bef2dc7097f5eb514838f0ec46322ef4 | rsE9Zw== | 1,358 |
| t2d__delta | t2d home delta (774 files) | 6,233,961,339 | d10061ac64b0968c97977b76bab892ec4f30b6b5ea1830cd5cc8830eda6dd9f3 | /6lGfw== | 774 |
| t1s__t3_dirs | t1s `t3_*` dirs | 4,927,078,342 | 5d53dacc30054626d7c280784eee7c7b2907581b35f12f14d7b5ec4c80b31f2d | 54O10g== | 7,272 |
| t1s__t2_dirs | t1s `t2_*`/`t1_pack*` dirs | 3,511,245,779 | 1ebec1413fdca4763d343e064d7a9d2c8314468c0f372ef939b25942cb2043ef | rt6+iw== | 587 |
| arch__durable_misc | archive `durable/` extras | 3,113,506,931 | f332931dd4e95674aa6cf18e441b68b769eeb860c35ab1938728dc4815a47d7f | 8YEVcA== | 227 |
| t1s__track1_out | t1s `track1_out/` | 1,969,182,157 | c264a9ce8e8ce6d9edc2e5fc4050f44abc45f84a0d28bcef721a090e0d45e47b | PxjtyA== | 142 |
| t1s__roster_dirs | t1s roster dirs | 1,241,262,392 | e06bbbcf33bb23b6af5cca9646a5e7cc22fdcc526848d683469f2c9e30529d1f | 4gdXwg== | 831 |
| t3g1__extras | t3g1 extras + `t2_export/track2_donor_eval.py` | 784,956,573 | 15c9da32ec997842bcfece39fd5dc8edd2e361b8a4d82f4f27e62a683721820a | odDjhg== | 354 |
| t1s__misc_dirs | t1s blitz/scripts/verify | 394,541,929 | 3135f3f7a1d0ff392ba6a1637d1a9c152b95d4552b0331250bdcddbd0bab7064 | 3awAvw== | 405 |
| arch__durable_b_extras | archive `durable_b_extras/` | 351,317,995 | b198c0ae5153e397058b3baef10950e766ac4ee6c975cc7f328a684a3fb0469c | YBZLwA== | 129 |
| t1s__track1_in | t1s `track1_in/` | 70,385,043 | d181647e3bba7e27049792139a9b2de21581d7a2bce50037235f606d17abc417 | yytM1g== | 16 |
| t1s__home_files | t1s home loose files (106) | 7,167,081 | 00bf5ed1ead0a9b292690a88350190c734b9017a0cdb901faf1e2f944ed7fe53 | NcfsVw== | 105 |

Receipts live at `preserve/_receipts/` (15 objects); per-unit file manifests at
`preserve/<unit>.manifest`.

## Credential handling

- `arch__durable_b_extras` contains `durable_b_extras/.env_v2d` — a real
  credential file. It is **excluded from the archive** (`--exclude=.env*`) and
  its manifest line is annotated `# EXCLUDED-CREDENTIAL not-in-archive`.
- Two units (`t1s__t2_export`, `t1s__kaggle_export`) were initially skipped by
  a conservative name-filter (false positives: warp `.envs` kernel-cache names,
  `simple_tokenizer.py` weight files). Re-inspected: zero real credentials;
  uploaded with corrected manifests.
- `.config/gcloud` trees are excluded everywhere; no credential material is in
  any exported object.

## Duplication evidence (decides alternates' fate — pending separate approval)

| Pair / set | Evidence | Result |
|---|---|---|
| `track1_out` t1s ↔ archive | full `diff -r` + name/size manifests | **byte-identical** |
| `v2d_t3` t1s ↔ t2d | `diff -r` (45,162 files) + name/size | **byte-identical** (56 diff lines = dead-symlink noise both sides) |
| `t1_upgrade` t1s ↔ archive | `diff -r` round-2 | **byte-identical** |
| `t2_export` t1s vs t2d/t3g1 | full `diff -rq` | t1s = **strict superset**; t3g1's only delta = `track2_donor_eval.py` (exported in `t3g1__extras`) |
| `t2_pack_set` t2d ↔ archive | name+size manifest | identical listing — **content-level check not run** |
| `blitz_out/t3` t3g1 ↔ GCS mirror | sha-verified earlier | covered by container + mirror |

## Remaining unknowns / explicitly NOT resolved

- `t2_pack_set` (t2d vs archive): name+size identical only; if deletion of the
  archive copy is later requested, either accept listing-identity or run a
  byte-diff first. Archive copy is exported (`arch__durable_misc`); t2d copy
  is the only unverified alternate.
- Home-tree remainders not in the export set: dotfiles, conda envs, OS state —
  excluded by policy, considered re-provisionable or credential-adjacent.
- Snapshot home dirs may contain additional dot-cruft outside the exported
  dir list; only policy-excluded categories.
- `t2d__delta` members=774 equals its file count — verified.

## Verification summary

- 15/15 objects present at stated sizes; 15 manifests; 15 receipts.
- Every archive decompress-listed end-to-end (member counts above) — archive
  readability proven, not assumed.
- `roster_v2_poses.tgz` (tier-3 injection input, all-30-episode poses)
  separately preserved at `teardown/roster_v2_poses.tgz`.
- Ops-bucket access logging enabled 2026-11-05 → `…-receipts/access_logs/`.

## Deletion gating — state for the record

Export ≠ deletion approval. When/if deletion is requested, targets remain:
3 snapshots (`v2d-t1-sprint-disk-snap-20261102`, `v2d-t2-durable-b-snap-20261102`,
`v2d-t3-gate1-snap-20261028`), disk `v2d-archive` (us-central1-a), instances
`v2d-img-build` (us-central1-a, incl. boot disk) + `v2d-t2-repair`
(us-central1-c). Preconditions per `TEARDOWN_RECEIPT_20261105.md` remain: owner
confirmation of exact IDs, post-delete HTTP check of the public container.
