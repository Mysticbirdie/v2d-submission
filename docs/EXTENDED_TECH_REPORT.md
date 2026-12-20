# V2D Technical Report — Draft Skeleton

> **Release note (2026-12-19):** this report is published as a historical
> evidence artifact, frozen as written during the campaign. The "private
> draft" status and release gates described below record the pre-release
> state. Since then: the enabling filings cited below remain in force
> (USPTO provisionals 64/078,750 and 64/191,372), the secrets scan and
> leak gate were executed for public release, the license decision is
> resolved (MIT + patent-reservation `NOTICE` at repo root), and the
> repository is now public. References to "private" access inside the
> text are the as-written state, preserved unchanged by design.

**Working title**: *A Declared-Edge Substrate for Queryable Video Pipelines:
Stella on the V2D Challenge Corpus*

Status: private draft — **enabling filing made 2026-11-04** (USPTO
provisional application 64/191,372, confirmation 2546; the delayed
"Nov-1-target" instrument — no Nov-1 filing exists). The filing
precondition is satisfied; the release gates are NOT waived — leak
gate, secrets scan, provenance lock, §3.6 privacy posture, and the
license decision each remain before any report submission or repo
access. Report text and repo contents are both enabling disclosures;
uncovered disclosure still burns EPO/CN novelty.

**Role update (2026-10-31):** this document is now the **evidence
archive**. The short submission-facing argument lives in
[`AWARD_REPORT_DRAFT.md`](AWARD_REPORT_DRAFT.md) and cites numbered
sections/receipts below. Keep adding measured material here; keep the
front report short and linked.

## Current findings and evidence status (2026-11-01)

*(2026-11-04 addendum — Track-1 closeout in flight: ep04/ep09/ep10
clean refits complete; real30 repack running on CPU workers; see
"Archive — Nov-4 closeout" at the end of this document. The enabling
filing was made this day — USPTO 64/191,372 — satisfying the
disclosure-ordering precondition only; release gates stand.)*

The strongest measured result is separation of similarity-ranked primary
results from relationship-derived results. On the evaluated corpora, merging
declared-edge emissions into primary top-k can displace nearest neighbors;
separating the channels preserves the matched primary channel and exposes
related artifacts. Equal-return deeper-primary controls still win some
primary-fed suites. Conventional adjacency reproduces the static traversal
recalls, so these tests do not establish a uniquely necessary topology.
Deduplication reduces resident item counts while reducing relational supply
diversity. Lifecycle probes exercise declared lineage, supersession and
deletion boundaries; they do not establish general erasure compliance,
transaction isolation, or compounded robot-task gains.

Robotics results distinguish artifact retrieval, provenance-assisted data
repair, and physical robot execution. Same-episode clean-donor studies are
internal oracle-adjacent controls, not competitive Tier-2 inputs. Campaign
audits were manual provenance investigations, not measured memory-assisted
detections. Diagnostic survival with termination disabled is not task success.
No causal improvement in official policy performance from Stella is established.

This is a chronological evidence archive. Earlier dated baselines are not the
current capability/deployment summary. The short award-facing report is
AWARD_REPORT_DRAFT.md; historical product/design/review context is private
supporting material, not evidence that its proposals shipped.

| Surface | Current status | Scope boundary | Supersedes |
|---|---|---|---|
| Signed records | §6j / Lane 10, pinned-key verification | experimental signing backend; does not claim all records or deployments signed | supersedes §4/§6g unsigned baseline |
| Real corpus | OXE 63,438 items, 2,526 queries (§6ad/§6af) | offline benchmark; the synthetic 1M sweep is separate | supersedes §5's 751-only scale limit |
| Lifecycle | §6s/§6w absorption/lineage, §6ai supersession, §6ao deletion boundary | tested workloads; task benefit unmeasured | qualifies §4's unmeasured baseline |
| Robot execution | §10 diagnostics; later guarded pilot in ledger | negative results; no memory-caused official SR lift | not data-repair scores |
| Campaign spend | Oct-22 mixed ≈$645 snapshot; Oct-01→31 billing export Compute Engine $1,304.22 | different windows/scopes; no current combined total | supersedes old total |

## 0. System, contributions, and final status (synthesis, 2026-11-04)

This document is a chronological evidence archive; this section is the
present-tense account assembled from it. Three evidence streams run
through the campaign — they share a corpus and a budget, not a causal
chain. Stella did not run inside the producing submission pipeline
(§7 boundary); the engineering stream is a contribution in its own
right, not incidental support work.

| Stream | What belongs here | What it establishes |
|---|---|---|
| Competition artifacts | Track-1 packs + receipts (§7, §7b), Track-2 tier packs, official board scores, producing repo `v2d-submission` | What was delivered and how it scored |
| Pipeline engineering | §7a hotfix manifest, checkpoint/resume machinery, claim markers, pack receipts, `sm_75` fallback (Nov-4 closeout) | What had to be implemented to make execution possible |
| Stella research | §3–§6 retrieval controls, channel separation, lineage, integrity cells | What the memory mechanisms demonstrated |

**Track-1 milestone ladder** — distinct states, not one "done":
reconstruction complete → packing complete → local validation passed
→ submission accepted → official score returned. As of 2026-11-04:
15 `done/` markers under `t1_finish/` plus the ep04 clean-run receipt
(`e454dbf0…`); ep22 carries a flagged quarantine entry — lineage
unresolved, not assumed clean; the real30 repack is in flight on CPU
workers; validation, acceptance and final scores are pending. Earlier
pack states (real17 etc.) remain below as dated history.

### Main measured results — compact form

| Mechanism | Measured benefit | Cost / limitation | Comparator | Receipt |
|---|---|---|---|---|
| Channel separation (primary + relational returns) | Recovered related-artifact sets no equal-return primary served (4/6 suites; 63,438-item corpus) | Equal-return deeper-primary controls still win some primary-fed suites | Deeper-primary controls; adjacency parity (§4b) | §6ad |
| Write-time dedup absorption | ~1.9× fewer resident items (real), ~6.2× (synthetic); absorbed members reachable; 0 lineage violations | Reduced relational supply diversity | — | §6s/§6w |
| Indexed query path | 172µs at 1M items; 18.6× vs same-run exhaustive; strict recall Δ −0.0022 | Timings exclude embedding, persistence, cert construction | Exact flat IndexFlatIP parity control | §6ae |
| Declared-edge traversal (constructed audit) | 10/10 mismatch detection; 3 unknown-provenance flagged | Purpose-built hash join matches detection — no mechanism advantage on anticipated audits | Hash join; manifest-trust baseline | Archive-MC |

Falsifier for the channel-separation result: an equal-information,
equal-return-budget comparator meeting the same joint criteria without
the separation — the equal-return controls exist to test exactly that.
These are bounded mechanism results; no causal effect on pipeline
effort or official policy scores is claimed anywhere in this report.

### Execution environment and resource envelope

- Local development and coordination: Apple M1, 16 GB RAM.
- Heavy computation: rented cloud GPU/CPU workers, including
  interruptible (spot/preemptible) capacity.
- Staffing: one developer assisted by agentic coding and model-review
  tools; no prior robotics experience.
- Spend: approximately **$1,800** campaign total, developer-reported
  as of 2026-11-04, substantially credit-offset; the reconciled
  October Compute Engine billing export is $1,304.22 (§9 — overlapping
  snapshots are not additive).
- Operating context: solar-powered cabin — context, not an
  energy-efficiency measurement.

The constraints shaped the mechanisms, not just the budget:

| Constraint | Engineering response (receipt) |
|---|---|
| Limited accelerator memory | Broadcast-materialization fix + bounded-chunk rasterization (P1a/P1b, §7a) |
| Interruptible workers | Stage sync every ~10 min + 300-step refinement checkpoints every 50 (§7a) |
| Transient machines | `done/claimed/failed` markers, CAS claims, stale-claim reaping (§7a, Archive-MC) |
| Concurrent agent sessions | One integration owner, owned-path staging, worktree isolation (Archive-MC) |
| Cropped inputs, strict contracts | `crop_len`-vs-`meta` frame checks, scored-frame provenance (Nov-4 closeout) |
| Per-op CUDA gaps | stderr-signature-gated CPU fallback, not general retry (`31b53501`) |

The falsifier for these resilience claims is a run receipt showing the
described mechanism did not preserve the claimed progress; claims here
are tied to observed runs, not extrapolated.

### Final per-episode artifact manifest — PENDING REPACK

When the real30 pack lands, this section carries the per-episode
table: episode ID, checkpoint identity, crop interval + source-frame
mapping, packed NPZ/GLB sha256, REAL/STUB status, scored-frame counts
by provenance tier, validation result, and any unresolved lineage
qualification. ep22 is the known open row — a `done` marker plus a
`rework_partial_repair_flagged` quarantine entry is not verified
lineage. No final score or rank claim before the artifact + audit.

### Superseded-status index

Dated statements below remain as evidence, not current conclusions:

- "17/30 pack-ready" / real17 inventory → predates the
  ep04/ep09/ep10/ep22 landings; authoritative inventory is the repack
  audit's output.
- "The remaining gap is scheduling, not pipeline validity" (§7a) →
  marked superseded inline 2026-11-04.
- Track-1 board standings → dated snapshots; refresh on repack.
- §7d open items → updated inline where resolved, dated.

## Metric dictionary and scored surfaces

Retrieval lanes below use k=12 unless a section says otherwise. Let
R_q be the set of unique returned item IDs on the stated scored surface,
G_q the suite relevance set, and E_q the exact embedding top-k (size k).
All IDs are deduplicated WITHIN a query, not across queries.

- **strict ANN recall**: mean(|R_q ∩ E_q| / k). Range [0, 1].
- **full-suite micro recall** (raw key `weighted`):
  sum_q |R_q ∩ G_q| / sum_q |G_q|. [0, 1].
- **full-suite macro recall** (`macro`): mean_q(hits_q / |G_q|) over
  nonempty G_q. [0, 1].
- **relevance yield per capped-k budget** (raw key `weighted_at_k`):
  sum hits / sum min(k, |G_q|). A yield, not a recall — it can exceed 1;
  the finite corpus maximum is sum|G_q| / sum min(k,|G_q|), possibly
  restricted further by the returned surface. Values such as 1.438,
  1.487 and 3.069 are preserved exactly and raw JSON keys are unchanged.
- **macro capped-k yield** (`macro_at_k`): mean(hits_q / min(k,|G_q|));
  can exceed 1.
- **answerable metrics**: the same definitions with an explicitly
  eligible G_q — a different denominator, reported beside the literal
  full-truth metrics, never substituted for them.
- **tolerance-aware boundary yield** (raw key
  `ann_recall_tolerance_aware`): mean over queries of the number of
  unique returned IDs scoring ≥ the k-th exact score minus tolerance,
  divided by k. It can exceed 1 on expanded or tied surfaces and is not
  a bounded recall unless the scored return budget guarantees that.

Return contract: older rows merge emitted IDs into one top-k; the
§6aa/§6ad contract returns A = k primaries plus a bounded relational
side rail B. Unless a row says Channel A explicitly, scored surfaces
are combined (lane24 `_suite_agg` scores combined composed IDs) and
actual `n_ret` is preserved per row. Larger returns change opportunity,
so equal-return controls are included wherever the contract differs.
Resident-item collapse under dedup is not total-byte compression, and
scan is measured work per corpus item, not an accuracy or privacy
guarantee. Object/input-repair scores and physical-policy evaluation
are distinct surfaces: official SP-SR thresholds 0.10 m / 0.5 rad and
MP-SR 0.03 m / 30° must not be confused with the 1.5 rad internal
diagnostic thresholds. (Definitions per `fractal_measure.py`
`evaluate`, `lane1_t2.py` suite metrics, `lane24_composite_2ch.py`
`_suite_agg`, `lane26_fanout.py` `aggregate`/`n_q_cap`.)

## Timing scopes

Two separate timing passes appear in this archive; neither is an
end-to-end deployment latency.

| Pass | Workload | Timed surface | 1M mean | Scope |
|---|---|---|---|---|
| `gate_probe_modes` | first 64 queries, `EMPTY_CTX` forced centroid fallback | `_pick_shards` only, separately timed | 8,163 → 164 µs (49.9×) | synthetic sweep, per gate mode |
| `fm.evaluate` full battery | normal resolver — keyed + fallback mixture, warmups and rotated repeated passes over `retrieve`, then a separate scoring pass | full query path | 3,205 → 172 µs (18.6×) | same capture family |

Both exclude embedding generation, persistence I/O and certificate
signing. These are different workloads and separate timing passes, not
nested samples or an additive end-to-end latency budget. The four-point
gate-growth series is empirical evidence of sublinear scaling over the
tested range, not proof of asymptotic logarithmic complexity.

## 1. The claim (one sentence)

Stella makes pipeline-known relationships — derivation, containment,
temporal adjacency, task membership — first-class traversable bindings
alongside similarity retrieval. On the evaluated V2D corpus, this retrieves
related artifacts missed by the tested embedding-only baselines and records
retrieval and declared-edge traces in per-query derivation certificates.

## 2. System

- Stella Octangula topology (T1 factual / T2 reflective + octahedral
  resonance); declared-binding layer with per-kind decay (`BINDING_GAMMA`),
  bounded inherited-score expansion (`flat_emit_cap`), and
  `RetrievalCertificate` audit records.
- V2D ingest: **751 items** (the historical challenge-corpus ingest —
  the later OXE corpus is 63,438 items; see the current-status table)
  across all three challenge tracks — 30
  third-person episodes (track_1) + 20 egocentric episodes (track_3) = 50
  `v2d_episode`; 180 `v2d_clip`; 360 CLIP `v2d_frame`; 93 `v2d_trajectory`
  (60 numeric track_2 pose embeddings with clean/corrupted provenance —
  30 tier_1 + 30 tier_2 — plus 33 track_3 per-object Vicon trajectories);
  22 `v2d_task` + 46 `v2d_object` text entities — **1,266** declared
  bindings (`derived_from`, `temporally_adjacent`, `contains_object`,
  `performs_task`, `has_derivative`).
- Deliberate honesty: clip embeddings are mean-of-frames (no task text);
  trajectory embeddings are numeric-pose space (no text). CLIP text/image
  embeddings share a trained space; numeric trajectory projections do not.
  The reported binding gains concern the tested embedding-only baselines,
  not an impossibility result for all encoders or relation-aware systems.

### 2a. Substrate, embodiment, and design motivation

*Moved verbatim to `PRIVATE_RESEARCH_APPENDIX.md` (A1) in the
2026-11-01 consistency pass — historical design context, not
current endorsement.*

## 3. Results (k=12, all-3-tracks corpus: 751 items, 1,266 bindings)

**Metric**: truth-count-weighted recall@12 — sum of retrieved ground-truth
items divided by the sum of ground-truth set sizes across a suite. The
driver does not use the macro average of per-probe fractions. The new
fractal measurement also reports macro recall separately; for P9 these
are .860215 weighted and .911681 macro, so they are not interchangeable.
Probe counts: p1=30, p2=30, p3=10, p4=360, p5=360, p6=30, p7=30,
p8=30, p9=39, p10=20: **939 entries**, 528 distinct query vectors.
The `weighted` full-suite micro-recall defined above remains the correct
metric for this historical table; the later lanes' scored surfaces —
capped-k yields, tolerance-aware boundary yield, per-channel return
contracts — are defined in the metric dictionary above.

| Regime | Suite | stella (flat, cap10, γ_derived=.95) | flat_exact | hnsw |
|---|---|---|---|---|
| Embedding-incomparable | p10 ep3→trajectories (t3) | **1.000** | 0 | 0 |
| " | p9 object→trajectories | .860 | 0 | 0 |
| " | p2 text→clips | .317 | 0 | 0 |
| " | p1 text→frames | .264 | 0 | 0 |
| " | p4 frame→episode | .181 | 0 | 0 |
| Embedding-sufficient | p3 object→episodes | .900 | 1.000 | 1.000 |
| " | p5 frame siblings | .503 | .510 | .510 |
| " | p6/p8 easy provenance | 1.000 | 1.000 | 1.000 |
| Noisy-similarity | p7 fragment→source | .500 | .500 | .500 |

- **420 audited queries** in P1/P2/P4 are a subset of the full 939-entry
  battery. The earlier trace parser annotated ~11.4 returned IDs/query
  that also appeared in binding-candidate traces; this is not proof that
  every annotated candidate won through inheritance. The new audit pass
  validates live declared edges and labels those annotations explicitly.
- Retired octahedral consult underperformed on the all-track run:
  P1=.011, P2=.006, P4=.000; P9=.591 and P10=.909 versus the values above.
  These are historical consult-ablation results, not a verdict on all
  octahedral or fractal architectures.
- Harm disclosure: P3=.900 versus 1.000 embedding-only baseline
  (27/30 versus 30/30 truth items, −10 percentage points); P5=.503030
  versus .510101 (−0.707 percentage points). The earlier .502 baseline
  cell is corrected from the archived run and the frozen-input rerun;
  this was not merely rounding. Full binding expansion can displace
  otherwise valid nearest neighbors. The existing k=20 sweep also
  separates the uncapped frontier policy from the shipped cap10.

## 4. Innovation-award mapping

Each claim is tagged by evidence status: **[measured]** = implemented and
evaluated in this V2D experiment; **[production]** = implemented and
deployed in the Birdhouse/AirTrek system, not re-measured here;
**[proposed]** = architectural capability, not yet evaluated.

- **Economic Viability**: simplifying the vector/metadata/relationship/audit
  stack is the architectural objective **[proposed]**. The private V2D
  experiment exercises retrieval, declared relations and certificates
  over one corpus **[measured]**; it does not measure an end-to-end cost
  saving against a complete production stack. (The campaign's own cost of
  evidence is recorded separately in §9 — that is campaign-process
  evidence, not a production-stack saving, and does not upgrade this
  tag.) Ingest supplies episode,
  task, containment and derivation bindings; retrieval traverses them
  rather than inferring relationships **[measured]**. Rich compound scene
  queries such as "all clips where a hand grasps the watering can" remain
  an application proposal, not a separate measured query language.
- **Data Flywheel**: the claim is scoped to the *loop*, not accretion —
  a larger corpus is not a flywheel; use must leave structure behind
  for the next pass. The measured components of that loop: retrieved
  artifacts carry declared derivation paths **[measured]**; absorbed
  members keep `absorbed_from` lineage and stay reachable through
  exemplar expansion (§6s, §6w) **[measured]**; every audited query
  emits a derivation certificate — usage itself produces evidence
  structure (§6d/§6g) **[measured]**; and §4e's incumbent archive is
  the control for the anti-pattern — it accumulates every observation
  and wins broad recall while generating zero reusable structure. Track
  2 clean/corrupted trajectory pairs have live bindings; no
  policy-training examples or accepted robot-policy results were
  generated by this substrate experiment. Binding inheritance on
  absorption is implemented privately and unit-tested, not deployed or
  evaluated as a consolidation lifecycle on this V2D corpus — a historical
  baseline; lifecycle probes are measured later in §6s/§6w/§6ai/§6ao (see
  the current-status table). Continuous
  learning/consolidation value is therefore still **[proposed]** here —
  what is measured is that each pass through the substrate leaves
  derivation, lineage and audit residue; whether that residue
  compounds into task-level advantage is the open question, not an
  assumed one.
- **Innovation**: treating video-derived artifacts as persistent,
  relation-aware agent memory is the systems thesis **[proposed]**. A
  queryable corpus with declared relationships and recorded retrieval
  evidence is demonstrated **[measured]**; no claim that all other video
  pipelines are stateless or lack persistent graph storage is made.
- **Complexity Reduction**: similarity retrieval, declared relations and
  audit records share the experimental substrate **[measured]**. A net
  complexity/deployment reduction against the full incumbent is not yet
  measured. Certificates are *recorded, not cryptographically signed*
  (historical baseline — pinned-key signature verification is measured
  in §6j; see the current-status table).
  Their canonical corpus hash enumerates structural item IDs; it does
  not itself authenticate embedding contents or prove cache freshness —
  the tamper suite in §6g measures this boundary directly.

### 4a. vs. the toolkit's `video_ingestion_agent` (the incumbent pattern)

NVIDIA's reference pipeline does LangGraph segmentation → VLM-extracted
entities/relationships → **two SQLite stores** (graph.db + vector.db) →
retrieval-agent loops with hierarchical relaxation. Our substrate:
- edges are **pipeline-declared** (deterministic) not VLM-inferred;
- embeddings and declared bindings share the topology; the read uses
  top-k plus emit-capped expansion, not an LLM tool-call loop. Emit cap
  bounds candidate emissions, not all scanned references or total work;
- retrieval evidence records declared-edge consideration and returned IDs;
- consolidation/lifecycle operations are available in Stella, but this
  experiment does not compare their lifecycle behavior with NVIDIA's stores.
Honest counterpoint: their pipeline *extracts* structure automatically.
This is a code-level architectural comparison, not a timed head-to-head
experiment or evidence that their tables are strictly append-only.
The strongest framing may be substrate-under-extraction: their
pipeline declares edges while it works; Stella serves them.

### 4c. Declared vs inferred edges — measured extraction cell

The §4a counterpoint is now quantified, not just framed. Two extractors
ran over the same item inventory and metadata fields the declarations
derive from (`v2d/extract_vs_declared.py`, unordered pair diff, kind
checked separately):

- **schema-aware** (knows the dataset structure): recovers all 1,266
  declared pairs with exact kind agreement — 1.000 recall, 1.000
  precision. Confirms the honest framing: declared edges *are* metadata
  lifts; a knowledgeable extractor reproduces them.
- **schema-agnostic** (generic field equality + text matching — this
  implemented heuristic, modeled on the `video_ingestion_agent`
  pattern, NOT the NVIDIA incumbent itself): also recovers all 1,266
  pairs — the metadata is rich — but emits 3,939 pairs: **2,673 hallucinated
  (32.1% precision)** plus 30 kind disagreements (clean↔corrupted tier
  pairs labeled `derived_from` instead of `has_derivative`). The
  hallucinations are structural, not noise: cross-track `episode_index`
  collisions (`clip:0:0`↔`traj:2:0` — different datasets sharing an
  integer), `performs_task` text-prefix leakage onto all 180 clips,
  frame→object text mentions, and same-episode trajectory cliques.

The differential is therefore not "extraction can't find the edges" —
on this corpus it finds all of them. It is that inferred edges arrive
**unvalidated**: the generic pass needs a rejection layer for 2.7k false
edges and 30 wrong kinds before traversal is safe. Declared edges are
production metadata made first-class — declared at write time, so this
extractor's inference errors are avoided; source metadata, endpoint
identities, kinds and liveness still require validation
(`results/extract_vs_declared_20261010_003901.json`).

### 4b. What this comparison does not isolate

Every baseline above lacks the edges entirely, so the results establish:
*declared relationships recover information that similarity-only
retrieval misses.* They do not by themselves isolate what Stella's
topology contributes over a conventional implementation of the same
relationships.

An **HNSW-with-the-same-binding-policy attribution control** is now
implemented: two per-plane FAISS indexes supply k seeds each while the
original registry, one-hop binding scorer, gamma/epsilon, scan/emit caps,
deduplication, legacy fill and result wrapper remain unchanged. At k=12,
all ten weighted task-suite recalls match the original and corrected trial
exactly, including the formerly zero embedding-only suites.

This isolates the vector-search leg from the declared-relation mechanism;
it confirms that an ANN backend with the same relationships can reproduce
these retrievals. It is not a minimal-memory external graph/vector stack:
the original topology remains for binding/legacy bookkeeping.

A **standalone adjacency-map control** now exists as well
(`v2d/adjacency.py`): a plain dict-of-dicts edge map — no topology, no
certificates, no persistence, no pending resolution, no lifecycle —
replicating the shipped policy byte-for-byte (per-plane top-k seeds,
γ/ε inherited scoring, scan uncapped, emit cap 10, merge/dedup-max/top-k).
On the full 939-entry battery it reproduces **all ten suite recalls
exactly at k=10, 12 and 20** — including the formerly zero
embedding-only suites — and lands the identical `binding_inherited`
count (2,800). The traversal mechanism needs nothing Octangula. What the
substrate adds is where those edges live: typed planes, audit records,
pending-declaration resolution, consolidation and persistence — the
differential is integration + audit + lifecycle, not traversal
capability, now with the literal control measured
(`results/adjacency_parity_20261010_003557.json`). Static recall parity
does not prove that Stella uniquely provides those capabilities or that
integration is cheaper; those claims need separate measurements.

### 4d. Retrieval is not execution — the intent/authority boundary

A live objection in the demonstration-learning discourse: a recorded
demonstration — human or robot — is evidence that *a* physical
configuration realized a task, not evidence that its motion is
realizable, efficient, or admissible for a different embodiment.
Transfer the objective and task structure; re-derive the transition
from the target's own mechanics and current state. Under that framing,
any substrate that stores and retrieves trajectories risks being read
as selling transferable physics. This one does not — and the sharpest
evidence is the report's own negative cell:

- **§6l is that critique, already measured.** Strict
  leave-one-episode-out transfer fails: no retrieved donor beats the
  raw corrupted baseline (29–57 cm vs 1.87 cm position error) even
  though retrieval is lossless when the provenance pair is in-store
  (AUC 1.000). A retrieved trajectory is a data artifact; cross-episode
  substitution does not manufacture an admissible motion. Reported,
  not repaired.
- **The metric never claims dynamics.** MPPE / SP-SR / MP-SR / AUC
  score kinematic data repair — reconstructing pose samples against
  ground truth. They assert nothing about joint limits, torque
  envelopes, compliance, or executability under *any* embodiment,
  including the demonstrator's. "Repair" here is a data-integrity
  claim; nothing in this report prices a motion.
- **What the substrate supplies is audit authority, not execution
  authority.** Declared bindings record *which* information crossed —
  provenance, containment, temporal adjacency, task membership — and
  §4c measures the precision tax when those edges are inferred rather
  than declared. The signed certificate records what was retrieved and
  how it derived. A downstream admissibility layer (the target's own
  constraint/physics stack) thereby consumes a replayable evidence
  record instead of an opaque artifact: it can verify *what it was
  handed* before deciding *what it may execute*.
- **The designation channel is the same boundary on the write side.**
  The robotics battery's authority flag (M1–M3/FN,
  `benchmarks/robotics/`) is a caller→substrate contract: the caller
  designates what must persist; the substrate guarantees availability
  under consolidation — not that the preserved content is actionable.
  A memory layer that conflated retention with actionability would
  fail exactly the way the objection predicts.

The positioning is deliberately two-sided, and both sides are measured:
retrieved demonstrations *do* carry exploitable structure beyond the
bare objective — provenance, derivation chains, temporal context that
"move object A to B" flattens away — *and* none of it confers execution
authority. The differentiated claim is the auditable bridge between the
two regimes: a memory layer that records precisely what transferred,
certifies the derivation, and leaves admissibility to the embodiment
that owns it.

### 4e. The open-recall inversion — the honest incumbent wins the
    broad axis, measured (robotics battery, Δ1)

The §4d designation channel has a measured counterweight that belongs
in the report, not a footnote. `benchmarks/robotics/measure.py` runs
two arms over the same frozen query set and planted-event stream:
`stella` (bounded tiered store — consolidation, eviction, authority
flags) and `baseline` (the honest incumbent — FAISS flat index plus
pose graph, retains every observation, no guarantees). At smoke scale
(hash-fallback encoders, synthetic scenes — a structural regime, not
a semantic one) the seed-stability arm found:

| seed | stella open recall@10 | baseline open recall@10 | delta |
|---|---:|---:|---:|
| 42 | .3783 | .7959 | +.4177 |
| 43 | .3107 | .4260 | +.1152 |
| 44 | .3577 | .8569 | +.4992 |

(receipts `results/measure_meta_20261012_{210443,211659,211726}.json`
— seeds 42/43/44, one run each; predeclared protocol and verdict in
`WORK_ORDER_BASELINE_DELTA.md`, commit `4fc8c133`.)

**The incumbent archive wins the benchmark's broad-recall axis at
every seed** — direction is not a seed artifact, though magnitude
varies widely. This is the expected shape, not a refutation of the
contract: open recall rewards retaining everything, and the baseline
retains everything. Stella's contract is different in kind — bounded
footprint (measured ~3.3× smaller on the same stream) plus
*conditional* retention of designated items (safety-critical recall
held 1.0 under pressure bursts; the flag-off ablation arm lost
37.5–87.5% of the same planted items, so the designation channel —
not luck — carries the survival). Two honest consequences follow:

- **The cost is measured, not hidden.** Stella pays consolidation
  work at write time — throughput decays superlinearly with stored
  volume under sustained overfill — while the archive defers its
  cost to the scale boundary where it fails instead of decaying.
  Which side of that trade wins is regime-dependent, and this
  report does not claim the bounded arm wins on axes it was not
  built for.
- **The finding bounds the claim surface.** Where open recall is
  the objective, the incumbent is the correct choice at this scale;
  Stella's claim is confined to the axes it was designed for —
  designated retention, bounded storage, and derivation audit.
  Scale-replication (60k observations, 15× capacity overfill) and
  the real-encoder column are in flight at this writing; their
  verdicts will update or falsify this cell.

## 5. Honest limitations (state them — judges reward it)

- Bindings must be declared by the pipeline; they don't emerge from data.
- Where corruption preserves locality (P6/P8), embeddings already solve
  it — the substrate adds *audit*, not lift.
- Where the top-k boundary is saturated (P7), inherited scores can fail
  to displace stronger organic hits. That negative result does not imply
  bindings can help only when an embedding path is entirely absent.
- Pair-uniqueness: one binding kind per unordered pair; declaring another
  kind replaces the previous one. Live placement and lookup are two-sided;
  inverse kinds cannot coexist, but declaration direction is not itself a
  one-way traversal contract in the current implementation.
- Relational scale shown in the early lanes: 751 real-data items
  (historical baseline — the later OXE corpus is 63,438 items; see the
  current-status table). The additional 10,000-item
  geometric tests below are synthetic, not a second real-data corpus.
  Birdhouse/AirTrek supplies separate production context; its performance
  and character-isolation claims do not transfer to these benchmarks.
- The §6a–6e fractal timing pass itself excludes live
  continuous-learning, concurrent-mutation, character-era leakage and
  external-stack lifecycle comparisons; cold-process latency and the
  mutation workload were subsequently measured (§6u, §8 receipts).
  Snyk remains unavailable in this environment — a semgrep equivalent
  ran on the benchmark tree instead (2 reviewed-benign findings;
  `results/wo3_security_scan_20261010_213548.json`); no full
  production-readiness pass is claimed.

## 6. Private fractal-first experiment (2026-10-09)

The owner's speed hypothesis remains a research target: centroid-guided,
self-similar nesting may reduce work enough to match or beat HNSW. This pass
repairs one Octangula embodiment; it neither replaces the hierarchy with
HNSW nor establishes a speed win.

Three immutable input sets share 512-dimensional float32 stored vectors:
V2D (751 items, 939 probe entries / 528 distinct vectors), synthetic
hierarchical clusters (10,000 items, 128 independently drawn queries), and
synthetic uniform-sphere data (10,000 items, 128 independent queries).
The favorable hierarchical set uses four tetrahedral directions at four
latent scales in 12 orthonormal dimensions, plus prescribed latent/ambient
noise. It is a controlled synthetic regime, not proof that all real memory
has that geometry.

Method: k=12; fixed beams 1–4; FAISS M=32, efConstruction=200,
efSearch={16,64,128}; 100 warmups and three timed repetitions with rotated
arm order; one FAISS/BLAS thread on ARM64 CPU (Python 3.12.11, NumPy 2.5.3,
FAISS 1.15.1). Truth is float64 dot product over the same stored float32
vectors and scored query. **Strict recall** uses stable corpus-index tie
order; **tolerance-aware recall** additionally permits a fixed absolute
similarity margin 2e-6 and is not a mathematical exactness proof. No result
memoization or query-ID lookup. Work counters run in a separate untimed pass.

The trial corrects leaf representative updates, split seeding, descendant
routing and supported-mutation matrix/centroid freshness. Bootstrap guides
are distinct from resident representatives; all descendants use the trial
class; bounded FIFO remains root-only. Switching to the scrambled control
changes only query ordering on the same frozen trial tree. Other policy and
binding changes are not included, so this is a combined correctness-repair
comparison; the same-tree scrambled control isolates geometric selectivity.

### 6a. V2D primary similarity retrieval

These means include one query normalization, per-plane top-k merge and
common result packing, but exclude bindings, legacy lateral fill and
certificates. The earlier 879-query timing subset was not identified and is
not silently treated as this complete 939-entry battery.

| Arm | Mean µs/query | Strict recall@12 | Tolerance-aware recall@12 |
|---|---:|---:|---:|
| Original Octangula, beam4 | 181.73 | .999290 | 1.000000 |
| Corrected trial, beam3 | 129.07 | .999290 | 1.000000 |
| Corrected trial, beam2 | 81.03 | .992545 | .993255 |
| Complete cached flat | 24.34 | .999379 | 1.000000 |
| FAISS HNSW, ef64 | 31.58 | .998935 | 1.000000 |

At matching aggregate strict/tolerant recall, trial beam3 is **28.98% lower
latency than original beam4**, not faster than HNSW. The corrected tree has
18 nodes versus 66, depth3 versus 6, zero empty leaf tetrahedra versus 42,
and zero unary internal nodes versus 12 (both memory planes counted).

### 6b. Hierarchical 10,000-item selectivity result

| Arm | Mean µs/query | Strict recall@12 | Stored vectors scored/query |
|---|---:|---:|---:|
| Original Octangula, beam1 | 130.29 | .167318 | 1,113.5 |
| Corrected centroid trial, beam1 | 65.44 | .999349 | 157.9 |
| Same-tree scrambled traversal, beam1 | 59.97 | .010417 | 158.0 |
| Complete cached flat | 590.46 | 1.000000 | 10,000 |
| FAISS HNSW, ef16 | 29.56 | .999349 | native counter: 158.6 distances |
| FAISS HNSW, ef64 | 51.53 | 1.000000 | native counter: 301.1 distances |

The corrected centroid walk scores **1.57875% of stored vectors**, plus
24 centroid comparisons, and reaches 99.9349% recall. Scrambled direction
at essentially the same leaf work reaches only 1.0417% recall. This supports
geometric selectivity in this constructed regime. It does not prove a
universal fractal advantage or biological cognition.

At equal aggregate recall the Python trial remains **2.214× slower than
FAISS ef16**. Native distance counters and Python centroid/leaf operations
are disclosed separately, not assumed identical total work. Exhaustive
trial beam4 remains expensive: 2,047.13µs versus original beam4 1,551.64µs,
both strict recall1.0. Better construction alone does not make exhaustive
search fast. A compiled *nested* routing kernel was subsequently built
and measured (private benchmark arm, `fractal_perpair_20261009.json`):
a single-call `stella_retrieve` kernel plus a fused packed-leaf NumPy
path, both guarded by a per-pair numerical bound (η_i = γ_dim·absdot_i
plus per-engine terms; literal LCB/UCB set boundaries at leaf and merged
levels) that falls back to reference scoring rather than risk one wrong
order. Ordered IDs stayed exact on every dataset and beam, but the
guarded arms remained **slower than both the recursive tree and HNSW**:
on this corpus ~62–100% of planes still require reference rescoring —
a property of rank-boundary score gaps, not bound looseness — and each
trip pays the fused work and the full reference path. Compiled nested
routing did not beat HNSW anywhere measured.

### 6c. Unstructured-data limitation

On the uniform-sphere 10,000-item set, corrected beam1 reaches only
.042969 recall (65.41µs), beam2 .220052 (288.64µs), and beam3 .590495
(858.39µs). Exhaustive beam4 reaches1.0 at 2,068.94µs, while complete cached
flat reaches1.0 at 514.57µs. HNSW ef128 reaches .841146 at 408.56µs and is
**not recall-matched** to the exhaustive arms. The narrow centroid walk is
not a good general high-dimensional ANN solution on this regime.

### 6d. Full binding retrieval and audit cost remain separate

For the real V2D battery, original/default and corrected/default beam4 and
the HNSW-with-identical-binding-policy control match **all ten weighted task
recalls**. Mean complete wrapper retrieval costs are respectively
284.90µs, 288.23µs, and 174.59µs. No full-default retrieval improvement is
claimed. These include the historical service normalization/packing and
binding merge and are not interchangeable with the primary table above.

A separately timed canonical audit pass covers 420 P1/P2/P4 queries per
arm: means642.39µs original,608.05µs trial,504.55µs HNSW+same bindings.
It includes structural enumeration, membership consistency, declared-edge
validation and certificate creation; precomputed flat truth is excluded.
Actual backend/instance beam is recorded. The inherited evidence contains
fan/ref traces, not a full node-by-node or FAISS-internal path, and candidate
traces are not automatically causal winning-inheritance proofs. No signing.

### 6e. Storage and reproducibility caveats

The old `StellaArm.storage_bytes()` uses **94 dimensions**, not the captured
512, and must not support a whole-store memory claim. Actual primary vector
buffers are 1,538,048 logical embedding bytes plus 1,538,048 cached-matrix
bytes on V2D, before centroids, raw sums, guides, metadata, bindings and
Python overhead. The new result records referenced-array categories rather
than physical RSS; shared backing allocations are not deduplicated as a
physical-memory measurement. No storage superiority claim is made.

Input SHA256: `ad652c3ca27a34caef5e11ab06c994b2fbf9ddf5ed62ee400bb86100bd014860`.
Raw result: `results/fractal_stage_aprime_20261009.json` (SHA256
`55c90e681fa1cdd3fd259d678d2c2b02efaeb8df30fc7ebbaf48217a0631d662`).
All corpus/query/truth inputs are frozen in `results/fractal_inputs_20261009.npz`;
results include per-query IDs/scores/work and captured/current source hashes.
Verification:110 focused tests passed; three strict expected failures
characterize the untouched original defects. The full existing simulation
parity gate passed but does not instantiate this trial. Mutation workload
costs (§6u), second-corpus replication (§6z), cold-process timings and a
security-scan equivalent (§8 receipts) have since landed. No production
files changed, no push/deploy/public release.

### 6f. Fleet scoping — two scoped instances over a shared corpus (Lane 6)

Fleet model measured on the same frozen capture: `agent_a` = track_1
episode/clip/frame items (570), `agent_b` = ep3/traj:3 items (53),
`shared` = task/object/traj:1/traj:2 items (128). Each agent gets a
scoped instance holding its private items plus the shared corpus —
the same construction as production `get_stella_for_user` (physical
per-scope topology), exercised here in-process, not re-measured in
production. A pooled-union instance (all 751) is the no-isolation
control. Expectations were written before numbers
(`results/lane6_predeclared_20261009.md`).

**Isolation (939 probes per instance, k=12, shipped consult path).**
Zero foreign-scope items returned: fleet_A surfaced only
{agent_a 9,294; shared 1,974} hits, fleet_B only {agent_b 693;
shared 10,575}. Hard-asserted in the driver; a single foreign hit
would abort the run. The pooled control exposes both private scopes
(agent_a 9,305 + agent_b 321 surfaced hits) — the substrate itself
enforces no scope anywhere; isolation is construction-level only.

Per-suite weighted/macro recall vs reachable-restricted truth (exact
counts in receipt; `—` = zero reachable truth, labeled not zeroed):

| Suite | fleet_A | fleet_B | pooled | pooled, user_id=A filter |
|---|---|---|---|---|
| p1 text→frames | .2639/.2639 | —/— (360 unreach.) | .2639/.2639 | .3472/.3472 |
| p2 text→clips | .3167/.3167 | —/— (180) | .3167/.3167 | .4333/.4333 |
| p3 obj→episodes | .9000/.9000 | —/— (30) | .9000/.9000 | .9333/.9333 |
| p4 frame→episode | .1806/.1806 | —/— (360) | .1806/.1806 | .1806/.1806 |
| p5 frame sibs | .5030/.5030 | —/— (3,960) | .5030/.5030 | .5030/.5030 |
| p6 t2→t1 traj | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | —/— (30) |
| p7 frag→t1 | .5000/.5000 | .5000/.5000 | .5000/.5000 | —/— (30) |
| p8 t1→deriv | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | —/— (30) |
| p9 obj→trajs | .9333/.9310 (56/60; 33 unreach.) | .9032/.9630 | .8602/.9117 | —/— (93) |
| p10 ep3→trajs | —/— (33 unreach.) | 1.000/1.000 | 1.000/1.000 | —/— (33) |

fleet_A's A-scope suite recalls are identical to pooled on this corpus —
scoping cost nothing on shared/agent-local queries. p9 is the fleet
cell: both scoped instances beat pooled (.9333/.9032 vs .8602) — the
union candidate pool pays a displacement cost under emit cap 10. The
`user_id` equality filter is NOT a fleet-scope mechanism: 0 foreign
returns, but shared items (uid 0) become unreachable — every
shared-truth suite is lost (`—` cells, 213 unreachable truth items).
Full-path strict/tolerant ANN recall vs flat reachable top-12:
fleet_A .93974/.93974, fleet_B .97595/.97755, pooled .92536/.92536,
filtered .77742/.77742 (includes binding-consult displacement and the
4×-fetch filter trim — not comparable to the §6a primary-only numbers).

**Cross-scope declared-binding boundary (measured spec).**
Half-resident corpus edges declared into a scoped instance land in
`_pending_bindings`: fleet_A 33 pending (traj:3→object) + 20
constructed fleet edges, fleet_B 60 (episode→task/object) + 20.
Pending edges: never enter `twin_index`, produce zero `inherit_` emits
across 1,878 audited queries, `resolve_bindings()` resolves 0, stay
pending after a further insert, and are counted in `stats()`
(pending=53/80, dropped=0) — counted, never silently dropped at this
scale (10k cap untested). So: a cross-scope declared pair cannot
traverse a scoped instance — exclusion is at the scope boundary, and
the deferred declaration is visible bookkeeping. In pooled, the same
20 constructed A↔B edges placed live and **emitted 20/20** (the
foreign partner was emitted as an inherited candidate) though it
landed below the top-12 cutoff (returned 0/20) — the mechanism crosses
scopes whenever construction permits; only score competition bounded
it here.

**Naive global-id declaration (invariant-#6 hazard, quantified).**
Declaring corpus-global integer ids inside a re-numbered scoped
instance silently mis-binds: fleet_A_d3 → 1,200 true + **8 wrong live
edges** (B items at idx ≤697 alias resident tail-shared items) + 58
src KeyErrors; fleet_B_d3 → **290 wrong live edges, 0 true** + 976
KeyErrors. Wrong edges traverse: 366 of 123,947 fleet_A_d3 emits and
**13,085 of 13,417 fleet_B_d3 emits (97.5%)** carried partners through
mis-bound pairs — silent within-scope mis-attribution, not a leak
(foreign_returned stayed 0). Edge ids must be remapped through the
instance's seg→item map; integer reuse across scopes corrupts the
binding layer without any error.

**Provenance attribution in certs.** `corpus_hash` is pairwise
distinct (A `78e804f9…` / B `41084147…` / pooled `46312dae…`); every
cert re-validates only against its own scope's resident set — all 6
cross-instance checks mismatch correctly. 939 certs per scoped
instance: every returned id and every `inherit_` endpoint is resident
(asserted). Certs carry **no scope field** — attribution is
instance-relative: local ids → seg_id → scope via the instance's map,
bound to the scope by corpus_hash. Honest limit: a third party can
verify *which corpus* was queried given each scope's manifest, and can
walk derivations; it cannot read an agent label off the cert itself.
That's "per-agent memory, shared substrate, attribution preserved" —
with attribution external, not embedded.

Receipt: `results/lane6_fleet_scope_20261009.json` (SHA256
`b485b360997af3c213f8a8e5d2a8f25bb44c3c8a40cff4b5ad03d95ffc733244`);
per-module source sha256s pinned in receipt metadata. No production
files changed; `results/` is gitignored. 6/6 synthetic lane tests pass
(`test_lane6_fleet_scope.py`). **No silent cross-scope leak found.**

### 6g. Certificate tamper suite — "auditable," tested (Lane 3)

89 certificates were issued on the frozen V2D corpus (39 p9 + 20 p10 +
30 p4 queries, k=12, beam4; every cert carries recorded `inherit_`
candidate edges, mean 88.9/cert), then the corpus, graph, or cert was
tampered post-issuance and a third-party verifier re-checked the record.
Mechanisms are labeled by what they require — CERT-STATIC: checks
computable from cert + live corpus alone (membership hash over the
structure-walk id set, returned-id residency vs `removed_ids`,
inherit-edge liveness vs `twin_index`, inherited-score recomputation
`sim(q,home)·γ_kind−ε`); REPLAY: re-executing `search_with_audit` and
comparing every recorded field; INTERNAL: the store's own redundancy
(`item.embedding` vs each `VertexStore._emb_matrix` row); PINNED:
comparison against the SHA256-frozen input capture — available because
this benchmark publishes its inputs, not a certificate feature.

Detection counts are certs flagging / 89; "—" = zero.

| attack | CERT-STATIC | REPLAY | INTERNAL | PINNED |
|---|---|---|---|---|
| content edit, single-copy, returned non-home item | edge_score:30 | 30 | registry_cache:89 | embeddings:89 |
| content edit, single-copy, recorded-edge home | edge_score:89 | 89 | registry_cache:89 | embeddings:89 |
| content edit, cached row only | — | 89 | registry_cache:89 | — |
| content edit, consistent (item + all copies) | edge_score:89 | 89 | — | embeddings:89 |
| content edit, consistent, off-path item | — | 31 | — | embeddings:89 |
| binding removed on recorded path | edge_liveness:89 | 89 | — | bindings:89 |
| binding kind flipped on recorded path | edge_liveness:89 | 89 | — | bindings:89 |
| binding added post-issuance | — | 89 | — | bindings:89 |
| binding removed off all recorded paths | — | — | — | bindings:89 |
| tombstone mid-chain (kill a recorded-edge home) | corpus_hash:89, edge_liveness:89, returned_residency:31 | 89 | — | bindings:89, embeddings:89 |
| forged derivation: non-existent hop | edge_liveness:89 | 89 | — | — |
| forged derivation: wrong kind | edge_liveness:89 | 89 | — | — |
| forged derivation: wrong score | edge_score:89 | 89 | — | — |
| forged derivation: real edge, correct score, un-emitted | — | 89 | — | — |
| cert fields edited post-hoc | — | 89 | — | — |
| mutate → exact restore (replay attack) | drifted: hash+edges flag; restored: all checks green | — | — | — |
| remove + reinsert same item_id (binding-stripped restore) | corpus_hash: **clean on all 89**, edge_liveness:21, resurrected_id:89 | 21 | — | bindings:89 |

Every attack row was flagged by at least one mechanism on every
certificate — but which mechanism did the flagging is the finding:

1. `corpus_hash` saw **no** content or binding edit. It digests the
   resident id set only: zero flags across all embedding and binding
   mutations, including the remove+reinsert restore that deleted every
   recorded edge on the tampered path — all 89 certs still hash-matched.
   It fires only on membership change (the tombstone row, 89/89).
2. Static path checks see only recorded paths. On-path removal and kind
   flips were caught on all certs; a post-issuance edge *addition*
   contradicted nothing recorded (0 static flags); an off-path removal
   was invisible to every cert check — a cert attests its own paths,
   not whole-graph integrity (the 89-cert pool's paths touch 569/751
   items; off-path space exists and shrinks with pool size).
3. REPLAY is the deepest check: the recorded trace is exact enough that
   re-execution exposes any outcome-visible drift — including a forged
   derivation that is fully self-consistent (a real edge, correct
   recomputed score, never emitted: flagged only as
   recorded-not-replayed). What replay cannot see is outcome-invisible
   edits; the consistent off-path mutation still surfaced in 31/89
   certs because leaf-local rank shifts made it visible more often than
   predicted.
4. INTERNAL redundancy caught every single-copy content edit (89/89) —
   naive in-place tamper leaves the item record and the search matrix
   disagreeing. A consistent rewrite of both evades it.
5. Tombstones resolve honestly: the killed home's recorded edges went
   dead (89/89), cited items classified via `removed_ids` as tombstoned
   rather than never-resident, and the membership hash fired. Residue:
   after remove+reinsert of the same `item_id`, `removed_ids` marks a
   resident id (`resurrected_id`, 89/89) — liveness is id-keyed, so id
   reuse is ambiguous; the audit record alone cannot distinguish
   "restored" from "still dead."

**What the certificate proves** — measured, not designed: membership
integrity at emit time; that every recorded derivation edge existed and
scored as recorded; that cited items resolve to live, tombstoned, or
never-resident status; and that the record is internally consistent
enough for re-execution to expose divergence. **What it does not prove**:
content integrity (the hash covers ids, not embeddings), whole-graph
integrity (off-path edits are invisible), continuity (an exact restore
returns every check to green — a clean verify cannot attest an
untampered interval), and provenance (records are unsigned — advisory
fields are malleable and a consistent fabrication is only caught by
replay divergence; signatures are Lane 10's measured gap).

Pre-declared expectations vs measured: 8/16 attack rows matched the
declared flag set exactly; all 8 misses were over-detection — real paths
are denser than the small-corpus model (mutated "non-home" items are
homes in other certs' paths; kind flips shift γ and therefore emit
scores; a tombstoned item's bindings die with it, flagging
pinned_bindings). No tamper class passed undetected on any cert.
18 verifier tests pass on a synthetic arm; the full battery reruns
deterministically (identical detection counts across two runs).
Receipts: `results/lane3_tamper_20261010.json` (+ `.md`). Source drift
vs the capture manifest: `run_v2d.py`, `fractal_experiments.py`,
`fractal_measure.py` carry uncommitted edits — recorded in the receipt;
`certificates.py` and `topologies.py` are unchanged since capture.

### 6h. Scale extension — dense V2D (8.7K) + synthetic curve (2026-10-10)

The 751-item corpus was re-ingested at every-2nd-frame density (CLIP
encoded once, cached): **8,675 items** (8,284 frames, 180 clips,
93 trajectories, 50 episodes, 46 objects, 22 tasks), **17,114 declared
bindings** — 11.6× the pilot. Same suite shapes (10 probesets, 939-entry
battery plus frame-sampled p4 at scale), same frozen-capture discipline
(SHA256 input manifests, pinned source blobs, no memoization). Truth-set
sizes now exceed k=12 on p1/p2/p5, so those suites additionally report an
at-k capped denominator `min(k, |truth|)`; raw fractions are retained and
labeled — the two numbers are not interchangeable.

**Suite recall (weighted / at-k-capped), original full-scope beam4:**
p6, p8, p10 hold exactly 1.000/1.000 — the binding-only suites are
scale-stable at 11.6×. p7 unchanged at 0.500. p9: 0.8602 weighted /
0.9117 macro, matching the pilot. **p4 (frame→episode) = 0.000 — a real
degradation, not a bug**: at ~165 same-scene frames per episode the
episode's text embedding is crowded out of top-12 by sibling frames, and
`frame→episode derived_from` edges emit children-of-hit, not parents, so
a frame query has no inbound path to its episode node. Flat exact also
scores 0.000 — the regime, not the tree, owns the failure. The pilot
already showed the pattern (p4 = 0.181); density completed it. The
attribution is reported, not repaired.

**Latency scaling 751 → 8,675 items (same code, same machine):**

| Arm | 751 µs | 8.7K µs | growth | vs <2×/10× bar |
|---|---:|---:|---:|---|
| Complete cached flat | 31 | 487 | 15.9× | linear — expected |
| FAISS HNSW ef64 | 48 | 50 | 1.03× | passes |
| Original primary, beam4 | 231 | 1,148 | 4.98× | **fails** |
| Trial centroid primary, beam4 | 219 | 2,161 | 9.88× | **fails** |
| Original full-scope + bindings | 379 | 2,607 | 6.89× | **fails** |
| HNSW + same-bindings control | 255 | 1,392 | 5.47× | fails |

**The knee is structural and measured**: at 8.7K, shipped beam-4 descent
visits 155 leaf tetrahedra (of 620 leaf-store calls; 16 nonempty vertex
stores) and scores **all 8,675 stored vectors — leaf-scan fraction
100%**. The tree degenerated to a flat scan at the shipped beam: 206
nodes, depth capped at 6, only 16 nonempty vertex stores vs 9 at 751.
The degradation is graded, not binary — original-arm vectors scored by
beam: b1 1,647 (19%), b2 3,618 (42%), b3 6,454 (74%), b4 8,675 (100%).
Dense same-scene CLIP frames are near-identical in embedding space, so
they funnel into the same cells; leaves reach `VERTEX_CAPACITY=128` at
the depth-6 ceiling and cannot split further. The hierarchy's
selectivity assumption fails on this density regime — reported as the
finding, not hidden.

**Audit pass** (420 certs/arm): binding-reached candidates appear in
304/420 queries' returned IDs (5,840 total) — the mechanism fires at
scale; generation mean 8.6ms (p95 10.6ms) original, 7.4ms HNSW control.
The classic 8,344-cert battery recorded 5,678 binding-reached hits
(0.68/query mean) across six arms.

**Classic arm battery, dense corpus** (weighted recall @k12; k10/k20 in
`v2d_run_20261010_002818.json`):

| Suite | stella | frontier | octa_retired | **nobind** | flat | hnsw |
|---|---:|---:|---:|---:|---:|---:|
| p1_text2frames (raw) | .364 | .364 | .014 | .000 | .000 | .061 |
| p2_text2clips (raw) | .117 | .117 | .000 | .000 | .000 | .000 |
| p3_obj2eps | .900 | .900 | 1.000 | **1.000** | 1.000 | .533 |
| p4_frame2ep | .000 | .000 | .000 | .000 | .000 | .000 |
| p5_frame_sibs | .859 | .859 | .859 | .859 | .859 | .859 |
| p6_tier2→tier1 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | .967 |
| p7_frag→tier1 | .500 | .500 | .500 | .500 | .500 | .500 |
| p8_tier1→deriv | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | .967 |
| **p9_obj2trajs** | **.860** | .860 | .591 | **.000** | .000 | .000 |
| **p10_ep3→trajs** | **1.000** | 1.000 | .909 | **.000** | .000 | .000 |

Three measured contrasts carry the challenge argument at scale:
(a) **p9/p10 — cross-modal provenance is binding-only**: numeric
trajectories sit outside CLIP space, so flat ANN, HNSW, and the no-bind
ablation all score 0.000 while declared `has_trajectory` edges deliver
.860/1.000 — the auditable-path claim survives 11.6×.
(b) **p3 — bindings cost recall**: stella .900 vs nobind 1.000, the only
suite where binding emission displaced stronger organic hits. Reported
as harm, consistent with the emit-capped policy intent.
(c) `octa_retired` (old bucket-geometry consult) underperforms the
shipped flat consult on p9 (.591 vs .860) — bucket geometry adds nothing
here either, matching the pilot's finding.
p4 = 0.000 on every arm is the density crowding failure described above,
not an arm difference.

**Binding-declare scaling defect found, then fixed in production**:
the benchmark first measured `StellaOctangulaTopology.bind()` at O(E)
per declaration — `_pair_unplace` rebuilt all six `_bind_buckets` lists
per call, O(E²) bulk declaration (17K dense bindings ≈ 5min/arm; a 30K+
synthetic pass stalled outright). The harness now bulk-declares via
`topo._declare` on a deduplicated edge set (O(1)/edge). The production
fix then landed mid-run: `_pair_refs` incremental per-pair unplace
(commit `c3d79c93`, 2026-10-10) — measured post-fix `bind()` at
0.084s/1,266 edges vs 2.41s pre-fix (≈29×). Harness fast-path
re-verified bit-identical against the *new* `bind()` on the 751 corpus:
twin_index, pending, buckets, twin_ids **and _pair_refs** all equal.

**Synthetic scaling curve** (declared bindings: cluster rep
`has_derivative` child, in-episode `temporally_adjacent` chains; 128 ANN
probes + 64 provenance + 64 temporal probes per N; seed 4242):

| N | flat µs | HNSW ef64 µs (strict) | orig b4 µs (strict) | trial b4 µs (strict) | orig full µs | leaf-scan |
|--:|---:|---:|---:|---:|---:|---|
| 10,000 | 549 | 55.5 (.99089) | 1,823 (1.0) | 2,390 (1.0) | 1,925 | 10,000/10,000 = 100% |
| 30,000 | 3,034 | 81.3 (.95833) | 4,262 (1.0) | 8,750 (1.0) | 4,278 | 30,000/30,000 = 100% |
| 100,000 | 9,748 | 180 (.89355) | 10,886 (1.0) | 21,063 (1.0) | 10,894 | 100,000/100,000 = 100% |

Three additional observations: **HNSW strict recall degrades
monotonically with N at fixed ef64** (.99089 → .95833 → .89355) — its
sublinear latency is bought with recall the predeclared criterion won't
accept; **tree build cost is now the wall** (original 618s@30K →
7,586s@100K, trial 555s→5,270s, vs 6s→18s HNSW) — superlinear
construction, separately recorded from query latency; and original leaf
count **saturated at ~60 nonempty stores** (9→56→60 across N) —
depth-6 geometry reached steady-state: growth goes to leaf mass, not
leaf count (~1,667 items/leaf at 100K). s_prov decayed .359→.016 as
cluster crowding tightened — the displacement boundary's N-dependence
is itself measured.

At N=10K the synthetic tree is *already* exhaustive (leaf-scan 100%,
strict recall 1.0 because the scan is complete). The curve's job is
pinning the knee shape, not proving sublinearity — the binding suites
isolate the same displacement boundary seen at p7: `s_prov` = 0.359 on
every arm including flat (emitted rep at ~0.95·γ−ε cannot displace
~0.99 same-cluster organics); `s_temp` = 0.0 (cross-cluster successor,
same mechanism). Binding emission fires — the γ-discounted score loses
the top-k merge in a saturated neighborhood. Suite recall and the
displacement finding are consistent with the real-corpus p7 row.

300K/1M synthetic and the uniform regime are **deferred**: the knee is
demonstrated at both 8.7K real and 10K–100K synthetic; larger N adds
cost, not information (SCALE_PLAN permits capping). [OXE replication
landed — §6z]

### 6i. Miss taxonomy — where every miss lives (Lane 5)

Same frozen capture, same 751-item corpus: 9 instrumented arms × 939
queries (8,451 runs), every unreturned declared-truth item classified
twice — once by the verbatim production `classify_miss`
(none/tiebreak/capacity/unclassified, unedited) and once by a
benchmark-side cause label derived from independent evidence: the
`inherit_` audit trace (candidate generated), the reconstructed post-cap
emit set (survived `flat_emit_cap`), the recorded leaf visits (item's
vertex actually searched), `twin_index` presence (edge exists),
`removed_ids`/`_items_by_id` (resident). Precedence: tombstoned >
displaced > cap_truncated > emitted_outscored > scored_lost > beam_miss.
The replica merge (primary hits + reconstructed emits re-sorted, dedup'd)
reproduced the real `search_with_audit` output on **all 8,451 queries —
0 mismatches**, so the flags are the mechanism, not an approximation.
Expectations were written before numbers
(`results/lane5_predeclared_20261009.md`); one was refuted (below).
Source blobs drifted post-capture (oxe routing, `_declare` fast path,
V2D_CACHE override) — semantically neutral here: no oxe items in this
corpus, identical `twin_index` asserted (1,266 pairs). Full-path queries
use `unit(unit(q))`, the certificate/`audited()` normalization.

| Suite | hits/truth | w@12 | m@12 | displaced | cap_trunc | emitted_outscored | scored_lost | beam_miss | tombstoned |
|---|---|---|---|---|---|---|---|---|---|
| p1 text→frames | 95/360 | .2639 | .2639 | 22 | 204 | 27 | 12 | 0 | 0 |
| p2 text→clips | 57/180 | .3167 | .3167 | 11 | 82 | 24 | 6 | 0 | 0 |
| p3 obj→episodes | 27/30 | .9000 | .9000 | 3 | 0 | 0 | 0 | 0 | 0 |
| p4 frame→episode | 65/360 | .1806 | .1806 | 48 | 0 | 247 | 0 | 0 | 0 |
| p5 frame sibs | 1,992/3,960 | .5030 | .5030 | 29 | 976 | 92 | 871 | 0 | 0 |
| p7 frag→tier1 | 15/30 | .5000 | .5000 | 0 | 2 | 2 | 11 | 0 | 0 |
| p9 obj→trajs | 80/93 | .8602 | .9117 | 0 | 7 | 6 | 0 | 0 | 0 |
| p6/p8/p10 | 93/93 | 1.0000 | 1.0000 | 0 | 0 | 0 | 0 | 0 | 0 |

(original_full arm; the trial and HNSW-with-bindings arms produce
identical suite numbers and near-identical cause counts — the mechanism,
not the index, owns the pattern.)

**P3 is displacement, not cap truncation — predeclared expectation
refuted.** All 3 P3 misses are `displaced`: the truth item WAS in the
per-plane primary top-12 and was pushed out by emitted binding candidates
(emitted-outranked verified 3/3 in merge replay). `flat_emit_cap` sweep:
P3 = 1.0000 at cap 0, flat .9000 at every cap ≥ 10 — raising the cap
cannot recover it, because the miss is merge displacement, not a cut
candidate. This is the §3 harm cell's mechanism, now attributed.

**P5's cap binds nothing.** 1,968 missed siblings decompose as 871
scored_lost (item's leaf searched, lost the merge — embedding-level
floor) + 976 cap_truncated + 92 emitted_outscored + 29 displaced at
cap 10. Sweeping the cap converts cap_truncated → emitted_outscored
almost 1:1 (976→0, emitted 92→1,068 at uncapped) while w@12 never moves:
.5030 at every cap ≥ 10. The cut candidates don't outscore even when
emitted — the γ-discounted sibling loses to organic hits. The .503 vs
.510 harm is the 29 displaced sibling hits pushed out by emitted
candidates (cap 0 = .5101, matching nobind exactly).

**ANN-truth decomposition confirms the harm is real, not tiebreak.**
Strict recall vs exact top-12: full consult arms .9271; primary-only
and nobind .9993; flat .9994; HNSW ef64 .9988. Tolerance-aware
(2e-6 absolute): primary/nobind/flat/HNSW all 1.0000 — their residual
misses are pure boundary ties. The consult arms' tolerant recall stays
.9271 — emitted candidates genuinely outrank true top-12 members in
true-similarity terms (821 ANN-truth misses = 813 displaced by emitted
candidates + the same 8 scored_lost residual the primary-only path
also shows). Raising the cap does not recover strict recall
(.9270–.9271 across 10→uncapped); it only relabels misses.

**Negative space, measured**: `tombstoned` = 0 (no removals on the
frozen corpus, as predeclared); `beam_miss` = 0 across all 2,682
declared-truth misses — every missed truth's leaf was routed to at
beam 4 (misses are merge/capacity losses, never routing failures);
verbatim `classify_miss` verdicts are `none`/`unclassified` only — no
capacity or tiebreak events exist to classify. Cross-arm sharing:
2,620 misses hit by all 9 arms (data/embedding floor), 32 shared only
by the three full-consult arms (the consult-specific harm), 361 mixed,
**zero single-arm misses** — no miss is an artifact of one arm's
quirks.

Receipts: `results/lane5_miss_taxonomy_20261009.json` (per-query
evidence flags + verbatim verdicts), `lane5_cap_sweep_20261009.json`
(7 caps × 3 consult arms, all suites), `lane5_summary_20261009.md`;
`results/` is gitignored. 23 lane tests pass
(`test_lane5_miss_taxonomy.py`), including per-cause reachability on a
real topology and cap-reconstruction parity against a live capped run.
No production files changed. Lane 5 only.

### 6j. Signed certificates — recorded → verified under a pinned issuer key (Lane 10)

The §6g gap — certs are recorded but unsigned — is now closed and
measured. `RetrievalCertificate` gains `sign()`/`verify()`: Ed25519 over
`canonical_cert_bytes`, the 16 recorded fields in pinned order
(`SIGNED_FIELD_ORDER`), which include `corpus_hash` and the full
`audit_trail` derivation path. The crypto primitive is a pluggable
backend (`register_signing_backend`), so the module stays
stdlib+numpy-pure per the schema-contract gate and key material never
enters the class; the benchmark wires Ed25519 via `cryptography` 50.0.2.
The same 89-cert pool and the **same Lane-3 attack battery** re-ran on
signed certs, adding one mechanism: **SIG** — signature verification
under the pinned issuer public key, the only check that needs cert +
pubkey alone (no corpus, no replay, no manifest); "unsigned" flags under
a must-be-signed policy. Non-SIG detection was **identical to Lane 3 on
all 17 shared rows**.

| attack | SIG | CERT-STATIC | REPLAY | INTERNAL | PINNED | signing adds |
|---|---|---|---|---|---|---|
| baseline | valid:89 | — | — | — | — | — |
| content edits (5 rows) | valid:89 | same as §6g | same | same | same | none — integrity already covered |
| binding edits (4 rows) | valid:89 | same as §6g | same | same | same | none — integrity already covered |
| tombstone mid-chain | valid:89 | corpus_hash:89, edge_liveness:89, returned_residency:31 | 89 | — | bindings+embeddings:89 | none |
| forge_skip_hop / wrong_kind / wrong_score | invalid:89 | edge flags:89 | 89 | — | — | signature verification (integrity already covered) |
| forge_consistent_edge | invalid:89 | — | 89 | — | — | signature verification + offline verify (integrity already covered by replay) |
| cert_field_edit | invalid:89 | — | 89 | — | — | signature verification (integrity already covered by replay) |
| **cert_advisory_only_edit** | invalid:89 | — | — | — | — | **NEW COVERAGE — advisory-field integrity** |
| sig_strip | unsigned:89 | — | — | — | — | policy enforcement |
| forge_resign_wrong_key | invalid:89 | — | — | — | — | pinned-key enforcement (wrong issuer key rejected) |
| replay_mutate_restore | valid:89→valid:89 | drifted→flagged; restored→clean | two-stage | | | none |
| replay_remove_reinsert | valid:89 | edge_liveness:21, resurrected_id:89 | 21 | — | bindings:89 | none |

Measured findings:

1. **Integrity coverage expands on exactly one row.** The
   `miss_classification`-only edit — proven invisible by §6g (flagged
   there only because a `returned_item_ids` reversal rode along) — is
   caught by SIG on 89/89, every other mechanism 0. On the other,
   already-detected attack rows, the added benefit is offline
   verification against the pinned issuer key rather than extra
   detection coverage — the kill-criteria scenario, reported as such.
2. **Pinned-key verification is mechanical.** A cert re-signed under an
   attacker key is valid Ed25519 but invalid under the pinned issuer
   pubkey (89/89); a stripped signature reads "unsigned" and is rejected
   (89/89). Signing binds the record to the pinned issuing key — a
   third party needs only the 32-byte public key. It does not prove
   real-world issuer identity, private-key custody, rotation or
   revocation freshness, legal non-repudiation, or record truth.
3. **Corpus/graph tamper doesn't touch the record.** Signature stays
   valid on all 11 corpus-side rows while the §6g mechanisms flag the
   drift — signing certifies the *artifact's provenance*, not the corpus;
   that was already the pin/replay/static job.
4. **Separately measured record cost**: sign ≈365µs, verify ≈220µs
   per certificate. These costs are not included in retrieval timings
   and are not negligible relative to every retrieval regime reported
   here.

Honest limits (signing does NOT fix):

- Emit-time annotations outside the signed surface (`binding_reached`,
  `witness_meaning`) remain unsigned-advisory — malleable by design; a
  consumer needing them signed would extend `SIGNED_FIELD_ORDER`.
- `signature_scheme`/`signature` are themselves unsigned metadata:
  flipping the scheme label cannot forge, only get the cert rejected —
  fail-safe direction, noted for completeness.
- Continuity remains unattested: the mutate→exact-restore row verifies
  "valid" at both stages — a signed cert vouches for the record's
  issuer+content, never the tamper-free interval.
- Offline verify covers the *record*; re-executing the derivation still
  needs the corpus — the mechanisms compose, not substitute.

Key handling: issuer seed from env `STELLA_CERT_ED25519_SEED` (64-hex) or
ephemeral in-process (this run — `os.urandom(32)`, never persisted); the
receipt carries only the 32-byte public key. Rotation = reissue under a
new seed + repin the pubkey; a verifier needs nothing else. Production
wiring (key custody, a `cryptography` requirements pin, deploy) is a
separate change — this extension is dormant until a caller signs.

Receipts: `results/lane10_signed_certs_20261010.json` (+ `.md`). Note:
`certificates.py` now differs from the capture manifest (this
extension); unsigned `to_json()` is byte-identical and Lane-3 detection
counts reproduced exactly on all shared rows. 24 signing tests +
18 Lane-3 verifier tests + audit/schema-contract suite green.

### 6k. T2 reflective-plane contribution — does anything need the
    second plane? (Lane 1)

The central metaphor under audit: if every answer lives in T1, "dual
memory planes" is architecture, not evidence. Two independent
implementations ran the lane (`lane1_t2.py`, this subsection;
sibling `lane1_t2_planes.py`) — **all 30 arm×suite capped-k yield
(`weighted_at_k`) numbers agree to 6 decimals**; verdicts identical.

**Residency** (leaf walk, not declaration): T1 holds 540 items
(360 `v2d_frame`, 180 `v2d_clip`); T2 holds 211 (22 `v2d_task`,
46 `v2d_object`, 50 `v2d_episode`, 93 `v2d_trajectory`). Zero
declared-vs-resident mismatches; zero octa residency (the
min(s1,s2)>0.4 resonance gate admits nothing on this cross-modal
corpus). T2 is 28% of items — the "T2 unexercised" null is unavailable
as storage, so the question becomes mechanism.

**Truth-plane split**: T1-resident truths = p1/p2/p5 (4,500 truth
rows); T2-resident truths = p3/p4/p6–p10 (636 rows — 7 of 10 suites
can only be answered by T2 items).

| suite | base w@12 | base m@12 | t2_blind w | t2_absent w | Δblind | Δabsent |
|---|---|---|---|---|---|---|
| p1_text2frames | .2639 | .2639 | .0694 | .0750 | **−.1944** | **−.1889** |
| p2_text2clips | .3167 | .3167 | .0778 | .0778 | **−.2389** | **−.2389** |
| p3_obj2eps | .9000 | .9000 | .1333 | 0 | **−.7667** | **−.9000** |
| p4_frame2ep | .1806 | .1806 | .1806 | 0 | **0** | −.1806 |
| p5_frame_sibs | .5030 | .5030 | .5030 | .5104 | 0 | +.0073 |
| p6_tier2_to_tier1 | 1.0 | 1.0 | 0 | 0 | −1.0 | −1.0 |
| p7_frag_to_tier1 | .5000 | .5000 | 0 | 0 | −.5 | −.5 |
| p8_tier1_to_deriv | 1.0 | 1.0 | 0 | 0 | −1.0 | −1.0 |
| p9_obj2trajs | .8602 | .9117 | 0 | 0 | −.8602 | −.8602 |
| p10_ep3_to_trajs | 1.0 | 1.0 | 0 | 0 | −1.0 | −1.0 |

(`t2_blind` = T2 primary search disabled, bindings live; `t2_absent` =
T2-typed items never inserted, within-T1 edges only. Trial and original
topologies produced identical metrics on every suite.)

Measured findings:

1. **p4 is the pure-mechanism suite.** At baseline, ZERO of its 65 T2
   episode hits arrive via T2 primary — cross-modal frame→text queries
   never rank episodes high enough; all 65 land via T1→T2 cross-plane
   emits. `t2_blind` reproduces baseline recall exactly (.1806=.1806):
   T2 items reachable *only* through declared edges. This is the
   binding-mechanism claim in its cleanest form.
2. **T2 is an emit anchor for T1 truths, not just a payload.** p1/p2
   lose ~73–75% of recall under *both* ablations. At baseline,
   T2-resident primary hits (episode/task items ranking on task-text
   queries) anchor 711 T2→T1 emitted candidates — the
   text→episode→frame bridge is literally routed through the second
   plane. Removing T2 *primary* (items still emittable) already kills
   most of it.
3. **6 T2-truth suites collapse to literal 0 under `t2_blind`** — their
   emit anchors are T2 entities that can no longer be primary hits.
   p3 keeps 4/30 via T1-anchored cross-plane emits.
4. **p5 is untouched** (δ=0 blind) and *improves* +.0073 under absent —
   T2 items consume emit-cap slots that displace sibling-frame hits;
   the displacement harm Lane 5 diagnosed is quantified on the
   T2 axis too.
5. **Cross-plane pairs are exactly 540/1266 (42.7%)** — the
   clip→episode (180) + frame→episode (360) `derived_from` edges;
   every other kind is within-plane (T1-T1 510, T2-T2 216). p4's
   entire recall rides those 540 edges.

**Verdict**: T2 load-bearing on 9/10 suites — NOT the null outcome. The
two-plane claim is exercised in both roles: payload (7 suites' truths
are T2-resident) and infrastructure (T2-anchored emits serve T1
truths on p1/p2). Scope the claim honestly, though: on V2D, T2 is a
declared *entity/aggregate* plane — "reflective" is AirTrek's framing;
what's measured load-bearing is typed planes + cross-plane declared
edges, not reflection semantics per se.

**Predeclared scorecard** (`results/lane1_predeclared_t2_20261010.md`,
written before the run): 6/7 confirmed — census exact, octa ≈0, p4
survives blind, p6–p10 collapse, p1/p2 drop-but-not-zero under absent,
cross-plane ≈43%, topology-invariant verdict. One prior refuted: the
p1/p2 `t2_blind` delta was predicted "mild"; measured −.19/−.24 — the
T2-anchor role was underestimated because T2-primary hits are the
dominant emit anchors for task-text queries.

Honest limits: p4 baseline is only .18 — T2 delivery is real but weak
in absolute terms (cap/displacement regime per §6i); `t2_absent`'s
literal-0 on T2-truth suites is definitional (answerable-only variants
are null by construction — the signal is on T1-truth suites); the emit
volume is heavy (123,548 pre-cap emit rows over 939 queries → 10 kept
per query — cap saturation deserves its own look). Attribution
conventions differ between the two implementations (pre-cap-touch vs
post-cap reconstruction with both/emit/primary/lateral split) — both
disclosed, verdict invariant to the choice.

Receipts: `results/lane1_t2_20261010_011044.json` (this run) +
sibling `results/lane1_t2_planes_20261010_004403.json` (+ `.md`); both
predeclared docs in `results/lane1_predeclared_*.md`. 13 lane tests
(`test_lane1_t2.py`) green; no production files changed.

### 6l. Track 2 end-task repair — official scorer, measured

Receipt `results/track2_repair_20261010_011804.json`
(`v2d/track2_repair.py`). Corrupted tier-2 trajectory → query the 751-item
store → substitute the best retrieved donor's clean track (Umeyama
alignment fit on the observed span) → score vs ground truth with the
official metric kit (MPPE / SP-SR / MP-SR / AUC on 4,096-pt mesh
subsamples — local approximation of leaderboard scoring). All values are
chassis means over the 30 episodes. `prov` = provenance pair in-store;
`loo` = strict leave-one-out (entire episode excluded). All five
retrieval arms (`stella`, `flat_exact`, `hnsw`, `adj_hnsw`, `adj_flat`)
produced numerically identical results in every cell.

| scope | donor pick | pos (cm) | ang (°) | pair-hit | AUC |
|---|---|---|---|---|---|
| full, prov | first | 2.08 | 6.6 | .93 | .933 |
| full, prov | best-residual | **0.00** | **0.0** | **1.00** | **1.000** |
| full, loo | best-residual | 29.10 | 115.7 | 0 | — |
| frag 40%, prov | first | 46.13 | 89.4 | .30 | .300 |
| frag 40%, prov | best-residual | 32.74 | 62.6 | .50 | .505 |
| frag 40%, loo | best-residual | 57.18 | 123.8 | 0 | — |
| raw corrupted (no repair) | — | 1.87 | 21.4 | — | .423 |
| clean reference (oracle) | — | 0.00 | 0.0 | — | 1.000 |

What this measures and what it does not. With the provenance pair
in-store, retrieval + substitution is lossless on full-trajectory
queries — the declared `has_derivative` edge puts the clean artifact one
hop from the corrupted query, and a deployable residual test (alignment
fit error on the observed span; no ground truth) picks the right donor
every time: pair-hit 1.00, AUC 1.000, zero pose error. First-hit donor
selection loses two episodes (pair-hit .93) where a wrong-episode
trajectory ranks above the pair — the residual protocol fixes both.

That prov cell is a substrate demonstration, not a deployable result:
challenge tiers 2–3 forbid same-episode clean access. The honest
deployable arm is strict LOO, and there no donor beats the raw
corrupted baseline (29–57 cm vs 1.87 cm raw position error) — the 30
episodes are too heterogeneous for cross-episode trajectory transfer.
Partial-observability is the harder middle regime: a 40% fragment
surfaces the pair only half the time even when it is in-store
(best-residual pair-hit .50 vs first .30 — residual ranking rescues the
cases where the pair is present but not first).

Two caveats apply. (i) The all-arms-identical result is expected given
§4b: traj-to-traj queries already place the clean twin at the top of
every arm's list, so the binding path surfaces a pair the embedding had
already found — the end-task metric differentiates store-content and
donor selection, not retrieval policy. (ii) An earlier draft of the
residual fit compared the donor's full track compressed into the
observed span (rather than the donor's own prefix on the full timeline)
and reported frag-prov best at 0.10 / AUC .100 — methodology receipt:
fixed and rerun; the numbers above are the corrected ones.

### 6m. The depth-6 ceiling — diagnosed, then escaped (Lane 12)

Receipts `results/lane12_escapes_20261010_012821.json` +
`lane12_summary_20261010_012821.md` (`v2d/lane12_escapes.py` —
subclass-only sibling file, zero edits to the shared harness; 22 tests
in `test_lane12_escapes.py`). Pre-declared expectations written before
numbers in `results/lane12_predeclared_20261010.md`. Dense capture sha
`8cbba99c…` verified on load; live-vs-frozen source-blob drift recorded
in the receipt (`run_v2d.py` scale-session `_declare` fast path,
`certificates.py` in-flight signing, this driver) — no audit rows ran
here so signing code is not exercised. `bind()`≡`_declare` index-state
equivalence is pinned by test (twin_index/_bind_buckets identical on a
small corpus), preserving §6h cross-comparability.

**Diagnostic — raising the ceiling does not fix it (pre-declared:
CONFIRMED).** `geo_max_depth` 8/10/12: leaf-scan stays **1.000**,
strict recall flat at 0.9992, mean latency *grows* 2,986→3,281µs
(+10–21%), and the degenerate tree just grows taller — 254→590 nodes,
empty leaves 98→327, unary internals 14→84. The `depth < 6` literal
(`topologies.py:209`) is therefore **not** the binding constraint at
8.7K: same-scene frames are inseparable at every depth. The constraint
that binds is leaf capacity under inseparable geometry, not depth.

**Structure-fallback splitter (pre-declared: restores sublinearity —
NOT met as stated).** The declared axis does discriminate where
geometry cannot — 22–25 `source_t` splits fire per arm. But the query
path is unchanged beam-4 embedding descent: at fanout 4 every declared
child is inside the beam → leaf-scan stays **1.000** (strict 0.9992
held, no free lunch). Only fanout > beam prunes: f6 → scan 0.842 @
strict 0.9816; f8 → 0.749 @ 0.9697. The pre-declared "<~40% scan"
expectation was wrong about the mechanism: the fallback buys scan
reduction only by letting geometric descent *miss* declared buckets —
a recall-for-scan trade, not restored sublinearity. The conditional
"provisional-#4" trigger (structure-fallback restores sublinearity)
evaluates **NOT MET for M1** as specified.

**Bounded leaf sub-index (pre-declared: bounds cost — CONFIRMED, with
the recall bill).** An insert-time scoring buffer inside the leaf
VertexStore (recent/stride policies) bounds instrumented rows scored:
stride-128 → scan 0.719, recent-128 → 0.783, stride-256 → 0.884 —
but strict recall pays 0.755/0.820/0.900. The bound holds exactly;
the omitted rows carry truth ~10–25% of the time at k=12. Viable where
recall slack exists; on this corpus it moves cost, not the knee.

**Episodic horizontal partition (sketch — the mechanism that actually
escapes).** 81 shards — one trial topology per declared
`(track_group, episode_index)` plus a `shared` shard — with a
corpus-wide binding overlay (`twin_index` / `_bind_buckets` /
`_items_by_id` shared by object identity, so `flat` consult emits
partners resident in unvisited shards). Shard selection is a centroid
gate (top-s + always-shared).

| shard_top | leaf-scan | mean µs | strict |
|---|---:|---:|---:|
| 1 | **0.034** | **105** (26× faster than trial base) | 0.859 |
| 2 | 0.059 | 166 | 0.887 |
| 4 | 0.111 | 316 | 0.924 |
| all | 1.000 | 3,929 | **1.000** |

Suite detail (capped-k yield, raw key `weighted_at_k`): object-anchored suites *beat* baseline —
p3_obj2eps 1.000 vs 0.900, p9_obj2trajs 1.000 vs 0.860, p6/p8 1.000 —
the overlay's declared edges emit cross-shard correctly. But emission
fires only from in-shard primary hits: where the centroid gate
misroutes, nothing bridges — p10_ep3 0.061@s1 → 0.758@s4 → 1.0@sall;
p1/p2 = 0.000 below sall (episode shards are not centroid-separable
across 50 episodes; the gate is geometric where a declared query key
would fix it).

**Verdict.** At 8.7K the binding constraint is geometric saturation,
not the depth literal — and the measured escape is horizontal
partition by declared structure with an edge overlay, whose residual
gap is gate quality, not the mechanism. Receipt marked
**provisional-#4 review** per
`notes/2026-10-09-stella-scale-escape-mechanisms.md`: the M1 trigger
was not met as specified, and the M2 number (3.4% scan, 26× latency,
cross-shard emission intact, gate-limited recall) is the
counsel-relevant result. Lane 12 only; no production edits.

### 6n. Stella-Bench — the episodic-memory test battery (Lane 9)

*Regime: real-corpus cells run on the frozen capture
(`fractal_inputs_20261009.npz`, sha `ad652c3c…`, 751 items / 939
battery queries); synthetic cells are controlled-similarity regimes —
the mechanism is measured, not encoder quality. k=12. Arms: `stella`
(flat binding consult, γ·sim−ε emission, cap 10), `stella_nobind`
(consult off — same topology, no binding leg), `flat_exact`
(brute-force top-k), `hnsw`. Expectations were pre-declared before any
numeric run in `results/lane9_predeclared_20261010.md`; receipts in
`results/lane9_stella_bench_20261010_020214.json` +
`lane9_summary_20261010_020214.md`.*

Seven paradigms, each with a Stella arm and flat/nobind controls:

**Pattern completion — the strongest arm separation.** A cue reinstates
an episode's full item set (~21 items: ep+task+object+6 clips+12
frames). Episode-anchor cue: stella weighted@k **0.728** vs **0.250**
on every control (controls only ever land the three text-side items —
the per-content-type table shows ep/task/object = 90/90 hits on
controls vs 89 clips + 138 frames emitted on stella; stella trades
text-item hits for clip/frame hits — task 5/30). Task-text cue:
0.586 vs 0.211. Frame cue: 0.920 vs 0.915 — near-tie, both saturate.
The cost cell: stella strict-ANN on the anchor cue drops to 0.186 —
emitted bound partners displace near-neighbors.

**Context-dependent retrieval — the consult does what geometry
cannot.** Query = 0.5·object + 0.5·episode-item blend; truth = the
target episode's clips+frames. Controls score **0.000** matching and
mismatching (the blend never reaches frame/clip items
geometrically). Stella: match 0.483 / mismatch 0.088, modulation
index **0.396** — the episode item lands in primaries and emits its
bound children. Context routing is a binding property, not an
embedding property.

**Long-horizon interference — slower decay, not immunity.** Earliest
episode's recall as 1→32 same-object distractor episodes intervene:
controls decay 0.479 → 0.222; stella 0.549 → 0.396. The binding path
is interference-resistant but not flat — emit-cap crowding +
wrong-episode cross-emission degrade it; stella strict-ANN declines
0.840 → 0.743 across the same sweep.

**Pattern separation — modest stella edge, clean gradient.** Two
synthetic episodes sharing context, direction cosine swept 0.988 /
0.773 / 0.054: all arms improve with separation (0.49→0.66 flat,
0.52→0.72 stella); stella is modestly ahead at every level with fewer
cross-family lure hits (36 vs 51 at the easy end). The consult does
not eliminate lure intrusion — 20–24/24 probes still show ≥1
cross-episode item.

**DRM lures — the honest negative cell.** *Real corpus*
(same-object-other-episode items as lures): stella lure hits 157 vs
165 on p5 (−5%) at a 0.7-point recall cost; on p1 stella hits *more*
lures (81 vs 56) — lure primaries emit their own bound partners
(cross-emission). *Planted near-copies* (Gram-Schmidt lures at exact
cos 0.99 / 0.80, unbound, declared as frames; n=4 probes each —
small): strong lures intrude on 4/4 probes on **every** arm and
outrank all truth 4/4 — the consult cannot reject a geometrically
primary lure. Moderate lures also appear in top-k on every arm
(present 4/4) but on stella they never outrank all truth
(lure-beats-truth 0 vs 4 on controls) — emitted bound partners
demote marginal lures below the truth frontier rather than removing
them.

**Source monitoring — tombstone+lineage vs deletion, measured.**
Every emitted candidate across the battery carries derivable source
attribution: 2,296 emitted items resolved to 2,282 same_episode +
14 entity_partner derivations, **zero** cross-episode or fabricated
sources. Mutation cells on a shared corpus: `remove_item` with
`absorb_into` keeps partner-edge survival at 1.0, records
`absorbed_from` lineage, resurrects nothing, and the survivor still
reaches probes via emission; plain delete drops 2/3 of the removed
item's partner edges and the survivor route with them.

**Serial position — a deliberately flat cell.** Per-clip-position and
per-frame-slot recall curves are flat-to-mildly-recency on *all* arms
(0.46→0.55 across clip index) with no arm gap — the substrate has no
positional channel; whatever serial structure exists is the encoder's,
not Stella's.

**Verdict.** The consult's advantage is *structural*, not metric:
the tested pure-similarity arms reached at most 0.25 on pattern
completion and 0.000 on context routing over the evaluated k values,
versus 0.728/0.483 for bound emission. This is evidence about these
arms, not all encoders. It does **not** reject
similar lures — 0.99-cosine unbound impostors beat every arm — it
only demotes marginal ones (moderate-lure-beats-truth 0/4 vs 4/4).
Tombstone+lineage preserves source attribution where deletion erases
it (1.0 vs 0.333 partner-edge survival). Costs are real: strict-ANN
drops up to 0.81 absolute on emission-heavy cells (cap-10 crowding),
and lure primaries amplify their own families. Claims conditioned on
declared structure; synthetic cells label the encoder regime
explicitly. `snyk_code_scan` on the new driver: 0 issues. Lane 9
only; no production edits; nothing committed.

### 6o. Depth-6 deconfound battery — three defects, separated (Lane 12b)

*Regime: frozen dense capture (`capture_dense_20261010.npz`, sha
`8cbba99c…`, 8,675 items / 939 queries), k=12, embedding-only query
contract. Expectations pre-declared before any run in
`results/lane12b_predeclared_20261010.md`; receipts
`results/lane12b_deconfound_20261010_021320.{json,md}` (plus a
`--quick` partial pass). All arms subclass the shared trial harness;
zero edits to shared files. Sibling to §6m — the M1–M4 architecture
arms are not redone; this lane deconfounds the diagnosis they rest on.*

The council's charge was that "geometric-only splitting" conflated a
balance defect (degenerate split rule), a routing-signal defect, and
build superlinearity — plus one verified invariant: beam=4 = fanout=4
makes traversal structurally exhaustive, so leaf-scan 1.000 is not by
itself a saturation signature (the healthy hierarchical corpus scans
100% too). Six experiments, cheapest first; scorecard against the
pre-declared doc:

| cell | predeclared prediction | measured | verdict |
|---|---|---|---|
| E0 occupancy | top store ≥10%, top5 ≥30% | max 6.4%, top5 22% | partial — skewed but less than feared |
| E0 split signature | ≥30% of internals send ≥80% to one child | 31.7% (14/63 unary) | confirmed |
| E0 depth-6 mass | majority at ceiling | 69.6% | confirmed |
| E1 leaf geometry | saturated-leaf median cos ≥0.99 | 0.947–0.973; frac≥0.99 ≤10%; intrinsic dim PR 4.5–11 | **falsified in strong form** — tight, not exhausted |
| E2 ±1e-5 noise | shape ~unchanged | unary +57%, rest ±10%; ±1e-3 also degenerate | mostly confirmed — split defect not noise-resolution limited |
| E3 beam sweep | scan(b1) ≥0.4 | **0.0416** | **falsified** — greedy prunes hard; mass is flat across leaves |
| E3 strict(b1) | ∈ [0.3, 0.8] | 0.739 | confirmed |
| E4 meta control | permuted metas → identical fingerprint | identical | confirmed (hard assert) |
| E4 f8 active arm | scan ≈0.75; p5 drops below 0.870 | scan 0.7715; p5 0.874 ≈ unchanged | scan confirmed; p5 branch ⇒ f8 recall cost is bucket-miss, not semantic |
| E5 balanced structure | unary ≈0, empty ≈0, max leaf <2% | 0 unary, 0 empty, max 2.2%, gini 0.814 vs 0.932 | confirmed — the degenerate split rule caused all of it |
| E5 b4 falsification | scan 1.000, latency ±30% | 1.0000, +27% | confirmed |
| E5 b1 decisive | scan <0.10, recall craters | scan 0.0321, strict 0.380 | confirmed — routing signal fails under perfect balance |
| E5 uniform control | parity on healthy tree | strict 1.0 both, latency −9% | confirmed — forced balance doesn't hurt |
| E6 salting | degeneration vanishes? | unary/empty persist at every α (10–20 / 78–110); strict craters to 0.37 at α=0.8 | **falsified** — injected signal doesn't cure the split rule, and pays recall |

**What the decomposition actually is.** Forced-balanced median splits
prove a good partition existed all along: 49 internal nodes, every one
with 4 nonempty children, zero unary chains — at lower build cost than
the shipped splitter (2.34s vs 3.03s). So the 127/1/0/0-style
structure (one real child, ~empty siblings; here measured as
`frac_max_share≥0.8` = 31.7% and 22% unary internals) is a defect of
the outlier-seeded *split rule*, not of the embedding space. Yet
balance alone buys nothing at the shipped contract: at b=4 traversal
is exhaustive regardless (scan 1.000, balanced even +27% slower on
node overhead), and at b=1 the balanced tree prunes to 3.2% scan but
strict recall collapses to 0.380 — *worse* than the degenerate tree's
0.739, because unary chains hand the whole corpus's mass to one child
and a single-path query can't misroute when there's no choice to make.
The routing-signal defect is real and separable: quartile children
whose centroids sit ~0.96 cosine apart cannot be told apart by
embedding-only descent.

**The honest ceiling statement.** "Geometric exhaustion" survives only
in weakened form — saturated leaves are tight (median cos ~0.95–0.97)
but not identical, and intrinsic dimension ~4–11 means structure exists
that neither the shipped splitter nor centroid descent uses. The
depth-6 latency wall decomposes as: traversal invariant (b=fanout ⇒ no
pruning possible) × weak within-leaf routing signal × degenerate split
rule — with the split rule now measurably the cause of the *shape* and
routing signal the cause of the *recall cliff* once pruning engages.
This is precisely why §6m's M3 episodic partition is the working
escape: it routes on declared structure (3.4% scan, 26× faster at
shard_top=1), bypassing the geometric routing question entirely rather
than answering it. Build superlinearity (the council's third defect)
was not exercised at this corpus size — flagged as a 30K-synthetic
regime, not measured here.

Two predeclared predictions missed and both misses are findings: the
greedy path does *not* concentrate corpus (base b1 scan 0.042 — unary
chains pool mass in children, not in the visited path), and permuted
keys leave p5 untouched while costing 12 strict-ANN points (bucket
partnership is semantic-blind; episode semantics never entered the
geometric tree). Lane 12b only; no production edits; nothing
committed.

### 6z. Second real corpus — OXE BridgeData V2 at 63,438 items (84.5×)

Corpus: 30 TFRecord shards of `bridge_data_v2/0.0.1` (public GCS;
pure-python `tfrecord` reader — no TF dependency on this machine).
1,556 episodes → 59,520 step images (CLIP `image_0`), 806 unique
`language_instruction` tasks, 1,556 action-trajectory items (seeded
numeric projection — deliberately outside CLIP space, mirroring
v2d_trajectory). **63,438 items, 120,132 declared bindings**
(`performs_task` when instruction non-empty, step `derived_from`
episode, step `temporally_adjacent`, episode `has_trajectory` traj —
all from dataset fields, none inferred; `has_language=0` episodes carry
literal `<no instruction>` text). Frozen capture `oxe_inputs_20261010.npz`
SHA256 `6c126ff9…`; 2,526 probes (seeded subsample caps recorded);
450-query audit subset × 3 arms. Artifact:
`results/scale_oxe_20261010.json`.

**Primary recall (strict / tolerant, k=12):** original b4 .944/1.000
at 11.9ms; trial b4 .947/1.000 at 31.6ms; cached flat .950/1.000 at
11.2ms; HNSW ef64 .915/.955 at 206µs; scrambled-b1 control .0008 vs
centroid-b1 .519 — the same-tree ordering control holds at 63K (the
geometric walk carries low-beam recall; at b4 both reach ~flat because
both are exhaustive). Tree leaf-scan: 63,438/63,438 = **100% again** —
998 nodes, 115 nonempty leaves, depth 6. The knee replicates on a
second real embedding distribution.

**Binding-traversal suites (weighted / at-k capped):**
q2_task→eps **.972/.997** — the direct task→episode edge delivers at
scale; q1_task→steps .175/.681 and q4_step-siblings .236/.809 are
truth-set-limited; q6_ep→steps .099/.313.
**q3_step→ep .203 — the p4 mechanism replicates cross-corpus**: ~40
same-scene sibling steps outcompete the episode's text item in top-12,
and `derived_from` emits children-of-hit, not parents. **q5_traj→ep
.035 — the V2D p9/p10 provenance path does NOT replicate in the
derivative→entity direction**: `has_trajectory` emission fires but the
episode's inherited score cannot displace dense organic traj hits;
direction and neighborhood density bound where bindings convert.

**Full-scope strict recall dropped .944 → .618** (all three full-scope
arms ~.62): at 120K declared edges the γ-discounted emitted candidates
displace stronger organic hits — binding *emission cost is measurable
recall harm at this density*, the strongest in-program evidence that
the emit budget is load-bearing, not cosmetic. Latency: original
full-scope 18.3ms vs HNSW+same-bindings 2.9ms at equal .618 recall —
the control matches recall at 6.4× lower cost; audit generation
48ms/cert mean (corpus-scaled; recorded, unsigned).

Build wall-times recorded separately: original 112s, trial 182s,
HNSW index 96s, attribution control 48s.

### 6p. Replay-trained shard gate + TCM context — the learned composite,
measured (Lane 18)

*Regime: same frozen dense capture (`capture_dense_20261010.npz`, sha
`8cbba99c…`, 8,675 items / 17,114 bindings / 939 queries), same
81-shard episodic partition arm as §6m, k=12, embedding-only query
contract. Expectations pre-declared before any run in
`results/lane18_predeclared_20261010.md`; receipts
`results/lane18_gate_learn_20261010_025040.json` (plus earlier passes
at 022841 quick and 023656 pre-ambiguity-union).
`lane18_gate_learn.py` is a sibling
file — zero edits to lane12/lane14 machinery; a `LearnedGateArm`
subclasses `GateArm`, and every inherited gate was pinned pick-for-pick
+ retrieve-identical against `GateArm` in tests. Lane-12 parity: exact.
Lane-14 parity vs the post-ambiguity-union receipt
(`lane14_shard_gate_20261010_024134.json`): exact on every re-measured
config — the lane-15 resolver evolution landed mid-lane and is
absorbed, not hidden.*

*Contract note — the parallel lane-15 session extended the declared-
context contract while this lane ran: byte-identical anchors now form
an AMBIGUITY CLASS (17 of 939 queries; 85% of p10), and every
ctx-using gate — including this lane's new gates, adopted to match —
unions ALL class-member shards past `shard_top`. Conservative
over-scan (a production packet carries the exact key; the simulation
channel cannot disambiguate, so it understates rather than overstates
the mechanism): picked count rises ~2.0→3.6 only on the 17 ambiguous
queries, leaf-scan moves +0.001.*

The neuro-council consensus for lane-14's residual (6/7 votes) was a
gate trained on FREE labels — the declared partition itself — plus
retrieved-context reinstatement (TCM/CMR). Lane 18 is that composite:

- **Labels** (declared structure only, no truths/suites):
  `L(i) = {shard(i)} ∪ {shard(p) : p ∈ twin_partners(i)}` minus
  `"shared"` (auto-added at pick, never scored; tasks/objects are never
  truth by construction). Mean label size 1.006 — most partners live in
  the owner's shard; multi-shard labels concentrate on entity items.
- **Features** per (query, shard): `[centroid_cos, declared_ev,
  binding_ev, mass_log, bias]` + `ctx_cos` for the TCM model; evidence
  channels are lane-14's vote functions verbatim. Deterministic seeded
  logistic scorer, weights in receipts.
- **TCM** `ctx ← ρ·ctx + (1−ρ)·unit(mean(top-3 emitted))`, updated
  *after* each pick (post-emission reinstatement, not pre-gating
  leakage); suite-blind `session_key` from ctx meta; `tcm` = drift,
  `tcm_reset` = reset on key change, `tcm_rho70` = ρ 0.7; `ctxmix_*` =
  `α·centroid + β·ctx` only. Ambiguity classes (17 queries, 848 corpus
  items) widen every channel conservatively.

**Learned weights are the mechanism receipt.** `[cent .591, decl 2.566,
bind 2.577, mass −.486, bias −4.698]` — the scorer learned that the
two declared-evidence channels dominate centroid geometry by ~4×.
`learned_holdout` (every corpus item in any query's ambiguity class
excluded, n=7,827 trained) is **bit-identical in recall on every row**
— the scorer generalizes channel selection; it is not memorizing its
own anchors.

**Per-suite capped-k yield (`weighted_at_k`), full scope** (`s` = shards queried +
`"shared"`; oracle = `sall`, all shards visited):

| suite | centroid s1 | declared s1 | binding s1 | **learned s1** | learned s2 | tcm s1 | sall |
|---|---:|---:|---:|---:|---:|---:|---:|
| p1_text2frames | .000 | .000 | .411 | **.411** | .400 | .411 | .364 |
| p2_text2clips | .000 | .000 | .117 | **.117** | .117 | .117 | .117 |
| p3_obj2eps | **1.000** | .600 | .600 | .600 | .767 | .600 | .900 |
| p5_frame_sibs | .835 | .855 | .855 | **.855** | .855 | .855 | .855 |
| p7_frag_to_tier1 | .367 | .367 | .367 | .367 | .467 | .300 | .500 |
| p9_obj2trajs | 1.000 | .935 | .935 | **.957** | .935 | .935 | .860 |
| p10_ep3_to_trajs | .061 | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | 1.000 |

(p4 = 0 on every arm including sall — oracle-failure suite; p6/p8 = 1.0
everywhere.) **p10 closes to the oracle at s1** — the ambiguity union
is the entire fix: 85% of p10's queries sit in ep3 collision classes
(same task text → byte-identical embeddings), and visiting all class-
member shards raises truth-shard coverage 0.50 → **1.00** while picked
count grows only 2.0→3.6 on those queries. The earlier pre-union read
("emission-bound, not routing") was wrong — ~55% of p10 was *routing*-
bound on the collision class; once routed, emission follows.

At s1 the learned gate **closes 7 of 8 closeable suites to oracle**
(p4 = oracle-failure, p7 = oracle-limited and excluded per the
predeclare): p1 and p2, where every non-binding gate ever measured
scored exactly 0.000 — and it *exceeds* the sall oracle on p1
(.411 > .364) and p9 (.957 > .860), because oracle shard coverage does
not imply oracle emission ordering. It is the first gate that mixes
channels: binding's p1/p2 win AND declared's p5/p9/p10 profile in one
scorer, at ~3.7% leaf-scan. On suite-closure count `learned_s1` (7)
beats `ensemble_s4` (6) outright.

**What it does not close.** Strict primary: `learned_s1` 0.886,
`learned_s2` 0.904 vs `ensemble_s4` 0.930 — the predeclared target
("ensemble-s4 recall at s1 scan") is **not met**. The residual
decomposes to exactly one routing suite plus the two oracle-limited
ones:

- **p3 (0.600 vs oracle 0.900): still needs the centroid channel.**
  Object ctx puts declared+binding evidence on ~5 label shards
  uniformly; at s1 the scorer must pick one and binding_ev ranking
  beats the .591 centroid feature — truth-shard coverage 1/3. Only the
  geometric channel knows which of the labeled ep shards is *this*
  object's episode. A `learned ∪ centroid` hybrid (2-shard cost ≈ s2)
  is the predicted next arm — unioning the geometric winner with the
  evidence winner is the only channel combination not yet occupied.
- **p7 (0.367, oracle 0.500): unanchored queries** give the evidence
  channels nothing to learn from — the scorer degrades to its centroid
  feature and inherits centroid's number.
- **Full-scope strict: `learned` 0.854 < `centroid` 0.876** at the same
  ~3.7% scan — declared/evidence picks emit bound partners that
  displace organic primary hits. Measurable emission cost of right
  routing; consistent with §6z's emit-budget finding at 120K edges.

**TCM context: honest null on this query stream.** `tcm` ≈ `learned`
within ±0.001 on every row (the learned ctx weight is only .443);
`tcm_reset` marginally best on p1 (.425) and marginally worst on p7 —
boundary bleed and reinstatement gains offset. `ctxmix_40_60`
collapses at s1 (strict 0.421): context alone, without declared
evidence, is actively harmful across session boundaries. Lag-CRP: all
arms sit at ~0.96–1.0 same-shard transitions, forward/backward nearly
symmetric (replay-stream ideal 0.994); contiguity is a corpus property
here — the stream is episode-grouped, so declared evidence already
carries the session signal and ctx reinstatement has nothing left to
add. The channel is validated *and* redundant on this stream; whether
it pays on interleaved sessions is an open question, flagged not
claimed.

**Verdict.** Provisional-candidate is **not** marked — the strict bar
was missed, though the margin is thinner than any prior lane: learned
sits at-or-above oracle on every closeable suite except p3. What the
lane did measure: a scorer trained on declared-structure labels learns
*channel selection* (evidence >>> geometry), closes the entity-query
residual that every single-channel gate failed (p1/p2 to oracle at
s1), generalizes under a strict anchor-holdout, and benefits cleanly
from the shared ambiguity contract (p10 → oracle). The remaining
misses localize precisely — one routing residual (p3, centroid-union
needed), one contract residual (p7, unkeyed queries) — plus a real
emission cost on the strict primary axis. The "unoccupied composite"
is real and mostly occupied. Lane 18 only; no production edits;
nothing committed.

### 6q. Declared-context shard gate — the §6m residual closed
    (Lane 14)

*Regime: same frozen dense capture (`capture_dense_20261010.npz`, sha
`8cbba99c…`, 8,675 items / 17,114 bindings / 939 queries), same
81-shard episodic partition arm as §6m, k=12, embedding-only query
contract. `v2d/lane14_shard_gate.py` is a sibling file — imports
`EpisodicPartitionArm`, subclasses it as `GateArm`; zero edits to
lane-12 machinery or the shared harness; 30 tests in
`test_lane14_shard_gate.py`. Expectations pre-declared before numbers
in `results/lane14_predeclared_20261010.md` (plus a disclosed
post-smoke addendum); receipts
`results/lane14_shard_gate_20261010_025720.json` +
`lane14_summary_20261010_025720.md` (earlier superseded passes at
015917/024134/025340 kept on disk). Lane-12 parity: 96 comparisons —
s1/s2/s4/sall × primary/full × strict+tolerant+per-suite — zero
drift; `gate="centroid"` reproduces §6m exactly.*

The §6m residual named three cells: p1/p2 = 0.000 at every
`shard_top`, p10 needing s4 to recover. This lane swaps the gate, not
the partition: each query's declared context is reconstructed by exact
float32-byte match against corpus items — suite-blind and truth-blind
by construction (`anchor_idx`/`meta` only; `anchor_idx ∉ truths[j]`
asserted for all 909 anchored queries). Five gates compete on the
identical arm: `centroid` (baseline, delegated unchanged),
`declared` (`episode_index` → own shard via `_shard_key`;
`object`/`task` → inverted field index → evidence-ranked candidates,
top-s + always-`shared`), `declared_epwide` (key at episode width —
the granularity ablation), `binding` (anchor's `twin_index`
neighborhood → partner shards + own), `ensemble` (centroid picks ∪
declared candidates), and `sall` (all shards; strict 1.000).

**Which suites carry usable keys — measured, not assumed.** p1/p2
task queries anchor 100% but resolve 0% — `v2d_task` meta is
`{task_index, task}` and no item field maps task→episode; declared
falls back to centroid on all 60 (pre-declared falsifier confirmed:
the task→episode link is an edge, not a field). p3–p6, p8–p10
anchor+resolve 100%; p7 anchors 0% by construction (fragment
embeddings are not resident items) → honest centroid fallback.

**Ambiguity class (post-smoke addendum).** 17 of 939 queries — 85% of
p10 — share byte-identical embeddings across *distinct* items (same
task text → identical ep3 vectors). First-match resolution misroutes
them (the pre-union pass read p10 = 0.545 ≈ first-member share).
Fix, disclosed in `lane14_predeclared_20261010.md`: the ctx carries
the whole class and gates union ALL member shards past `shard_top` —
conservative over-scan (p10 picked 3.6 shards at ~0.9% mass), since a
production packet would carry the exact key. p10 truth-shard coverage
then reads 1.0.

**The named residual closes at s=1.** Full-scope capped-k yield (`weighted_at_k`):

| suite | centroid s1 | declared s1 | binding s1 | sall |
|---|---:|---:|---:|---:|
| p10_ep3_to_trajs | 0.061 | **1.000** | **1.000** | 1.000 |
| p1_text2frames | 0.000 | 0.000 (fallback) | **0.411** | 0.364 |
| p2_text2clips | 0.000 | 0.000 (fallback) | **0.117** | 0.117 |
| p5_frame_sibs | 0.835 | **0.855** | **0.855** | 0.855 |
| p6 / p8 | 1.000 | 1.000 | 1.000 | 1.000 |
| p3_obj2eps | 1.000 | 0.600 → 0.900 @s4 | 0.600 → 0.900 @s4 | 0.900 |
| p9_obj2trajs | 1.000 | **0.935** | **0.935** | 0.860 |
| p4_frame2ep | 0.000 | 0.000 | 0.000 | 0.000 |
| p7_frag_to_tier1 | 0.367 | 0.367 (fallback) | 0.367 | 0.500 |

Scan at s1 stays 3.4–3.7% of leaves scored (declared 0.0349, binding
0.0371); mean primary latency 80–97µs vs sall ~2,940µs → **~35×**,
retaining §6m's win. Aggregate primary strict rises under the keyed
gates (declared s1 0.8810, binding 0.8861, ensemble s4 0.9297 vs
centroid 0.8588/0.9237).

**Where the keyed gates still pay — disclosed, not hidden.**

- **p3/p9 multi-shard truth**: an object spans ~3 episode shards
  (cand 3.30); declared/binding top-1 caps below oracle (0.600) until
  s4. The centroid channel — retained in the composite — already
  covers p3 at s1 (+0.100 over oracle).
- **Recall is not monotone in picked-set.** `ensemble` s1 on p3 =
  0.600 < centroid-only 1.000: extra picked shards add high-scoring
  distractor primaries that crowd truth out of k=12. Same reason
  gates can *exceed* sall (p1 +0.047, p3 +0.100, p9 +0.140):
  `flat_emit_cap`=10 concentrates emission on the picked neighborhood
  while sall dilutes it across 81 shards. The oracle bounds
  reachable truth, not weighted@k.
- **Key width ablation**: `declared_epwide` collapses p6/p8 at s1
  (0.300/0.133 — equal-evidence group shards capped to the wrong
  group) and never beats `declared` — pins `(group, episode_index)`
  as the right key width.
- **p4/p7 are oracle-limited, not gate-limited**: p4 = 0.000 under
  every gate *and* the oracle (emit-only suite); p7 rides the
  centroid fallback (0.367/0.467 vs oracle 0.500) — unkeyed queries
  simply have no declared channel.

**Verdict.** The composite declared-context gate — own-shard key +
object field index + binding neighborhood + ambiguity-union, with
centroid fallback for unanchored queries — takes every gate-limited
suite to sall-or-better at s ∈ {1,2} while holding ~3.5% leaf-scan
and ~35× latency. Per pre-declared Prior 5 this closes the §6m
residual, and the receipt is marked **provisional-candidate — counsel
review**: the live claim-drafting question in
`notes/2026-10-09-stella-scale-escape-mechanisms.md` now has its
measured answer — the gate key is declared *context*, and the
field-vs-edge split is the mechanism (task queries are
edge-reachable only). Named sub-residuals for the next lane: p3
candidate ranking at s1, and the unkeyed-query fallback class (p7).
Lane 14 only; no production edits; nothing committed.

### 6r. Competitive retrieval dynamics — RIF suppression + synaptic
    tag-capture (Lane 17)

*Regime: same frozen dense capture (`capture_dense_20261010.npz`, sha
`8cbba99c…`, 8,675 items / 17,114 bindings / 939 queries), k=12, real
flat-consult merge semantics — `DynamicsArm` replicates the shipped
T1/T2 → `_consult_bindings` → dedup → top-k path with the
pre-truncation field exposed; `dynamics=False` output is pinned
identical to `topo.search` (fixture tests + a 60-probe in-run parity
assert). `v2d/lane17_dynamics.py` is a sibling file; 25 tests in
`test_lane17_dynamics.py`; expectations pre-declared before numbers
in `results/lane17_predeclared_20261010.md`; receipts
`results/lane17_dynamics_20261010_070942.json` +
`lane17_summary_20261010_070942.md`. Both mechanisms were proposed by
the neuro council (4 members RIF per Kimi's cue-keyed pin; 5 members
tag-and-capture per mistral/nemotron).*

**(A) Retrieval-induced suppression — cue-keyed, leak-free, and
vacuous at the emit boundary under anchor keying.** Marks land on
merged-but-not-emitted competitors within a window W=k of the cut,
keyed `(item_id, cue)`; suppressed candidates take
`score × clip(1+strength)` inside the merge. The decisive
independent-probe check passes in the strongest possible form: `rif`
emission rates of the 311-item canonical suppressed pool are
**bit-identical** to `ctrl` on novel same-episode anchors (0.0016),
never-practiced episodes (0.0007), and self-vector probes (0.0183) —
zero leak, zero collateral. The structural consequence nobody
pre-declared: under per-anchor cue keys, marks can only exist on
losers of the *same* cue, so the suppressed population is exactly the
population that never emits under that cue — the orig-cue emission
drop is **0.0000 by construction**, not by weakness (the >80% prior
was vacuous). The effects live sub-cut: paired counterfactual ranks
vs `ctrl` show marked items sinking +0.07 under their marking cue
while unmarked items in the same probes *rise* −0.16 (crowding
relief — the RIF signature, small). A shared-cue ablation
(`cue_mode="episode"`) gives the mechanism teeth: same-cue novel
emission drop +0.0003 vs independent-probe −0.0005, self-probe
suppression +1.81 paired ranks, −1.2pt battery recall. The global
contrast arm (`glob`, one shared key) is the bug-detector's proof:
−5.3pt strict, suppressed items sink on every probe class including
nrp (+0.46) and self (+2.42). Dose-response grades cleanly (self
marked-delta 0.146/0.283/0.307 at step 0.1/0.3/0.5). **Kill criterion
A does not fire** — no global inhibition — but the honest headline is
mechanism-verified/effect-marginal, not a precision win: dense-cluster
emit composition is identical (same-episode share 0.9179 both arms)
because the emitted winners never change.

**(B) Synaptic tag-and-capture — survivors flip, tag mass is
retained, and the declared consolidation field is too coarse to price
quality.** Sub-threshold consult candidates accrue a decaying tag;
the lane-side consolidation pass picks near-dup-cluster survivors by
argmax tag vs argmax centroid-similarity (today's redundancy-
geometry-only rule), then absorbs victims through the real
`remove_item(absorb_into=)` machinery. `flips_vs_geo` = 31/63 clusters
under the full tag map, **36/63 under the novelty-gated map** — the
gated signal flips more survivors with less volume, and it preserves
the most post-merge tagged-suite recall (0.1548 vs geo 0.1506, full
0.1464). Resident tag mass post-merge: `tagged` retains 1,514.7 vs
`geo` 1,433.2 (+5.7%) — tagged survivors genuinely carry more
accumulated consult-miss evidence. **Kill criterion B does not fire**
— outcomes change. Two honest limiters, both disclosed: (i) the tag
is nearly non-selective on this corpus — 8,668/8,675 items were a
sub-threshold consult candidate somewhere, novelty gating removed
only 5; (ii) the pre-declared θ=0.98 single-linkage field chains
whole same-scene episodes — 8,432 items absorbed into 63 survivors,
strict 0.939→~0.16 under *every* rule, so the recall cost is
field-dominated and survivor-quality deltas read through small
numbers only. Integrity holds under real absorption: walk==registry,
zero dangling twin refs, `absorbed_from` lineage + adoption writes on
all 8,432 absorbs. Named residual: a bounded consolidation field
(pair-level near-dups rather than episode-wide chains) is needed to
price survivor quality against absorbed-truth cost.

**Verdict.** Two council mechanisms verified working as designed —
leak-free cue-specific suppression, tag-conditioned survivor
selection — with both kill criteria surviving. The negative-space
findings are the deliverable: RIF's emit-boundary effect is
vacuous under per-anchor cues (marks only land on losers), real but
small under shared cues; tag-capture is real but non-selective and
field-dominated. No production edits, nothing committed — Lane 17
only.

### 6s. Insert-time near-duplicate absorption — the degenerate regime
    removed at write (Lane 13)

*Regime: same frozen dense capture (`capture_dense_20261010.npz`, sha
`8cbba99c…`, 8,675 items / 17,114 bindings / 939 queries), k=12,
embedding-only query contract. `v2d/lane13_dedup.py` is a sibling file —
`DedupTrialArm(FractalTrialArm)` plus detector strategy objects; zero
edits to the shared harness or `functions/`; 24 tests in
`test_lane13_dedup.py`. Expectations pre-declared before numbers in
`results/lane13_predeclared_20261010.md`; receipts
`results/lane13_dedup_20261010_071438.json` +
`lane13_summary_20261010_071438.md` (quick 3-arm pass at 071222 kept on
disk). Lane work order + council flag: §6h's saturation mass is
*redundancy stored as first-class items* — an ANN index treats the point
set as given; a memory substrate controls its own writes.*

**Mechanism.** A near-dup detector fires at INSERT: on a hit the item is
written through the real insert path and immediately absorbed into the
exemplar via the production cascade `remove_item(member,
absorb_into=exemplar)` — pending-binding inherit, live-binding
adoption, leaf/octa/registry purge, `removed_ids` append, exercised
verbatim. The exemplar carries a posting list (member ids, seg ids,
source_t extent, clip span) plus `meta["absorbed_from"]` lineage —
recorded lane-side because production's `absorbed_from` write is
bindings-gated and a production posting structure is a schema decision,
both disclosed. Retrieval stays honest by construction: a hit exemplar
expands to its posting members rescored by TRUE member cosine
(`unit(member)·q`), merged into the same top-k — the video keyframe
pattern (keyframe hit → shot fan-out re-ranked). Declared pass-2 edges
remap endpoints through `absorbed_to`; absorb-at-insert +
remap-at-declare ≡ production bind-then-absorb on twin_index/bucket
ref sets (test-pinned).

**Detector choice (the lane asks for justification).** Corpus insert
order is temporal; the near-dup mass is consecutive same-scene frames —
so the candidate set at insert is {the current run's exemplar} and an
O(1) "open exemplar per scope" cosine check suffices. SimHash/LSH
maintains a parallel hash index the substrate does not have, and its
Hamming buckets still need an exact-cosine re-check to express a
threshold — it answers "candidate set," not "is-dup," and buys nothing
on temporally-ordered input. `tree_k` — the substrate detects its own
duplicates via `T1.search(emb, probe_k)` at insert — is the measured
alternative for non-contiguous revisits. Calibration on the capture:
consecutive-frame cosine p01 = 0.9802 / p50 = 0.9972 (n = 8,254);
cross-episode max cosine 0.9818 — the episode-scope guard is
load-bearing at tau ≤ 0.98 in principle.

**Density collapse — exact match to the pre-registered simulation**
(587 / 1,155 / 2,055 / 3,531 at tau .95/.98/.99/.995):

| arm | resident | absorbed | exemplars | posting p50/p90/max | edges 17,114 → |
|---|---:|---:|---:|---:|---:|
| dedup_t0.95 | 587 | 8,088 | 196 | 28 / 84 / 249 | 1,083 |
| dedup_t0.98 | 1,155 | 7,520 | 764 | 6 / 23 / 148 | 2,211 |
| dedup_t0.99 | 2,055 | 6,620 | 1,664 | 2 / 9 / 92 | 3,993 |
| dedup_t0.995 | 3,531 | 5,144 | 3,140 | 1 / 4 / 52 | 6,919 |
| dedup_t0.98 (tree_k) | 1,032 | 7,643 | 641 | 6 / 28 / 173 | 2,130 |

The binding layer collapses with the item layer: 14,903 duplicate
remapped edges folded at t0.98 (self-loops 0 — the real corpus declares
no member↔member edges; counted, not hidden).

**Tree shape vs the §6h degenerate baseline** (trial_base rebuilt
in-run: 254 nodes, depth 6, 94 nonempty stores, 98 empty leaf
tetrahedra, leaf-scan 100%): the dedup_t0.98 tree is **26 nodes, depth
4, 21 nonempty stores, 0 empty leaf tetrahedra, 0 unary**. The
degenerate structure does not merely get scanned less — it largely
disappears; what remains is heterogeneous mass (non-frame items +
exemplars) the geometry actually discriminates. Honest framing: leaf
vectors scored is still ~100% of RESIDENT rows — dedup shrinks N, it
does not repair selectivity. The claim is "redundancy absorbed before
it can saturate the index."

**Primary battery (beam-4 centroid; mean µs / strict / tolerant):**

| config | leaf-scan | µs | strict | tolerant |
|---|---:|---:|---:|---:|
| trial_base | 8,675 (100%) | 2,257 | 0.9992 | 1.0000 |
| t0.95 expand | 587 (6.8%) | 300 | 0.9686 | 0.9694 |
| t0.98 expand | 1,155 (13.3%) | 373 | 0.9884 | 0.9892 |
| t0.99 expand | 2,055 (23.7%) | 572 | 0.9879 | 0.9887 |
| t0.995 expand | 3,531 (40.7%) | 1,074 | 0.9876 | 0.9885 |
| t0.98 tree_k expand | 1,032 (11.9%) | 384 | **0.9951** | 0.9959 |
| t0.98 no-expand (cost row) | 1,155 | 284 | 0.3280 | 0.3288 |

The no-expand row is the honest cost floor: truth sets are
member-level, so without expansion the tree returns exemplars only —
strict recall craters exactly as pre-declared. Expansion is the
mechanism that keeps recall honest, and it is cheap: 19–200 posting
rows rescored per query (mean, arm-side counter — not folded into
`leaf_vectors_scored`), ~3–7 exemplars expanded, +30–190µs.

**Full-scope (bindings + expansion; µs / strict / p5 / p9):** t0.98
expand 696µs / 0.9280 / 0.853 / 0.860 vs trial_base 4,221µs / 0.9389 /
0.855 / 0.860 — 6.1× faster at −1.1pp strict; tree_k 721µs / 0.9347
(−0.4pp). **p9 = 0.860 on every arm** — remapped declared edges land
on exemplars and trajectory-provenance anchors are non-dedup types, so
the auditable-path result is preserved verbatim. p4 = 0.000 everywhere:
the §6h emit-only regime failure survives dedup — reported, not
repaired. p5 holds at 0.849–0.855: a hit exemplar emits its run.

**Member reachability + lineage.** Own-embedding probe on 512 sampled
members per arm: reachable via expansion 0.961–1.000 (t0.98: 0.998,
tree_k: 1.000, mean member rank 1.0); noexpand 0.000 — members are
invisible without the posting path, as designed. Whole-set lineage
audit over EVERY absorbed member id (5,144–8,088 per arm): **0
violations on all 7 arms** — each id in `removed_ids`, in exactly one
posting list, in its exemplar's `meta["absorbed_from"]`, and in no
resident store.

**Ablation + detector notes, disclosed.**
- `scope="any"` at t0.98 produced a **bit-identical arm** (same 1,155
  resident, same 7,520 absorbs) — corpus insert order is
  episode-contiguous, so the cross-episode 0.9818 risk never fires on
  this ingest order. The guard remains required for interleaved
  production writes; measured conflation cost on this corpus = nil.
- `tree_k` absorbs more (non-contiguous revisits — extent spans
  71.6 t-units vs 18.5 open-exemplar) AND recalls better (0.9951):
  members sit within tau of a *resident* exemplar rather than the run
  start. Cost is paid at insert (20,237 hits scanned; build 2.9s vs
  2.0s) — an ingest-time trade, reported as such.
- Build seconds: trial_base 1.6s; dedup arms 1.4–2.9s — absorption
  through the full production cascade is cheap at this scale.
- Strict recall loss is real: −1.08pp at t0.98 = truth members under
  un-hit exemplars. Expansion cannot emit what the tree never
  surfaced; tree_k's tighter runs recover most of it.
- M3 composition sketch (`DedupEpisodicArm`, 81 shards / 1,155
  resident): primary expand 136µs / 0.8462 — the miss is owned by the
  s1 shard gate (member reachable only when its shard is visited;
  reachability 0.971), not by dedup; full-scope p9 = **1.000** — the
  shared binding overlay routes above shard geometry. Labeled sketch,
  not a candidate.

**Verdict.** Pre-registered kill criteria: no latency win OR >5%
strict-recall loss with expansion → negative. Measured: latency win at
every tau (primary 2.1×–17.9×; 6.0× at t0.98), strict loss with
expansion ≤3.06pp (t0.95) and ≤1.16pp across t0.98–t0.995 — under the
floor at every point on the sweep, with tree_k at −0.41pp. The lane is
**positive**: density collapses (86.7% of items absorbed at t0.98),
the degenerate tree largely evaporates, recall holds within ~1pp, and
lineage survives whole-set on every absorbed member. Receipt marked
**provisional-candidate — counsel review** — the council's unoccupied
composite (insert-time absorption co-designed with consolidation) now
has a measured answer. Lane 13 only; no production edits.

### 6t. Feeling-of-knowing — calibrated confidence on the derivation
    certificate (Lane 15)

*Regime: two frozen captures — the §3 pilot corpus (`v2d`, 751 items /
939 queries, capture `ad652c3c…`) and the dense corpus
(`v2d_dense_8675`, 8,675 items / 939 queries, capture `8cbba99c…`),
k=12. FOK signals are read off the derivation certificate: per-query
margins, leaf-scan fraction, fan fraction, frontier pressure,
consult-won count. `v2d/lane15_fok.py` is a sibling file; expectations
pre-declared before numbers in `results/lane15_predeclared_20261010.md`;
receipts `results/lane15_fok_pilot_20261010_064404.json`,
`lane15_fok_dense_20261010_064405.json` +
`lane15_summary_20261010_064811.md`.*

**Pilot corpus** (`original`/`trial` consult arms measured identical —
same table values):

- `original_narrow`/`trial_narrow`: predeclared composite FAILS
  globally — AUROC 0.073 (deep 0.067), spearman -0.607, ECE 0.633 —
  confidence anti-correlates: near-duplicate corpora give clean hits
  *small* margins (between-suite inversion). Within-suite resolution
  survives (p9_obj2trajs: AUROC 1.000 on 20 clean/7 scrape);
  frontier_pressure is the best single raw signal (AUROC 0.758).
  Seeded held-out logistic recalibration of the same cert signals:
  AUROC 0.981, ECE 0.023 — the certificate carries the information;
  the fixed weights were wrong-signed.
- policy `original_emitcap`/`trial_emitcap`: widening changes 0.002
  of answers (strict 0.927→0.927, scan 1.000→1.000). τ=0.3 gates
  0.659 of queries, recall gain 0.000 vs random-gate -0.167 and
  oracle -0.167, at scan-share None — no widening value here — the
  lever is dead on this arm.
- rescue-sign check FAILS (predicted positive) on `original`/`trial`:
  42 rescue_top3 queries realize strict 0.690 vs baseline 0.927 — a
  consult-supplied winning score is a *scrape* signature (binding
  patch on weak geometry), not a rescue of a good hit.

**Dense corpus** (8,675 items — the failure replicates, with a second
operating point exposed):

- `trial_narrow`: predeclared composite FAILS globally — AUROC 0.059
  (deep 0.057), spearman -0.559, ECE 0.719 — confidence
  anti-correlates: near-duplicate corpora give clean hits *small*
  margins (between-suite inversion). Within-suite resolution survives
  (p9_obj2trajs: AUROC 1.000 on 20 clean/7 scrape); frontier_pressure
  is the best single raw signal (AUROC 0.807). Seeded held-out
  logistic recalibration of the same cert signals: AUROC 0.983, ECE
  0.018 — the certificate carries the information; the fixed weights
  were wrong-signed.
- `episodic_s1`: predeclared composite FAILS globally — AUROC 0.181
  (deep 0.191), spearman -0.569, ECE 0.489 — confidence
  anti-correlates: near-duplicate corpora give clean hits *small*
  margins (between-suite inversion). Within-suite resolution survives
  (p5_frame_sibs: AUROC 0.966 on 352 clean/8 scrape);
  frontier_pressure is the best single raw signal (AUROC 0.831).
  Seeded held-out logistic recalibration of the same cert signals: AUROC
  0.886, ECE 0.043 — the certificate carries the information; the
  fixed weights were wrong-signed.
- policy `trial_emitcap`: widening changes 0.002 of answers (strict
  0.939→0.939, scan 1.000→1.000). τ=0.3 gates 0.800 of queries,
  recall gain 0.000 vs random-gate -0.167 and oracle -0.167, at
  scan-share None — no widening value here — the lever is dead on
  this arm.
- policy `episodic_s1_to_s4`: widening changes 0.143 of answers
  (strict 0.876→0.934, scan 0.034→0.111). τ=0.3 gates 0.024 of
  queries, recall gain 8.917 vs random-gate 0.500 and oracle 54.000,
  at scan-share 0.037 — the lowest-confidence tail carries real
  policy value even where global calibration fails.
- policy `episodic_s1_to_sall`: widening changes 0.246 of answers
  (strict 0.876→0.939, scan 0.034→1.000). τ=0.3 gates 0.024 of
  queries, recall gain 8.917 vs random-gate -0.417 and oracle
  58.417, at scan-share 0.024 — the lowest-confidence tail carries
  real policy value even where global calibration fails.
- rescue-sign check FAILS (predicted positive) on `trial`: 34
  rescue_top3 queries realize strict 0.642 vs baseline 0.939 — a
  consult-supplied winning score is a *scrape* signature (binding
  patch on weak geometry), not a rescue of a good hit.
- rescue-sign check FAILS (predicted positive) on `episodic_s1`: 115
  rescue_top3 queries realize strict 0.335 vs baseline 0.876 — a
  consult-supplied winning score is a *scrape* signature (binding
  patch on weak geometry), not a rescue of a good hit.

**Verdict.** The predeclared composite confidence is wrong-signed on
both corpora — global AUROC 0.073/0.059 is anti-prediction, not weak
prediction — and this is now a two-corpus result, not a corpus quirk.
Three honest positives survive the failure: within-suite AUROC is
perfect-to-strong where a suite contains both clean and scrape hits;
held-out logistic recalibration of the same certificate fields
reaches AUROC 0.98/0.89, so the signal is present and the fault is
the hand-set weights; and under the sharded arm the gated
low-confidence tail buys real recall per unit scan (gain-share up to
0.579 at τ=0.7). The rescue-sign refutation is a disclosure the lane
predicted in the wrong direction: a consult-supplied winning score
marks scrape-prone queries (strict .64–.69 rescued vs .93 baseline),
not rescued good hits. Lane 15 only; no production edits; nothing
committed.

### 6u. Mutation dynamics — correctness under churn, and its price
    (Lane 2)

*Regime: same frozen dense capture (`capture_dense_20261010.npz`, sha
`8cbba99c…`, 8,675 items / 939 queries / 17,114 bindings), trial
topology, beam=4, centroid, shipped consult (flat emit-cap 10).
Expectations pre-declared before numbers in
`results/lane2_predeclared_20261010.md`; receipts
`results/lane2_mutation_20261010_011642.json` +
`lane2_mutation_20261010.md`.*

**Correctness under churn HOLDS on every axis** — zero liveness
violations; declared recall inside the declared ±0.02 bound at all
churn rates (static 0.93885; 1/100q → 0.9392, max declared delta
−0.0028; 10/1Kq → 0.9387; 100/10Kq → 0.9389 — burst granularity
makes no measured difference, the per-mutation epoch bump is the
same either way). Tombstones are terminal: 20 truth-bearing
originals removed over the query stream produce **0 resurfaced hits
across ~2,800 subsequent queries and 0 emit-probe violations** —
removed items never appear even as `inherit_` partners; residual
declared-recall loss accounts exactly to the removed items
(answerable denominators recover to 1.0 on p6/p8/p10; p4 stayed 0 —
already unreachable in this dense regime, unrelated to removal).
Pending bindings are inert-until-resolved with resolve-at-insert
semantics: `bind(live, future_id)` queues, partner insert makes the
binding live immediately, tombstoning a pending source drops its
record — no orphan declarations. The prepared plan fails hard on
staleness: `search_planes` raises RuntimeError post-mutation until
`rebuild()`.

**The honest price.** Rebuild is O(tree), measured both ways: flat
in mutation delta (1→41.8ms, 500→37.6ms at fixed ~8.7K — rebuild
compiles a full snapshot), growing with corpus N (~5µs/item here:
9.9K→36.5ms, 12.9K→69.3ms). The plan contract in one line:
**~40–70ms rebuild per mutation at 8.7–13K items** buys the
guarantee that `search_planes` never serves stale structure.
Prepared-plan users pay that per-mutation tax — correct-by-
construction but not free; the unpooled direct topology path needs
no rebuild but is the slower query path (Lane 7 probe, sparse
capture). No op broke correctness; the kill criteria resolve clean.
Lane 2 only; no production edits; nothing committed.

### 6v. AirTrek production-path validation — the era-locking leak,
    measured (Lane 8)

*Regime: synthetic corpus ONLY (312 fabricated items, 6 era
characters + Lyra, 97 declared bindings) — controlled-similarity
embeddings with deliberate cross-era twins ~0.9 cosine; measures
mechanism, not encoder quality. Production path measured:
`StellaService` on `StellaOctangulaTopology`, `svc.search` +
`svc.recall_via_edges`. Consolidation scoped out (triply dormant in
production). Expectations pre-declared before numbers in
`results/lane8_predeclared_20261010.md`; receipts
`results/lane8_airtrek_20261010_011837.json` (plus 011748 / 025759 /
063810 passes) + `lane8_airtrek_20261010.md`. Per the lane rule, the
adverse finding is reported first, ahead of all favorable numbers.*

**HIGHEST-PRIORITY FINDING: the era-locking invariant leaks through
`recall_via_edges`.** Five wrong-era hits surfaced across 6
character probes, all passing the shipped `min_score=0.1` gate at
scores 0.106–0.142 (marcus/rome ← yuki+sora/edo; sora ← aelia/rome;
mir/sindh ← aelia ×2; aelia, yuki clean). Mechanism verified in
code, not inferred: the BFS walks structural cube adjacency — not
declared bindings — and the output filter checks `user_id` only;
`character_id` is carried on every returned item but never
compared. Era is not a gate anywhere in `recall_via_edges`,
`search_via_edges`, or `svc.search`. Supporting evidence: 1
non-Lyra cross-era emit through the binding consult (a yuki/edo
partner emitted off a mir/sindh home via a declared
journey-continuity binding); 132/486 emitted candidates land
outside the query's era total; `svc.search` returned 3 wrong-era
hits — by design (user-scoped index; disclosed, not an invariant
violation — the era contract lives in the recall path and prompt
assembly). **Lyra positive control: 2 cross-era hits — cross-era
surfacing works, by the same ungated mechanism.**

**Proposed minimal fix (NOT applied — production code):** an
era-aware output gate on `recall_via_edges` — items already carry
`character_id`, and character→era is derivable from the
character-pack config; cleanest form is a caller-passed allowed
character set for the seed's era (+ Lyra exemption), filtered at
the existing hit loop next to the `user_id` check. The same gate is
needed on the `search()` consult emit path for full closure. Era as
a typed field on items would make this mechanical instead of
convention. Routed via change-protocol/stella skill, not this lane.

**Secondary measurements (all behind the leak in priority).**
Dialogue recall w@12 0.28–0.36 per character (synthetic regime —
not a production quality claim). Seed discipline holds: every
edge-recall seed = "dialogue", media markers never seed.
`aelia` edge recall = 0 hits — allowed behavior (empty recall,
degrade to digests), noted for completeness not a defect.

**Verdict.** A kill-criteria lane: the leak is real, measured
end-to-end through the production service path, and attributed to a
verified mechanism — which is exactly what a substrate audit is
for. The favorable numbers stay subordinate to the receipt. Lane 8
only; no production edits; nothing committed.

### 6w. Reconsolidation-window read-repair — the §6d lineage gap
    closed at retrieval, not at write (Lane 16)

*Regime: frozen capture `fractal_inputs_20261009.npz` (sha
`ad652c3c…`, 751 items / 1,266 bindings / 939 queries), k=12, Lane-4
75% merge replay for the lineage measurement plus a 25-item
contradiction-injection regime and a clean-corpus write-amp control.
`v2d/lane16_reconsolidation.py` is a sibling file — a `LabileRetrieval`
wrapper around the trial topology plus a lane-side `LabileBank` state
map; the labile window is a LANE construct (item meta flag / external
map), `topologies.py` untouched; 17 tests in
`test_lane16_reconsolidation.py`. Expectations pre-declared in
`results/lane16_predeclared_20261010.md`; receipts
`results/lane16_reconsolidation_20261010_071425.json` +
`lane16_reconsolidation_20261010.md` (the earlier `071046` JSON is
kept as the measured footprint of a bug found mid-lane). Council:
GLM's formulation — certificate anomaly → labile window → async
re-check (re-embed, re-bind, fresh lineage) → serve stale.*

**Mechanism.** On retrieval the certificate is audited for three
triggers: `binding_rescue` (an `inherit_` trace line served a partner
above its own geometry), `low_margin` (top1/top2 score margin < τ),
`lineage_mismatch` (a served survivor's merge ancestry lacks a terminal
`absorbed_from` record). A hit opens a bounded window: the query is
answered stale immediately, repair is enqueued, and a drain pass
re-embeds (oracle = the frozen capture vector — "re-encode stored
content under the current encoder"), re-checks declared bindings, and
commits a fresh lineage record only on mismatch. Repairs go through
the benchmark-side `refresh_item`/`_rekey_home_refs`/`bind` path — no
production lifecycle change anywhere.

**M1 — name-lineage completeness.** The baseline moved first: the
shipped `absorbed_from` fix (post-Lane-4) recovered direct-pair naming
to 65/563 (redundancy) / 248/563 (random) from Lane-4's 47/156 — the
eager write names bound victims on their direct survivor. The residual
gap is one-hop: when the direct survivor is itself absorbed, the name
dies with it. Labile repair closes exactly that residual on
retrieval-exercised survivors: **terminal-transitive naming 563/563
on both orderings** — every victim names a live terminal ancestor —
at 39 / 97 lineage commits. Integrity post-repair: zero dangling twin
edges, zero pending entries on removed items, walk==registry. Strict
ANN recall moves only ±noise (0.90087 red −0.0002, 0.86635 rand
+0.0057 — the repaired edge set shifts emission pools; measured, not
hidden). The predicted coverage bound (unexercised survivors can't be
repaired by a read-triggered mechanism) did not bind at this scale —
every survivor was returned-or-emitted during the battery; the bound
stays real and `trans_unexercised` is reported per regime.

**M2 — contradiction injection.** 25 bound truth-named items rotated
to cos≈0.3 vs their true vectors. On the self-query probe the labile
arm recovered **24/25** (rank < 3, own-sim 1.0 vs 0.3 — the re-embed
commits on drift) where the static arm recovered **0/25**. The honest
failure class is measured, not asserted: `never_rescued = [489]` —
one item whose partners never surfaced it into a served hit on either
arm; detection requires the binding graph to carry the item.
Disclosed masking effect: the static arm's *battery* recall is higher
(0.95385 vs 0.93113) because the consult keeps serving corrupted items
via `inherit_` at inflated scores on both arms (242 vs 249 serves —
serve-stale holds identically); the claim rests on the self-query
probes, exactly the predeclared fallback. Commits: exactly 24 — zero
drift writes on healthy items.

**M3 — write-amplification.** The budget argument **holds on the
write side and fails the open side**. Commits are anomaly-gated:
clean corpus opened 2,421 windows and committed **zero** — every
window was a check. Merged-corpus commits are real work: 39/97
lineage + 837/128 edges the absorb path genuinely lost and repair
restored. But opens are not selective on this corpus: `low_margin`
fires on **84.7% of queries at τ=0.02** (dense frame corpus — top-2
margins are sub-τ almost always) and `binding_rescue` ~0.9/query;
~97% of queries open a window. The predeclared honest-failure branch
fires — the margin trigger needs a relative or contested-change form,
not retuned here, reported as measured. Refires confirm the same
finding: rescue/margin are persistent *serving-mode* properties and
re-trigger (1,459/1,781), while `lineage_mismatch` is idempotent
(windows 39/97 == commits 39/97). Dead/self re-bind skips
(1,321/2,831): the dominant case is a partner absorbed *into* the
item — the edge correctly dies as a self-binding. Max queue depth 18.

**Bug found by measurement, fixed mid-lane.** The first run's repair
path re-bound declared partners that had died absorb: `bind()` defers
to `_pending_bindings` when the partner isn't resident, the liveness
pre-check can never satisfy, and every refire re-committed + bumped
`_query_epoch` — 1,932/2,691 commits were phantom work plus 377/434
pending→removed leaks (kept in the superseded receipt). Fix: resolve
the partner through the lane's merge shadow to its live `chain_end`
terminal — adopted edges check out live (no write), genuinely lost
edges get a real bind, dead ends skip. Post-fix: zero leaks, commits
are real work only; pinned by test.

**Disclosed oracle dependencies.** `reembed_oracle` returns the frozen
capture vector; `lineage_mismatch` + dead-partner resolution read the
lane's absorb-event shadow — the production analogue is a
consolidation event log that `remove_item` does NOT emit today. That
log is the deployment prerequisite, not claimed as shipped. Scoped
follow-ups recorded in the receipt: the event log, a selectivity pass
on the two serving-mode triggers, and a Lane-4-style audit of the
`pid in survivor.twin_ids` adoption skip — a plausible source of the
837/128 genuinely-lost edges.

**Verdict.** The mechanism works as designed: retrieval-triggered
re-checks close the transitive name-lineage gap completely on
exercised survivors (563/563), repair contradicted items through the
binding channel where static storage cannot (24/25 vs 0/25), and
write amplification is gated — zero commits on a clean corpus. The
open side is non-selective on dense corpora (97% of queries open) —
the predeclared honest-failure outcome, reported as a tuning finding
alongside the coverage bound. Lane 16 only; no production edits.

### 6x. Emission budget — the s1 residual decomposed, and the OXE
    harm recovered by a confidence gate (Lane 19)

*Regime: frozen captures — dense `capture_dense_20261010.npz` (sha
`8cbba99c…`, 8,675 items / 17,114 bindings / 939 queries, the
81-shard episodic arm family at s1, centroid + learned gates) and OXE
`oxe_inputs_20261010.npz` (sha `6c126ff9…`, 63,438 items / 120,132
bindings / 2,526 queries, single `FractalTrialArm` tree), k=12.
`v2d/lane19_emit_budget.py` is a sibling file: `lane19_search` is a
replica of shipped `search(consult_mode)` with the emit stage factored
through `_emit_select` — `policy="shipped"`/`"off"` delegate to
`topo.search` untouched and `policy="cap10"` is pinned hit-for-hit
(939/939 episodic + 200/200 trial queries, 0 mismatches vs shipped;
the dissection replica matches `retrieve` on 100/100; `evaluate_lite`
reproduces `fm.evaluate` at 0.0 diff on both anchor configs; dense
rows match lane-18 anchors at 1e-9 and OXE rows sit inside 5e-3 of
the `scale_oxe_20261010` b4 anchors). Expectations pre-declared in
`results/lane19_predeclared_20261010.md`; receipts
`results/lane19_emit_budget_20261010_075305.json` +
`lane19_dissection_20261010_072247.json` + summary md. Tests in
`test_lane19_emit_budget.py` (27 pins).*

**Phase 0 — miss dissection: the dense s1 residual is NOT an emission
problem.** Every strict-truth miss on the s1 episodic arm was
classified into four buckets — (a) within-shard, (b) gate (truth in an
unpicked shard), (c) emit-budget, (d) unreachable — with emission
precedence over routing for touched items. On `centroid_s1` consult-flat:
**1,175 gate misses (84.4%), 217 emit misses (15.6%), 0 within-shard,
0 unreachable** (1,392 total); consult-off isolates the pure gate cost
at 1,591. The learned-gate cut shows the same partition shifted toward
emission (942 gate / 699 emit) — better routing trades gate misses for
emit exposure without moving the total. **P0a falsified**: the
predeclare predicted gate < 40% of misses with emission/within-shard
dominating; the residual is gate-dominated and within-shard is *zero*.
The "one shared mechanism" hypothesis (emission crowding explains both
the dense residual and the OXE harm) is therefore half-falsified — the
two corpora have *different* dominant defects. Reconciled with §6p/q:
every gate channel misroutes the *same* items, so the residual is not
a missing channel — it is a missing signal, which Lane 20's escalation
design targets directly.

**Phase 1 OXE — the harm is real, regime-dependent, and 100%
displacement.** Shipped `flat` consult at 120K edges: strict **.6187**
vs `.9469` nobind — emission costs ~33 strict points, reproducing the
§6z-scale harm on the replicated path within .002 of the b4 anchors
(`orig_shipped` .6198 / `orig_nobind` .9462 cross-check on
`V2DStellaArm`; anchors .6182/.9440). `two_pass` (primaries take k
first; emits fill only spare slots) lands **exactly at the nobind
bound .9469** — the entire measured harm is displacement, no residual.
`uncapped` ≡ shipped ≡ `cap10` (.6187): the pre-cap field averages
**258 emitted entries/query** and letting all of them merge changes
nothing — the `flat_emit_cap=10` was never the binding constraint;
the top-of-field inherited scores do all the harm. `emit_boundary`
(admit emits only above the k-th primary score) also ≡ shipped while
admitting 26.7 candidates/query — the emitted candidates displace
primaries *legitimately on the merged score axis*; `γ·sim − ε` is not
commensurate with primary sims, so "deserved by score" ≠ "actually
better". `kind_quota` ≡ shipped at both shares — `temporally_adjacent`
is not the displacement driver. On dense the same consult is
net-positive (.8765 flat vs .8588 off) — P0b confirmed: emission
rescue exceeds harm on the sparse-binding corpus and inverts on the
dense-binding one.

**The gated arms.** `conf_gate` at τ=0.5/0.7 — emit only when the
shard's own dedup'd primaries show a decisive top-2 margin (`min(1,
margin_1_2/0.02)`, the Lane-15 `s_margin12` sub-score) — recovers
**.9420/.9426 strict** (within .004 of nobind), firing on only
23.9%/17.2% of queries (2.4/1.7 kept entries vs shipped's 10.0). The
margin signal suppresses three quarters of the OXE consult field and
keeps the quarter that earns. `conf_gate_inv` (fire only on LOW
margin) lands at shipped (.6236) — the harm concentrates exactly
where the gate says it does. `fp_gate` (emit only when
`frontier_scanned/(2k) ≤ τ`) **degenerates on OXE**: mean field
pressure ≈ 10.7 ≫ τ — it fires on 0% of queries and collapses to
nobind (.9469, 0.00 emits); the crowding counter is a perfect
detector but suppression can't preserve suite recall. `mmr` shows a
clean dose-response (.6779 at λ=.3 → .7457 at λ=.6) — diversity
selection is a real but insufficient lever.

**The honest cost.** The predeclared provisional-candidate rule
(strict ≥ .7811 AND every q-suite ≥ shipped − .005 AND ≥ nobind) is
**not met by any arm**: every strict-recovering policy surrenders the
relational suites the consult feeds — conf05 keeps q3_step2ep .172
(vs .203), q5 .035 and q4 .811 but zeroes q1_task2steps (.681→.000)
and q6_ep2steps (.308→.000); mmr06 keeps them partially (.392/.174)
but stalls at .7457 strict and misses the q4 nobind bar (.809<.821).
The unmet clause names the actual mechanism: **the emitted hits ARE
the answers on q1/q6** — emission is simultaneously the strict-harm
channel and the relational-recall channel on this corpus, so no
single static budget can satisfy the joint criterion. Suite-aware or
two-channel emission (reserved-kind floors, margin-keyed budgets) is
the open policy surface — wired, predeclared, unswept variants live
in `_emit_select`. Dense-side nothing beats shipped .8765: consult is
net-positive and every gate only costs (conf05 −.0026 on strict,
p9_obj2trajs 1.000→.957).

**Verdict.** The emit budget is confirmed load-bearing and its harm is
fully characterized: it is displacement (two_pass bound), it is not
the cap (uncapped ≡ shipped), it is not fixable by score-thresholding
emits (emitbnd ≡ shipped — the score axes are incommensurate), and it
is regime-dependent (net-positive on dense, −33 pts on OXE). A
primary-confidence gate recovers the strict-recall harm almost
completely (.942 vs .947 bound) with an honest, per-suite-disclosed
relational cost; a field-pressure gate detects crowding perfectly but
collapses to nobind. `conf_gate` τ=0.5 is the emit policy Lane 21
wires for the composite arm — the measured strict-recall winner short
of full suppression, with its suite cost disclosed. Lane 19 only; no
production edits; the shipped `flat` consult is unchanged and the
policy arms are benchmark replicas, not shipping proposals.

### 6y. Adaptive shard escalation — probe cheap, widen on doubt
    strictly dominates the fixed frontier BELOW the headline bar
    (Lane 20)

*Regime: frozen dense capture `capture_dense_20261010.npz` (sha
`8cbba99c…`, 8,675 items / 17,114 bindings / 939 queries / 81-shard
episodic arm, centroid gate, consult flat, beam 4), k=12.
`v2d/lane20_escalate.py` is a sibling file — zero edits to
lane12/14/15/18/19 machinery; imports their classes/functions. 19
tests in `test_lane20_escalate.py`. Expectations pre-declared in
`results/lane20_predeclared_20261010.md`; receipts
`results/lane20_escalate_20261010_081644.json` + this summary.*

**Mechanism.** s1 probe → escalation score computed from the s1
certificate/query state (the falsified-composite conf, three 2-fold
cross-fitted logistics — fitq on s1-quality, fitg on s4-gain, fitb on
has-b_gate — plus six raw signals with train-fitted direction) →
widen ONLY flagged queries to s2/s4/sall. Composition is exact:
phase-1 merged hits ≡ `retrieve`@s1 on 939/939 queries; composed sN
hits ≡ `retrieve`@N on all 1,878 sampled (query,target) pairs;
composed-s4 ids AND `leaf_vectors_scored` equal lane-15 stored
records on all 939. The hand-built dissection reproduces lane-19's
categories exactly: b_gate 1,175 / c_emit 217 / a 0 / d 0.

**Fixed frontier (measured this run).** s1 .8765@.0344 · s2
.9026@.0591 · s4 .9340@.1110 · sall .9387@1.000.

**Result — domination is real, the bar was set at the wrong altitude.**
The predeclared PRIMARY (≥.93 strict @ <.06 scan) does NOT fire — no
adaptive row reaches s4-level recall at half the scan; the best
sub-.06 row is `fitb` τ=.05→s4 at .9213@.0447. But ~100 (flag,τ)
rows strictly dominate s2 — the cheap band exists, it is just the
LOW band: `sig_leaf_scan_frac` τ=.05→s4 lands **.9181 @ .0346 — s1's
scan (+0.5%), +4.2pts over s1, +1.6pts over s2's recall at 59% of
its scan**, from a single unfitted raw signal (a query whose s1 scan
is anomalous widens). The fitted `fitb`/`fitg` variants land .9212
@ .0440-.0447 at ~30% gate rates. `conf_fixed` — the falsified
composite — still dominates s2 trivially at τ=.95 (≈escalate-all),
no cheap-tail structure.

**The surprise: sall is not the ceiling.** Escalating a selected
tail to ALL shards beats sall-everywhere — `fitg` τ=.35→sall lands
**.9540 @ .1410** (+1.5pts over the 100%-scan arm at 14% of its
scan), and the oracle bound (sort-by-gain prefix) peaks at **.9751 @
.1825 at 15% coverage** vs .9387 at 100%. Widening is not monotone:
the 81-shard merge's emission crowd displaces strict truths on ~half
of all-sharded queries (lane-19's displacement result, independently
re-measured), so universal widening poisons the very recall it buys.
"Probe cheap, widen on doubt" beats "widen always" on BOTH axes —
the confidence schedule does not just save scan, it avoids the
emission harm.

**b_gate slice (P2 — the dissection target).** Misses concentrate
harder than the τ=0.3 premise implied: `sig_margin_1_k` τ=.95→sall
flags **70 queries (7.5%) carrying 551 of all 1,175 b_gate misses —
100% recovered**. fitg τ=.35→sall: 101 flags, 794 b_gate misses on
them, .981 recovered = 66.3% of the total pool. At s4-target the
on-flag recovery caps at ~.49–.55 — ranks 2–4 of the centroid order
usually still miss the home shard; the correct escalation on high
doubt is to skip the middle rung entirely.

**Flag quality (P3).** fitb AUROC .943 on has_b_gate, fitg .932 on
s4-gain, raw margin_1_k alone .927 — the certificate does separate
recoverable gate misses from the rest (P5's feared inseparability
fails). `conf_fixed` .866/.796 — the falsified composite is usable
but strictly worse than every fitted variant, re-confirming §6t.

**Honesty + cost ledger.** Every dominated row's worst-suite delta ≥
-.0021 (tolerance -.01) — no suite pays for the mean. Scan charges
serving-path `leaf_vectors_scored` only; dissection probes and
census replays are instrumentation, memoized and uncharged.
Cross-fit isolation held: every fitted score is held-out (2-fold,
seed 20261010).

**Verdict.** "Confidence-scheduled corpus traversal" is a REAL and
occupied-claim-space mechanism — but at the honest statement: it
buys the LOW recall band at s1-scan prices (s2 dominated ~100 ways,
best .9181@.0346) and buys ABOVE-sall recall at ~14% scan (.9540
dominates the ceiling arm on both axes). It does NOT buy s4 recall
at s2 prices — the oracle shows a 15%-flag s4 route to .9345@.0365
exists, but the current flags cannot isolate that set. Provisional-
candidate stands, scoped: shard-escalation scheduling dominates the
fixed-width frontier at both ends measured; the s4-cheap gap names
the next experiment (a flag trained on "s4 specifically recovers",
not "any widening helps").

### 6aa. Suite-aware emission — the §6x joint clause met, but only
    by changing the return contract (Lane 22)

*Regime: the same frozen captures as §6x — dense
`capture_dense_20261010.npz` (sha `8cbba99c…`) and OXE
`oxe_inputs_20261010.npz` (sha `6c126ff9…`), k=12.
`v2d/lane22_suite_emit.py` is a sibling file — zero edits to lane-19
machinery; it imports `_emit_select`, `lane19_search`, the arm
classes, and the parity/eval helpers. 20 tests in
`test_lane22_suite_emit.py`; shipped parity pinned hit-for-hit
(cap10 ≡ shipped on 939/939 episodic queries; shared policies ≡
lane-19 `_emit_select` on 360 sampled policy/query pairs, 0
mismatches). Expectations pre-declared in
`results/lane22_predeclared_20261010.md` before any measured pass;
receipts `results/lane22_suite_emit_20261010_104648.json` + summary
md. The joint clause is the predeclared one: OXE strict ≥ .9370
(≈ conf_gate's .9420) AND every q-suite's capped-k yield (`weighted_at_k`) ≥
shipped−.005 AND ≥ nobind; two-channel rows must additionally beat
the equal-return `nobind@k+side` control on the suite bar.*

**Phase 0 — the kind census falsifies the separation hypothesis.**
On the cap10 emit field, `derived_from` is 524,616 of 611,150 field
pids (86%) and carries **3,634 of 3,658 emit-won suite answers AND
6,623 of 6,655 displacement wins** — the answer channel and the harm
channel are the same binding kind (γ=.95, the strongest). The
predeclared fork resolves on the shared-kind branch: no within-k
kind filter can separate answers from displacement. As predicted in
that case, `kind_ban` on temporally_adjacent ≡ shipped exactly
(TA wins 27 displacements and 9 answers — rounding error both ways)
and every `kind_floor` variant ≡ shipped exactly — the reserved
kind already dominates the top of the field, so reserving it
changes nothing.

**Within-k arms: the observed tested frontier, measured.**
`margin_budget` interpolates monotonically as predicted —
strict .619 → .738 → .807 as the low-margin budget tightens
(s10b2 → s6b0 → s4b0) — but every step sacrifices q1/q6
proportionally (q6 .308 → .201 → .138 at s4b0): budget cuts remove
answers and displacement in the same proportion because they are
the same pids. `floor_gate` is the best within-k shape: fg05_dfp2
reaches strict .874 (vs conf05's .942) with q1/q6 held at
.152/.069 — the floor re-admits `derived_from` displacement along
with `derived_from` answers on suppressed queries. No within-k arm
comes within .07 of the strict bar while holding the suite bar —
that Pareto frontier is the observed tested within-k bound for the
fixed-k policies evaluated on this corpus, not an impossibility
proof for all fixed-k methods.

**two_channel satisfies the clause — by construction and by
measurement.** Channel A is primaries-only dedup top-k (emits can
never displace: measured displacement 0.0/query, strict ≡ nobind's
.9469 at every rail size); channel B is the top-`side` dedup'd
emitted pids by inh, B ∩ A = ∅, returned as k+side. Suite
dose-response on the rail: q1 .329 → .658 → **.987 → 1.316** and q6
.156 → .312 → **.467 → .623** at side 4/8/12/16 (shipped baselines
.681/.308). `2ch_s8` misses the q1 bar by .018 — the predeclared
dose prediction (s8 suffices) was wrong, the mechanism was right —
while **`2ch_s12` and `2ch_s16` satisfy the full joint clause with
zero suite deficits**, and q3/q5 go 0.203/0.035 → 1.000 because
single-answer relational truths are exactly top-inh emit items.

**The equal-return control is what makes the claim honest.**
`nobind@k+side` (p4/p8/p12/p16 — spend the extra slots on more
primaries) lifts strict to .960–.964 but scores **q1 = q6 = 0.000
at every depth**: relational answers were absent at every evaluated
return depth, so the rail's suite gains are not a return-count
artifact within the tested range. The matched-n cost is real and disclosed:
at n≈25, p16's .9637 vs 2ch_s16's .9469 — spending ~13 slots on
emissions rather than primaries costs ~.017 strict-equivalent
coverage, and buys the entire relational channel in exchange.
On dense (the must-not-cost regime) `2ch_s8` is strict-positive
(+.0085) but worst-suite −.0108 — the rail demotes in-k
consult answers to rail positions and capped-k yield (`weighted_at_k`) credit drops
accordingly; the within-k arms that are dense-neutral (floors,
bans) are exactly the ones that do nothing on OXE. The dense bar
is not claimed met for two_channel; n_returned differs by
construction.

**Verdict.** CANDIDATE (two-channel), per the predeclared rule: the
§6x joint clause was met by the tested two-channel arms — a bounded
answer rail beside top-k, not a rebudgeted top-k; other fixed-k
methods are not excluded by this result. The honest within-k bound
is now measured rather than argued: on a single commingled score
axis at fixed k, strict and relational recall are the same channel
on OXE for the policies tested (best within-k row:
strict .874 at q1 .152 vs the .937/.676 bars). Benchmark replicas
only — an upstream emit-policy proposal would mean shipping a
second return channel, which is a serving-contract change, not a
budget retune; dense-side cost and return-count deltas are
disclosed, not hidden. Lane 22 only; lane-19 files unmodified.

### 6ab. The s4-recovery flag — the oracle's 15% set exists but the
    tested predictors miss the recovery-concentration bar (Lane 23)

*Regime: the same frozen dense capture as §6y —
`capture_dense_20261010.npz` (sha `8cbba99c…`, 8,675 items, 939
queries, k=12). `v2d/lane23_s4_recovery.py` is a sibling file —
zero edits to lane-20 machinery; it imports the arm probe, composed
retrieval, escalation grid, logistic fit, and parity helpers. 11
tests in `test_lane23_s4_recovery.py`; all §6y pins re-verified
(probe ≡ audited ≡ retrieve at s1 on 939/939, composed ≡ retrieve
at s4 on 1,878 stored ids, scan ≡ stored to <1e-9, labels ≡ the
§6y receipt on all 939, dissection ≡ lane-19's counts). Expectations
pre-declared in `results/lane23_predeclared_20261010.md` before any
measured pass; receipts `results/lane23_recovery_20261010_105419.json`
+ summary md. The label: `rec4` = the query has a b_gate miss whose
s1 answer loses AND the composed s4 top-k recovers it — "s4
specifically recovers", not "any widening helps".*

**The label bound holds — the label is right.** Flagging exactly
the `rec4` set (n=134, 14.3%) for s4 yields .9340@.0365 — equal
strict to fixed s4 at a third of the scan, a strict domination;
flagging `gain_4` (n=125) yields .9345@.0365, matching the §6y
oracle-prefix row exactly. The oracle's route is real and the
recovery label names its set.

**The learned flag gets closer — and still can't isolate the set.**
Cross-fit logistic on the `rec4` label over the full cert-side
feature vector plus nine new gate-ladder features (centroid sims
at ranks 1/2/4/5, ladder margins, rel_r4, crowd_01 — all cert-side,
all satisfying `order_keys ≡ probe.order_keys`) reaches AUROC
**.9735** vs rec4 (`fitr_b`) — up from §6y's .9323 on has_bgate;
the ladder features are worth ~.04 AUROC over the same label
without them (.9292). It is the best flag measured on this corpus.
At the oracle-comparable count it captures 119/134 → .9220@.0364;
the best sub-.06 adaptive row anywhere on the grid or matched
frontier is **.9277@.0463** — 88.3% of the .8765→.9345 oracle gap.
Reaching 100% of rec4 requires flagging 55–67% of all queries →
.9340 only at .066–.076 scan, over the cap. PRIMARY and STRONG
verdicts are both False.

**Where the signal dies — the factor table, measured.** The
predeclared decomposition P(rec4) = P(has_bgate) × P(home_4|bg) ×
P(rec4|home∧bg) lands at .143 = .178 × .862 × .930. The dead factor
is not where it was predicted: `home_4 | has_bgate` — "is the
miss's home shard inside s4's ranks-2..4 pick set" — IS learnable
(rank-2 centroid sim AUROC .9414; the flat-ladder hypothesis was
right), and the last factor is near-deterministic (.930). The
signal dies in the **joint ranking tail**: a 14%-rate label needs
near-perfect concentration, and .97 AUROC still leaks ~15 positives
below the top-141 mark. Reachability features anti-predict rec4
overall (sim_r2 AUROC .33) because reachability-high queries are
mostly clean probes that never miss — factor-level learnability
does not compose into label-level learnability.

**The isolating signal exists — only post-widening.** This is the
work order's named honest-negative branch, measured rather than
conjectured: `extra_beats_s1_boundary` (a rank-2..4 hit scoring
above s1's k-th boundary) and `n_extra_in_topk` both reach
**AUROC 1.0000** vs rec4 — the answer to "does s4 recover" is
written into the widened shards' hit contents, perfectly, but
reading it costs the scan it exists to save. The raw
`extra_top_score` alone is only .44 — it is the boundary
*comparison* that carries the signal. The charged two-stage bound
confirms the limit: stage-1 `fitr` top-rate → s4 → keep iff an
extra hit entered top-k (a truth-free keep rule, deployable in
principle) lands .9255@.0410 at rate .25 — and even the
truth-reading `oracle_keep` bound lands .9261@.0410. **Stage-1
coverage is the limiter**: `fitr`'s top-25% covers 94% of rec4;
the residual 6% is not recovered by the tested cert-side ranking.

**Side results.** 181 grid rows dominate fixed points: 133×s2 —
the cheap band again, with a new best row (`fitr_b` .9266@.0409,
improving §6y's .9213@.0447); 38×sall — `fitr` τ=.85→sall gives
.9542@.1379, replicating §6y's .9540@.1410 on the recovery flag;
10×s4 but all at ≥.102 scan (marginal — e.g. `sig_margin_1_k`
τ=.95→sall, .9340@.1084 at a 7.5% gate, the one surprise worth
preserving).

**Verdict.** Honest negative with a measured bound, per the
predeclared rule: none of the tested s1-cert flags attained .9340 at
<.06 scan on this corpus; the best tested points were about .928 at
<.05 scan (88.3% of the oracle gap). The evaluated progressive-widening
schedules and the tested cert-picked stage-1 reached at most .9261;
other routes are not ruled out. A future escalation lane needs
a stage-1 flag covering >97% of rec4 at ≤20% flag rate — a bar the
tested predictors, features and thresholds did not reach on this
corpus's cert signals, not a learnability theorem. The §6y
"15%-flag route" remains oracle-only; its existence is confirmed
and the tested predictors' shortfall is now bounded, not argued.
Lane 23 only;
lane-20 files unmodified.

### 6ac. The composite — dedup x partition x overlay x conf-gate x escalation, measured as one stack (Lane 21)

*Regime: dense `capture_dense_20261010.npz` (sha `8cbba99c…`,
8,675 items, 939 queries, 81 episodic shards) and OXE
`oxe_inputs_20261010.npz` (sha `6c126ff9…`, 63,438 items, 2,526
queries, ~1,556 episode shards), k=12. `v2d/lane21_composite.py` is a
sibling file — zero edits to lane-12/13/14/19/20 machinery; it imports
`l12_build_dedup_ep`, `lineage_audit`, `member_reachability`,
`lane19_search`, `conf_gate`, `evaluate_lite`, and lane-20's
grid/honesty helpers verbatim. 17 pins in `test_lane21_composite.py`.
Expectations pre-declared in `results/lane21_predeclared_20261010.md`
before any measured pass (P1–P8, incl. the declared honest-negative
branch); receipts `results/lane21_composite_{dense,oxe}_20261010_*.json`
+ combined summary md. The composite arm: dedup-at-write (cos≥.98,
episode scope, absorb+posting expansion) → declared-episode shards →
shared binding overlay → per-shard conf_gate(τ=.5) emit → optional
escalation, all composed from ONE all-shard instrumented pass per
query (union-set identity parity-pinned vs retrieve@N, scan accounting
included). Ablations measured as ctor toggles of the same arm:
dedup-off, partition-off (single tree), emit-off (shipped), bind-off
(no consult), esc-off (s1 row).*


The constituent receipts (SS6s dedup-at-write, SS6m/6o episodic partition + shared overlay, SS6x conf-gated emit, SS6y adaptive escalation) do not sum. Lane 21 runs them as a single arm on both captures and measures the interaction costs directly. All conventions hold: cert-side signals only, held-out fits, expansion cost disclosed beside (never inside) leaf scan, shard_top composed from ONE all-shard pass per query (union-set identity parity-pinned vs retrieve@N).

**dense** — composite resident 1155/8675 (7520 absorbed, 764 exemplars, 2211 edges after remap; lineage violations 0):

| point | strict | scan_corpus | scan_resident |
|---|---:|---:|---:|
| s1 | 0.8613 | 0.0110 | 0.0823 |
| s2 | 0.8918 | 0.0139 | 0.1042 |
| s4 | 0.9237 | 0.0201 | 0.1511 |
| sall | 0.9286 | 0.1331 | 1.0000 |

dedup-on minus dedup-off (same emit policy, same partition): s1 -0.0126, s2 -0.0098, s4 -0.0108, sall -0.0108
conf-gate minus shipped emit (deduped shards): s1 -0.0026, s4 +0.0005, sall +0.0007

armed escalation (honest, scan<.10): fitg_t0.5_all 0.9418@0.0239; fitg_t0.55_all 0.9418@0.0239; fitg_t0.4_all 0.9418@0.0239; fitg_t0.45_all 0.9418@0.0239
member reachability (own-emb query): 1=0.969, 2=0.992, 4=0.996, all=0.996; path mix {"1": {"primary": 248}, "2": {"primary": 254}, "4": {"primary": 255}, "all": {"primary": 255}}
miss taxonomy: {"b_gate": 1027, "c_emit": 246, "m_absorbed": 290} (member subtree: {"exemplar_shard_unpicked": 172, "exemplar_emit_blocked": 118})
per-suite strict @s1: p10_ep3_to_trajs=0.417, p1_text2frames=0.897, p2_text2clips=0.897, p3_obj2eps=0.858, p4_frame2ep=0.957, p5_frame_sibs=0.968, p6_tier2_to_tier1=0.186, p7_frag_to_tier1=0.197, p8_tier1_to_deriv=0.194, p9_obj2trajs=0.703
per-suite strict @s4: p10_ep3_to_trajs=0.550, p1_text2frames=0.897, p2_text2clips=0.897, p3_obj2eps=0.858, p4_frame2ep=0.982, p5_frame_sibs=0.990, p6_tier2_to_tier1=0.639, p7_frag_to_tier1=0.622, p8_tier1_to_deriv=0.625, p9_obj2trajs=0.705
per-suite strict @sall: p10_ep3_to_trajs=0.629, p1_text2frames=0.439, p2_text2clips=0.439, p3_obj2eps=0.458, p4_frame2ep=0.982, p5_frame_sibs=0.990, p6_tier2_to_tier1=1.000, p7_frag_to_tier1=1.000, p8_tier1_to_deriv=1.000, p9_obj2trajs=0.733

**oxe** — composite resident 33621/63438 (29817 absorbed, 29703 exemplars, 60498 edges after remap; lineage violations 0):

| point | strict | scan_corpus | scan_resident |
|---|---:|---:|---:|
| s1 | 0.4871 | 0.0128 | 0.0242 |
| s2 | 0.5071 | 0.0130 | 0.0244 |
| s4 | 0.5140 | 0.0132 | 0.0250 |
| sall | 0.6593 | 0.5300 | 1.0000 |

dedup-on minus dedup-off (same emit policy, same partition): s1 -0.0082, s2 -0.0061, s4 -0.0056, sall +0.0008
conf-gate minus shipped emit (deduped shards): s1 +0.0001, s4 +0.0001, sall +0.0002

armed escalation (honest, scan<.10): fitb_t0.8_all 0.6459@0.0992; fitb_t0.85_all 0.6453@0.0980; fitb_t0.9_all 0.6446@0.0972; fitq_t0.2_all 0.6418@0.0988
member reachability (own-emb query): 1=0.902, 2=0.961, 4=0.980, all=1.000; path mix {"1": {"primary": 231}, "2": {"primary": 246}, "4": {"primary": 251}, "all": {"primary": 256}}
miss taxonomy: {"b_gate": 6446, "c_emit": 8386, "m_absorbed": 714} (member subtree: {"exemplar_shard_unpicked": 650, "exemplar_emit_blocked": 55, "posting_outbid": 9})
per-suite strict @s1: q1_task2steps=0.477, q2_task2eps=0.475, q3_step2ep=0.834, q4_step_sibs=0.863, q5_traj2ep=0.002, q6_ep2steps=0.307
per-suite strict @s4: q1_task2steps=0.479, q2_task2eps=0.477, q3_step2ep=0.932, q4_step_sibs=0.946, q5_traj2ep=0.010, q6_ep2steps=0.300
per-suite strict @sall: q1_task2steps=0.336, q2_task2eps=0.354, q3_step2ep=0.961, q4_step_sibs=0.962, q5_traj2ep=0.996, q6_ep2steps=0.629

**Predictions vs actual** (`lane21_predeclared_20261010.md`, checked not fitted)

**dense**
- P1 dedup×gate: fired_shards/q 0.458 vs 0.382 (×1.20; pred ≥1.5× → PARTIAL); emit field 88 vs 298 (3.4× smaller — CONFIRMED); emits_in_final 0.71 vs 0.71 (comparable — CONFIRMED)
- P6 dedup×truth-is-duplicate: s1 0.8613 in [.8639, .8739] band → OUT-OF-BAND; member reach@1 0.969 (pred ≥.95)
- P7 gate price inside deduped shards (composite − emit_off): s1 -0.0026, s4 +0.0005, sall +0.0007
- P8 honest-negative guards: lineage violations 0 (must be 0); member reach@1 0.969 (floor .80)
**oxe**
- P1 dedup×gate: fired_shards/q 0.951 vs 0.933 (×1.02; pred ≥1.5× → PARTIAL); emit field 34 vs 43 (1.3× smaller — CONFIRMED); emits_in_final 0.51 vs 0.43 (comparable — CONFIRMED)
- P2 partition×emit suites: q3/q5/q6 @s4 {"q3_step2ep": 0.932, "q5_traj2ep": 0.01, "q6_ep2steps": 0.3} vs l19-conf05 (in-run ref {"q3_step2ep": 0.172, "q5_traj2ep": 0.035, "q6_ep2steps": 0.0}); q1 @s4→sall {"q1_task2steps": [0.479, 0.336]}
- P3 frontier: s1 0.4871 (pred .80–.90 → out-of-band); best honest <.10-scan point fitb_t0.8_all 0.6459@0.0992
- P4 dedup collapse: resident 33621/63438 = 0.530 (pred .40–.80 surviving → CONFIRMED)
- P5 escalation asymmetry: leaf→s4 sig_leaf_scan_frac_t0.05_4 0.5130@0.0131; fitg→sall fitg_t0.05_all 0.6063@0.1984 vs fixed sall 0.6593@0.5300
- P7 gate price inside deduped shards (composite − emit_off): s1 +0.0001, s4 +0.0001, sall +0.0002
- P8 honest-negative guards: lineage violations 0 (must be 0); member reach@1 0.902 (floor .80)

**Verdict** (predeclared criteria)

HONEST NEGATIVE (P8): no honest composite point reaches .935 strict at scan<.10 — composite loses to trial conf05 as an architecture; C30 suite-aware emission is the next lane.
Salvage: composite still strictly beats l19-conf05 on 5 suite(s) — q1_task2steps, q3_step2ep, q4_step_sibs, q5_traj2ep, q6_ep2steps — so the emit-path suite wins transfer; what fails is strict recall under the overlay (bind_off sall 0.9830760095011877 shows the shards hold the truth).

**Attribution.** Lane 21 only — lane-12/13/14/19/20 files unmodified;
the section was drafted by `lane21_composite.py::summarize` from the
two receipts (predictions scored against the predeclared file, not
fitted post-hoc). The verdict's C30 handoff is already executed:
§6aa's two-channel emission is the suite-aware lane this negative
mandated, and §6ab bounded its escalation route.

### 6ad. The composite under the two-channel serving contract — one stack, rail included (Lane 24)

*Regime: same two frozen captures — dense `capture_dense_20261010.npz`
(sha `8cbba99c…`, 8,675 items, 939 queries, 81 shards) and OXE
`oxe_inputs_20261010.npz` (sha `6c126ff9…`, 63,438 items, 2,526
queries, ~1,556 episode shards), k=12. `v2d/lane24_composite_2ch.py`
imports lane-21's composite arm and lane-22's `lane22_search` /
`_emit_select22` verbatim — zero edits to either (the import seam is
pin-verified, not assumed). 21 tests in `test_lane24_composite_2ch.py`.
Expectations pre-declared in `results/lane24_predeclared_20261010.md`
(P1–P9, incl. a 5-model ollama council's point predictions recorded
for the record); receipts
`results/lane24_composite_2ch_{dense,oxe}_20261010_140623.json` +
combined summary. The arm: identical insert path to §6ac (dedup
cos≥.98 episode scope + posting expansion), query path = centroid
gate → per-shard `lane22_search(policy="two_channel")` → channel A
(dedup'd primaries, emit-ineligible) merged to top-k, channel B
(emitted pids, best-inh) unioned with GLOBAL A-elision → top-side;
post-merge posting expansion on A always, on the rail per the
predeclared `expand_rail` fork. Served surface = k+side (contract
change, disclosed; equal-return controls beside every row). §-letter
resolved by grep at write time.*

The unmeasured claim closed here: §6ac showed the emit channel inside
the partition is the strict tax (bind_off .9831 vs composite .6593 at
OXE sall) and §6aa showed the bounded rail satisfies the joint clause
on a single tree. Lane 24 asks whether the two receipts compose —
whether the rail survives deduped, partitioned shards.

**dense** — c2ch_s12 resident 1155/8675 (same collapse as §6ac; lineage 0):

| point | strict | scan_corpus | n_ret |
|---|---:|---:|---:|
| s1 | 0.8812 | 0.0110 | 24.0 |
| s2 | 0.9107 | 0.0139 | 24.0 |
| s4 | 0.9435 | 0.0201 | 24.0 |
| sall | 0.9949 | 0.1331 | 24.0 |

chanA≡bind_off pin: 4 dedup-on 2ch variants × 3,756 checks, 0
mismatches (composed channel-A ids AND scan ≡ bind_off composed
ids/scan at every target). bind_off row reproduces §6ac exactly:
.8462 / .8773 / .9129 / .9892.

armed escalation (refit on this arm's own rows): fitg→all
**0.9916@0.0570**, fitb→all 0.9923@0.0559 — the armed frontier lands
above §6ac's .9418@.0239, higher recall at additional scan cost, not
Pareto dominance (the floor moved .9286→.9892, so the same machinery
reaches a higher frontier).
member reachability (own-emb): 1=0.973, 4=1.000, all=1.000 — rail
path carries 1 member the primary channel misses at every target.
miss taxonomy: {"b_gate": 1027, "c_emit": 87, "m_absorbed": 225}
(nox: m_absorbed 290, posting_outbid 65 — the expansion fork's
member-truth argument, measured: rail expansion recovers 65 absorbed
member-truths at s1 on dense).

**oxe** — c2ch_s12 resident 33621/63438 (lineage 0):

| point | strict | scan_corpus | n_ret |
|---|---:|---:|---:|
| s1 | 0.7647 | 0.0128 | 24.0 |
| s2 | 0.7847 | 0.0130 | 24.0 |
| s4 | 0.7927 | 0.0132 | 24.0 |
| sall | 0.9833 | 0.5300 | 24.0 |

chanA≡bind_off pin: 4 × 10,104 checks, 0 mismatches; bind_off
reproduces §6ac OXE exactly (.4789/.5077/.9831). t2ch_s12_nodup ≡
lane-22 l22_2ch_s12 replica pin: strict + all six suites bit-exact
(0.9468857218263395 both).
armed escalation: fitb→all **0.9903@0.2292** (gate_rate .418),
fitg→all 0.8826@0.1952 — the honest ≥.90@≤.25 point the predeclare
required, reached at a scan the deep control cannot match
(nb_p12's best ≤.25-scan armed point: 0.6764@0.2421).

**The rail-vs-depth comparison (the honesty contract, OXE):**

*(All suite cells are capped-k yield — combined returned IDs for
two-channel rows, primary-only IDs for the primary controls; values
can exceed 1.)*

| surface @sall | q1 | q2 | q3 | q4 | q5 | q6 |
|---|---:|---:|---:|---:|---:|---:|
| c2ch_s12 | 0.238 | 0.993 | 0.844 | 0.820 | 0.485 | 0.129 |
| chanA (=bind_off) | 0 | 0.992 | 0 | 0.819 | 0 | 0 |
| flat (same pass, k+side primaries) | 0 | 1.016 | 0 | 1.438 | 0 | 0 |
| nb_p12 (deep pull control) | 0 | 1.016 | 0 | 1.487 | 0 | 0 |
| c2ch_s12_nodup | 0.408 | 0.992 | 0.997 | 0.821 | 0.703 | 0.222 |

and at the cheap targets the ordering inverts: strict@s1 c2ch_s12
**0.7647** vs nb_p12 **0.4800** vs nb_p16 **0.4800** — equal-mass
extra primaries buy nothing the gate doesn't already find (depth is
shard-local; p16≡p12 at s1 to four decimals). The rail is lateral
reach: its items are emitted neighbors of primaries, carried by the
shared overlay — provenance shows `seed:shared` on all 2,526 queries
at s1 (top-3 seed share .80) with home shards spanning 1,257
distinct episode shards. Where shard starvation is the failure mode,
the rail adds +.28 strict; where the corpus is already scanned
(sall), depth saturates and wins the primary-fed suites
(q2 1.016/1.020, q4 1.44–1.66 vs .820). Rail-only wins: q1, q3, q5,
q6 — suites no primary surface serves at all.

per-suite strict @s4 (the §6ac suite-wins point): c2ch_s12
q1=1.000, q2=0.999, q3=0.943, q4=0.958, q5=0.010, q6=0.696.
These strict ANN recalls are not directly comparable to l19-conf05's
capped-k yields (`weighted_at_k`): the truth sets and denominators
differ, so the earlier cross-metric "wins on 5/6" claim is withdrawn.
For the same strict metric, §6ac reports q1=.479 and q6=.300,
versus 1.000 and .696 here. The reported nb_p12 @s4 control wins
only q3/q4.

**Dedup × rail interaction (the named risk, measured):** rail fill
does not starve — emits_in_final = 12.0 of 12 on deduped and nodup
shards alike (the per-pid dedup'd-best selection needs only `side`
winners). The shrink lands on supply diversity: emit field −21%
(33.8→43.0/q at s1; −29% corpus-wide), rail candidate pool −35%
(5,003→7,646 at sall), and emit-fed suite coverage −15% to −42%
vs nodup (q3 .844→.997, q1 .238→.408, q5 .485→.703, q6 .129→.222)
— absorbed members cannot emit, so exemplar-fed suites lose rail
supply exactly as predicted, at the top of or above the predeclared
band. Dense shows the same shape at 3.36× field shrink (88.5 vs
297.7). Dedup's price on this arm: −.0077 strict at sall
(.9833→.9910) against half the leaf scan (.530→1.000).

**Predictions vs actual** (`lane24_predeclared_20261010.md`, checked
not fitted)
- P1 chanA≡bind_off pin: PASS — 4 rows × {3,756 dense, 10,104 OXE}
  checks, 0 mismatches; floors .4789/.5077/.9831 OXE,
  .8462/.9129/.9892 dense reproduced exactly.
- P2 OXE strict: sall .9833 (band .983–.987, low end ✓); s1 .7647
  and s4 .7927 (bands .48–.53/.51–.56 → both OUT-OF-BAND high —
  the rail's contribution at starved targets was under-predicted
  by ~+.25, the lane's headline effect).
- P3 suite bar: 5 wins preserved and amplified @s4 ✓; rail-only
  wins q1/q3/q5/q6 at sall vs both controls ✓ (magnitudes .238/.129
  vs predicted ≥.6/≥.3 — attenuated below band, direction right).
- P4 dedup×rail: supply shrink 21–42% (band: dense 20–50% ✓, OXE
  10–30% → above band on the emit-fed suites); fill rate unaffected
  → named risk bounded, not fatal.
- P5 partition×rail: ≥80% seed-from-picked+shared ✓ (confirmed
  extreme: shared overlay seeds virtually the whole rail at s1).
- P6 control binds: INVERTED below sall — nb_deep loses to the rail
  .48 vs .76 at s1/s4 (predicted nb_deep > c2ch everywhere, like
  §6aa's trial); nb_deep wins only at sall (.9975 vs .9833).
- P7 dense: armed .9916@.0570 beats .9418@.0239 on recall ✓ but at
  additional scan cost — not Pareto dominance (scan above
  the .04 bound — the refit flag fires on 36–38% of queries);
  per-suite non-regression vs nb_deep FAILS at sall on p5 (−.137)
  and p7 (−.267) — the coverage trade, disclosed.
- P8 honest negative: does not fire.
- P9 council: sall .984–.991 vs actual .9833 (all above); s1
  .484–.561 vs actual .7647 — every model under-predicted the
  rail's starved-target contribution.

**Verdict** (predeclared criteria)

POSITIVE — all PRIMARY criteria met: (a) chanA≡bind_off theorem pin
holds on both captures; (b) OXE strict ≥ bind_off floor at every
fixed target AND an honest armed point ≥.90 at scan ≤.25
(.9903@.2292); (c) the 5 §6ac suite wins preserved and amplified
@s4; (d) every 2ch row beats its equal-return controls on ≥1
emit-fed suite at sall (4 of 6, rail-only). STRONG partially met:
sall .9833 > .9831 (+.0002 rail bonus) but the full joint clause
does not hold inside the composite — nb_deep wins q2/q4 at sall and
strict at sall; the architecture trades primary-fed depth for
emit-fed reach, and at the operating points that matter (s1–s4,
≤2% corpus scan) the trade is worth +.28 strict.

**Attribution.** Lane 24 only — lane-12/13/19/20/21/22 files
unmodified (import seam pinned by the t2ch replica and the chanA
identity, not by trust). Section drafted from the two receipts;
predictions scored against the predeclared file. One scope fix
landed mid-lane (f7fc90f6): the chanA≡bind_off pin was scoped to
dedup-matched substrates after it correctly fired on the nodup
ablation — the pin's intent was always same-substrate identity.

### 6ae. Shard-representative gate index — the selector goes sublinear (Lane 25)

*Regime: the synthetic correlated generator of the four-point scale
sweep (`v2d/scale_composite.py`), same seed/parameters — the corpus is
bit-identical to the sweep's at every N, verified by the exhaustive
row reproducing the sweep's strict to ±.0000 at each point (the
cross-run latency ratio .27 differs between the two runs — both
readings are reported, and this lane's own exhaustive column is the
like-for-like anchor). `v2d/lane25_gate_index.py`
subclasses `DeclaredDedupEpisodicArm`: a FAISS index over
`_shard_vecs` — the per-shard representative centroids
`EpisodicPartitionArm.finalize()` already computes — built once at
finalize. Three gate modes swept on ONE arm: `exhaustive` (the §6m
matvec verbatim), `flat` (IndexFlatIP — the engine-parity control:
same argmax, different engine), `hnsw` (IndexHNSWFlat M=32 efC=200
efS=64 — the §4b control's params). The mirrored `_pick_shards` also
removes the second O(n_shards) term the map named — the
`[k for k in _shard_keys if k in top]` filter, ~ms-scale at 30K keys —
replaced by positional emit. 13 tests pin flat≡exhaustive and
exhaustive≡parent pick identity on every query. Expectations
pre-declared in `results/lane25_predeclared_20261010.md`; receipts
`results/lane25_gate_index_{63000,100000,300000,1000000}_20261010_134*.json`,
`lane25_gate_index_summary_20261010_134957.json`,
`lane25_summary_20261010_134957.md`; sweep anchor
`scale_composite_summary_20261010_112903.json`. §-letter resolved by
grep including letters claimed by pending sibling summaries.*

The measured bottleneck this closes: the shard gate was ~all of
decl_s2's 9.86ms at 1M (gate_us 4→387→2,716→10,491 superlinear in
shard count; the store itself scaled — dedup collapse 6.24×, strict
flat across 15.9× N). The gate now queries an index of shard
representatives instead of scanning all of them:

| N | shards | gate µs (exh / flat / hnsw) | decl_s2 µs (exh / flat / hnsw / stale) | strict exh → hnsw | Δstrict |
|---:|---:|---:|---:|---:|---:|
| 63,050 | 1,940 | 164 / 82 / 45 | 187 / 153 / 142 / 141 | .5408 → .5421 | +.0013 |
| 100,035 | 3,078 | 335 / 128 / 50 | 235 / 169 / 140 / 144 | .5595 → .5569 | −.0026 |
| 300,040 | 9,232 | 1,594 / 398 / 73 | 670 / 259 / 151 / 154 | .5100 → .5113 | +.0013 |
| 1,000,025 | 30,770 | 8,163 / 1,465 / 164 | 3,205 / 580 / 172 / 192 | .5547 → .5525 | −.0022 |

*(Timing scope: the `gate µs` columns time `_pick_shards` alone on the
first 64 queries under forced `EMPTY_CTX` centroid fallback, separately
from the `decl_s2 µs` column, which is the `fm.evaluate` full battery —
keyed + fallback mixture, separate scoring pass. Different workloads and
separate passes, not nested samples or an additive end-to-end budget;
see the timing-scopes table at the top of this archive.)*

At 1M the gate is **49.9×** faster (8,163→164µs, p95 8,030→428µs) and
decl_s2 lands at **172µs** per query — 18.6× vs the same-run
exhaustive row. Gate growth is
45→50→73→164µs over a 15.9× shard-count range — empirical sublinear
growth over the tested range, not proof of asymptotic logarithmic
complexity; `flat` stays exact-but-linear
(82→1,465µs — SIMD constant, same picks).

**Honesty disclosures** (the work order's second half — the index must
not silently misroute):

- *Engine parity*: `flat` mode picks are **identical to exhaustive on
  every query at every N** (delta = 0; any nonzero delta is a mirror
  bug — none observed). The index machinery itself is faithful.
- *Declared channel invariant*: s_prov .4688 / s_temp .8594 bit-equal
  under both gates at 1M; truth-shard coverage 1.0 — keyed queries
  never touch the index (as designed).
- *Pick instability, measured not hidden*: HNSW fallback top-1
  shard-pick agreement vs exhaustive degrades with shard count —
  **.812 / .781 / .500 / .281** at 63K→1M, exact-set .109 at 1M —
  far below the predeclared .95 bar. Root cause measured, not
  conjectured: the mean top-2 representative margin is **0.0042**
  cosine — the top-j boundary sits in a crowd of near-tied
  centroids, so approximate search legitimately returns different
  near-identical shards. The churn is recall-neutral here (Δstrict
  −.0022) *because the exhaustive gate was already lossy on unkeyed
  queries* — but it is a real bound: where pick fidelity itself is
  load-bearing (per-shard provenance weighting, shard-level
  accounting), the indexed gate is approximate in a way the matvec
  is not. Disclosed.
- *Rep drift under dedup*: `_shard_vecs` is post-absorption; a
  stale/pre-dedup index drifts (rep cosine min/mean
  **.7445/.9743**, p05 .9105 — drift concentrates in member-heavy
  (1,ei) shards where long runs re-weight the mean; anchored (3,ei)
  shards sit at ~1.0). Stale-vs-fresh picks differ on ~46% of
  queries (exact .542, jaccard .641). End-to-end, the stale-index
  arm measures **.5543 strict at 1M — above the fresh-hnsw .5525**:
  pick churn cuts both ways and the drift costs ~nothing. Rebuild
  is 6.42s at 30,770 reps (rep recompute 1.79s + indexes 4.63s,
  HNSW construction-dominated) — cheap enough that eager refresh
  is unnecessary; a periodic policy suffices.
- *Store invariants under the new selector*: member reachability
  256/256 = 1.0, lineage violations 0 — unchanged.

**Predictions vs actual** (`lane25_predeclared_20261010.md`, checked
not fitted): H1 speed PASS (gate <1ms by 6.1×, decl_s2 <2ms by 11.6×,
growth sublinear as declared). H2 honesty partial — flat delta=0 and
|Δstrict|=.0022 both inside bar; the pick-agreement bar itself failed
at scale and is reported, not relaxed. H3 partial — mean rep cos .974
missed the .99 band, pre/post pick .54 missed .9, rebuild 6.42s
brushed the 5s bar; the stale-index arm (added mid-flight when the
drift numbers demanded the end-to-end question) showed the miss is
pick-level, not recall-level.

**What it means.** Over the tested scale range the fallback gate probe
grew sublinearly. At 1M the full-mixture retrieval mean was 172µs,
while the separate fallback gate probe mean was 164µs. These are
different timing samples/workloads; neither establishes the gate's
share of the full-query latency. Measured peak RSS at 1M is 6.6GB
(vs .71GB at 63K — resident items grow linearly with N under a
bounded-collapse dedup) — a separate resource cost; the next limiting
resource under other workloads is not established by these timings.
Scope disclosure: this indexes the benchmark arm's centroid-fallback
gate; production Stella's `_pick_shards`-equivalent is not yet wired
— the mechanism is measured, not shipped.

**Attribution.** Lane 25 only — scale_composite/lane12/13/14 files
unmodified (subclass seam; the mirror is pinned by the
exhaustive≡parent characterization test, not by trust). Section
drafted from the four per-N receipts + combined summary; predictions
scored against the predeclared file.

### 6af. Streaming write path — the batch-shape objection, answered
(Lane 28 / WO-28)

*Regime: frozen OXE capture (`results/oxe_inputs_20261010.npz`, SHA-pinned;
63,438 items / 120,132 binds / 2,526 truth-graded queries). First 80%
batch-built via the existing path; the last 20% — 313 complete episodes,
12,687 items, 24,341 tail-sourced binds — streamed in **sensor order**:
steps in temporal order, the episode item at episode close. Binds are
declared at source arrival through the production `topo.bind()` path
with pre-assigned item ids, so every `derived_from` lands on the real
`_pending_bindings` machinery until its episode item arrives — the
hydration shape (stable external ids, out-of-order arrival). A single
committer drains a bounded ingest queue (cap 1,024, `block` =
producer-side backpressure); two readers serve the battery lock-free.
`v2d/lane28_streaming.py`; expectations pre-declared in
`results/lane28_predeclared_20261010.md`; receipts
`results/lane28_streaming_20261010_{223559,223802,224001,230759,231211,231836}.json`;
summary `results/wo28_summary_20261010_231919.md`. Council flagged the
batch-shaped insert path as the #1 structural objection to the
streaming-ingest claim (filing-2 §Q.1).*

The headline: a streamed-order tree lands at **batch parity**. Scored on
the full 2,526-query battery under the identical strict metric
(`|hits ∩ top-K truth| / K`, `ground_truth(twice=True)` semantics), the
post-drain streamed tree reads **.61791** vs the batch-built receipt's
**.61820** — Δ = −.0003. Insertion order did not change the measured
strict parity on this corpus.

| cell | items/s | lost residency | pending max → final | pairs live / declared | query p50/p99 conc (quiet) |
|---|---:|---:|---:|---:|---:|
| `block`, fleet 1 (full) | 369.8 | 0 | 99 → 0 | 120,132 / 120,132 | 20.3 / 37.9 (14.0 / 28.5) ms |
| `block`, fleet 16 | 409.3 | 0 | 494 → 0 | 120,132 / 120,132 | 17.6 / 31.6 (12.4 / 26.2) ms |
| `drop_oldest`, fleet 1 | 407.7 | **2,820 / 3,171** | 61 → **1 dangling** | 114,712 / 120,132 | 21.9 / 57.7 (n=75) |
| `block` + `--rwlock` | **16.5** | 0 | 99 → 0 | 120,132 / 120,132 | 18.4 / 58.3 (11.9 / 15.5) ms |

Three findings, in the order the patent payload needs them:

- **The declared-policy backpressure is the mechanism, not a detail.**
  `drop_oldest` loses 89% of streamed items (8,236 producer-dropped
  events) and leaves a dangling pending binding; `block` loses zero at
  the same ingest rate. The safe/lossy pair is the §Q.1 argument in two
  cells — the policy is what makes the guarantee.
- **Single-committer unlocked reads beat the lock in the measured
  regime.** In the measured unlocked single-committer regime the
  reader/writer lock variant lost 0 items but ran ~22× slower on
  writes (16.5 vs 369.8 inserts/s) with worse query p99 (58.3 vs
  37.9 ms). This is a measured regime result in the cited receipts'
  runtime — one committer, ref-atomic dict/list swaps — not
  transaction isolation and not a claim about lock-free behavior
  under other runtimes.
- **Pending occupancy tracked open-episode structure in the tested
  streams.** The
  `_pending_bindings` sawtooth tracks open-episode span — max 99
  sequential (≈2× max steps-per-episode), 494 under 16-way fleet
  interleave — and drains to zero post-stream with
  `_dropped_bindings` = 0 (cap 10K never approached). Resolve-on-insert
  is sufficient; no sweep trigger needed.

Honesty disclosures: (a) self-probe reads 398/400 top-k — the 2 misses
are `"<no instruction>"` episodes whose hundreds of identical CLIP
vectors form a >12-way exact-score tie that displaces self under k=12;
duplicate-content tie displacement, not lost updates, both items remain
reachable via bindings (per-miss forensic in the receipt). (b) Torn
visibility is small-but-nonzero as declared — 0 hits sequential, 1
under fleet — items become visible mid-commit; flagged, not hidden.
The `block` rows recorded no exceptions and no lost items; no generic
concurrent-read safety is claimed beyond this measured regime.
(c) The
rwlock cell is quick-mode; the ~22× gap is descriptive of this
workload comparison, not a matched-workload causal estimate. (d) Hash-real OXE embeddings — structural claim, not the
`--real-encoders` gate.

Predictions vs actual (`lane28_predeclared_20261010.md`): all six
expectations pass — E1 both directions, E2 max per-suite strict Δ = .0083
vs ±.02 bar, E3 1.45×/1.33× vs 1.5×/4× bars, E4 bounded-and-drains, E5
zero exceptions, E6 insert p99 6.9 ms vs the 50 ms bar.

**What it means.** The council's #1 structural objection was that all
inserts are batch-shaped — nothing had shown the store serving live
queries while a writer streams. It now is, on the same real 63K corpus,
at batch parity, under four regimes including the adversarial-fleet and
lossy-policy contrasts. For §Q.1 this is the streaming-ingest embodiment:
bounded queue, declared `block` policy, pending bindings carried as
first-class substrate state and drained by episode close.

**Attribution.** Lane 28 only — `lane28_streaming.py` is new; the
substrate (`topologies.py`, `stella_service.py`) is source-blob-pinned in
every receipt. Numbers from the receipts; predictions scored against the
predeclared file.

### 6ag. Relational fan-out decomposed — supply, not gate, and the
serve-list fix (Lane 26)

*Regime: both real corpora — dense (`capture_dense_20261010.npz`,
SHA-pinned, 8,675 items / 939 queries) and OXE
(`oxe_inputs_20261010.npz`, SHA-pinned, 63,438 items / 2,526 queries).
Diagnosis-first lane: every truth item missed by the baseline
two-channel composite is funneled into exactly one bucket — `gate` /
`m_gate` (never scanned), `a_cut` / `m_a_cut` (channel-A top-k cut),
`rail_cut` / `m_rail_cut` (channel-B cut), `emit_blocked` /
`m_emit_blocked` (admitted but outbid), `posting_outbid` — so each
fix's effect is attributable to the stage it repairs. Driver
`v2d/lane26_fanout.py`; criteria predeclared in
`results/lane26_predeclared_20261010.md`; receipts
`results/lane26_fanout_{dense,oxe}_20261010_{212636,221132}.json`
(letter 6ag follows the out-of-order 6af taken by Lane 28).*

The decompositions settle *where* relational misses live, and they
differ by corpus:

| suite | corpus | dominant bucket at s1 | at visit-all |
|---|---|---|---|
| `p4_frame2ep` | dense | `rail_cut` 234 of 265 | `rail_cut` 253 / `a_cut` 27 |
| `p1_text2frames` | dense | `m_gate`+`gate` 8,284 | emit-layer (`m_emit_blocked` 3,605…) |
| `q5_traj2ep` | OXE | `gate` 392 of 398 | `a_cut` 206 |
| `q6_ep2steps` | OXE | `m_gate`+`gate` 11,352 of 11,352 | emit-layer (`m_a_cut` 3,777, `a_cut` 3,149, `emit_blocked` 1,485…) |
| `q1_task2steps` | OXE | `m_gate`+`gate` 14,010 | emit-layer (13,152) |

Two supply mechanisms were then measured, both **additive** (the
served surface gains a channel; the rail is never re-ordered):
`f48`/`f96` (fan-out expansion — episode→member/channel-C widening of
the rail's candidate field) and `sl24`/`sl48`/`sl48f48` (resolver-seeded
serve-lists — the anchor's declared episode members joined to the
served surface directly). `f48bn` is the budget-neutral control — C
competes for the rail's own slots.

**Dense** (capped-k relevance yield / strict ANN recall per cell —
each cell is scored over the combined served surface; strict recall is
not invariant under these additive returns and the table reports the
changes rather than treating primary-channel identity as a guarantee
for the combined score):

| suite | cell | base | f48 | sl24 | sl48f48 | f48bn |
|---|---|---:|---:|---:|---:|---:|
| `p4_frame2ep` | 4 | .222/.993 | **1.000**/.993 | **1.000**/.993 | **1.000**/.993 | .025/.994 |
| `p10_ep3_to_trajs` | 4 | .545/.596 | .939/.596 | **1.000**/.596 | **1.000**/.596 | .848/.596 |
| `p5_frame_sibs` | 4 | 1.661/.994 | 3.069/.994 | 1.661/.994 | 3.069/.994 | 1.268/.995 |
| `p1_text2frames` | all | .214/1.000 | 1.844/1.000 | .214/1.000 | 1.844/1.000 | .467/1.000 |

`p4` closes completely — it was pure supply starvation (`rail_cut`),
not gate or pick quality. `p10` closes via serve-lists (and near-closes
via f48). `p5` improves but stays bounded: truth cardinality ≈290
siblings/query vs a max served width of 120 — a structural capacity
limit, not a pick defect. `p1` at cells ≤4 stays 0 on every variant —
its misses are `m_gate`, upstream of emit; fan-out cannot reach them
(the OXE `q1` analog confirms the same shape). The budget-neutral
control is the instructive negative: `f48bn` collapses `p4` to .025 —
forcing C through the rail's slot budget destroys the rail's ordering.
The right shape is an additive channel, not substitution.

**OXE** (capped-k relevance yield / strict ANN recall per cell —
combined served surface):

| suite | cell | base | f48 | sl24 | sl48 | sl48f48 |
|---|---|---:|---:|---:|---:|---:|
| `q5_traj2ep` | 1 | .005/.002 | .020/.002 | **1.000**/.002 | **1.000**/.002 | **1.000**/.002 |
| `q5_traj2ep` | all | .485/1.000 | **1.000**/1.000 | **1.000**/1.000 | **1.000**/1.000 | **1.000**/1.000 |
| `q6_ep2steps` | 1 | .000/.696 | .000/.700 | .856/.700 | 1.466/.700 | 1.466/.700 |
| `q6_ep2steps` | all | .129/.979 | .797/.979 | .961/.990 | 1.502/.990 | **1.609**/.990 |

`q5` goes from near-zero to fully served by the serve-list at *every*
gate width — the truth (1 item/query) simply was never in the rail's
field. `q6` (37 members/query) reaches .86 capped-k yield via sl24 and
exceeds 1.0 via wider lists at `all`. In the stored aggregate cells
of the two cited final receipts, no negative strict-recall change
exceeds the predeclared 0.005 regression allowance. Positive changes
can be larger; this is a non-regression observation, not an
absolute-delta bound or proof of strict-recall invariance.

**Honesty disclosure — leak-adjusted reading of the OXE serve-list
numbers.** `anchor_truth_leaks` on OXE = **806 of 2,526** queries: the
OXE capture's queries are corpus embeddings, so a byte-matched anchor
(or ambiguity-class member; 1,406 ambiguous queries, 1,565 collisions)
can sit inside its own truth set. The serve-list mechanism is
resolver-seeded, so for those queries the sl channels trivially place
a truth item — the sl numbers on OXE carry this caveat. Two bounds
keep the mechanism claim honest: (a) dense has **zero** leaks and
shows the same sl effect (`p4`/`p10` → 1.000), so the mechanism is not
leak-dependent; (b) the non-resolver `f48` mechanism reaches .797/1.0
on `q6`/`q5` at `all` — the additive-supply conclusion stands on a
leak-free channel. The count was recorded, not hidden
(`lane26_fanout_oxe_*.json` `dataset.resolver`).

**What it means.** Relational fan-out weakness splits cleanly by
stage: dense `p4`/`p10` were rail-supply starvation (closed by
additive supply), `p5` is capacity-bound (structural, disclosed), and
`p1`/`q1`/`q5`-at-low-cells are upstream gate misses that no emit-side
mechanism can reach — they wait on the gate, not the rail. For the
patent payload the measured point is the decomposition itself: the
miss taxonomy attributes every missed truth item to exactly one stage,
which is what makes "the rail carries relational suites" a claim with
a denominator.

**Attribution.** Lane 26 only — `lane26_fanout.py` +
`test_lane26_fanout.py` new; shared lane files unmodified
(`_ROOT`-fixup and the `anchor_truth_leaks` driver assert landed in
the fixup commit `3f2a14f9`). Numbers from the two receipts;
predictions scored against the predeclared file (the funnel
invariant — every truth item served or bucketed — held on all rows).

### 6ah. Deadline-bounded anytime retrieval — the caller's budget
becomes part of the contract (Lane 27)

*Regime: both real corpora. `v2d/lane27_anytime.py` —
`AnytimeArm(Composite2chArm)`: the caller passes `deadline_ms`; the
schedule probes `"shared"` first (the `picked_keys` contract adds it
to every non-empty plan) then shards in gate-index order; the deadline
is checked at shard boundaries (granularity disclosed in every cert);
the best-so-far answer is retained by construction — cells accumulate
and the compose runs over the scanned prefix through
`compose_config24(row, arm, n_nonshared_scanned)`, which is exact
because `picked_keys(order, m)` ⊆ the scanned prefix. The
`deadline_ms=None` call delegates to `retrieve()` verbatim — unbounded
parity is by construction, not by approximation. Criteria predeclared
in `results/lane27_predeclared_20261010.md` (plus a post-measurement
addendum, below); receipts `results/lane27_anytime_{dense,oxe}_
20261010_{224126,230439}.json`.*

Every call emits a lane-side cert dict (the `fm.audited` precedent —
the production `RetrievalCertificate` is unmodified) carrying the
spec-Q.2 completeness class:

- `complete` — scanned_n == corpus_n (the schedule finished);
- `gate_truncated` — scanned_n == plan_n < corpus_n (the gate's plan
  ended below the corpus; the esc arm's confidence schedule lands
  here);
- `partial_budget_exhausted` — scanned_n < plan_n (the caller's
  deadline cut the plan).

plus `plan_n`, `scanned_n`, `corpus_n`, `coverage_fraction`, the full
`schedule_order`/`scanned_shards`, `elapsed_ms`, and
`deadline_granularity: "shard_boundary"`. An independent verifier
recomputing the class from (scanned, plan, corpus) disagreed on **0**
of 2,670 measured certs across both receipts.

**The anytime profile — dense** (939 queries, 81 shards; strict vs
deadline, `all` arm):

| deadline (ms) | 0 | 0.1 | 0.25 | 0.5 | 1 | 2.5 | 5 | 10 | 25–∞ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| strict | .000 | .123 | .928 | .984 | .994 | .993 | .995 | .995 | **.9949** |
| coverage | 0 | .012 | .035 | .072 | .132 | .252 | .419 | .992 | 1.000 |
| class | pbe | pbe | pbe | pbe | pbe | pbe | pbe | 925c/14pbe | complete |

Strict saturates at the unbounded value **.9949** by ~10ms — the
deadline buys the full answer at the point the 81-shard scan fits
inside it, and the curve rises smoothly through it: a bounded answer
at every budget, never a crash and never an empty claim of
completeness. Mean elapsed tracks the deadline to within the
shard-boundary overshoot (p95 8.9ms at the d=10 cut; the 14 rows that
stay `partial_budget_exhausted` there are exactly the >10ms tail —
the class records reality rather than the request).

**The anytime profile — OXE** (396 queries, 1,557 shards; `all` arm):

| deadline (ms) | 0 | 0.5 | 1 | 2.5 | 5 | 10 | 25 | 50 | 100 | 250 | 500 | 1000 | ∞ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| strict | .000 | .418 | .682 | .785 | .767 | .727 | .709 | .767 | .842 | .959 | .976 | .978 | **.9806** |
| coverage | 0 | .001 | .002 | .012 | .026 | .048 | .107 | .200 | .373 | .861 | .976 | .991 | 1.000 |
| mean elapsed | 0.8 | 1.1 | 1.1 | 2.6 | 5.1 | 10.7 | 30.8 | 61.2 | 106.5 | 258.9 | 313.2 | 329.1 | 322.2 |

At 63K items/1,557 shards the full scan costs ~322ms mean — and the
contract scales with it: a 25ms caller gets 10.7% coverage and a
strict of .709 rather than nothing. `complete` first appears at
d=250 (19 rows) and covers 385/396 by d=1000 — the class transition
is where the real scan fits the budget, corpus-shaped rather than
configured.

**An honest non-monotone band.** OXE strict *dips* .785→.709 across
d=2.5–25ms before recovering — three consecutive decreasing
adjacent-grid points, above the predeclared noise allowance, reported
per the predeclare's rule. The mechanism is visible in the compose:
mid-gate-order shards inject high-scoring distractor candidates that
displace already-found truth items under the fixed top-k output cap.
The anytime contract guarantees a bounded answer, not a monotone
score — coverage is monotone by construction, strict is not promised
and here measurably isn't over cov ∈ [.01,.11]. (Dense shows the same
phenomenon at trivial magnitude: a single −.0016 dip at d=2.5.)

**The esc arm demonstrates `gate_truncated`.** Under the
`conf_fixed{τ=0.15 → all}` schedule (the lane-24 fitted mid-grid
point) every measured call at a feasible deadline classifies
`gate_truncated` — plan {shared, top-1} completes well inside any
budget ≥0.25ms (dense strict .8812; OXE .7424). Two disclosures:
(a) the conf signal never fired to `all` on either corpus at τ=.15 —
the class shown is the non-fired path; (b) the esc arm's mean elapsed
is ~11.5ms on OXE vs the `all` arm's 1.1ms at the same deadline — the
escalation *decision* (`probe_sig24` over the OXE cells) is itself a
~10ms fixed cost, which is what a production anytime contract would
spend its first budget on.

**Zero regression unbounded (H1).** `deadline_ms=None` returns
`retrieve()` verbatim — 1,878 dense + 792 OXE per-query checks, **0
mismatches** in both ids and scores. Cross-receipt corroboration: the
esc arm's unbounded strict (.8812 dense) equals the lane-24 grid's
`conf_fixed` cell to 4 decimals — the anytime path reproduces the
offline-composed number bit-for-bit.

**Predeclare addendum (disclosed).** The predeclared H4 line asserted
`anchor_truth_leaks == []` on both captures; the OXE run measured 66
leaks on the 396-query subsample (806/2,526 full-set, §6ag). The
criterion was rescoped with a labeled addendum: dense keeps the assert
(0 held), OXE records + discloses — justified because the anytime path
never calls `resolver.resolve()`; the leak criterion guards
resolver-seeded mechanisms, and this arm has none.

**What it means — the patent payload.** Spec §Q.2's embodiment is now
measured end-to-end: a caller-supplied deadline, shards probed in
gate-index order with `shared` first, best-so-far retained by
accumulating cells, and a completeness class in the retrieval
certificate that an independent verifier reproduces exactly. Claim
36's mechanism language — *gate-index order + best-so-far retention +
completeness class* — maps one-for-one onto `retrieve_anytime`'s three
behaviors, and the curve quantifies what the contract buys: bounded
latency with measured, class-labeled coverage at every budget.

**Attribution.** Lane 27 only — `lane27_anytime.py` +
`test_lane27_anytime.py` new (14 pins); production certificate schema
and shared lane files untouched. Numbers from the two receipts;
predictions scored against the predeclared file + its addendum.

### 6ai. Supersede semantics — temporal replacement without
tombstone's terminal removal (WO-29)

*Regime: controlled synthetic store — structural/sim semantics only;
no corpus recall claim, predeclared as such.*
`v2d/wo29_supersede.py` over `functions/stella/supersede.py`:
hand-built 8-item `StellaOctangulaTopology` — mug facts v1@t=10 ("on
counter") and v2@t=20 ("on shelf") on near-identical embeddings so
both surface on a mug query, a planted always-wrong bad@t=15, episodes
E1/E2, distractors; `derived_from` edges declared fact→episode.
`SupersedeLayer` rides `topology.bind()` — a side index of
`Supersession` records keyed by stale_id, kind `superseded_by`
twin-registered like every declared edge; **no scored-path edits, no
item storage** — removing the layer loses the was-true-until
semantics, not the facts. Six cells predeclared in
`results/wo29_predeclared_20261010.md` with an explicit
honest-negative guard (C1 suppression ≠ exactly the stale set, or C5
emitting nothing, voids the mechanism claim); impact map
`.devin/impact-maps/wo29-supersede-semantics.md`; receipts
`results/wo29_supersede_20261010_224121.json` +
`wo29_summary_20261010_224121.md`. Machine: macOS-14.6.1-arm64,
Python 3.12.11; layer + driver + 11-pin test at `4234b59e` /
`5e24096b`. **All six cells pass.**

| cell | mechanism under test | predeclared | measured |
|---|---|---|---|
| C0 | baseline stale-fact leak | v1+v2 both served | served `[1,2,4,5]` — leak=1, present as predicted |
| C1 | default suppression | v1 dropped exactly, v2 served | raw `[1,2,4,5]` → fresh `[2,4,5]`, suppressed `[1]` — exactly the stale set |
| C2 | `as_of` windows | per-variant sets at t∈{5,15,25} | record-view `{1,2}/{1,2}/{2}`; full-history `{}/{1}/{2}` — exact match, both variants |
| C3 | certificate marks | signed fields carry supersession | `recall_conditions_active{supersede_filter, as_of_latest}` + `audit_trail` supersede lines; ed25519 verify=True (sig_len 128) |
| C4 | tombstone contrast | terminal ≠ superseded | bad absent in default **and every as_of view**; successor removed → predecessor resurfaces |
| C5 | emit channel | successor emitted through the edge | `inherit_2<-1:superseded_by:0.799` in audit_trace — update channel fires before suppression |

**The activation rule is three-part, and the third clause is the
interesting one.** A supersession is ACTIVE iff `valid_from ≤ as_of`
AND (no `valid_until` or `as_of < valid_until`) AND *the successor is
resident*. Resident-gating does two disclosed things at once: a
supersession pointing at an unlanded successor is inert — consistent
with §C pending declarations degrading to pending rather than
firing — and a tombstoned successor *resurfaces the predecessor* (C4b:
declare v1→v2, `remove_item(v2)` → v1 back in the default view).
"Serve the latest known" is preferred to "serve nothing" by
construction, not by fallback code.

**Tombstone stays terminal — that contrast is the point.** C4a:
`remove_item(bad)` removes the always-wrong fact from the default view
*and* every `as_of` window (full-history `{}/{1}/{2}` for ids
{bad,v1,v2} at t∈{5,15,25} shows v1/v2 only — bad is gone even at
t=15 where it would already have been observed). A tombstone removes
the record from served views — deletion says nothing about whether the
fact was ever true; supersession models temporal replacement — the
successor serves where the predecessor did. Neither operation proves
truth. The
spec's moved-object case — a world-state update *writes a superseding
observation* rather than deleting — is exactly the C0→C1 path: the
stale mug-on-counter fact is suppressed from the served surface, not
erased; every temporal view remains reproducible.

**The certificate carries the staleness decision inside the signed
envelope.** C3's cert pins `supersede_filter` + `as_of_latest` in
`recall_conditions_active` and the four `supersede:` audit_trail
lines — suppressed set, fresh id, kind, valid_from — under the Ed25519
signature. A verifier checking the cert learns *that* a supersession
fired and *which* ids it touched; the staleness ruling is auditable,
not a silent filter.

**Emission precedes suppression.** C5 queries v1's own embedding: v2
arrives through the declared `superseded_by` edge
(`inherit_2<-1:superseded_by:0.799`) — the update channel propagates
the successor to anyone holding the stale fact *before* the filter
drops it. Declaration, propagation, and suppression compose on the
same edge rather than needing three mechanisms.

**What it means — the patent payload.** §Q.5's staleness/invalidation
model and claim 39's core elements are now exercised on the substrate:
declared binding kind carrying valid-from/until metadata, default
retrieval surfacing the freshest non-superseded item, as-of-time
retrieval returning the item set valid at a supplied logical
timestamp, resident-gated activation, and a hard semantic line between
supersession and tombstone. Two disclosed boundaries, stated plainly:
(a) this is a semantics fixture — 8 hand-built items, no corpus recall
claim made or measured; and (b) three §Q.5 elements remain
unexercised: the `invalidation_propagating` mark on derivation edges,
`valid_until` expiry, and multi-hop chains/cycles (fixture stats:
`{records 1, stale_items 1, active_latest 1, broken_successors 0,
cycles 0}`). Kind-naming delta also disclosed: the spec recites
`supersedes`/`invalidates` while the measured layer names the kind
`superseded_by` — the summary's §Q.5 embodiment note is marked
"candidate new matter — Kelly's call on the spec edit," so claim-text
alignment is an amendment decision, not silently assumed.

**Attribution.** WO-29 only — `v2d/wo29_supersede.py`,
`test_wo29_supersede.py` (11 pins), `functions/stella/supersede.py`
new; scored/shared path untouched (the layer rides `bind()` and
filters served surfaces). Numbers from the two receipts; predictions
scored against the predeclare.

### 6aj. Spatiotemporal item model — declared (t, scope, pose,
frame) with exact range operators, on OXE (WO-30)

*Regime: real-data (frozen OXE capture) for the range/partition
cells; operator-exactness cells are structural on declared data.
The layer is a new dormant module — zero production-path edits.*

Filing-2 §Q.4 declares item metadata `(pose, frame_id, timestamp)`
plus `time_range` / `pose_radius` / `causally_precedes` operators
and `transformed_to` frame bindings; until this lane no element of
that model was exercised on the substrate.
`functions/stella/spatiotemporal.py` adds `SpatiotemporalLayer` —
a side index of `SpatiotemporalRecord`s `(item_id, t, scope,
pose_pos, pose_ori, frame_id)` over an existing topology, with
residency gating on `_items_by_id` (a tombstoned item returns in
no view) and `declare_frame_transform` riding `topology.bind()`
so the transform edge lives on the same overlay + audit path as
every other declared binding. `v2d/lane30_spatiotemporal.py`
declares records for all 59,520 `oxe_step` items on the frozen
capture: `t = step_idx` on the episode axis (bridge steps carry no
wall clock — disclosed), `scope = episode_index`, pose =
`steps/observation/state` re-parsed from the 30 enumerated
tfrecord shards (`state[:3]` EEF position + `state[3:7]`
quaternion; orientation carried, ungated in v1 — disclosed), frame
`bridge/widowx` (single-embodiment constant — disclosed). Integrity
join: re-parse order == `episode_index`, cross-checked by
`episode_id` + `n_steps` equality — **1,556 episodes checked, 0
mismatched**. Seven cells predeclared in
`results/lane30_predeclared_20261011.md`; impact map
`.devin/impact-maps/v2d-repair-lane30.md`; receipts
`results/lane30_spatiotemporal_20261011_091921.json` +
`lane30_summary_20261011_091921.md`. Machine:
macOS-14.6.1-arm64, Python 3.12.11; layer + tests at `93ddf06e`,
driver at `759235ab` (13 unit pins in
`test_lane30_spatiotemporal.py`). **All seven cells pass.**

| cell | mechanism under test | predeclared | measured |
|---|---|---|---|
| C0 | operator exactness | sampled sets = brute force | 200 time windows 0 mism, 200 pose radii 0 mism; boundary cells (empty/t0==t1/inverted-raises/r=0) as pinned |
| C1 | scoped serve vs unscoped | scoped in-window precision 1.000; unscoped <0.5 | scoped 1.000 / unscoped **0.000** over 20 tasks (cover 1.000/0.000) |
| C2 | pose-radius on OXE | set recall 1.000; multi-episode span | exact on all 100 probes; r_p1=0.0306, r_p5=0.0533; **every** nonzero radius touched >1 episode (frac 1.000) |
| C3 | partition interaction | scope→1 partition; gate cov@4 <20% | all 200 scope ranges touched exactly 1 partition; pose-radius span mean 52.9 (max 156); gate coverage of needed partitions 0.00/0.00/0.00/0.026/0.070/0.327 at N=1/2/4/8/16/64 |
| C4 | causally_precedes | exact same-scope earlier set | 200/200 exact, 0 cross-scope leaks |
| C5 | transformed_to + cert | cross-frame set exact; edge + signed marks | 364 cam-frame records resolved through the 5 cm x-offset: 50 probes 0 mismatches; unreachable "mars" frame excluded AND counted; edge in `twin_index` both directions; ed25519 verify=True |
| C6 | overhead | measured (no directional predeclare) | 232.0 B/record raw + 87.6 B/item index+pose arrays = **319.6 B/item**, 7.60% of the wo3 4,204 B/item store; serialized layer 6,538,409 B → 109.9 B/item; 59,520 declares in 0.125 s (~0.48M records/s) |

**The C1 delta is the whole argument.** The probe is "steps in the
last quartile of episodes performing task T" — k=12, task embedding
as query. Scoped serve is trivially in-window (1.000 by
construction, pinned); the unscoped arm — the same embedding
through `topo.search` flat consult — scored in-window precision
**0.000 across all 20 tasks**: not one of the 240 unscoped hits was
in the last quartile of a task-matched episode. Similarity alone
cannot see declared time at all on this corpus — the temporal
scope has to be declared, not inferred. That is §Q.4's motivating
claim measured, not argued.

**C3 quantifies the partition-key interaction, and it cuts the
expected direction.** Episode-derived partitions align perfectly
with declared time scope — every one of 200 probed single-scope
`time_range` calls touches exactly one partition — but the
*embedding-centroid shard gate* (replicating `l12._pick_shards`:
top-N partitions by unit-centroid similarity + always "shared")
recovers almost none of the partitions a scoped query needs:
**0.0 coverage at N ≤ 4, 7.0% at N=16, 32.7% at N=64** across the
C1 probes' needed partition sets. A gate that selects shards by
embedding centroid is structurally blind to which episodes a
declared-time window addresses; scope-aware routing is required
before episode partitioning can serve temporal queries without
full fan-out. Pose-radius tells the same story spatially: a 2 cm
radius touches a mean of 52.9 partitions (max 156 of 1,557) —
spatial proximity is not episode-local.

**C5 is the spec's frame-transform claim exercised end to end.** A
synthetic `bridge/widowx_cam` frame bound to `bridge/widowx` by a
declared `transformed_to` edge + recorded 4×4 offset (cam = base +
5 cm x); 364 step records re-declared in cam coordinates.
`pose_radius(p, r, frame=base)` resolves them back through the
transform chain to set-equality with the transformed brute force
(50 probes, 0 mismatches), while an item in frame "mars" — no
declared path — is excluded AND counted in
`unresolved_transform_paths`, not silently dropped. The binding is
visible in `twin_index` in both directions and the signed
retrieval cert carries the transform marks (`transformed_to:
cam->base`, offset seq, moved count) under ed25519 — the frame
resolution is inside the audit envelope.

**Cost is small and now measured.** C6: 319.6 B/item total
declared-record overhead — 232.0 B mean pickled record, 87.6
B/item for the scope index + per-frame pose arrays — 7.60% of the
wo3-measured 4,204 B/item whole-store figure; the full layer
serializes to 6,538,409 B (109.9 B/item). Declaration throughput
is 59,520 records in 0.125 s — not a write-path concern.

**What it means — the patent payload.** §Q.4's elements are now
exercised on real data: declared time/pose/frame metadata as a
residency-gated side record (no scored-path edits — removing the
layer loses only the when/where semantics), `time_range` /
`pose_radius` / `causally_precedes` operators exact against brute
force, `transformed_to` bindings as ordinary declared edges whose
recorded offsets resolve cross-frame queries, and signed certs
carrying the transform marks. Three disclosed boundaries: (a)
`t` is a declared coordinate on a named axis — bridge steps have
no wall clock, so "time" here is step order (the operator doesn't
care; a wall-clock corpus would use it identically); (b) pose
gating is positional — orientation rides the record ungated in
v1; (c) one synthetic second frame exercises the transform path —
multi-frame generality is structural, not corpus-measured. The
§Q.4 embodiment note in the summary (scope = named time axis) is
marked candidate new matter — Kelly's call on the spec edit.

**Attribution.** WO-30 only — `v2d/lane30_spatiotemporal.py`,
`test_lane30_spatiotemporal.py` (13 pins),
`functions/stella/spatiotemporal.py` new; scored/shared path
untouched (operators gate on `_items_by_id` and ride `bind()`).
Numbers from the two receipts; predictions scored against the
predeclare.

### 6al. Fleet overlay + cross-robot donors — attested lineage
###    across tenants, and the honest repair verdict (WO-32)

*Regime: real-data (frozen OXE capture) partitioned into two tenant
stores; donor-repair cells on the action channel under declared,
seeded corruption. The overlay is a new dormant module — zero
callers outside this lane.*

The council's sharpest gap was fleet consistency: every prior lane's
tenants were single stores, and the AUC-1.000 donor result (§6l) was
a same-episode clean-donor cell, not cross-robot evidence. WO-32
builds the fleet surface and re-measures honestly.
`functions/stella/fleet.py` adds `FleetOverlay` — a read-only
aggregate over `TenantHandle`s: `retrieve()` fans a query to every
tenant's own topology and merges by score; writes (`insert`, `bind`,
`remove_item`, `consolidate`) raise `ReadOnlyError` rather than
forward. Cross-robot lineage is explicit, not pooled: a
`fleet_lineage` overlay edge joins same-task `oxe_traj` records whose
episodes live in different tenants, and each edge requires **both**
endpoint tenants' Ed25519 signatures over the canonical edge record
(sequence excluded — assigned at declare). Attestation verifies via
injected callables, so the benchmark signs with lane-side keys and
production could substitute HSM/KMS verifiers without touching the
overlay. `v2d/lane32_fleet.py` partitions the frozen OXE capture by
`episode_index` parity — tenant A = even episodes, 32,012 items;
tenant B = odd, 32,232; `oxe_task` items replicated per-tenant as
private vocabulary records — and verifies every corpus binding kind
(`performs_task`, `has_trajectory`, `derived_from`,
`temporally_adjacent`) is intra-tenant by a full parity audit before
any cell runs. Predeclared in
`results/lane32_predeclared_20261011.md`; impact map
`.devin/impact-maps/v2d-repair-lane32.md`; receipts
`results/lane32_fleet_20261011_091550.json` (sha-pinned
`9258886175…`) + `lane32_summary_20261011_091550.md`. Machine:
macOS-14.6.1-arm64, Python 3.12.11, numpy 2.5.3.

**Isolation — the hard requirement, all cells pass.** Overlay write
refusals: insert, bind, remove_item, consolidate — all refused.
Tenant store snapshots (item count, twin_index, pending,
corpus_hash, tree fingerprint) identical **before and after** the
full run — the overlay exercised 24 targets × 2 query modes and
mutated nothing. UID audit: A serves uid 1, B serves uid 2; zero
cross-tenant pairs inside either tenant's twin_index. Attestation
gate: unsigned, single-signed, and tampered-signature edge
declarations all refused. 10 test pins
(`test_lane32_fleet.py`) cover the same contract at unit scale —
merge faithfulness, emit provenance (`fleet_inherit_*[B]<-*[A]`
trace lines with scores), refusal battery, attestation negatives.
**664 lineage edges declared, 664 fully attested.**

**The repair cells.** 24 seeded targets stratified by donor-
availability — {both: 10, fleet_only: 8, own_only: 4, none: 2} from
census {both: 256, fleet_only: 83, own_only: 45, none: 708} —
corrupted on action dims 0–5 (gripper excluded): N(0, .20·σ_d) +
drift→.15·σ_d. Query = `traj_emb(corrupted)`, the same channel
stored `oxe_traj` items embed. Donor repair = donor track resampled,
Umeyama-aligned on the observed span (same-episode donors verbatim,
matching the §6l convention). AUC is the declared threshold-sweep
convention, not the kit mesh AUC.

| full-observation cell | n | pos_err_cm | rot_err_deg | AUC | task_match |
|---|---:|---:|---:|---:|---:|
| prov — any arm (own-traj in pool) | 24 | 0.000 | 0.000 | 1.000 | 1.00 |
| LOO — fleet, first-donor | 24 | 6.889 | 3.755 | 0.8604 | 0.125 |
| LOO — fleet, best-donor | 24 | 4.888 | 3.520 | 0.9003 | 0.208 |
| LOO — fleet+lineage, best | 24 | 4.857 | 3.511 | 0.9009 | 0.208 |
| LOO — pooled, best | 24 | 4.888 | 3.520 | 0.9003 | 0.208 |
| LOO — single_A, best | 16 | 5.252 | 3.828 | 0.8930 | 0.313 |
| LOO — single_B, best | 8 | 4.462 | 3.185 | 0.9090 | 0.125 |
| **raw corrupted baseline** | 24 | **2.684** | **0.683** | **0.9441** | — |

**What the fleet bought — donor availability, measured per cell.**
10 of 24 fleet best-donor picks came from the *other* tenant's
store. On `fleet_only` targets — where the single arm has zero
same-task donors by construction — the overlay's best picks were
**75% cross-tenant** and reached task_match 0.125 where singles
score 0.00 (single_A 6.16cm → fleet 5.06cm on the shared subset).
On `own_only` the fleet *dilutes*: task_match 0.50 vs single_A's
1.00 — cross-task donors from the partner tenant crowd the ranking;
disclosed as the aggregation cost, not hidden. On `none` targets
task-match is 0.00 everywhere — the fleet cannot conjure donors.
`pooled` (single store over the union) reproduces `fleet` row-for-row
on every cell — the overlay's merge is aggregation-faithful (P6,
exact). `fleet+lineage` edges fired in live traces (sampled emits:
`fleet_inherit_27029[B]<-24561[A]:fleet_lineage:0.899`) and shifted
the aggregate a hair (4.857 vs 4.888cm) — the declared edges are
real and attested, but at this scale similarity already finds most
of what they name.

**The kill criterion fires.** Best-donor LOO repair — single *or*
fleet — loses to the raw corrupted signal (4.46–5.25cm vs 2.68cm;
AUC ≤0.909 vs 0.944). This replicates §6l's honest boundary at OXE
scale and heterogeneity, now with cross-tenant donors in the pool.
Per the Stage-3 criterion, the repair claim remains
clean-donor-only: the `prov` cell's 0.0cm/AUC-1.000 is verbatim
same-episode substitution — a substrate sanity cell, not deployable
— and no donor protocol beats raw. The fleet result to take forward
is narrower and still real: **the overlay supplies donors a single
tenant structurally lacks (75% cross-tenant picks on fleet_only),
with isolation proven by snapshot and attestation, at zero cost to
aggregation faithfulness** — the substrate for fleet forensics
exists and is correct; the repair-quality win over raw signal does
not yet exist.

**Frag40 (40% observed prefix).** prov ≡ loo row-for-row —
own_traj_hit_rate is 0.0 at k=12 under the fragmented query, so the
prov/loo distinction is vacuous there (disclosed). Fleet best
11.56cm/AUC 0.775; singles 10.17–10.80cm; raw 2.68cm on full-track
scoring (unobserved tail identical in every arm — the comparison is
fair on the observed span, and donors lose it here too).

Boundaries, plainly: (a) the overlay is in-process — "cross-tenant"
is two stores in one address space, not a wire protocol; (b)
attestation proves key possession over a canonical record, not a
fleet-wide identity/PKI story; (c) tenants are a parity partition of
one dataset — "cross-robot" is a by-construction proxy for disjoint
collections, not multi-site hardware; (d) donors are picked by
corrupted-query embedding similarity with no task prefilter —
task_match is measured, and its low absolute value (0.208 fleet) is
the retrieval-quality headroom, not a bug; (e) no repair arm beats
raw — the section reports the negative, it does not argue around it.

**Attribution.** WO-32 only — `functions/stella/fleet.py` (new,
dormant), `v2d/lane32_fleet.py`, `test_lane32_fleet.py` (10 pins),
impact map `v2d-repair-lane32.md`; tenant topologies and the shared
retrieval path untouched (the overlay composes existing read APIs).
Numbers from the receipts; predictions scored against the
predeclare.

### 6am. Edge-cloud sync — the pending queue as a sync journal (WO-33)

*Regime: structural/sim semantics on a controlled partition; dense-capture
items and bindings for scale, but no recall claim — this measures
synchronization, not retrieval quality.*
`v2d/lane33_edgecloud.py` exercises filing-2 §Q.6 on the shipped
substrate with **zero production edits**: `bind()` pends declarations
whose partner isn't resident (`_pending_bindings`, FIFO,
`_PENDING_CAP=10_000` counted eviction), `insert()` re-declares the
shipped item's carried `twin_ids` and auto-drains
`resolve_bindings()`. The lane-side `reconcile(edge, cloud)` is the
§Q.6 protocol directly: snapshot the journal + an item-digest manifest
(pair→kind summary + id set), replay journal entries — `bind()` where
the declarer is cloud-resident, purge-aware append where it isn't —
then ship **only the items the journal plus cloud-pending entries name
as missing**. Predeclared in
`results/lane33_predeclared_20261011.md`; impact map
`.devin/impact-maps/v2d-repair-lane33.md`; receipts
`results/lane33_edgecloud_20261011_085615.json` +
`lane33_summary_20261011_085615.md`. Machine: macOS-14.6.1-arm64,
Python 3.12.11. **All cells pass — 7 sim + 1 dense.**

| cell | mechanism under test | predeclared | measured |
|---|---|---|---|
| S0 | journal = declaration FIFO | ordered list | exact match |
| S1 | spec reconcile | placed + carried + residual, 0 unaccounted | 2 placed, 1 append→hydrated, residual = nowhere-declaration only, unaccounted 0 |
| S2 | idempotent re-sync | pure no-op | 0 placed, 0 conflicts, 0 items, state identical |
| S3 | ordering | placement seq monotone in journal order | seqs 1,2,3,4 strictly increasing |
| S4 | cap eviction | oldest evicted, counted | cap 5, 8 declared → 3 dropped counted, 5 resolve, unaccounted 0 |
| S5a–e | divergent-edge conflicts | declared policy, every purge counted | journal-order wins live/pending surfaces; manifest diff initiator-wins; same-kind skips; all winners = edge kind |
| S6 | bandwidth bound | items_shipped < edge items | 1 of 3 |
| dense | all of the above at scale | see below | see below |

**Dense cell.** `capture_dense_20261010.npz` (sha-pinned
`8cbba99c…`): 8,675 items / 17,114 bindings partitioned cloud =
[0, 7175), edge = 500-item shared window [6675, 7175) ∪ 1,500-item
edge-only tail — 2,000 edge items. Each store declares the bindings
sourced on items it owns through `bind()` itself (edge-declared 3,850,
cloud-declared 13,264); the cloud then re-declares 50 window-sourced
corpus pairs under a `conflict_probe` kind while "disconnected" — the
divergent-edge stream — and 25 declarations to out-of-corpus ids give
the residual class. Disconnect phase: the edge accumulates **141
journal entries** (116 corpus + 25 danglers) in 0.27 s of declaration
time.

**Reconnect — one pass, converged.** Replay: 102 entries take the
`bind()` path (declarer cloud-resident — **zero items shipped**, the
pure journal-resolution win), 39 append (declarer edge-only). All 50
injected conflicts resolve to the edge-journal kind, each purge
counted; 0 unaccounted. Hydration ships **33 items — 1.65 % of the
edge store** — exactly the unique missing endpoints the journal +
cloud-pending name. Final: 116 placed, residual = the 25 danglers and
nothing else, `divergence_after` empty, dropped = 0 on both sides.
Edge-side audit balances: declared 3,875 = placed 3,734 + pending 141
+ dropped 0.

**Convergence time.** Total reconcile wall **774.6 ms** single-core:
snapshot+digests 14.8 ms, manifest diff 0.0004 ms, **journal replay
509.8 ms**, hydration requests 0.02 ms, ship+hydrate 242.0 ms, audit
8.0 ms. Replay dominates — the append path and `resolve_bindings()`
scan pending lists linearly per pass (O(journal × pending)); disclosed
as the scaling term, not hidden. Store builds (2.15 s) sit outside the
sync window.

**Bandwidth.** 141 journal entries + 2,000 item digests (~388 KB est)
+ 33 items (~73 KB) vs a naive full-state ship of 2,000 items
(~4.37 MB): ≈**9.5×** on estimated bytes, and 102 of 116 resolutions
needed no items at all — digests + bindings did the work, per §Q.6's
"ship bindings and digests, items only on request."

**What it means — the patent payload.** §Q.6's mechanism is exercised
end-to-end on unmodified substrate primitives: pending declarations as
the tier-sync journal, digest-manifest diffing, hydration on request,
conflict surfacing with a declared deterministic policy (incoming
journal order wins; manifest diffs resolve initiator-wins), and
convergence verified by a placed+pending+dropped ledger rather than
asserted. Boundaries, stated plainly: (a) `reconcile()` is an
in-process pass — "convergence time" is compute, not wire latency,
and there is no transport layer; (b) conflict policy is single-journal
initiator-wins — not a multi-writer consensus result; (c) shipped
items alias `MemoryItem` objects (process-local sim — no serialization
round-trip); (d) hydration cascades: shipped items re-declare all
their `twin_ids`, leaving 1,269 cloud-side pendings toward still-
absent partners — honest pending state per the substrate's retain-
unresolved semantics, reported not resolved away; (e) the edge journal
itself stays populated (141 entries) post-sync — partners remain
absent *from the edge*, so its local pending view correctly persists.
This is a Q.6 mechanism measurement, not a distributed-systems
guarantee.

**Attribution.** WO-33 only — `v2d/lane33_edgecloud.py`,
`test_lane33_edgecloud.py` (17 pins), impact map
`v2d-repair-lane33.md`; `functions/stella/` untouched. Numbers from
the receipts; predictions scored against the predeclare.

### 6an. Binding-selected donors — the declared edge IS the
###     score delta (WO-T2-DONOR)

*Regime: real-data, donor-aided — provenance-pair retrieval
(oracle-adjacent, disclosed), not a pure estimator. The pure-
estimator record on tier-2 remains tilt_slide 0.470. Whole-
trajectory donor substitution was already measured dead (§6l,
15–30×); this lane feeds donors only through the twin-walk
soft-obs channel.*

This internal study tests provenance-assisted data repair with
unequal donor eligibility; it does not isolate a uniquely necessary
memory architecture. `v2d/track2_stella_donor.py`
runs five arms on the **identical** estimator (`tw_anchor`:
restpose snap anchors + hand-FK coupling); only the donor pool
differs. `donor_stella` pools items reached by the shipped consult
machinery — `topo._consult_bindings(mode="flat")` seeded on the
scored `traj:2:e` item, one extra hop for object/task co-members —
filtered to tier-1 clean records. `donor_flat` pools a metadata
join on `object_name` (no bindings; as implemented, the object-name
join cannot express the same-episode provenance pair — an explicit
provenance table could, and remains the missing equal-eligibility
control). `donor_flatall` pools all 29 cross-episode tier-1
trajectories — residual-only selection, no structure, the "would
any donor do?" control. `donor_stella_noself` ablates the
same-episode pair. Selection inside every pool is the same
deployable rule: argmin Umeyama residual on the corrupted span;
the donor then enters as a residual-gated, σ-weighted observation
on both smoother channels — never a substitution. Predeclared in
`results/track2_stelladonor_predeclared_20261011.md` (sha-pinned
before any numbers); receipts
`track2_stelladonor_20261011_093825.json` + summary; impact map
`v2d-track2-stella-donor.md`.

| arm | pos_err_cm | ang_err_deg | AUC | MPPE | SP-SR | MP-SR | hit | bind-attr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| estimator_only (tw_anchor) | 1.88 | 20.66 | 0.470 | 2.41 | .800 | .833 | 0/30 | — |
| donor_flat (object join) | 1.94 | 21.26 | 0.468 | 2.48 | .767 | .800 | 2/30 | 0.00 |
| donor_flatall (corpus-wide) | 3.14 | 62.40 | 0.195 | 5.14 | .167 | .033 | 30/30 | 0.00 |
| **donor_stella (bindings)** | **1.65** | **9.63** | **0.726** | **1.88** | **.933** | **.967** | **30/30** | **1.00** |
| donor_stella_noself | 1.94 | 21.26 | 0.468 | 2.48 | .767 | .800 | 2/30 | 0.11 |

**Attribution line (the WO payload): memory-selected donors
contributed 45,978 of 45,978 repaired frames; ΔAUC vs
metadata-join selection = +0.258.**

The estimator alone reproduces the banked tw_anchor arm exactly
(0.470 / 20.66° — wiring equivalence by construction and by
receipt). On top of it, the `has_derivative` edge surfaced each
episode's own tier-1 clean record 30/30 times and the gated
soft-obs channel absorbed it: AUC +0.256, angle −11.0°, position
−0.23cm — the best internal oracle-adjacent repair row in this
study, not a competitive Tier-2 submission result. Best per-episode:
ep1 16.6°→1.4°, ep15 17.6°→1.4°, ep19 17.2°→1.3°.

**Pool-access ablation.** `donor_flatall` —
the same donor machinery, the same estimator, the same obs
channel, minus the clean-pair eligibility — is catastrophic: AUC 0.195,
ang 62.4°, MP-SR 0.033 (raw corrupted baseline scores 1.0; the
arm *fails* scenes outright). Umeyama-aligned cross-episode
donors produce uniformly-wrong observations; the residual gate
catches frame-level outliers but a uniformly mismatched donor
saturates σ without being masked. The estimator and
donor-application rule are held fixed, but eligible donors differ.
The clean-pair pool improves AUC by +0.256 vs estimator-only, whereas
the cross-episode-only pool changes it by −0.275. This supports
correct-partner access for this estimator, not unique-Stella
attribution. The explicit provenance-table control with identical
donor eligibility remains missing.

**Why the join is insufficient as implemented here.** Objects are
near-unique in this track-2 corpus — 28 distinct objects across
30 episodes, only `tall_bar_stool` repeats (eps 0/21). The
`donor_flat` pool is therefore *empty* for 28 episodes, and on
the two where it is non-empty the cross-episode donor actively
hurt (ep0 23.9°→32.0°): same-object demos do not transfer even
when they exist. `donor_stella_noself` ≡ `donor_flat` row-for-row
(0.4684 both — on this corpus the binding pool minus the pair is
exactly the join), an internal consistency check; the entire
+0.258 delta is the provenance pair. Predictions scored vs
predeclare: stella>flat PASS, stella>estimator PASS, flat>0 FAIL
(−0.002, honest), noself<<stella PASS, attribution reported.

**Disclosures (honest regime, non-negotiable).** (a) `traj:1:{e}`
is the clean record *of the scored episode* — the §6l
provenance-pair convention. It is near-oracle, not injected: the
donor enters only as a weighted soft observation, the smoother
still resolves it against the corrupted stream (residual 0.97cm
mean; outputs land at 1.65cm/9.63°, not zero). The deployment
analog is a robot recalling its own recorded demonstration — the
mechanism claim is "the memory retrieves and correctly applies
its own prior clean record," and the internal score must be
labeled oracle-adjacent; it is not a valid competitive Tier-2
result. (b) A corrupting
record is not a clean memory — tier-2 donors are excluded from
stella pools. (c) `donor_flatall` has no abstention threshold by
design (it is the no-structure control, not a proposal); a
production memory would abstain at high σ. (d) `repaired_frames`
counts pos-channel + quat-channel changed frames (>1e-4) on the
0–2T scale — `binding_attributed_frames` on the same scale, so
the fraction is comparable across arms. (e) The measured +0.258
isolates *access to the clean provenance partner* under this
estimator — the equal-eligibility control, an ordinary explicit
provenance table granting identical donor eligibility, has not been
run. This is therefore not a unique-Stella attribution, not a
competitive Tier-2 result, and not evidence that ordinary joins
cannot represent provenance; it is an internal oracle-adjacent
provenance-assisted data-repair demonstration.

**Attribution.** WO-T2-DONOR only — `v2d/track2_stella_donor.py`
(driver), `test_track2_stella_donor.py` (5 pins), the
user-authored `donor=` hook in `track2_twinwalk_repair.py`;
scored kit files and `functions/` untouched (the consult is the
shipped read path, exercised not modified). Numbers from the
receipt; predictions scored against the predeclare.

### 6ao. Cert-vs-erasure — post-erasure certificates reference
###    tombstoned ids, measured (WO-35)

*Regime: certificate-semantics on the frozen v2d capture (same
input, same 89-cert probe pool as §6g/§6j — detection profiles
comparable). Structural measurement, not retrieval quality.*

The signed certificate (§6j) records plaintext item ids —
`returned_item_ids`, `inherit_<p><-<h>` derivation lines, the
advisory `binding_reached` surface. §Q.8 claims certificates
that "sign item digests and derivation paths" survive erasure
with an epoch-scoped revocation ledger; AMENDMENT_PLAN marks the
ledger path unmeasured. WO-35 measures it: emit the pool,
tombstone three items the certs demonstrably reference
(`[134, 293, 238]` — inherit-home ids), then run two arm
families for what a post-erasure certificate should look like.

**The premise is real: 484 plaintext references** to the three
erased items persist across the pool (236 + 6 + 242 — returned-id
slots, derivation-line endpoints, advisory fields). Baseline
verification still works and flags everything (corpus_hash 89,
edge_liveness 65, pinned 89+89, replay 65 — the §6g tombstone
profile), but every reference remains readable. Detection ≠
erasure.

**Arm R — redact the historical record.** A post-erasure sweep
rewrites the 65 certs that reference an erased id, replacing
ids with `<erased>` markers. Measured:

- **R1 naive**: refs → 0, but every touched certificate's
  signature goes **invalid (65/65)** — and worse, the stock
  verifier cannot *parse* the rewritten derivation lines
  (`int("<erased>")` fails): **65/65 unparseable**, so
  corpus-relative verification dies entirely, not partially.
  An adversarial twin — the same redaction machinery applied
  to a live, never-erased item — produces the identical
  signature-level verdict on the cert it touches (invalid +
  unparseable): **legitimate redaction and hostile censorship
  are indistinguishable at the certificate**.
- **R2 redact + issuer re-sign**: signatures return to "valid"
  89/89, but (a) the cert is still unparseable to the
  derivation verifier — the signature now attests bytes nobody
  can audit — and (b) only the 24 untouched certs keep their
  historical bytes; the other 65 are provenance *replaced*,
  plus the issuer key must be online at erasure time.
- **R3 redact + signed erasure receipt**: a second
  issuer-signed artifact binds {pre-redaction cert sha256,
  redacted field positions, erased **content** digests} —
  89/89 verify, a forged receipt (attacker key) is rejected,
  and the receipt itself leaks **0** plaintext refs (digests
  only — a receipt naming the erased id would re-create the
  leak). The verdict becomes *"issuer-redacted"* vs
  *"unattributed alteration"* — attribution is restored, but
  only by a second artifact, and the derivation bytes are
  still gone.

**Arm H — hash-reference from the start.** Certs emitted against
digests instead of ids; nothing is ever rewritten.

- **H1 `sha256(item_id)`**: signatures stay valid (89/89),
  bytes rewritten: 0 — but the id space is dense integers, so
  an attacker enumerates `0..N`: **100% of all 569 digest
  references resolve**, all 3 erased items recovered.
  Measured compliance failure — id-digest is an encoding, not
  a removal.
- **H2 content-digest + revocation ledger**: certs sign
  `sha256("stella-item-v1"‖content_type‖text‖emb32)` item
  digests and digest-form derivation paths; erasure publishes
  the item's digest to an issuer-signed ledger (epoch-bumped
  per publication). Post-erasure: signatures valid 89/89 with
  **zero bytes rewritten**, id-space enumeration recovers **0**
  refs, and `verify_digest_cert` (the §6g mechanisms ported to
  digest space) reports **valid∧revoked on exactly the 65
  certs that referenced an erased item — the same set the
  redact arm had to touch** — 242 derivation edges classified
  revoked, 24 certs valid∧clear, 0 unknown. Detection parity
  vs the E1 baseline holds modulo the honest relabel:
  corpus_hash 89 → corpus digest-hash 89, replay 65 → 65;
  id-domain `edge_liveness` dead-flags become digest-domain
  `revoked` verdicts (a ledger mark, not a tamper flag); the
  PINNED corpus-vs-manifest check is representation-
  independent and stays id-domain (disclosed). Replay ports
  by digesting the re-run — derivation comparison survives
  intact.

| arm | refs post-erasure | enum recovery | signature | bytes rewritten | revocation verdict | offline verify |
|---|---:|---:|---|---:|---|---|
| baseline (id certs) | 484 | n/a (ids are the refs) | valid 89 | 0 | none | yes |
| R1 naive redact | 0 | 0 | **invalid 65** | 65 certs | none | invalid — indistinguishable from tamper; cert unparseable |
| R2 redact + re-sign | 0 | 0 | valid 89 | 65 certs | none | valid — over replaced, still-unparseable bytes |
| R3 redact + receipt | 0 | 0 | invalid 65 + valid receipts 89 | 65 certs + 89 receipts | receipt-level attribution | attributable, two-artifact |
| H1 id-digest | 0 | **100% (569/569)** | valid 89 | 0 | ledger-compatible | valid — compliance fails |
| **H2 content-digest + ledger** | **0** | **0** | **valid 89** | **0** | **membership — §Q.8 verbatim** | **valid sig + revoked verdicts** |

**Verdict.** §Q.8's design survives measurement and the
amendment's "not measured" gap closes: content-digest certs
plus an issuer-signed revocation ledger give zero recovery under
the tested ID-enumeration attack
(0 recoverable refs), verification that survives erasure
byte-identical (no rewrite, signature intact, replay +
corpus-digest detection preserved), and audit-chain integrity
(every derivation hop still classified — live / revoked /
forged). The redact arm's measured failure is structural, not
a bug: a signed record cannot be rewritten without either
destroying its verifiability (R1), replacing its provenance
(R2), or delegating trust to a second signed artifact (R3) —
and R3's receipt itself requires content digests to avoid
re-leaking, so the arms converge: **digests are needed
somewhere; the question was only whether in every certificate
or only at erasure**. H1's enumeration negative is the
load-bearing control: the digest must cover content (or hold
a key), not the dense int id. Predeclared in
`results/lane35_predeclared_20261011.md`; receipts
`lane35_cert_erasure_20261011.{json,md}`; impact map
`v2d-repair-lane35.md`. Predictions vs predeclare: all hold,
plus two measured tightenings — redaction renders certs
*unparseable* (worse than "invalid"), and H2's revoked set
exactly equals the redact-arm touched set (cross-arm
consistency, unforced).

Boundaries, plainly: (a) `removed_ids` still stores plaintext
erased ids — the substrate's tombstone log is a separate,
by-design surface the cert representation does not purge;
(b) item digests are commitments, not pointers — a holder of
the erased *content* (e.g. the pinned input manifest)
recomputes the digest and confirms the reference (3/3
confirmed); under the tested enumeration, non-holders could not
resolve — this does not cover all linkage/privacy attacks or
establish erasure compliance; (c) `era_filtered_*` digest-rewrite is
synthetic-pinned only — the audit path never sets
`allowed_character_ids`, so zero such lines occur in the pool;
(d) replay flags the tombstone in every arm — detection parity
is the metric, not suppression; (e) the ledger `epoch` is a
monotone republish version under one issuer, not a time wheel —
multi-issuer and time-scoped revocation are future work;
(f) the digest canonicalization mirrors `certificates.py`'s
pinned-order mechanism lane-side — a production version
parameterizes the module, which this lane deliberately did not
touch.

**Attribution.** WO-35 only — `v2d/lane35_cert_erasure.py`
(driver + all arm machinery), `test_lane35_cert_erasure.py`
(11 pins), impact map `v2d-repair-lane35.md`;
`functions/stella/` and the existing lanes untouched. Numbers
from the receipts; predictions scored against the predeclare.

### 6ap. Bounded multi-kind pairs — the §Q.9 alternative
###    embodiment, measured (WO-34)

*Regime: structural benchmark on the shipped read path — a
lane-side kind-set index measured against the production
single-kind invariant; mechanism + recall on real structure,
in-process timing, zero `functions/` edits.*

The shipped substrate enforces **one binding kind per unordered
pair**: `bind()` on a same-pair different-kind declaration purges
the old edge (pending + live + both `twin_ids` records). Filing-2
§Q.9 discloses the alternative: "the pair key maps to a binding
*set* — kind-indexed payloads per ordered pair — and posting
lists and the overlay treat (a, b) as reaching any of its kinds
under the query's kind filter." The constraint is not free —
the corpus already works around it (`corpus.py:207-215`: a real
`derived_from` relation is declared as `has_derivative` because
the honest re-declare would purge it). WO-34 builds the §Q.9
embodiment lane-side and measures all four WO asks: storage/
index cost, query latency delta, suite recall delta, migration
path.

**The embodiment.** `MultiKindIndex`: `pairs[(a,b)] = {kind: seq}`
bounded by `max_kinds`; kind posting lists; `adj[a][b]` shares
the pair's kind-map (one dict per direction pair, so kind-set
mutations are visible from both endpoints — the twin_index
analog); pending entries are per-(a,b,kind) and coexist without
cross-kind purge. Bound eviction: the new declaration always
lands; the victim is the lowest-γ pre-existing kind (ties →
oldest seq). At `max_kinds=1` the policy reduces *exactly* to
shipped last-declared-wins. `mk_consult`/`mk_retrieve` replicate
the shipped flat consult + search-merge verbatim (γ map, ε,
emit-cap 10, dedup-keep-max, liveness gate) plus the §Q.9
`kind_filter` argument. `migrate_from(topo)` lifts shipped state
to singleton kind-sets; `project_single()` is the γ/seq-priority
rollback projection. Seven synthetic pins (S0–S6) lock the
mechanism: add-not-purge, per-kind filtered reach, bounded
eviction with counted victims, pending coexistence, **exact
singleton-data parity vs the shipped consult and search**, and
the remove cascade.

**Overlay corpus (751 items).** The natural corpus has 0
duplicate pairs *by construction* — so the lane synthesizes the
multi-kind load from ground truth: 1,173 overlay declarations
verified against meta fields (frame→clip/episode `temporally_
contained`, adjacent-clip `same_episode`, traj-pair
`derived_from` + `same_episode` + `same_object`, traj→episode
`same_episode`) on 1,113 pairs — kind-multiplicity histogram
{1: 153, 2: 1083, 4: 30}, 2,439 memberships (~1.9× the 1,266
single-kind pairs). Under shipped overlay-last order, 1,113 of
1,266 pairs lose their original kind at declare time.

**C1 — kind-filtered reachability** (the spec sentence tested
directly; reach = pre-cap emission, cap pressure belongs to C3):

| filter | single_last | single_first | **mk** |
|---|---:|---:|---:|
| prov (derived_from / has_derivative) | **0.000** | 1.000 | **1.000** |
| temp (temporally_adjacent / _contained) | 0.968 | 0.310 | **1.000** |
| obj (contains_object — never overlaid) | 1.000 | 1.000 | 1.000 |

mk reaches every scanned probe under every filter — the pair
reaches "any of its kinds" verbatim (1926/1926, 2100/2100,
246/246). The single-kind arms each destroy a direction:
overlay-last purges *every* overlaid provenance edge (prov
reach 0/1926); overlay-first purges the containment overlay
(temp reach 0.310). The obj control holds at 1.0 on all arms —
the mechanism distinguishes kinds, it does not smear.

**C2 — unfiltered p1–p10 parity.** `single_repl` (the lane's
retrieve over the migrated single-kind index, routed through
the production `_consult_bindings`) reproduces `topo.search`
output on **all ~939 probes, 0 mismatches** — replication
verified before deltas are read. Then:

| suite | ctrl | single_last | mk | mk_emit_per_kind |
|---|---:|---:|---:|---:|
| p1 text2frames | 0.264 | **0.033** | 0.264 | 0.264 |
| p2 text2clips | 0.317 | **0.056** | 0.317 | 0.317 |
| p3 obj2eps | 0.900 | 1.000* | 0.900 | 0.900 |
| p4 frame2ep | 0.181 | **0.000** | 0.181 | 0.181 |
| p5 frame_sibs | 0.503 | 0.510* | 0.503 | 0.503 |
| p7 frag2tier1 | 0.500 | 0.500 | **0.533** | 0.533 |
| p9 obj2trajs | 0.860 | 0.968* | 0.860 | 0.860 |
| p10 ep3→trajs | 1.000 | 0.970 | 1.000 | 1.000 |
| p6, p8 | 1.000 | 1.000 | 1.000 | 1.000 |

mk ≡ control on 9/10 suites and *exceeds* it on p7 (+0.033 —
the overlay's `derived_from` upgrades `has_derivative` pairs
from γ=.8 to γ=.95: a real recall gain from restoring the
truth). The purge regime's story is two-sided and must be told
whole: catastrophic on binding-driven suites (p1 −0.231, p2
−0.261, p4 −0.181 — provenance reach destroyed) but
*accidentally positive* on p3/p5/p9 (starred) — purged edges
free emit-cap slots for unrelated candidates. Those wins are
cap-relief artifacts, not semantics; the predeclared
"mk ≥ single_last" gate was amended post-run to **mk ≥
control** (restoring true kinds must never regress the
no-overlay baseline — held) because single_last is not a valid
lower bound. Amendment logged in the predeclare.

**C3 — emit-cap pressure.** Naive per-(partner,kind) emission
costs **+106,347 candidate emissions pre-cap (+86%)** on 939
probes — every corpus probe saturates the 10-slot emit cap, so
the duplicates are pure budget waste; at cap they displaced 59
unique partners. Dedup-keep-max emit (the shipped shape) is the
right default; per-kind emit is measured and rejected.

**Dense capture** (8,675 items / 17,114 shipped bindings /
17,021 overlay decls — the shipped invariant drops **17,021 of
34,135 true kind-memberships at declare time**, 49.9% of the
real relation data):

- **D1 storage/index cost.** Per bound K on the overlaid
  stream: K=1 keeps 17,114 memberships with 17,021 counted
  evictions (≡ shipped); K=2 → 34,075 memberships, 60
  evictions; **K≥4 = unbounded on this data** (natural max set
  size is 4 — 16,961 multi-kind pairs, zero evictions).
  Serialized: shipped pair→kind map 626KB vs mk-set 1.16MB
  pairs + 434KB postings ≈ **2.5× bytes**, and per-(dir,kind)
  posting refs 68,270 vs 34,228 twin entries ≈ **2× entries**.
  The kind-set pays ~2× for ~2× the relation data — linear, no
  hidden blowup; adj entries stay 34,228 (one per direction per
  pair regardless of set size — the shared-kind-map design
  carries multiplicity for free on the adjacency surface).
- **D2 latency.** Consult layer alone: 1,301µs → 2,071µs
  median (+59%), p95 1,897 → 2,981µs — the scan visits ~2×
  kind-memberships per partner. End-to-end at k=12:
  `search(mode=flat)` 2,411µs → `mk_retrieve` 3,128µs (+30%);
  kind-filtered retrieve 3,041µs — filtering *reduces* kind
  visits (cheaper than unfiltered mk). The whole end-to-end
  delta is the consult pass; primary pulls are identical.
- **D3 migration.** `migrate_from` on the overlaid store:
  17,114 pairs lifted in **72ms** (O(E) single pass), pair→kind
  map exactly equal to shipped `twin_index`, and **0/200 stored
  queries** differ in output. Two findings worth keeping: refs
  must replay in global seq order (the `_bind_buckets` are
  anchor-routed — bucket-major iteration scrambles declaration
  order and breaks cap-tie parity; caught by the parity gate,
  fixed) and migration is **forward-only** — kinds purged at
  declare time are unrecoverable from shipped state.
  `project_single()` provides rollback to pair→kind by
  (γ desc, seq desc) priority.

**Verdict.** §Q.9's alternative embodiment is measured, not
just disclosed: the kind-set index preserves retrieval
semantics exactly (mk ≡ control with parity-verified
replication), restores ~2× true relation data the invariant
discards, and pays for it ~linearly — 2× index entries, ~2.5×
serialized bytes, +59% consult-layer latency (+30% end-to-end).
Bounded eviction reproduces shipped behavior at K=1 and needs
no eviction beyond K=4 on this corpus. Migration off
single-kind edges is a 72ms O(E) lift for 17K pairs with
output-identical retrieval — but it can only lift what
survived; the purge already deleted half the true kinds. If
the claim is filed, the drafting tension noted in
AMENDMENT_PLAN A15 (claim 44 vs claim 1) is now backed by
measurement: the invariant and the set-embodiment are genuinely
different machines — same persistence/lifecycle machinery,
different retention semantics. Predeclared in
`results/lane34_predeclared_20261011.md` (amendments A1–A4
logged); receipts `lane34_multikind_20261011_114506.{json,md}`;
impact map `v2d-repair-lane34.md`.

**Disclosures.** (a) Index + consult are lane-side — the
embodiment is measured, not shipped; `functions/` untouched.
(b) C1 reachability is mechanism-level (does the pair reach
under the filter), not end-task quality. (c) Migration is
forward-only — purged history is unrecoverable by
construction. (d) `project_single` is priority projection, not
declaration replay — reverse migration is lossy. (e) Latency
is in-process consult cost — no wire, no index service. (f)
Overlay declarations are meta-verified TRUE relations, but the
overlay itself is synthetic — the natural corpus has zero
multi-kind pairs *because the invariant forbade them*; the
measurement is "what the corpus would look like if declared
honestly." (g) Purge-order arms are symmetric by construction
(last-declared-wins measured in both directions).

**Attribution.** WO-34 only — `v2d/lane34_multikind.py`
(driver + MultiKindIndex + consult/retrieve replicas +
migration), `test_lane34_multikind.py` (14 pins);
`functions/stella/` exercised, not modified. Numbers from the
receipts; predictions scored against the predeclare with
amendments logged.

### 6aq. Lattice occupancy leak — the scaffold testifies
###    (WO-D1 index-leak red team; council name: Guhyagarbha)

*Regime: structural erasure-leak measurement on the frozen v2d and
dense captures — index-side dumps only (per-cell counts + scalar
counters), zero ids/keys/text anywhere in the attacker input;
in-process CPU measurement, zero `functions/` edits.*

The §6ao arm-H1 finding measured that **content digests erase the
item but the certificate's `sha256(item_id)` references remain
enumerable** — an id-space channel. The Guhyagarbha council
(glm53, `council_dharma_20261011_123547.md`) predicted the same
leak class one level up: even with every content bit gone, **the
index scaffold itself testifies** — per-cell occupancy histograms
may reveal tenant cardinality, cluster shape, and scope
distribution from index state alone. WO-D1 measures it.

**The attacker input.** `occupancy_dump()` emits per-cell item
counts across every item-bearing region of the topology — T1
leaves, T2 leaves, octa resonance buckets, the six binding buckets
— plus scalar counters (`pending_bindings`, `removed_ids`
tombstone mass, T1 `insertion_order`, T1
`pending_consolidation`). Purity is asserted, not assumed
(**S1**: zero occurrences of any resident item id or seg key in
the serialized dump, both corpora). Note the boundary:
`stats()` already ships the *aggregate* counters — enumerable
presence is real today; the per-cell granularity is the lane-side
export under test. Three attacker classes:

- **L1 blind** — dumps only. Cardinalities are enumerable
  presence; tenant structure estimated from histogram shape alone.
- **L2 schema** — dumps + the public ctype→tree routing table +
  per-tenant ctype histograms (region-total signature
  `[n_T1, n_T2, |t|]`). No embeddings, no corpus.
- **L3 replay** — dumps + the public corpus + the indexer (v2d is
  public challenge data). Replays the corpus → per-cell tenant
  signatures; argmax-cosine identification on sequential diffs,
  Lee-Seung NNLS support+mass recovery on mixed-subset diffs.

**Preconditions.** **S0** dumps are byte-identical across
in-process rebuilds and fresh subprocesses under pinned
`PYTHONHASHSEED=0`, both corpora. The pin is itself a finding:
`topologies.py:295` routes empty-children placement through
`hash(emb.tobytes()) % 4` — a seed-dependent builtin — so
production placement diverges across restarts (measured:
**10/196** T1 cells differ across seeds on v2d, **24/616** on
dense). Within one deployment the attacker view is stable;
layouts are not comparable across server restarts. **S2**
signature fidelity: a tenant's post-erasure delta equals its
precomputed signature *verbatim* on every item-owned region plus
the tombstone scalar (`Δ == Σ sig` linearity verified on real
arms — the mixed-diff draws below are computed on that identity
with per-k real-arm anchors, all verified).

**C1 — enumerable presence: exact on every channel.** One static
dump yields resident items (751 / 8,675), binding edges
(2,532 refs → 1,266 edges / 34,228 refs → 17,114 edges — the
lane34-documented counts, recovered losslessly), octa copies
(0 — this index state keeps octa empty), pending bindings (0),
tombstone mass, and the io/pc consistency relation. By
construction, not inference — the scaffold testifies *counts*
losslessly.

**C2 — blind estimation: unidentifiable, as predicted.** Tenant
count from leaf-count histogram modes: T̂ = 7 (v2d) / 9 (dense)
vs true 39 — the honest negative stands. Occupancy is extremely
concentrated (9–16 nonempty cells of 196/616 T1 leaves;
`gini` 0.97–0.99), so shape carries almost no tenant signal.
**L1 recovers cardinalities, not tenancy.**

**C3 — schema attacker: 0.077 / 0.718 vs chance 0.026.**
Region-total signatures alone identify the erased tenant on
sequential diffs: modest on v2d (3× chance, 39/39 steps tied —
the small-corpus signatures collide), but **0.718 on dense
(28/39)** — per-tenant ctype mixes are already distinctive at
3-dim resolution, no embeddings needed. Stronger than the
predeclare's "modestly above chance."

**C4 — replay attacker: 0.487 / 0.846 vs chance 0.026 — the leak
is real, below the council's ≥0.9.** Sequential per-tenant
erasure → cumulative diffs → argmax-cosine against the replayed
signature bank: 19/39 (v2d, 27 tied steps) and 33/39 (dense,
7 tied). The misses are *attacker ambiguity*, not measurement
error: mean off-diagonal signature cosine is **0.70** (v2d) /
**0.87** (dense) — small tenants whose mass lands in the same
dominant cells produce near-parallel signatures, and cosine
cannot separate them (max off-diag ≈ 1.0 both corpora). On
mixed-subset diffs (k∈{2,4,8}, 24 seeded draws) the NNLS support
is weak: exact-recovery ≈ 0–4%, F1 0.14–0.23 (v2d) / 0.24–0.41
(dense) — far above the C(39,k)⁻¹ chance floor but far below the
predeclared 0.8 bar; and **scope (mass share) recovery fails
outright** — normalized-ŵ L1 error 1.26–1.53 vs the
uniform-over-support baseline's 0.25–0.51. NNLS spreads weight
across all 39 correlated columns; the attacker learns *who* on
sequential diffs, not *how much* on mixed ones.

**Mitigations (dump-level transforms, dense arm, L3 re-measured):**

| transform | F1 | card. err | reading |
| --- | --- | --- | --- |
| — none (baseline) | 0.31 | — | support leaks |
| quantize Q=4 / 16 / 64 | 0.35 / 0.30 / 0.22 | +9 / +13 / −99 | partial — quantized signatures still separate tenants |
| totals_only | **0.026** | 0 | ≈ chance — cell granularity *is* the channel |
| pad_uniform(128) | 0.052 | **−6,627** | ≈ chance, but cap-padding *under-reports* mass |
| pad_max (region max) | 0.033 | **+17,937** | ≈ chance, at 2.1× padded-slot inflation |
| tombstone_suppress | 0.404 | 0 | **insufficient alone** — cell pattern still leaks |

Two structural notes fall out of the cost column:
`VERTEX_CAPACITY` is a split trigger, not a hard cap — real
leaves hold ~542 items against the nominal 128, so padding *to
capacity* would under-cover the true mass (a naive fix that
fails silently); and padding to the observed region max costs
+17,937 reported slots (≈207% inflation) to reach ≈chance —
**the price of occupancy uniformity is heavy quantization or
totals-only reporting**.

**Verdict vs the predeclare.** The index-leak finding (Guhyagarbha) is
**confirmed with reduced strength**: per-cell occupancy leaks
tenant identity at 19–33× chance on sequential diffs and the
schema-only attacker already hits 0.72 on dense — but sequential
identification lands at 0.49/0.85, not ≥0.9, mixed-subset
support F1 peaks at 0.41, and scope distribution is
unrecoverable. Enumerable presence (C1) is exact — *who* and
*how many* testify; *proportional shape* does not. **Flagged
for amendment**: existing erasure claims cover content digests
and cert digests (§6ao); they do not cover *structure* —
per-cell index occupancy is a distinct enumerable+attributable
channel and belongs in the amendment's channel inventory.

**Disclosures.** (a) The dump is a lane-side export — no shipped
path reports per-cell occupancy; `stats()` ships the aggregates
only, so the *enumerable-presence* half of the finding applies
today and the *per-cell* half bounds what an operator could
expose. (b) L3 assumes a corpus-holder adversary — true for the
public v2d challenge data; private-corpus deployments bound the
adversary at L2 (already 0.72). (c) Erased-cardinality is exact
by construction — enumerable presence confirmed, not an
inference result. (d) Placement is deployment-seed-dependent
(10/196 and 24/616 cells across seeds) — layouts are
restart-scoped. (e) bind/pending are interacting channels
deliberately excluded from signatures — measured attribution is
a lower bound. (f) Mixed/mitigation draws use the S2-verified
`Δ == Σ sig` identity with per-k real-arm anchors (all verified)
— the synthetic remainder is exact, not approximate.

**Attribution.** WO-D1 only — `v2d/laneD1_occupancy.py` (driver +
dump/attack/mitigation machinery), `test_laneD1_occupancy.py`
(18 pins); `functions/stella/` exercised, not modified.
Receipts `results/laneD1_occupancy_20261011.{json,md}`;
predeclare `results/laneD1_predeclared_20261011.md` (written
before numbers, one bring-up amendment logged in-line).
`hash(emb.tobytes())` seed-dependence filed as a substrate
finding; production file untouched.

### 6ar. Bounded stochastic survivor exploration — noise kills the
###    metaphor, randomness indicts the centroid (WO-E2)

*Regime: lane-side near-dup consolidation on the frozen dense capture
(8,675 items, 63 clusters / 8,495 clustered members inside
`episode_index` blocks, θ=0.98 transitive closure); survivor-selection
score perturbed BEFORE argmax — the consumed value the failed seed
(edge weights) was not. Six arms, identical cluster set, identical
8,432 merges each. Lane17 cluster/absorb primitives + lane4
checkpoint battery, unmodified; zero `functions/` edits.*

The DANCE-wave seed proposed noise injected into binding-edge
weights — falsified by inspection: production `consolidate()` never
consumes those weights. The amended contract moved the intervention
to a value the decision path actually reads: the survivor-selection
score `sim(item, cluster_centroid)` inside lane-side near-dup
consolidation. `geo` picks the argmax (status-quo redundancy rule);
noise arms add `uniform(±A)` to that score before argmax so the
perturbation can flip which member survives and which embeddings
stay searchable.

**Controls.** `zero` (A=0) reproduces `geo` byte-identically —
merge maps equal, all metrics equal. Nonzero amplitudes flip real
decisions: 35/46/49 flips at A∈{0.005,0.02,0.05}; `rand` flips 48.
Integrity clean on every arm: walk==registry, zero dangling refs,
zero dropped bindings, 8,432 `absorbed_from` records per arm.
Runtime 159s CPU.

**Primary endpoint — strict ANN recall@12 (resident-restricted
truth):** `rand` **0.8947** > `a05`/`a005` 0.8884 > `a02` 0.8866 >
`geo`/`zero` 0.8862. The predeclared kill criterion fires: `rand ≥
noise` on every endpoint — **bounded stochastic exploration is not a
mechanism on this corpus**. Nothing noise-specific survives the
random-choice contrast arm.

**The finding the kill exposed — the centroid rule is suboptimal.**
Survivor choice *does* move recall (+0.0085 strict for rand vs geo)
— the result is that `geo`'s most-central member is the wrong
representative. The suites decompose it: on `p1_text2frames` (the
dense-frame suite where the near-dups live) rand preserves 48/360
resident truth-hits vs geo's 19 — declared truths sit at cluster
periphery, not at the centroid; the "most average" frame is rarely
anyone's true answer. On `p2_text2clips` it inverts — geo preserves
29/30 clip truths, rand 0/180: clip clusters are tight and the
centroid clip IS the truth. **Survivor selection matters; "most
central" is not "most representative" — and which is right depends
on what the cluster's members are.**

**Secondary — ROUNDS=3 re-clustering ({geo, a02, rand}): zero
additional merges after round 1.** Near-dup absorption at θ=0.98
converges in a single pass on this corpus — re-clustering the
post-absorb resident set finds no new clusters. Compounding has no
substrate to compound.

**Verdict: MIXED → mechanism-negative, substrate-positive.** E2's
"stochastic resonance" framing dies a second time — even at the
consumed intervention point, scheduled noise buys nothing over
random choice. What survives is a measured indictment of the
shipped redundancy rule: on dense frame clusters the centroid
survivor is strictly dominated by random choice for ANN recall,
while on tight clip clusters the centroid is optimal. A
content-aware survivor rule (e.g., tag- or truth-informed, the
lane17 STC direction) is the defensible successor — **not noise**.

**Disclosures.** (a) Lane-side machinery only — production
`consolidate()` untouched; the lane4 battery drives the shipped
`remove_item(absorb_into=)` primitive explicitly. (b) Clusters are
computed once and shared across arms — equal-footprint by
construction, not by measurement. (c) Replay order is capture index
order. (d) `rand`'s edge is small (+0.0085 strict) and suite-mixed —
the finding is "centroid ≠ optimal," not "random is good." (e)
Deltas are single-run on one corpus — no best-seed selection was
performed, but no replicate-seed spread was measured either; the
mechanism claim is dead regardless of spread since rand ≥ noise
holds at every amplitude.

**Attribution.** WO-E2 — `v2d/laneE2_noise.py` (driver),
`test_laneE2_noise.py` (6 pins: zero-parity, seed determinism,
flip-capability, real absorption, rand member-of-cluster).
Receipts `results/laneE2_noise_20261011_153656.{json,md}` +
`laneE2_summary_20261011_153656.md`; predeclare
`results/laneE2_predeclared_20261011.md` (written before numbers).
`functions/` untouched.

### 6as. Causal change-triggered consolidation — the detector works,
###    the signal doesn't (WO-E3)

*Regime: corpus-order causal replay on the frozen dense capture —
items inserted bin-by-bin (BIN=200, 44 bins), bindings declared at
their later endpoint's arrival; at each bin boundary t the arm
contains exactly the committed prefix [0, t·200) minus merges, so
hindsight is structural-impossible, not asserted. Detector = lag-1
autocorrelation of the binding-commit rate over W=8 bins > 0.4,
cooldown 5 (frozen before numbers). Arms trig/sched/rand/none at
matched event count + Q=3 quota; snapshots at ~25/50/75/100%;
arrived-truth filter on interim suites.*

The seed idea — the song's "critical slowing before the
bifurcation" — is that rising variance/autocorrelation in the
arrival stream predicts phase transitions worth consolidating on.
Two findings, one per arm of the experiment:

**The detector works — where structure exists.** On planted
synthetic commit-rate streams the frozen detector detects a step
(λ 5→50) with **delay = 1 bin**, catches both planted pulses,
fires periodically through a linear ramp, and produces 2 false
alarms on a stationary Poisson control (inside the predeclared
≤2 tolerance). No hindsight: mutating `signal[t:]` cannot change
the decision at t (pinned test).

**The signal doesn't work — on this corpus.** The real
bind-commit stream is *stationary*: ≈400 commits/bin ±1 for all
44 bins (every item contributes ≈2 bindings at arrival; the
corpus's item mix has no density regime changes). The detector's
only trigger is at bin 44 — the end-of-stream fade (318→90) —
which lands outside the replay loop and executes zero events.
The corpus question is therefore **unanswered, not falsified**:
no meaningful triggers exist at these constants to compare
timing on. `rand`'s mid-replay event (bin 29) did demonstrate
the mechanics end-to-end — 1,253 absorptions, integrity clean,
end strict recall 0.9397 vs `none` 0.9389, noise-level delta —
but with one event per arm the timing comparison has no data.

**Verdict: BLOCKED (under-powered signal choice), detector
validated.** "Critical slowing → consolidation" remains a
plausible mechanism; what this run establishes is narrower and
honest: (a) a committed-prefix causal detector can be built and
is correct on planted transitions; (b) **bind-commit rate is a
poor transition signal on this corpus** — future E3 variants
need a structurally nonstationary stream (episode-boundary
commit latency, cluster-formation rate, or a synthetic
two-regime corpus) before the timing question is testable.
Reported as the predeclare's own under-powered branch requires
— not padded into a pass.

**Disclosures.** (a) Replay order is capture index order, not
physical time — episode boundaries are real only insofar as the
capture packs them. (b) The `none` arm is pure replay; interim
suite rows exclude queries whose truth items hadn't arrived
(arrived-truth filter), so interim numbers are scoped not
inflated. (c) `rand`'s absorbed total (1,253) vs others' 0 is a
quota-availability artifact — event count was matched at 1; the
matched-work contract held, work *opportunity* differed and is
disclosed. (d) The `sched` event landed at bin 0 (empty prefix)
— a disclosed no-op under the frozen spacing rule.

**Attribution.** WO-E3 — `v2d/laneE3_phase.py` (driver +
committed-prefix detector + arrived-truth checkpoint variant),
`test_laneE3_phase.py` (7 pins: commit-at-later-endpoint,
autocorr, prefix-only detect, cooldown, prefix-restricted merge,
sched count, incremental-replay parity vs build_arm). Receipts
`results/laneE3_phase_20261011_154619.{json,md}` +
`laneE3_summary_20261011_154619.md`; predeclare
`results/laneE3_predeclared_20261011.md`. `functions/` untouched.

### 6at. witnessed-declaration-v1 (council name: mudra contract) — adversarially
###    simulated (WO-E4)

*Regime: pure specification + adversarial state-machine simulation —
no corpus, no production cert code. Signing is `hmac-sha256-sim` over
canonical bytes (signed field set only, `sort_keys`, tight
separators — the `canonical_cert_bytes` discipline), declared
test-only. 30-cell predeclared matrix; every cell a pinned
expectation.*

The council's name, *mudra*, is a seal — a gesture that *commits*.
The trap the council
brief fell into was assuming a gesture + a signature makes a
contract: appending witness/consent fields to an existing cert
authenticates nothing unless the fields enter the canonical signed
ordering. E4 pins the actual contract: **observation,
authentication, authorization, consent, truth, and revocation are
distinct fields with distinct proofs.**

**Result: 30/30 cells pass.** The semantic boundaries the matrix
exists for:

- **Canonicalization is the contract's load-bearing wall.** Field
  order and witness order are canonicalized away (cells 4, 7);
  appended unsigned fields verify fine but are flagged `advisory`
  (cell 6) — advisory metadata can never escalate permission; a
  payload bit-flip kills the signature (cell 5); scope escalation
  post-sign is a sig mismatch (cell 17).
- **Witnesses attest observation, never authority.** A witness with
  a bad sig, a post-expiry observation, or identity equal to the
  issuer is rejected (cells 8–10); 100 valid witnesses cannot rescue
  a bad issuer signature (cell 29); a gesture without a signature is
  rejected outright (cell 28).
- **Consent is scoped, signed, and revocable.** Required iff
  `decl_type=write`; must name this decl, be signed by the subject,
  and be unrevoked (cells 11–15).
- **Expiry precedes replay.** A replayed decl that is also expired
  reports `expired`, not replay — the gate order is part of the
  contract (cell 25). Nonce scope is issuer-namespaced (cells
  23–24).
- **Revocation is itself a signed decl.** A valid revocation flips
  committed→revoked (cell 21); a forged record is ignored (cell 22).
- **`unknown` is first-class.** Malformed type → `rejected`;
  well-formed but unrecognized type → `unknown` — abstain, never
  silent validation (cells 16, 30). Missing or circular evidence
  yields abstain by construction — the E-wave cross-cutting GAP
  landed here as a state.

**Verdict: PASS as spec-execution.** The matrix passes trivially as
gates — that is the point: the lane's deliverable *is* the
regression-pinned contract, not a clever gate. Said plainly per the
predeclare's honest-failure branch: `hmac-sha256-sim` is a sim
primitive, no production signing claim is made, and no production
write/retention path exists — if this contract is ever adopted for
real, canonical signed-field coverage, revocation plumbing, and
inspect/delete coverage must land with it (the E4 spec carries all
three as requirements, not options).

**Disclosures.** (a) Sim only — `functions/stella/certificates.py`
exercised by inspection for the canonicalization finding, not
modified; no cert fields were added anywhere. (b) HMAC-sim keys are
test fixtures. (c) The matrix's value is the boundary semantics —
the "obvious" cells exist to pin gate order and state names against
future regressions, not to discover.

**Attribution.** WO-E4 — `v2d/laneE4_seal.py` (contract + evaluator
+ 30-cell driver), `test_laneE4_seal.py` (10 pins incl. the
matrix-passes pin). Receipts
`results/laneE4_seal_20261011_154951.{json,md}` +
`laneE4_summary_20261011_154951.md`; predeclare
`results/laneE4_predeclared_20261011.md`. `functions/` untouched.

### 6au. `compiled_under_regime` — demotion-as-flag (WO-36; council-adopted
###    mechanism; Ajoru robotics-license lane)

*Regime: signed-cert extension measured on the frozen corpus extract
(the `fractal_inputs_20261009.npz` capture — the receipt pins
`v2d_capture_sha256` to that file's sha256; same arm + 89-probe pool
as §6g/§6j/§6ao, directly comparable). Real Ed25519 — the lane reuses
lane10's backend. All-new sibling files; `functions/` untouched.*

Origin: the 2026-10-13 recalibration council (9 seats, then a full
seat-rotated second pass) converged on exactly one adoptable mechanism —
**demotion-as-flag**: certs record the regime they were compiled under;
under a different regime the cert *demotes* (flagged stale) rather than
being deleted or served silent-fresh. Every competing proposal — a
falsifier reservoir, a domain inventory, shift detectors — was killed
on this report's own measured numbers (§6w's 97% window-open rate, the
nearly-non-selective lane-17 tag, lane-E2's recall-neutral reservoir).

**Design constraint (measured §6ao).** `canonical_cert_bytes` commits to
a pinned 16-field `SIGNED_FIELD_ORDER`; adding a signed field
invalidates every previously issued cert. So `compiled_under_regime`
rides the *unsigned advisory surface* — but is covered by a second
signature: `regime_signature = Ed25519(canonical_cert_bytes(cert16) ||
canonical_regime_bytes(tag))`. The tag is therefore non-strip-able
except as a downgrade: removing it produces `regime_absent` (a
demote-eligible verdict), never a laundered fresh cert. Byte-strict
canonicalization (`sort_keys` + compact separators) pins the regime hash
against encoding malleability.

**Result: all eight predeclared gates pass** (WO-36; 89 regime certs +
89 legacy controls):

- **G0/G1 emission + same-regime**: 89/89 base-`valid`, regime verdict
  `match`, zero flags.
- **G2 cross-regime**: 89/89 `stale_regime` — base signature stays
  `valid` on every cert. *Demotion is a verdict, not an invalidation*:
  the artifact remains emitted, parseable, auditable.
- **G3 strip matrix** (25-cert cells): tag-stripped → `regime_orphan`;
  sig-stripped → `regime_unsigned`; both → `regime_absent`. Base
  signature `valid` in all three — no strip path produces an attested
  reading. Downgrade-only.
- **G4 tag forgery** (A→B edit): 25/25 `regime_sig_invalid` — the
  regime sig binds the tag *and* the signed 16; editing either kills it.
- **G5 legacy compat**: 89/89 plain lane10 certs verify base-`valid` +
  `regime_absent` — `SIGNED_FIELD_ORDER` untouched; every prior cert
  keeps verifying.
- **G6 promotion invariant**: tampered certs with regime layer intact →
  flagged `signature` + `regime_sig`; a `match` verdict can never clean
  a dirty cert (flags are a strict superset of the §6g set).
- **G7 episode-keyed regime**: certs compiled under episode-slice A flag
  `stale_regime` under held-out slice B — structural alignment with the
  §6l leave-one-episode-out transfer bound (flag alignment only; no
  transfer-repair claim).

**What this is.** The first mechanism in the report that makes a cert
*aware of its own staleness*: a stale prior stops being a silent
superstimulus and becomes a flagged, auditable one. Zero capacity cost —
the tag is metadata, not memory.

**Disclosures.** (a) Regime comparison is exact-match only; a caller
must supply regime descriptors — the lane never infers one. (b) Three
open limits carried as council dissent, unimplemented: the
observer-plant circularity (a detector reading the post-consolidation
stream cannot observe what was evicted before it looked), cold-start
under a truly novel regime (no prior = nothing to demote), and encoder
drift as a special case of regime change (a model swap strands every
compiled artifact — the encoder id belongs in the tag for exactly this
reason). (c) Lane-level evidence; no production cert code emitted the
fields — production adoption is a separate change with its own gates.

**Attribution.** WO-36 — `v2d/lane36_regime_cert.py`,
`test_lane36_regime_cert.py` (11 pins), `WORK_ORDER_REGIME_CERT.md`,
impact map `.devin/impact-maps/v2d-lane36-regime-cert.md` (impact review
GO 90%; the partial-strip cells and canonicalization pin it required are
G3 + the canonicalization test). Receipts
`results/lane36_regime_cert_20261013.{json,md}`.

## 7. Track 1 pipeline — artifact, boards, and the anchor-drift finding

The corpus measurements above are *substrate probes*, not challenge-task
results. Ingesting all three tracks' data is not the same as completing
all three submissions. The explicit split, stated once:

- **Challenge-task results** = the five Track-1 board scores in §7b and
  the Track-2 results in the sibling report. These come from the
  producing repo (`Mysticbirdie/v2d-submission`, private pre-invite),
  which is **Stella-free by construction** (OSS_BOUNDARY).
- **Stella's participation in the producing pipeline: none.** No Stella
  code, bindings, or retrieval runs inside the submitted pipeline; the
  substrate measurements in §3–§6 are separate probes over the same
  corpus, and the Track-2 donor deltas (§6l, §6an,
  `BASELINE_SCORE_DELTA.md` Δ4a/Δ4b) are internal-arm narrative only.
- **What the audit discipline changed vs. the stock pipeline**: six
  hash-pinned patch families (seven labeled fixes) were required to run
  NVIDIA's released code
  end-to-end at all (§7a); every pack carries a REAL/STUB receipt so a
  floor score is never conflated with reconstruction quality; and the
  §7c score paradox was caught, decomposed, and root-caused by the
  receipt chain rather than shipped unexplained. That is the
  engineering-auditability story, separate from any memory mechanism.

### 7a. Producing-code provenance and run resilience (as of 2026-10-16)

Draft — evidence the submission's engineering is auditable, not that the
run is complete. All artifacts below live in the producing repo
(`Mysticbirdie/v2d-submission`, private pre-invite).

- **Every deviation from NVIDIA's stock pipeline is hash-pinned and
  disclosed.** `pipeline/patches/track1_hotfixes_20261015/MANIFEST.md`
  records six patch families — seven labeled fixes — the released
  reconstruction code needed to run
  end-to-end on the scored corpus: a broadcast-materialization OOM in the
  refinement transform (P1a), a full-clip silhouette render that OOM'd a
  22 GiB L4 — fixed by bounded-chunk rasterization (P1b), a FoundationPose
  `inf` episode-killer sanitized at the emit funnel (P2), an xyzmap
  chunk bound (P3), mid-run refineout checkpointing enabling spot
  preemption resume (P4), a sub-pixel object-silhouette rasterize
  fallback (P5), and a pose-render batch bound for dense meshes (P6).
  Each entry names the file, the upstream-vs-patched sha256, and the live
  canary that proved it. That the stock pipeline required six audited
  patch families to run at all is itself evidence about the field's
  reproducibility gap — in these runs, obtaining valid artifacts
  required substantial systems engineering in addition to the released
  modeling pipeline.
- **The run recovered from preemptions with bounded recomputation.**
  Spot workers
  claim episodes by object-lock CAS, sync per-episode outputs back to
  object storage every ten minutes, checkpoint the 300-step refinement
  stage every 50 steps, and sweep locks only after confirming no live
  worker owns them. Across ~40 preemptions in the run so far, no episode
  lost more than ~1.7 h of optimization — resume is from synced stage
  markers plus the last refinement checkpoint, not from scratch.
- **Packing is receipted, not just emitted.** `track1_pack_episodes.py`
  decodes each `refined.pth` to MHR vertices and refits the kit's
  audited `mesh_to_mhr_params` parameterization; per-episode
  `pack_receipts.jsonl` records frame count, object-scale drift, and
  mean/max vertex error of the LM fit (first completed episode: mean
  1.17 mm, max 2.40 mm over 790 frames, float64 CPU). The kit packer's
  all-or-nothing 740,780-row validation passes on the merged artifact.
- **Floor submissions are receipt-marked.** `track1_stub_episodes.py`
  can emit format-valid placeholder episodes so a partially-complete run
  still produces a *submittable* artifact for pipeline validation;
  `stub_receipts.jsonl` marks every episode REAL vs STUB so a floor
  score is never conflated with reconstruction quality.

What this does not yet show: a complete 30-episode real artifact. As of
2026-10-22 the largest submitted pack carries 17/30 reconstructed
episodes (real17, receipt `track1_real17_receipt_20261020.json`); the
remaining 13 ship as receipt-marked stubs. The remaining gap is
scheduling, not pipeline validity. *(superseded 2026-11-04 — dated
interpretation, not current conclusion: crop-packing, subject-mask
repair, worker-script defects and lineage checks proved to be
remaining work beyond scheduling; see Archive, Nov-4 closeout.)*

### 7b. Submission packs and per-board standing (observed)

Every pack is a full 30-episode parquet: reconstructed episodes decoded
from `refined.pth` and refit to the kit's `mesh_to_mhr_params`
parameterization; unreconstructed slots carry receipt-marked `stub_v4`
placeholders. Scores are the official boards' returned values
(lower-better, cm):

| Pack (receipt) | Real eps | CD-H | CD-O | ACC-H | ACC-O | PEN |
|---|---:|---:|---:|---:|---:|---:|
| insurance floor, 2026-10-16 (`track1_insurance_submit_receipt_20261016.json`) | 1 | 67.10 | 422.22 | **0.1796** | **0.0836** | 0.0000 |
| real11, 2026-10-18 (`track1_real11_receipt_20261018.json`) | 11 | **41.34** | 103.31 | 0.4419 | 0.3450 | 0.0011 |
| real14, 2026-10-20 (`track1_real14_receipt_20261020.json`) | 14 | 43.92 | 100.46 | 0.5207 | 0.3696 | 0.0064 |
| real17, 2026-10-21 (`track1_real17_receipt_20261020.json`) | 17 | 51.69 | **100.58** | 0.6418 | 0.4469 | 0.0130 |
| real17-sH (E1b smoothing), 2026-10-20 (`track1_real17_sH_receipt_20261020.json`) | 17 | 51.63 | 100.65 | 0.2488 | 0.4469 | 0.0121 |

Live board, 2026-10-21 snapshot (`results/board_snapshot_20261021.md`,
38 teams/board, up from 29 on Oct-18): ACC-O **#15** at 0.08356, ACC-H
**#24** at 0.17963, CD-O **#36** at 100.46, CD-H **#36** at 41.34,
PEN **#4** at 0.000 (8-way tie). Per-board submission selection differs
(Kaggle promotes the best score per board): the ACC and PEN cells held
by our account come from the **frozen floor pack**, not from any
reconstruction — the degenerate-metric point §7c makes precise. Rank
decay Oct-18→Oct-21 is field growth at unchanged scores.

### 7c. The real-episode score paradox — decomposed to a mechanism

**The paradox.** Replacing frozen stubs with genuinely reconstructed
trajectories *monotonically degraded* the Chamfer boards (CD-H
41.34→43.92→51.69 as reals went 11→14→17) while the packs were
verifiably better motion: the stub stream is literally frozen
(root_span 0,0,0; poseAcc 0.0002 vs real ~0.046). Already-falsified
explanations, each with its own receipt: windowed-postopt seams (<2cm
A/B), crop machinery (frame-exact; tail-packet defect found and
repaired), frame-0 anchor convention (pose[0] edit is bit-identical —
the Sim(3) anchor is the *first scored frame*), the ep02 f800+ dropout
(outside its scored window), and the ep02 objAcc spike (isolated,
1.21mm fit error).

**The resolution (2026-10-22, `results/t1_drift_audit_20261022.md` +
`t1_engineer_council_synthesis_20261022.md`).** An anchor-relative
audit over `episodes_real17` separated translation from rotation:

- **Translational drift falsified.** Max root displacement inside every
  scored window is 0.5–16.5cm; jitter J_pose 0.18–3.02 — physically
  incapable of the observed +25.8/+77.7cm per-episode CD-H deltas.
- **Root-orientation yaw drift confirmed.** Six episodes ramp to 31–175°
  of end-of-window yaw (ep18: 174.6°), three more spike mid-window;
  axis decomposition is 85–94% vertical. The scorer anchors one Sim(3)
  at the first scored frame; post-anchor yaw error maps to vertex
  displacement at a ~0.4–0.85m body-radius lever — invisible to any
  translation audit, which is why it hid.
- **Body-specific, not frame twist.** ep18 body yaw 174.6° vs object
  40.5°; a whole-frame artifact would co-rotate both. The winding lives
  in the recon output itself (source-vs-staged npz bit-identical),
  consistent with the postopt pinned-wrist compass hypothesis — pelvis
  yaw is in the egocentric visual nullspace, so the optimizer lets it
  wind while pinning observed hands.
- **The statue mechanism is real but bounded.** A frozen centroid does
  beat a noisy trajectory under per-frame NN-Chamfer — that sets the
  ~35–41cm floor stubs occupy. It cannot produce 110cm-class deltas:
  the worsening is rotational drift, not scorer geometry. (H-statue
  survived as the floor explanation, died as the worsening
  explanation.)

**Repair posture (legitimate-optimization boundary).** Both reviewers
(Argon, Elorian) ruled yaw detrending legitimate only under: pelvis yaw
demonstrably unobservable, uniform application across episodes, no
scorer feedback, validation on ACC + held-out episodes. `t1_yaw_repair
v4` (3D vector tube on W-space, euler decode per official spec)
repaired the winding on {02,06,11,15,26,27} → `track1_r17_yawfix`
pack built 2026-10-21 (`track1_r17_yawfix_receipt_20261022.json`);
board verdict pending at this writing. **2026-10-22 correction:**
pre-submission council review found the pack's "euler decode per
official spec" used scipy `'xyz'` (components [x,y,z]) while MHR
`global_rot` is emitted as roma/pytorch3d `'ZYX'` ([z,y,x]) —
`lib_mhr/mhr_layer.py:357`, `mhr_head.py:314`, and
`mv_optimize_mhr_params.py:175` all agree. Outer components are
swapped: the submitted bytes decode ~148° (ep02 mean) / 36° (ep11)
off under the true convention, so the built pack is corrupt and was
NOT submitted. Fix = `'xyz'`→`'ZYX'` in decode+write-back, re-run,
re-audit repairA/caseB assignments (W-space distribution changes).
**2026-10-23: fix shipped.** `t1_yaw_repair.py` v5 decodes/writes
`'ZYX'` throughout (script sha256 `0a519beea7611cb5…`); re-audit under
the true convention reclassified ep01 caseB→repairA (Wmax 45.0°,
body-corr −0.39), all other verdicts unchanged → repair set
{01,02,06,11,15,26,27}, caseB {05,12,17,18,21} untouched, 13 stubs +
clean eps byte-identical. Post-repair Wmax residuals 15.1–18.5°
(tube ±15°), boundary steps at scored-window lo/hi preserved exactly,
translation/body/object streams byte-identical. Rebuilt pack
`track1_r17_yawfix_zyx.parquet` sha256
`f48e29566952a58242f0c495c5c37bc07d1297c6887d7cc8c1047fa9c2e346f5`,
740,780 rows aligned to sample; row-diff vs the corrupt v4 pack is
confined to exactly the seven repaired episodes. Receipt:
`track1_r17_yawfix_zyx_receipt_20261023.json`. The 30-frame row
inventory, stub byte-identity, and the ep11 geodesic-continuity
evidence in the receipt remain valid — the defect was confined to
the orientation convention used by the repair pass. **Board result
(submitted 2026-10-22, refs 57508354–57508486, all COMPLETE):
MIXED.** PEN 0.0130→0.0070 (~46% lower — unwound pelvis halves
interpenetration, the repair's intended symptom); ACC-O/CD-O
bit-identical as designed; but ACC-H 0.642→0.758 (+18%) and CD-H
51.69→52.83 (+2.2%) worse. Council review (Argon+Elorian,
`t1_yawfix_zyx_council_review_20261022.md`) rejected the naive
"partially observable yaw" reading: local evidence shows the real
mechanism is FK-compensation coupling — the optimizer had
counter-rotated downstream joints (`pose[:,6:]`, byte-identical in
our surgical root-only repair) to keep observed limbs image-locked
while the pelvis wound; unwinding the root expressed that stored
counter-rotation in world space (applied delta up to 180°
mid-window, yet chamfer moved only +1.14cm — consistent with
near-axial rotation, not small perturbation). Ruled out by local
evidence: euler-seam artifacts (seam crossings fell 24→0, 45→6),
tube-hinge acceleration spikes (root accel *decreased* 0.68–0.96×
on all repaired eps), tail offset (scored frames ⊆ window). Net
contribution: yawfix is the new PEN-board best only; the other
four boards keep their prior best rows (sH/f0/real17). The
defensible claim is that the low-frequency winding component is
visually unobservable — pending a reprojection-flatness check,
the method is a validated drift-suppression heuristic whose
ACC-H/CD-H cost is the disclosed price of root-only intervention.
Principled next variant per both councils: low-frequency drift
model on W-space (subtract the slow component, preserve fast
structure).
E1b temporal smoothing
(SO(3)-safe, frame-0 pinned) shipped separately: ACC-H 0.642→0.249 —
best real-pack ACC-H — with noise-level CD deltas, matching the
council's ruling that smoothing is legitimate for jitter and useless
against low-frequency drift.

### 7d. What remains open on Track 1

- real30 coverage: the real17-era 13-stub inventory predates the
  ep04/ep09/ep10/ep22 landings; the authoritative real/stub inventory
  is the repack audit's output (Archive, Nov-4 closeout; manifest
  pending in §0). The yawfix board result gates whether detrending
  scales to the remaining packs.
- ep03 is a *different* mechanism — object stream rotates 171° while
  the body stays low; its share of the {2,3,15} batch was mostly
  ep02+ep15 anyway.
- Council-named sub-questions still unmeasured: MHR posture at exact
  anchor frames (70% of mesh vertices are never camera-visible),
  interior GT-stretch gaps (the scorer does not re-anchor mid-episode),
  first-frame scale drift, and whether the Sim(3) fit is human-only
  (which would explain CD-O ≈ 2.5× CD-H).
- The frozen pack's ACC/PEN board cells are degenerate-metric holdings,
  not reconstruction quality — recorded as evaluator analysis, not
  capability (see Track-2 report §6.1.1 for the same finding there).

## 8. Also to fill in later

- [x] Private corrected-Octangula and same-tree query-order control;
  frozen real-data battery plus favorable/adversarial 10k synthetic regimes
- [x] HNSW vector-leg attribution control with identical binding policy (§4b)
- [x] Reconcile P3/P5 baseline cells, weighted-versus-macro metric and
  complete 939-entry input count (§3)
- [x] Certificate tamper suite — 5-attack battery, detection table, and
  the measured "what the cert proves" boundary (§6g)
- [x] Standalone adjacency-map control measured — all 10 suite recalls at
  k∈{10,12,20} + identical binding_inherited (§4b). Persistence, deletion,
  pending resolution and consolidation remain unimplemented in it *by
  design* — the control shows what the substrate adds on top of traversal.
- [x] Declared-vs-inferred extraction cell — schema-agnostic extractor:
  100% pair recall at 32.1% precision, 2,673 hallucinations (§4c)
- [x] Track 2 end-task repair — official scorer: lossless provenance-bound
  repair (AUC 1.000) as substrate demonstration; strict-LOO boundary and
  40%-fragment middle regime measured and labeled non-deployable (§6l)
- [x] Second REAL-data corpus replication at >10× scale — satisfied by
  substitution: OXE BridgeData V2 at 63,438 items (§6z, 84.5×) plus the
  dense V2D re-ingest at 8,675 items (§6h, 11.6×). The originally named
  track-3 densification was superseded by the SCALE_PLAN cap — the knee
  was demonstrated on both a second real corpus and the synthetic curve,
  so larger N added cost, not information
- [ ] Reviewed compiled nested-routing/shared-coordinate experiment,
  and separately authored conservative-bound numerical tests
- [x] Cold-process latency, larger-scale sweeps, actual physical
  storage accounting and required security scan (mutation-workload
  latency now measured — ~40–70ms rebuild per mutation at 8.7–13K
  items, churn parity within ±0.02 — §6u). **Closed** — all four items
  landed. Cold-process latency done —
  process-start→first-query wall clock, parent-measured
  (Popen→marker), 3 reps/mode alternating, Apple M1 Pro 16GB /
  Python 3.12.11, cold process + warm page cache: **63K OXE**
  composite store build **5.33s** (4.82–5.97; npz capture load +
  5.26s in-child build) vs persisted-load **1.94s** (1.92–2.12 —
  266.7MB ckpt unpickle 1.07s + 165MB npz query-source 1.86s);
  **8.7K dense** build **0.94s** (0.89–0.99) vs load **0.42s**
  (0.42, 24.6MB ckpt) — `results/wo3_cold_latency_{dense,oxe}_
  20261010_223*.json`. Physical storage accounting done — actual
  serialized bytes, 63K OXE store = 266.7MB whole-arm checkpoint
  (resident 77.1MB / postings 69.0MB / binding edges 13.1MB /
  gate-rep index 3.2–3.6MB; 4,204 B/corpus-item) and 8.7K dense =
  24.6MB ckpt (2,832 B/item) —
  `results/wo3_storage_{oxe,dense}_20261010_*.json`. Security scan
  done — `snyk code test` unavailable locally (401, expired OAuth;
  recorded, not treated as clean), semgrep 1.180.0 `p/python` +
  `p/security-audit` (201 rules, 134 files) run as the equivalent:
  2 findings, both CWE-502 `pickle` in `scale_monolith.py`
  checkpoint save/load, reviewed-benign (self-generated file, same
  process, benchmarks-tree-confined) and annotated in-code —
  `results/wo3_security_scan_20261010_213548.json`. The >10× corpus
  sweeps subsequently landed on the M1 box — composed-pipeline sweep
  63K/100K/300K/1M (`scale_composite_summary_20261010_112903.json`):
  build to 278.6s at 1M, dedup collapse stable 6.2×, strict recall
  flat ~.51–.56, and the shard gate measured as the named bottleneck
  (10.5ms at 30,770 shards → Lane 25, §6ae).
- [x] Character/era-eligibility audit before any hard architectural-
  isolation or per-character physical-topology claim — DONE, and the
  audit found a measured leak: `recall_via_edges` surfaces wrong-era
  hits (5 across 6 probes) because no era gate exists on the
  adjacency-walk output filter; fix proposed, not applied (§6v)
- [ ] Code-release package (post-provisional; private repo + invite
  Nvidia-V2D-Challenge collaborator)

### 8a. Back-to-body interaction protocol (WO-E5) — specified, unmeasured

*Moved verbatim to `PRIVATE_RESEARCH_APPENDIX.md` (A2) in the
2026-11-01 consistency pass — historical product/interaction
outlook, not current endorsement.*

## 9. Campaign economics — the auditable cost of evidence (appendix)


*Status: mixed-period owner-reported figures; not reconciled against a
billing export. This section describes the cost of producing the
evidence in this report, not the substrate's production economics. The
October-22 line-item table, provider token export and candidate sidebar
are preserved verbatim in `PRIVATE_RESEARCH_APPENDIX.md` (A3) as dated
context — the ≈$645 snapshot is not a current campaign total and the
sidebar must not be reused.*

The Oct-22 approximately-$645 snapshot mixed a gross GCP estimate,
prepaid credits, top-ups and monthly subscriptions. It is preserved in
the private appendix, not a current campaign total. As of Nov-1 the
owner reports roughly $1,500 in GCP spending; the Oct-01→Oct-31
billing export reconciles to **Compute Engine $1,304.22** (all other
services $0.00, no tax — the owner estimate was ~15% high). The
Oct-22 and October-window figures cover different periods and scopes
and MUST NOT be added. Credit allocations and purchases are not
consumption or remaining balances. The $10 adjudicator credit purchase
and the $4.12 consumed in the Oct 17–22 export are distinct. Monthly
plan/subscription charges, top-ups and measured usage require separate
periods and treatment. No verified-result denominator is defined or
countable from this table, so cost per verified result is NOT reported.

| Date | Row | Category | Evidence status |
|---|---|---|---|
| Oct 22 | cloud compute ~$500 gross | campaign spend | owner-reported snapshot; drawn against a $2,000 credit allocation — allocation ≠ spend ≠ remaining balance |
| Oct 22 | burst compute $75 | campaign spend | owner-reported; account closed, $2.41 residual banked (ledger) |
| Oct 17–22 | adjudicator calls $4.12 consumed / $10 credit purchased | provider spend | provider export (236 calls); purchase ≠ consumption |
| Oct 22 | agentic-coding plan ~$40 (plan + top-ups) | tooling subscription | owner-reported; plan/top-ups are not usage cost |
| Oct 22 | multi-model council plan $20/mo | subscription | owner-reported; a fixed monthly fee is not a measured per-seat resource cost |
| Oct 01–31 | Compute Engine $1,304.22 | campaign spend | billing export (all other services $0.00, no tax); overlaps the Oct-22 rows — do not add |


## 10. Track-2 Tier-3 campaign — 2026-10-31 re-arm session (evidence archive)

ep18 campaign arm with measured comparators; receipts in
`campaigns/t3c1/` + `council_corpus/t3_resarm_council_20261031/`; GCS
`gs://<ops-bucket>/campaigns/t3c1/` (5/5 eval-manifest
checksums verified this session).

**Three instrumented arms, identical ep18 input/eval** (all runs
termination-disabled, all truncated at frame 858 — pelvis-height timing
is the valid stability discriminator; contact_active counts contact
PAIRS, not verified grasp):

**Diagnostic evaluations: termination was disabled. Reaching the
858-frame trace limit is not normal-policy completion or evidence of
task success.**

| Readout | Baseline (10.24M learned residual) | Zero-residual (prior + finger playback) | Pilot (fresh learner, body 0.03/finger 0.15, σ 0.01, lr ×0.25, voc 0) |
|---|---|---|---|
| >50% worlds pelvis <0.5 m | t=167 | t=766 | t=761 |
| Median pelvis z @ t=800 | 0.07 | 0.16 | 0.151 |
| MPPE | 45.59 cm | 51.85 cm | 72.54 cm |
| Object pos err | 0.52 m | 0.52 m | 0.72 m |
| Palm→object root, min/med | 0.413 / — | 0.374 / 0.475 | 0.226 / 0.375 |
| contact-pair steps | ~7 | 768 | 1501 |

Reading: the tested residual intervention had a net stability effect
across these arms — the frozen prior alone delays collapse ~600 frames
and the 0.03-leash low-noise learner preserves the floor but cannot buy
object tracking (its residual DID move the palm closer than the
reference models, 5 worlds <0.30 m). This does not establish the
residual as the sole cause of instability, nor that learned residuals
are always harmful.

**Contact-feasibility audit (this session, $0, verified artifacts):**
the consumed reference IS a contact demonstration — palm→object
*surface* min 0.002 m / median 0.038 m over t≥196 (the earlier "standoff"
was a palm→root artifact on a ~0.20 m-radius object; `object_mesh_radius`
0.534 m is a bounding-sphere red herring). With 0.08 m fingertip
extension, 425/662 contact-window frames are feasible, longest run 282
consecutive. `hand_contact_active` labels are populated (701) and gate
the existing 5.0-weight `force_closure` term correctly — it simply never
pays out because the palm never reaches the surface. The archived
preflight (`campaigns/t3c1/t3_resarm_council_proposal_20261031.md`)
reports populated boolean contact-active indicators (701) but empty
explicit contact positions/normals — "no contact frames" means absent
explicit contact-frame data here, not no active contact timesteps.
The next hypothesis is that the objective supplies insufficient
approach incentive; the proposed intervention has not established
that cause, and it is not a single missing cause or contact
machinery.

**Two-seat council (Argon + Elorian)** — a convergent hypothesis, not
a measured causal diagnosis: objective mis-specification may be a
bottleneck over a contact-feasible reference
("mimic-leash": deviation required to contact is punished, sparse
object term gives no approach gradient). Do NOT port ResMimic
contact-tracking literally (the archived preflight has no explicit
contact-frame data; contact-active indicators ARE populated);
port an object-relative approach term. Body/palm only — fingers can't
bridge standoffs. ResMimic (amazon-far, Apache-2.0) is the matching
published architecture: frozen tracker + residual + dense object
tracking + contact rewards + annealed virtual-force curriculum.

**Proposed arm (unlaunched, owner-approval pending):** pilot params +
new `palm_object_approach` term (~25-line patch, weight-0 default so
stock behavior unchanged; cylinder-proxy surface distance, audit-
calibrated: mean 0.66 at perfect tracking vs 0.087 root-distance) +
VOC anneal 1.0→0.5→0.0 (reverses the pilot's voc=0 spec — the annealed
assist IS ResMimic's virtual-force mechanism). The proposal changes two
factors at once — the approach term and the VOC anneal — so a single run
cannot isolate either cause. Predeclared: pelvis ≥t700,
median palm→surface <0.10 m, object_pos_err <0.45 m vs 0.52 stationary;
if palm reaches surface yet object does not move, actuation dynamics —
not approach — is next. Spec + pass/fail:
`campaigns/t3c1/t3_resarm_council_proposal_20261031.md`;
patch `tools/palm_object_approach.patch`; curriculum
`tools/recon_body_approach_stage.yaml`.

**Dated status pointer (2026-11-01 — a separate later arm, not a
re-evaluation of the table above):** the later prescribed
ep18_body03_v2 arm passed its init guard; training was stopped after
the 1.024M evaluation failed the guard (`INFRA_LEDGER.md`, Nov-1
prescribed-arm result entry). An ep26 near-zero residual-scale candidate
passed the real typed-configuration CPU check
(`results/ep26_nearzero_preparation_20261101.*`); no rollout result
exists. Neither later outcome modifies the three measured arms above.

**Fleet note:** parallel T2 session ran retarget (`v2d-t2-fixup`,
done=6 fail=0, exported) then pack-staging — DO-NOT-TERMINATE marked in
INFRA_LEDGER. `v2d-pack-check` idle→owner-deleted. Evidence gap logged:
no pre/post SHA-256 bundle exists proving eval source restoration —
receipts name rev/files only.

## Archive-MC — Award-report moved campaign cases (added 2026-11-03)

The short award report's §2 was compressed to two cases plus a
bounded-checks paragraph per review; the full chronology is preserved
here, negative results included. Reconstructed 2026-11-03 from the
cited receipts after an uncommitted working-tree reset; substance and
citations match the original append.

**Case A — wrong-tier inputs.** Six Track-2 Tier-2 episodes (6, 7,
12, 13, 28, 29) had consumed released Tier-1 inputs while their
manifests declared Tier-2. A manifest label alone was insufficient
evidence of input origin; independent input hashing caught it only
after the unmodified official packer rejected the package. The
repaired inputs passed the official packer 30/30 and were later
submitted; official scores are in `INFRA_LEDGER.md`. This was not a
measured memory-caused improvement. The workflow burden it shows: a
queryable record of *which inputs produced each output*, checked
before the packer is the last line of defense.

**Case B — rotation-convention defect.** A Track-1 repair pack was
built with the wrong euler convention ('xyz' vs the kit's 'ZYX'); the
receipt chain caught ~148°/36° mean decode error *before* submission.
Same burden: superseded candidates and their convention assumptions
queryable as records, not buried in session logs.

**Case E — the egocentric Track-3 lane: per-object passes,
joint-scene mismatch.** The egocentric track (separate competition
from Track-2 Tier-3) consumed eight days of bounded pilot work —
Isaac Lab preflight PASS, an ep35 stage-0 canary (421 clean
object-track frames), real IK retargets (421/421 frames;
`--mano_to_robot_scale` A/B measured: 1.0 beats the kit-default 1.2
by ~10%), and a full loader→retarget→collider→train→eval run on ep35.
Its most useful records are *contract findings*: a CPU frame audit
(`t3_ep6_cpu_frame_audit_20261027.json`) proved that two per-object
retarget outputs, each passing its own frame checks, had world
origins **29.84 cm apart** — "per-object outputs pass their frame
checks; they are NOT a joint scene." Seven documented blockers were
recorded and fixed in-window (`results/t3_ep35_e2e_20261028.md`),
including a frozen donor checkpoint whose action dim (43) cannot load
against the environment's embodiment (56) — checkpoint existence is
not checkpoint suitability, the same defect class as Case D in the
award report. The manipulation stage itself FAILED as predicted at a
bounded budget (131k steps vs the ~10M+ real recipe;
object_position_error 1.072 m, orientation_error 144.8°,
spider_sr_uncentered 0.0 — `results/t3_ep35_e2e_20261028.md`); ~$4.3
that attempt, ~$10.8 cumulative on ep35 against a $16.5
authorization. The completion estimate for the full roster — roughly
$1,500 and two serial weeks at the measured throughput, with 8/20
episodes architecturally blocked behind a single-rigid-object loader
— is why the track was **deprioritized before major spend** ("Track
3 = separate EGOCENTRIC track — deprioritized, no entry," Oct-27).
The pilot's job was to price the track; it did. All outputs were
preserved sha-pinned off-VM.

**The check side working — bounded, not reliable.** The same
campaign's records show verification machinery catching real
failures. The Oct-27 mandated probe and all-30 sweep measured the
proposed candidate at 0.170 mean add_auc versus its 0.266
frozen-at-start comparator (loses on 28/30 episodes) — contradicting
a ~0.35 lead-level projection *the day it was scheduled for
submission* (`results/probe_t3_state0_ep02*`, `results/sweep_t3_all30*`).
On Nov-3, preflight gates held the 22-episode fleet when neither the
convert runtime nor the recon runtime resolved (~$3–4 reported setup
spend; the fleet was not launched — a boundary, not a measured
saving). The closeout ledger records what the pause preserved: a
measured eligibility map (20 fresh + ep07-resume + ep16 pilot),
sha-verified v2 masks for ep07/09/10 handed to the Track-1 lane, and
~$24–36/mo of disks held pending owner approval — nothing deleted
(`campaigns/t3c1/PAUSED_20261103.md`, `INFRA_LEDGER.md`).

**Gate instrumentation — where enforcement held and where it fell
apart.** Inside the gated pipeline the self-test log records real
catches on this defect class — a verifier rejecting
roster-substitution conditioning on Oct-29 ("would have been: shipped
v3-style conditioning") and a released-stream exclusion control
caught returning a silent no-match on Nov-2. The mechanism worked
where it was wired; the ungated upload/selection path is where
enforcement fell apart. The Nov-3 boundary miss is logged as a human
catch in the same instrument (`ajoru_selftest.jsonl`), not hidden.

**The Nov-3 evidence package.** The audit's output is itself the
artifact class this report argues for: byte-verified snapshots of
primary receipts, source transcripts kept separate from
interpretation, hash-pinned review verdicts, and a read-only
selection-state receipt — preserved under
`campaigns/t3c1/selection_audit_20261103/` so the claims above can be
checked against the same records we checked.

**Operational limitation — concurrent-session working-tree hazard
(2026-11-03).** Concurrent agent sessions initially shared a working
tree and staging index. A repository-wide checkout operation in one
lane overwrote uncommitted work belonging to another lane. Recovery
distinguished byte-exact copies (the award report, preserved on
Desktop), reconstructed material (the Archive-MC section above —
labeled, not byte-exact), and unresolved losses (uncommitted edits to
two t3c1 scripts, an impact map, three prior-art docs, and
drawings_NOV1.pdf — contents unverifiable; the frozen
patent_submission_NOV4.pdf itself verified intact against its
recorded sha256). Subsequent containment (adopted 2026-11-03 via a
shared active_goals.json directive): no repo-wide Git mutation, owned
paths only, no stderr suppression — one lane owns Git integration
until Kelly designates otherwise. This is an agent-orchestration
failure mode, not evidence that any memory system prevented data
loss; the falsifier is another cross-lane overwrite after adoption.

**IDE reliability smoke suite (2026-11-03).** A bounded IDE smoke
suite demonstrated same-path capture-to-retrieval within 90 seconds,
exercised memory use on several fixture tasks, and verified worktree
isolation in a disposable repository. It also exposed a
shell-indirection bypass in a command guard, retrieval-path asymmetry
(devtrail_search keyword matching vs devtrail_stella embedding recall),
and unbounded absence-search behavior. Cross-session freshness and
adoption of workspace isolation in live lanes remained incomplete.
Results: results/ide_reliability/results.jsonl (10 rows + label
corrections); diagnosis/proposals: FOLLOWUP_FIXES.md.

## Archive — Nov-4 closeout (2026-11-04)

**Track-1 refits complete.** ep04's clean rerun finished on a spot
A100 (`t1a100-ep04t`, us-central1-a, ~$3–5 actual): `done/ep04`
receipt — 574 frames (crop-aware `crop_len`, not `expected_frames`),
refined weights sha256
`e454dbf0fc124286b5613e1a7f6937540a47c9c75424d903fc5d15bdb452e6dc`,
wall 8,135s, seven stage markers landed, VM self-terminated on drain.
ep09/ep10 refits completed earlier; done-markers verified in object
storage.

**ep04 took four distinct failure classes to finish — each diagnosed
to root cause, none retried blind:**

1. *Garbage output, quarantined (observed Oct-20/21):* the first ep04
   output scored IoU 0.0 with 1.32 m/frame teleport — moved to
   `todo_hold` (`ep04_moved_to_todo_hold`) rather than packed.
2. *Crop frame off-by-one (observed Oct-22,
   `T1_EP04_EP22_DIAG_20261022.md`):* `ValueError: Wild video declares
   575 frames, expected 574` in stage-01 depth — the crop re-encode
   had kept source frames [100..674] inclusive = 575 versus spec
   [100..674) = 574. Verified frame-exact against the source video
   (mad alignment at head and tail), re-encoded to exactly 574 frames,
   and requeued under the supervisor's one-shot-retry semantics — a
   second failure would have left the episode permanently failed.
3. *Worker-script defects (observed Nov-3/4):* two latent bugs
   surfaced only on this episode — unbound variables under `set -u`
   (`T1_SYMMETRIC_EPS`, `T1_FP_SEQMODE`) killing `run_episode`
   mid-function, and a frame-count check reading uncropped
   `meta.json` instead of `crop.json`. Neither was capacity or
   environment; both were fixed in the worker script.
4. *Clean rerun (observed Nov-4):* the receipt above — the episode's
   first fully-receipted pass after all three failure classes were
   closed.

The episode is the campaign's clearest demonstration that "output
exists" and "output is a verified artifact" are different states —
three separate defects each produced plausible-looking failure or
success surfaces before the receipts caught them.

**ep04's fifth problem — the done state lives on the wrong lane
(observed 2026-11-04 ~14:40 MST, `gcloud storage ls` /
`gcloud compute instances list`).** The clean rerun landed its
`done/ep04` marker and full seven-stage checkpoint under
`t1_ep04_clean/` — a separate bucket prefix the refit lane used —
while the canonical `t1_finish/` tree still presents ep04 as
unfinished:

- `t1_finish/todo_hold/ep04` persists (stale hold marker);
  `t1_finish/done/` carries 15 episodes and **not** ep04.
- `t1_finish/checkpoints/ep04/` top level stalls at stage
  03_human_initialization; stages 04–07 exist only under
  `archive_v1orig/` (the pre-clean tree), alongside `.tmp.npy`,
  `.tmp.mp4`, `.materialized_inputs.h5.lock`, and a scatter of
  `.storage-repack.lock` files across both checkpoint trees.
- The real30 CPU repack is serial: `t1_pack_run/inputs/` held staged
  episode_000009 + episode_000010 only — ep04 not yet reached.
  `t1pack-cpu` is no longer present; only `t1pack-cpu2` (e2-standard-8)
  remains RUNNING.

So ep04 is simultaneously done and not-done depending which bucket
prefix a consumer reads — a lane-boundary lineage hazard, not a
quality problem with the artifact itself. Required reconciliation
before the repack consumes it: graft the `t1_ep04_clean` checkpoint
into `t1_finish/checkpoints/ep04` (or point the packer at the side
lane explicitly), clear the stale `todo_hold` marker, and record the
graft in the repack audit — otherwise the packer may skip ep04 or,
worse, reach into the stalled `t1_finish` tree.

**Probe-pack measurements (fixed-v5 diagnostic pack, server-scored).**
V-SO-T ep10 object-translation smoothing produced a measured pack-level
acc_o improvement (1.218→0.806, −34%) with collateral metrics unchanged
at reported precision; V-SH (predicted-trajectory smoothing) failed to
improve; V-H was a confirmed no-op. Lineage rule observed: candidates
compare against V0's returned scores, never against the older real20
or insurance artifacts. Full table:
`council_corpus/t1_sprint_20261101/SUBMISSION_LEDGER_20261102.md`.

**sm_75 kernel-image gap.** The Kaggle pack lane died at
`mesh_to_mhr_params --device cuda` with
`cudaErrorNoKernelImageForDevice` on T4 — the same gap class the torch
pin had fixed at provisioning, resurfacing per-op downstream. Bounded
fix in `track1_pack_episodes.py:convert_verts` (commit `31b53501`):
retry `--device cpu` once **only** on the specific "no kernel image"
stderr signature; all other failures hard-stop. Repack initially moved
to CPU workers (`t1pack-cpu`, `t1pack-cpu2`, us-central1-a).

**Spend teardown + lockdown (2026-11-04).** After a ~26h A100 canary
day and a vetoed lane restarting itself, all worker VMs and their
disks were deleted (~$152/mo), four redundant snapshots dropped
(~$104/mo), and a persistent spend-lockdown goal was injected: no paid
GPU/VM without explicit owner approval. Retained: `v2d-archive`,
`t1a100-ep04s` disk (ep04 target), sprint + durable-b snapshots. The
restart incident's mechanism — a session acting on a stale schedule,
not a quota bug — is the same cross-lane class as the Nov-3
working-tree loss; containment is goal-injection + one integration
owner, not enforcement.

**ep16 diagnosis (t3c1).** Convert-stage failure root-caused to a
staging defect — `bridge_phase2.py` existed in the pin bucket but the
on-VM staged path missed it; a bucket-side `pinned/convert/convert/`
double-nest was also present. Rerun queued behind ep04 on the landed
A100; cost ~$0.50–1.50. ep18 remains a repair-path decision, not a
rerun.

**Enabling filing executed.** USPTO provisional application
64/191,372 filed 2026-11-04 13:32 ET (conf 2546; 86pp spec + 22
drawings + equivalent cover + SB/15A certification, $65 fee).
Correction of record: only two provisionals exist — `64/078,750`
(May 30) and `64/191,372`; the "Nov-1" instrument was delayed and
became this filing (filing #2, not #3). Release gates — leak gate,
secrets scan, provenance lock, license decision — are NOT waived by
the filing.

**Guard + quarantine follow-through.** The cloud-safety-guard
indirection mitigation is live in both repos (tested forms only —
`$X`/eval/backtick/xargs/which-substitution heads fail closed;
script-opaque vectors like `python3 -c` remain documented residuals).
Synthetic fixture quarantine completed: nodes 325356–325358 removed
from the active store after backup, zero hits on both retrieval
routes post-respawn — with a new operational lesson: running
DevTrail servers hold the store in memory, so surgical store edits
require a server restart before the next capture re-persists stale
state.
