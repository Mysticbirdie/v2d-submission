# V2D Challenge — Technical Report (Ajoru)

**Team:** Ajoru · **Contact:** kelly@airtrek.ai · **Repo:** `github.com/Mysticbirdie/v2d-submission`

## 1. Introduction

We entered Track 1 (video-to-3D reconstruction) and Track 2 (robotic
grounding / policy evaluation). Our design objective was end-to-end
*auditability*: every submitted artifact carries the producing-code commit,
per-episode checkpoint hashes, and the script hashes of the packer,
evaluator, and uploader — so an independent verifier can re-derive each
file byte-for-byte rather than trusting our account of it. This report
summarizes the approach, the counted results, and the disclosures attached
to them.

## 2. Approach

**Track 1 — reconstruction.** Episodes were reconstructed with a SAM-3D-Body /
MHR fitting pipeline (per-frame body parameters plus a static object mesh),
then packed to the vertex-row Parquet contract by the kit packer. Corrected
episodes were rebuilt by swapping in validated replacement NPZ sets under
hash receipts rather than editing submission files post-hoc.

**Track 2 — learned-policy rollouts.** Per-episode policy checkpoints were
fine-tuned from a shared rebased initialization and rolled with the kit's
`evaluate_policy.py`; trajectories were packed by `pack_submission.py`. Every
row records `eval_script_sha256`, `eval_code_sha256`, `checkpoint_sha256`,
`packer_script_sha256`, `uploader_script_sha256`, and `code_commit_url`.

**Verification.** The shipped container contains the submitted files, the
producing reconstructions and checkpoints, the kits, model weights, and a
clean git checkout; `run.sh verify` runs the kit's `verify_container.py`,
and `run.sh pack` regenerates each Track-1 Parquet from the stored outputs.

## 3. Experiments & results

Counted leaderboard submissions (public scores):

| Board | File | Score | Ref |
|---|---|---|---|
| T1 cd_h | `track1_ext_v1.parquet` | **40.598** | 57526835 |
| T1 cd_o | `pack_vSO_T.parquet` | **88.618** | 57961510 |
| T1 acc_h / acc_o / pen | `staged_submission.parquet` | 0.180 / 0.084 / **0.000** | 57281958 / 57281962 / 57281967 |
| T2 tier1, tier2 | `track2_blitz30_official.csv` | AUC 0.20048 both | 57505868/88/99/915 · 57505039/58/71/83 |
| T2 tier3 | `track2_tier3_learned30_v3.csv` | 0.00000 | 57715449/68/97/525 |

Container verification of the packaged artifacts: **26 checks pass,
4 disclosed fails, 2 dataset-dependent skips.** `ext_v1` re-packs
bitwise-identical from its stored reconstructions; both Track-2 tier files
re-pack bitwise-identical and all 30 checkpoint hashes match.

**Disclosures (deliberate, not discovered).** (a) Three different Track-1
files were selected across boards, so the container covers all three; their
recorded `code_commit_url` stamps differ (`aea8442`, `9ed4f98`, a zero
placeholder from a pre-stamping build), and the verifier flags the two
non-HEAD stamps. (b) The `staged` file's producing NPZ set is unrecovered —
the file and its scoring receipts are retained, but its re-pack check cannot
run. (c) The tier-1 rollouts were evaluated against the tier-2
synthetic-noise input; scores are real on the shared ground truth, and tier
suitability is deferred to the organizers. (d) Tier-3's only
own-reconstruction entry scored 0.0; its recipe injects our poses over the
released human-motion scaffold and is flagged for organizer ruling.

## 4. Conclusion

The pipeline demonstrates that competition artifacts can be produced with
full hash-bound provenance end-to-end. Where the record is incomplete we
disclose rather than falsify — that is the property the system was built
to preserve, and the property this report asks to be judged on.

**Innovation areas (Industry Innovation Award).** *Economic viability:* the
audit layer is file- and hash-based — no service infrastructure; *Data
flywheel:* supersession and repair records become reusable provenance for
future runs; *Complexity reduction:* one manifest + one verify command
replaces manual artifact archaeology; *Innovation:* declared-relationship
evidence edges over the artifact corpus, with an accept/reject/unknown
checker runnable offline.
