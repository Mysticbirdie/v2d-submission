> **📄 Final PDF:** [INNOVATION_AWARD_REPORT.pdf](INNOVATION_AWARD_REPORT.pdf)

# V2D Industry Innovation Award Report — Submission-Facing Draft

**Working title**: *Reusable Artifact Memory for Auditable
Video-to-Robot Pipelines*

Status: private draft, revised per independent structure/tone review
(2026-10-31). **Enabling filing made 2026-11-04** (USPTO provisional
64/191,372, conf 2546) — the filing precondition is met; leak gate,
secrets scan, provenance lock and license decision remain separate
gates before any submission/share. The full `TECH_REPORT_DRAFT.md`
is retained as the evidence archive; this document is the short
front-facing argument. Every number below names its receipt or archive
section so an adversarial reviewer can re-derive it.

## 1. Executive summary

**What a robotics team can do with this today.** Run the shipped
standalone evaluator — `./reproduce.sh`, NumPy-only, no credentials or
network — to see artifact-suitability checking in action: given a
produced artifact and a consumer contract, declared-relationship
retrieval surfaces the linked evidence (source metadata, applicable
rulings, supersession records) that the evaluator's similarity-only
control misses. A separate deterministic checker emits accept /
reject / **unknown** verdicts; the two predeclared missing-evidence
checks return unknown. The pattern is adoptable directly: records +
declared edges + a checker, runnable and inspectable end to end.

**What demonstrates it.** The evaluator package itself — the vendored
`StellaOctangulaTopology` slice at pinned commit `6f127a64`, a
20-record fixture, four reuse questions × bindings-on/off arms, two
predeclared missing-evidence checks, frozen reference output with a
semantic comparator, an acceptance test, and a per-file sha256
inventory — verified runnable in a clean environment (2026-11-04).
Behind it: frozen-corpus comparisons (R1), a constructed
suitability-mismatch corpus (Experiment C), and the audited
production record in `TECH_REPORT_DRAFT.md`.

**What remains unproven.** A post-closeout retrospective ablation
tied relationship-expanded retrieval against flat retrieval on
decision accuracy (12/12 vs 12/12; no-retrieval 8/12) — retrieval
mattered on fact-dependent tasks, but no incremental accuracy benefit
is claimed. No historical-prevention claim: the campaign's failures
were caught by manual audit, not by memory. Production effort/cost
benefit is unmeasured. The selected cd_o artifact's staging-to-upload
binding is unestablished (`ARTIFACT_COMPOSITION_AUDIT_20261104.md`
§5a). §8 lists the falsifiers.

The challenge provides one application setting for a reusable
artifact-memory system; prospective extensions include dataset
curation, failure-repair reuse, and configuration-aware artifact
selection, with benefits in those settings remaining to be measured
(§5).

The campaign context — and why it matters for constrained-resource
teams — follows.

This campaign asks what one developer can accomplish in
video-to-robotics development with reusable agentic infrastructure and
a tightly constrained resource budget.

The campaign was conducted by one developer, without prior robotics
experience, working from a solar-powered cabin. An Apple M1 workstation
with 16 GB RAM served as the local development and coordination
machine; computationally intensive stages ran on rented cloud workers,
including interruptible capacity. Campaign spending was approximately
**$1,800** (developer-reported as of 2026-11-04; scope and
reconciliation in §6), supported substantially by Google Cloud credits.
The effort included Track-1 and Track-2 entries and substantial
exploration of the separate egocentric Track 3 — in a field that
included specialist academic robotics teams. The developer worked
solo, with agentic coding and model-review assistance — not unaided.

**Why I entered.** I approached V2D as a solo developer without prior
robotics experience, using a human-directed, agent-assisted development
environment built over approximately two years. I initially relied on
agents and programmatic inspection, only personally reviewing the
videos late in the campaign. My question was how far this workflow
could carry an unfamiliar-domain engineering effort — and where it
would fail. The campaign produced improved selected geometry scores
alongside revealing failures in artifact suitability, provenance
handling, and downstream integration. These observations describe the
overall workflow; they are not a controlled test of agent autonomy or
evidence that Stella caused the score improvements.

The human-directed, agent-assisted campaign improved selected Track-1
human Chamfer from 67.09885 to 40.59809 and object Chamfer from
422.22380 to 88.61777 relative to the October-16 scored submission —
approximately 39.5% and 79.0% reductions. Newer candidates regressed on
the physics boards, so final selections retained the October-16
artifact on acc_h/acc_o/pen. These are within-campaign submission
improvements, not evidence of state-of-the-art performance or a causal
Stella effect; the falsifier is a receipt review showing non-comparable
evaluation conditions or ineligible better-scoring configurations.

I discovered the challenge through a launch video on LinkedIn and began
work on October 7, after the competition opened on September 21. The
campaign brought approximately two years of prior agentic-development
infrastructure into a new robotics domain; it was not a claim that the
underlying IDE was built during the competition.

The engineering challenge extended beyond generating code or running
models: it required adapting the released pipeline to constrained
hardware, recovering interrupted work, tracing artifact lineage,
diagnosing incompatible outputs, and converting reconstructions into
submission-valid artifacts. §2 summarizes that operational record; the
accompanying technical archive (`TECH_REPORT_DRAFT.md`) preserves the
patches, failures, experiments, and receipts behind it.

**Campaign status (dated 2026-11-04, post-freeze):** final per-board
selections are owner-confirmed on the UI — Track-1 selections across
five boards and Track-2 `blitz30_official` (AUC 0.20048) on the
tier-1/tier-2 boards, `learned30_v3` on tier-3 — a scored provisional
candidate whose eligibility is unresolved on the disclosed human-input
lineage question; the
recorded table with submission refs is in the repository's
`FINAL_SELECTIONS_20261104.md`. ep04's clean reconstruction completed
and receipted but its audited replacement row missed the freeze
window — the scored candidate carries an ep04 placeholder, and the
surviving fit runs post-cutoff. Aggregate board displays lag ~24h;
scoring is not category approval. Track-2 board presence was recorded
October 25 (AUC 0.2005, a
dated observation); the October-31 audited output set failed official
packaging on input lineage, and category disposition remains pending.
Current organizer-facing status: `v2d-submission/docs/STATUS_20261104.md`.

Within that campaign, we investigate whether a persistent artifact
memory can make video-to-robotics development more reusable and
auditable. Video-to-robot pipelines produce more than trajectories:
they produce model outputs, transforms, checkpoints, evaluations,
repairs, and provenance records. Reusing those artifacts requires
knowing not only which files are similar, but which inputs produced an
output, which repairs apply, and which records have been superseded.
The system combines similarity retrieval with declared artifact
relationships, lineage, and per-query evidence records, and is deployed
in our development environment.

**Evaluate Stella first.** The accompanying standalone evaluator
package (`stella_eval_repo/`) demonstrates four artifact-reuse
questions against the Stella retrieval implementation — vendored
verbatim under `engine/` at commit `6f127a64` (CODE_PROVENANCE.md) —
with inspectable records, bindings-on/off controls, and two
predeclared missing-evidence checks. Stella retrieves
relationship-linked evidence; a separate deterministic checker
computes each verdict. The fixture uses synthetic embeddings and
retrospective campaign metadata — it demonstrates mechanism
behavior, not historical prevention or improved robot-policy
performance. The package is self-contained: NumPy only, no external
repository, credentials, or network access.

Three contributions, measured on frozen corpora or audited live
surfaces:

- **C1 — separate primary and relationship channels.** Under a
  constrained primary-search budget, a separate relational return
  channel recovered related-artifact sets that no equal-return primary
  surface served at all (four of six relation-fed query suites;
  internal corpus: 63,438 items, 2,526 queries). Equal-return
  deeper-primary controls still win some primary-fed suites, and a
  conventional adjacency map reproduces the static traversal recalls —
  the contribution is channel separation with evidence records, not a
  uniquely necessary topology.
- **C2 — declared lineage preserved through tested operations.**
  Write-time deduplication reduced resident item count ~1.9× on the
  real corpus and ~6.2× on the synthetic scale sweep with zero lineage
  violations, and absorbed members stay reachable; the measured cost is
  reduced relational supply diversity — not a general byte or safety
  guarantee.
- **C3 — audited V2D integration failures, with retrieval, repair and
  execution kept distinct.** The constructed structural-audit
  experiment (C, §7) found all 10 mismatches with both a purpose-built
  hash join and a declared-edge traversal arm — substrate equivalence
  supported separately by the stated §4b parity experiment, not by
  executing the shipped engine in that harness. The audit cases in §4
  were manual detections, not memory-assisted finds, and no causal
  improvement in official robot-policy performance is established.

Supporting evidence: at one million items the indexed query path
completed in 172µs — 18.6× faster than the same-run exhaustive
baseline, strict recall within 0.22 points (the separately timed
fallback gate probe: 49.9× — a different workload, not an end-to-end
latency).

Principal limitation, stated once and expanded in §8: the effect of
this memory on *robot-pipeline effort and official robot-policy
performance has not yet been established*. V2D audit cases in §4
illustrate the practical importance of the problems it addresses; they
are not measured Stella-assisted detections.

## 2. Executing the campaign under constrained resources

The competition pipeline is a research artifact, not a product:
making it produce submissions under this campaign's constraints was
itself engineering work — distinct from, and not dependent on, the
memory-layer claims that follow. The archive records the operational
layer the experiments sat on top of:

- **Making the released pipeline run.** Documented repairs closed
  environment/provisioning gaps (torch pin for the T4 `sm_75` gap),
  worker-script defects (unbound variables under `set -u`;
  crop-vs-meta frame-count mismatches), corrupted subject masks on
  ep09/ep10, and a per-op CUDA kernel-image gap that killed the pack
  lane mid-flight — the last closed with a bounded CPU fallback gated
  on the specific stderr signature, not a general retry (commit
  `31b53501`; archive §7, §10, Nov-4 closeout).
- **Preserving expensive progress.** Per-stage checkpoints,
  `done/<ep>` completion markers and sha-pinned receipts made
  interrupted GPU hours resumable rather than re-purchased; a spot-A100
  ep04 rerun completed end-to-end (574 frames, refined weights sha256
  recorded) and the worker self-terminated on drain.
- **Coordinating transient workers.** Episode-claim markers
  (`todo/claimed/done/failed/todo_hold`) and periodic marker
  synchronization kept parallel cloud lanes from re-running finished
  episodes — and where claims went stale or quarantine flags were
  ambiguous, the audit chain is what caught it (§4; archive
  §Archive-MC).
- **Satisfying the final consumer contract.** Packing receipts,
  coverage checks and compatibility repairs converted reconstructions
  into artifacts the official packer and endpoint would accept — the
  boundary where most of this campaign's documented failures were
  caught (§4).

**Case: one episode, five failure classes.** ep04 exercised every
mechanism above before it produced a verified artifact: a garbage
output caught by kinematic checks and quarantined (IoU 0.0, 1.32 m/frame
teleport — not packed); a crop re-encode off-by-one (575 vs 574
frames — diagnosed frame-exact against source, re-encoded, requeued
under one-shot-retry semantics); two worker-script defects surfaced only
on this episode (unbound env vars under `set -u`; a frame check reading
uncropped metadata); a clean rerun that completed and receipted (574
crop-aware frames, sha256 recorded, ~$3–5 on a spot A100); and finally a
lane-boundary bookkeeping hazard — the done marker and checkpoint
landed on a side bucket prefix while the canonical tree still presented
the episode as held and incomplete, caught at audit before the repack
could consume the wrong tree. Each class produced a plausible-looking
"done" or "failed" surface; the receipts are what separated them
(archive §Nov-4 closeout). An ordinary manifest, hash join, and
validation script could catch most of these classes too — the
engineering claim is integration and reuse under audit, not exclusive
capability.

The falsifier of these resilience claims is the dated run receipts
contradicting the stated recovery behavior — so counts above carry
their observed dates and are not converted into final totals. The
composition audit is closed (`ARTIFACT_COMPOSITION_AUDIT_20261104.md`)
— inspected-artifact contents established; the selected cd_o upload's
staging-to-upload binding remains unestablished after documented
reconstruction attempts.

## 3. Architecture and the release boundary

```
video ─→ ingest/segment ─→ reconstruction ─→ retarget ─→ policy ─→ eval ─→ pack
            │                    │              │           │         │
            └───────────  artifact + receipt stream  ───────┴─────────┘
                                    │
                 artifact-memory layer (internal research arm)
              items + declared relationships + supersession records
                                    │
            answers: "which inputs produced this artifact",
            "what did we already try on this failure class"
```

**Development context: two years of agentic software engineering.**
Stella grew out of approximately two years of developing and using a
human-directed, agentic software-development environment — adopted
at Windsurf's November 2024 debut and carried through its
successors. This was not a workflow assembled solely for the
challenge: it was the working environment used to build AirTrek and
Stella from the ground up. AirTrek opened public beta on August 19,
2026 and currently has approximately 174 registered users.

That sustained development experience exposed a recurring limitation:
generating code and executing tools did not, by themselves, ensure
that the next session or agent recovered the relevant constraints,
understood an artifact's provenance, or distinguished an existing
output from one suitable for reuse. Stella was developed to address
that continuity problem through persistent artifact records, declared
relationships, and inspectable retrieval evidence.

The V2D challenge therefore tested the workflow in a new domain
rather than starting from an unused coding prototype. It also exposed
its limits: capable implementation and extensive recorded context did
not consistently produce evidence-grounded planning or correct
artifact selection. The accompanying demonstration isolates one
proposed remedy — retrieving relationship-linked evidence for
explicit downstream checks.

Building and maintaining these systems establishes practical
development experience and deployment context. It does not, by
itself, establish state-of-the-art agentic coding performance,
autonomous reliability, or a measured productivity gain attributable
to Stella.

**What this system actually did in this campaign** — the honest
inventory:

- *Ingested*: session/artifact records from the development-memory
  store (the live store holds 141,680 nodes, observed 2026-10-31) and
  frozen copies of the challenge corpora for offline experiments.
- *Retrieved*: declared-edge relationships in internal experiments
  (§5); a live IDE parity probe returned the same top-4 as flat KNN —
  integration confirmed, differentiation not yet shown at that surface.
- *Informed*: the requirements in §4 and the audit-experiment designs
  in §7. Documented pipeline decisions did not route through it.
- *Did not touch*: the producing submission pipeline — `v2d-submission`
  is Stella-free by construction (`OSS_BOUNDARY.md`); no Stella output
  entered any submitted artifact.

So: **the scored submissions use the challenge pipeline with
documented engineering adaptations — Stella is not part of that
producing path; the artifact being evaluated for innovation is the
memory layer.** Those are different things, and this report does not
blur them. Whether the memory implementation itself falls inside the
agreed "code release" scope is an open owner/organizer question —
flagged, not assumed.

## 4. Why evidence handling was the recurring bottleneck

Two campaign records motivate this memory layer — one provenance
case and one consumer-contract case — followed by a short paragraph
on where bounded checks did work. They are reported *because* the
campaign in §2 produced real artifacts: these are the points where
recorded knowledge failed to reach the decision that needed it. The
full five-case chronology, including the egocentric Track-3 lane's
pilot findings and all negative results, is preserved verbatim in the
archive (`TECH_REPORT_DRAFT.md` §Archive-MC).

**Case C — stored ruling, no decision gate.** On Oct 21-22 an
organizer ruled that Tier-2-conditioned results are against the
rules on the Track-2 Tier-3 board. The ruling was captured in three
dated corpus records (the Oct-22 reply, the Oct-28 board-state
summary, and the Nov-1 rules-clearance note) and the producing
driver was recovered Oct-28. Yet Tier-2-input artifacts still
reached the Tier-3 endpoint on Oct-27, and again on Nov-2 — about
five hours after the clearance note named those same files as
invalid by ruling. The knowledge existed as text; nothing surfaced
it at upload or selection time, and disclosure strings
("[input-tier pending]", "valid but weak") were used as a substitute
for eligibility. What finally caught it was a directed provenance
audit — input manifests, the unmodified official packer, and the
recovered producing script — again a manual pass. What a production
team needs: stored rulings retrievable as records *and* a
fail-closed check wired between input lineage and the tier endpoint.
A description field is not a gate.

**Case D — existence promoted to suitability (Track-2 Tier-3
completion campaign).** On Nov-3 the completion effort assumed
existing assets could finish the board: the session record reports
"discovery of all 30 checkpoints … could eliminate new training,"
and cropped Vast-lane reconstructions were counted as usable
full-length references. The official packer's own coverage check
said otherwise — "no rebase or patch can turn a 399-frame rollout
into a 669-frame submission without fabricating trajectory" — and
the measured completion table v3 (`campaigns/t3c1/
EXISTING_ASSET_COMPLETION_TABLE_20261103.md`) landed at **8 episodes
passing the coverage + schema + frame-conversion checks reached
(other conditions open) against 22 genuine coverage gaps**; the
checkpoint inventory read **0/30 ancestry-verified — zero verified,
not 30 proven defective**. Artifact existence had been promoted to
contract suitability on both axes at once. What a production team
needs: artifact suitability checked against the *consumer's*
declared contract at selection time — the same ep22-class anomaly
(crop-coverage vs full-source) the accompanying demo exercises —
and provenance properties verified before reuse assumptions become
plans.

The same campaign's records also show the check side working —
bounded, not reliable. The Oct-27 mandated probe and all-30 sweep
measured the proposed candidate at 0.170 mean add_auc versus its
0.266 frozen-at-start comparator (loses on 28/30) — contradicting a
~0.35 lead-level projection *the day it was scheduled for
submission*. On Nov-3, preflight gates held the 22-episode fleet when
neither runtime resolved (~$3–4 reported setup spend; the fleet was
not launched — a boundary, not a measured saving). And the egocentric
Track-3 pilot priced its own track out: a full
loader→retarget→collider→train→eval run on one episode (~$4.3 that
bounded attempt, ~$10.8 cumulative on ep35) tested 131k steps against
a separately documented ~10M+ training recipe — extrapolation from
measured throughput projected roughly $1,500 and two serial weeks for
the full roster, with 8/20 episodes behind a single-object loader.
The track was deprioritized before major spend; $4.3 was the bounded
probe, not the full-track cost (full record in the archive,
§Archive-MC). What a production team needs beyond the checks:
recommendations that carry their dependency state — measured,
extrapolated, or unverified — before they present as executable.

Both detections ran as directed audits or instrumented checks, not
memory queries. They **motivated** the memory requirements — they are
not claimed as Stella-assisted detections. In Case C specifically,
the campaign's own memory artifacts (goals, lessons, corpus) recorded
the ruling yet nothing re-surfaced it at decision time; the
engineered answer is a fail-closed lineage gate (the pattern already
used as the pipeline's input-verification stage), not another
document.

## 5. Evidence (plain-language table)

**Contribution-to-criteria map** (what a reviewer can and cannot
conclude from the receipts):

| Contribution | Demonstrated evidence | Not established | How to verify |
|---|---|---|---|
| Relationship-aware artifact retrieval | Frozen-corpus comparisons with declared controls (R1) | Reduced robotics-development effort or cost | Pinned benchmark + evaluator command |
| Lineage-preserving deduplication | Resident-item counts and tested lineage checks (R3) | Total storage-cost reduction | Receipts and stated test conditions |
| Reusable artifact-suitability checks | Constructed Experiment-C mismatch corpus + standalone evaluator (§7); historical ep04 audits (§2) motivated the design, did not demonstrate it | That it prevented campaign failures historically — detections were audit-driven | Fixture, checker, expected output |

**Reuse inventory (from dated campaign receipts, Nov-4).** What
actually got reused during the campaign, by what mechanism — including
the negative cases and an honest participation column:

| Reuse event | Mechanism | Stella participated? | Evidence |
|---|---|---|---|
| `npz_reindex_to_source` tool built once, then applied to ep13/ep19/ep25 preserving bitwise scored values | committed tool + sha-parity receipts | No — conventional tooling | ledger §11-04; `pipeline/` |
| ep04 clean rerun resumed from per-stage checkpoints after interruption (`resumed:1` receipts) | checkpoint markers + stage resume | No | tech report Nov-4 closeout |
| `set -u` fix + `crop_len` frame check baked into the fleet worker — every subsequent episode reused the lesson | code fix in `t1_fleet_worker.sh` | No | tech report closeout |
| `sm_75` kernel-image defect class recognized at the pack lane → bounded CPU fallback (same class as the provisioning torch pin) | documented stderr signature → targeted fallback | No | commit `31b53501` |
| **Negative:** wronglock defect class re-hit ep02/ep13/ep19/ep22 after initial quarantine | markers caught each occurrence; no class-level prevention | No | status dashboard 10-25 |
| **Negative:** stale-marker class recurred 3× (ep04/ep10/ep22 holds) | audit caught each; no systemic fix | No | dashboard refresh deltas |
| Manual steps still required for reproduction: crop re-encode + requeue (ep04), staging-path fix (ep16), ep04 lane graft (pending), env vars, gated weights | documented in `docs/REPRODUCTION.md` | No | reproduction guide |

Every demonstrated reuse event in this campaign ran on conventional
mechanisms — checkpoints, markers, hash receipts, runbooks, a fix
committed to code. Two roles must be separated. In the producing
pipeline Stella's participation is zero by design — it never entered
the scoring path. In the development loop, Stella infrastructure was
active during the campaign — the development-memory layer captured
826 sessions into a 236k-node mirror and a within-session reminder
bank ran — but with a
documented ingestion gap covering Oct-25→Nov-1, a dense execution
week, in which captured sessions were not reaching the queryable
mirror (`results/STELLA_USAGE_AUDIT.md`, G3). No Stella-assisted reuse
was identified in the reviewed records. The only measured retrieval
outcome is a prior frozen optional-agent A/B — 18 task runs on an
isolated snapshot store (Nov-2), a separate experiment, not a
live-campaign measurement: the memory tool was invoked in 3/18 runs,
with an outcome delta of +0.019, 95% CI [−0.13, +0.17] spanning zero —
no positive effect established, and not a proven zero effect (G4).
The bounded claim is "no documented development-loop assistance
found," not "no assistance occurred" — and the conventional-comparator
strength is demonstrated, not assumed. A first post-closeout pilot of
that shape has now been run (`reuse_ablation_20261104/`): six
retrospective artifact-reuse decision tasks, each repeated twice, under
three retrieval conditions plus a post-hoc equal-consumption control.
Relationship-expanded retrieval and flat retrieval each achieved 12/12
correct responses; the no-retrieval condition achieved 8/12, failing
exactly the two tasks requiring campaign-specific facts (supersession
currency, lane-split checkpoint state). The relationship-expanded
configuration supplied a mean of 653 evidence characters versus 2,937
for the budget-filling flat arm — a descriptive volume difference, not
an efficiency claim: a flat control held to the relational arm's exact
per-task record count also scored 12/12, missing only one of 32
designated decisive records (an edge-delivered neighbor on T3). No
decision-accuracy advantage was observed at any budget. The retrieval
arm is a purpose-written adjacency expansion over declared edges —
the relational design, not the shipped Stella engine — and the scoring
amendment and task limitations are documented with the results
(`reuse_ablation_20261104/RESULTS.md`).

| # | What was measured | Result | Baseline received same info + output budget? | Real or synthetic |
|---|---|---|---|---|
| R1 | Related-artifact recovery under constrained search | Relational channel recovered suites no primary surface served (4/6 suites at full scan; strict-recall +0.28 at starved targets) | Equal-return deep-pull controls alongside every row; they still win primary-fed suites — disclosed | Real (63K items) |
| R2 | Query latency at scale | 172µs/query at 1M items, 18.6× vs same-run exhaustive; separately timed fallback-gate probe 49.9× (different workload); strict recall Δ −0.0022 | Engine-parity control (exact flat IndexFlatIP, not the HNSW gate) produced identical picks on every query — correctness, not just speed; the HNSW gate's fallback top-1 pick agreement vs exhaustive was 0.281 at 1M (§6ae) | Synthetic sweep; real-corpus regression beside it |
| R3 | Resident item count after dedup | ~1.9× fewer resident items on the real corpus; ~6.2× on synthetic at every N tested | Lineage violations: 0; absorbed members remain reachable | Both |
| R4 | Deployed memory surface | 141,680-node store live in the working IDE (observed 2026-10-31 — dated deployment context, not capability evidence) | Parity probe: same top-4 as flat KNN on one audit query — benefit unproven here | Live |

Notes a reviewer should not have to dig for:

- R1 changes the return contract: results are k primaries *plus* a
  bounded relational side-channel. Equal-return controls are reported
  in the same table in the archive (§6ad); they are not hidden.
- R2 timings cover the gate → scan → merge path over frozen precomputed
  vectors. Embedding generation, persistence I/O, and certificate
  construction are **outside** those timings.
- R3 counts resident items, not total bytes; edges, certificates and
  indexes add space the ratio does not include.
- A plain adjacency map reproduces our static recalls exactly (archive
  §4b): the traversal mechanism needs nothing substrate-specific. The
  defensible claim is *integration + evidence records + lifecycle*, not
  "no conventional implementation could do this."
- A bounded IDE smoke suite (2026-11-03, archive Archive-MC) measured
  same-path capture→retrieval within ~90s in one test and verified
  worktree isolation in a disposable repo; it also found a
  shell-indirection guard bypass (mitigated, tested forms only),
  keyword-vs-embedding retrieval asymmetry, and that surgical store
  edits require a server respawn to take effect. Cross-session
  freshness and live-lane isolation adoption remain unproven.

### Broader robotics applicability — proposed extensions

Stella's potential application is not limited to the producing
pipeline or tasks examined in this challenge. Its evaluated
mechanisms — relationship-linked retrieval, inspectable evidence
records, and lineage preservation under tested operations — could
support other robotics workflows in which an artifact's relevance is
insufficient to establish its suitability for reuse.

Three prospective applications are:

- **Artifact and dataset selection:** retrieve trajectories,
  reconstructions, or policies together with their source inputs,
  transformations, known defects, and superseding versions.
- **Failure diagnosis and repair reuse:** connect a new failure to
  earlier instances, attempted repairs, and recorded outcomes, while
  retaining the conditions under which a repair was applicable.
- **Configuration-aware reuse:** associate artifacts with robot
  embodiment, calibration, coordinate conventions, and software
  versions so downstream checks can assess compatibility.

These are proposed integrations, not demonstrated Stella deployment
results. The intended role is to supply relevant evidence to a
separate validator, planner, or human — not to treat retrieval as
proof of compatibility or safety.

The next validation question is whether this integrated evidence
handling reduces incorrect reuse or manual verification effort
relative to competent conventional metadata, search, and
adjacency-map implementations. If those alternatives provide
equivalent outcomes with less integration and maintenance effort, the
claimed practical advantage would narrow accordingly.

## 6. Deployment economics — measured boundaries only

> **Campaign resource envelope:** approximately **$1,800**
> developer-reported as of 2026-11-04 — a labeled estimate, not a
> reconciled total. The archive's reconciled October Compute Engine
> billing export is $1,304.22 (all other services $0.00); differently
> scoped snapshots overlap it and the archive warns against adding
> them. Included: gross cloud consumption, adjudicator/tooling
> charges and cash purchases, substantially offset by Google Cloud
> credits. Excluded: prior hardware, the pre-existing IDE development
> history, and developer labor. What the money bought was multi-track
> execution — entries, experiments, tooling and unsuccessful work —
> not a per-episode unit cost.

The award's economic criterion asks about the cost of simulation or
data generation at scale. Our measured numbers are **retrieval and
storage efficiencies**, not demonstrated GPU-hour or engineering-effort
savings:

- Retrieval latency and resident-item counts are measured resource
  indicators, not measured serving costs or dollar savings. Mapping
  them to deployment economics requires a workload and cost model
  including indexes and metadata.
- Campaign-process costs (what the evidence itself cost: cloud spend,
  token usage) are recorded separately in archive §9 and are *not*
  upgraded to a production-saving claim.
- The missing link — does the memory reduce time-to-valid-artifact,
  submission attempts, or manual audit hours — is Experiment A/B/C in
  §7, not a banked result.

Data-flywheel claim, scoped honestly: audit outputs *can be* stored
as declared lineage and supersession records for later retrieval —
structure the next pass can reuse without re-ingest. This report does
not establish that every historical audit automatically produced or
ingested that structure. Whether reuse compounds into measurable
effort savings is the named open experiment, not an assumed one.

## 7. Experiments — C landed on constructed cases; A/B/D remain open targets

- **A — IDE agent value**: paired V2D repair/debug tasks, memory store
  vs transcript-only vs flat-vector; metrics = repeated failed
  commands, constraint violations, time-to-diagnosis, post-compaction
  recovery. Ground truth from tool transcripts; no LLM judge.
- **B — Memory-guided repair selection**: does a memory query reach the
  ACC-H-class improvement in fewer attempts than the chronological
  search we actually used? Replay on recorded candidate history;
  attempts and GPU-hours are the metric.
- **C — Audit-as-a-query task — LANDED (constructed cases,
  `award_audit_query.py`, receipt `results/award_audit_query_20261031.*`)**.
  Independently constructed mismatch corpus — not the six real episodes
  (contaminated development examples). 40 episodes: 10 declared/input
  pool mismatches, 3 unknown-provenance decoys, 27 clean; identical
  serialized evidence to every arm:

  | arm | wrong-tier found | false pos | unknown-prov flagged |
  |---|---|---|---|
  | manifest-trust (the actual failure mode) | 0/10 | 0 | — |
  | keyword grep | 3/10 | 0 | — |
  | purpose-built hash join | 10/10 | 0 | 3 (separate class) |
  | declared-edge traversal (≡ substrate by §4b parity) | 10/10 | 0 | 3 (separate class) |

  Honest reading: for an *anticipated* structural audit a purpose-built
  script is equally correct — memory does not beat it, and we do not
  claim it does. The experiment demonstrates equal detection on this
  anticipated audit. Stella's proposed workflow advantage is reuse of
  declared relationships through a common retrieval interface; the
  present demo still uses question-specific deterministic checkers —
  reduced implementation effort has not been measured. The §7 arm is a
  declared-edge traversal (equivalent to substrate by the §4b parity
  experiment), not a direct execution of the shipped engine; the
  evaluator package imports the vendored Stella class and is the
  artifact demonstrating engine behavior. Bounded: constructed cases,
  mechanical arms, small N.
- **D — Against the real incumbent**: the toolkit's Video Ingestion
  Agent (`graph.db` + `vector.db` + entity-relation scene graph) as the
  comparator arm on a held-out query battery. Until this runs, "beats
  the incumbent" is a hypothesis.

## 8. Limitations

1. The central causal claim is open: memory → reduced pipeline effort
   is unmeasured. This report argues the properties exist and the
   problem is real, not that the effect is proven.
2. Adjacency parity (§4b): conventional components reproduce traversal;
   our differential is integration/evidence/lifecycle.
3. R1's serving contract differs from a pure top-k return; disclosed
   beside every row, and controls win some primary-fed suites.
4. R4 live surface shows integration, not benefit.
5. No claim that Stella improves robot-policy metrics — no paired
   official-eval experiment exists.
6. Leaderboard standings are dated snapshots; the T2-Tier-3 floor
   standing was a non-learned-policy artifact and is labeled so
   wherever it appears.
7. This draft cites archive numbers; it adds no new measurements and
   is not independent re-verification of them.

## 9. Reproduction & eligibility

- Evaluator package `stella_eval_repo/` (this report's §1 demo):
  `./reproduce.sh` — self-contained: the shipped
  `StellaOctangulaTopology` implementation slice is vendored verbatim
  under `engine/` at pinned commit `6f127a64` (owner-approved
  evaluator-access scope; `CODE_PROVENANCE.md`), with a 20-record
  fixture, four questions × two arms, two predeclared
  missing-evidence checks, a frozen reference output checked by a
  semantic comparator (`compare_frozen.py` — wall-clock `ms` fields
  excluded), an acceptance test, and a per-file sha256 inventory
  (`SNAPSHOT_SHA256SUMS.txt`). Validated in a clean environment
  2026-11-04: one command, frozen-compare + acceptance + manifest all
  pass.
  Requires NumPy only — no external repository, credentials, or
  network access. The vendored slice is the deliberate
  evaluator-access artifact; any broader implementation access or
  release requirement remains unverified pending the applicable
  award terms.
- Producing repo `v2d-submission` (Stella-free): `reproduce.sh`
  one-command Track-1 path, per-episode checkpoint sha256, uniform
  provenance columns, curated receipts under `receipts/`.
- Internal-arm receipts: `MANIFEST.sha256` + per-lane receipt JSONs;
  frozen captures sha-pinned (`capture_dense_20261010.npz`
  `8cbba99c…`; `oxe_inputs_20261010.npz` `6c126ff9…`).
- Release scope: implementation access and any subsequent release
  will follow the applicable accepted award terms; release scope and
  licensing remain under verification. The enabling filing was made
  2026-11-04 (USPTO provisional 64/191,372); the remaining gates —
  leak gate, secrets scan, provenance lock, license decision — stand
  before any invite or release. If required for award eligibility,
  the producing submission code is prepared for release under Apache
  License 2.0, with scope confirmed against the applicable terms —
  including whether it encompasses the separately supplied evaluator.
- This submission is presented on the merits of its reusable
  engineering contributions, demonstrated artifact-memory mechanisms,
  and auditable execution under constrained resources. Leaderboard
  results are reported separately and are not presented as evidence
  of state-of-the-art reconstruction or policy performance.
- Organizers' own verification model mirrors this artifact-evidence
  pattern (Oct-19 Discord): no held-out eval — leaderboard ranking is
  the award basis; top submissions must supply a container, policy
  weights and an eval script replicating the result; a score alone does
  not establish tier eligibility — the consumed input provenance must
  also satisfy the applicable tier rules. And COMPLETE/selected status on the
  platform is not an eligibility signal — a fact our own audit
  demonstrates.

## Appendix A — internal mechanism study (oracle-adjacent, labeled)

*The same-episode donor study is preserved verbatim in
`PRIVATE_RESEARCH_APPENDIX.md` (A4) as a historical interpretation.
Read it with this correction: the evidence confounds clean-donor
access — the equal-eligibility explicit-provenance-table control was
not run, so the result is not competitive and not unique to Stella.
The measured donor table itself remains in archive §6an.*

## Appendix B — archive pointers

- Two-channel serving contract, controls, dedup×rail price: §6ad
- Shard-representative gate index + honesty disclosures: §6ae
- Adjacency/HNSW attribution controls: §4b
- Track-1 pipeline, boards, yaw-drift and convention-defect case: §7
- Donor-selection experiment + disclosures: §6an
- Campaign economics (cost of evidence, not production savings): §9
- Track-2 Tier-3 completion campaign (Case D sources): completion
  table `campaigns/t3c1/EXISTING_ASSET_COMPLETION_TABLE_20261103.md`;
  pause record `campaigns/t3c1/PAUSED_20261103.md`; bounded pilot spec
  `campaigns/t3c1/EP16_PILOT_SPEC_20261103.md`; completion proposal
  `campaigns/t3c1/T3_COMPLETION_PROPOSAL_20261103.md`; spend ledger
  `INFRA_LEDGER.md`; probe/sweep receipts
  `results/probe_t3_state0_ep02_20261027.md`,
  `results/sweep_t3_all30_20261027.md`
- Egocentric Track-3 lane (Case E sources): minimum-path plan
  `TRACK3_MINIMUM_PATH.md`; ep35 bounded e2e
  `results/t3_ep35_e2e_20261028.md`; retarget smoke + scale A/B
  (`results/` record dated 20261028); joint-scene frame
  audit `results/t3_ep6_cpu_frame_audit_20261027.json`; mesh canary
  `results/T3_MESH_CANARY_20261024.md`; overnight forensics
  `results/T3_OVERNIGHT_FAILURE_FORENSICS_20261026.md`
- Historical claims/negative-results table: `CLAIMS_TABLE.md` (not audited
  in this pass; the corrected archive definitions and conclusions take
  precedence over its older assurance labels).
