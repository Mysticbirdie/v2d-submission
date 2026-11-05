# Award criterion → evidence map — 2026-11-04

The Industry Innovation Award asks: *"Which solution would a robotics
team actually put into production?"* — economic viability, data
flywheel, innovation, complexity reduction. Leaderboard rank is not
an eligibility requirement. This map pairs each criterion with the
strongest existing evidence and names what would strengthen it.

| Criterion | Best current evidence | What would strengthen it | What NOT to substitute |
|---|---|---|---|
| **Economic viability** | $1,800 total campaign spend incl. Track-1+2 entries; $0 local-evaluator stack (NumPy only); interruptible-capacity recovery discipline with receipts | A *measured, bounded* operation with a comparator — e.g. artifact-rebuild/recovery cost or validation overhead vs a conventional path | The $1,800 total alone as proof of cost reduction — it's scope, not savings |
| **Data flywheel** | `npz_reindex_to_source` built once, reused bitwise across ep13/19/25; `set -u`/`crop_len` fixes became persistent worker behavior; per-episode provenance tiers ride in packed artifacts | Show a newly captured record *changes a later decision* without manual repair — the proposed suitability-gate demo (Priority-3 doc) is the bounded test of exactly this | Stored-node counts (236k nodes) — volume isn't a flywheel |
| **Innovation** | Separate primary + declared-relationship channels; provenance-tiered packing (observed/coasted/bridged/tail/pad codes ride inside scored artifacts); evaluator's bindings-on/off control isolates the mechanism | State the challenged assumption precisely: "artifact suitability is decidable from similarity retrieval alone" — the fixture shows cases where it isn't | "No existing system does this" — unverifiable and unnecessary |
| **Complexity reduction** | Standalone evaluator: one command, NumPy-only, clean-env verified 2026-11-04; deterministic verdicts incl. UNKNOWN on missing evidence; no credentials/network | Measured intervention requirements from an independent runner — i.e., someone else runs the handoff and reports setup effort | Architecture descriptions — the rubric rewards deployability, not diagram size |

## Honest counters a judge will weigh

- The post-closeout ablation **tied** on decision accuracy — the
  efficiency signal is descriptive, not measured cost/latency.
- The conventional-reuse record (checkpoints/markers/hashes/runbooks)
  carried the campaign's demonstrated reuse — not Stella; the
  incremental-engine question stays open and is named so.
- Stella did not enter the producing/scoring pipeline by design —
  no claim that it caused geometry improvements; an ingestion gap
  (Oct-25→Nov-1) is documented as an integration failure, not hidden.
- The selected cd_o artifact's staging-to-upload binding is
  unestablished — disclosed, not excused.

## Suggested placement

- §1 opening now leads with mechanism + runnable evidence + unproven
  bounds (reframed 2026-11-04).
- This map can sit as a judge-facing sidebar or drive a final §10
  "criterion index" — each row already names its receipts.
