# Award eligibility & delivery checklist — 2026-11-04 (prepared, not executed)

Prepared for owner approval. **Nothing below has been executed** — no
invitations sent, no repository shared, no code released, no external
handoff performed. Each item names its current state and the gate
holding it.

## 1. Eligibility — what we're claiming

| Requirement (published) | State | Evidence |
|---|---|---|
| Valid final submission | **Met** — final per-board selections owner-confirmed on UI Nov-4 | `FINAL_SELECTIONS_20261104.md` refs 57526835 / 57961510 / 57281958/962/967 |
| Technical report | **Met** (draft complete) | `TECH_REPORT_DRAFT.md` + this report |
| Code-release commitment | **Prepared, not executed** — release scope requires clarification (§3) | award report §9 |
| Submission-associated commit | `v2d-submission@102f16e` stamps probe3 rows; older selected artifacts predate per-file commit locking — producing chains resolve via ledger/receipts | `FINAL_SELECTIONS` §delivery |

**Unresolved category questions (stated, not hidden):**
- T3 `learned30_v3` eligibility unresolved — disclosed human-input
  lineage; organizers' adverse ruling covered a different artifact
  class.
- T2 Oct-31 input-lineage finding (six episodes hash to released
  Tier-1 inputs under Tier-2 manifests) — stands as documented finding
  on those artifacts; tier acceptance not established.
- ep22 / vast.ai-11 source provenance — flagged unresolved in ledger;
  selection ≠ category approval.
- Selected cd_o staging-to-upload binding unestablished (audit §5a).

## 2. Organizer delivery requirements — confirm

- [ ] **Deadline check**: confirm whether any report/code-delivery
  deadlines remain post-freeze (challenge page / organizer comms) —
  *action: owner to check official channel; nothing on file.*
- [ ] **Delivery format**: confirm whether organizers want the
  submission repo invited vs an artifact bundle vs the dedicated
  reproduction container (open obligation — not yet built).
- [ ] **Evaluator handoff**: `stella_eval_repo/` package is
  prepared and clean-env validated (README contract: one command,
  FROZEN-COMPARE + ACCEPTANCE + manifest all pass). Handoff pending
  owner approval.

## 3. Release scope — clarification needed before anything ships

**Known discrepancy to resolve with organizers/counsel:**
- Challenge page references a "**research license**" for submissions.
- FAQ says winning submissions will be asked to release under
  "**Apache 2.0**".
- These are not obviously the same obligation — they may apply to
  different artifacts or stages. **Do not assume scope.**

**Release-scope questions to put to organizers/counsel:**
1. Which license applies to which artifact — submission code vs the
   separately supplied Stella evaluator?
2. Does the release obligation cover only producing-submission code,
   or any implementation used in development?
3. Is the vendored `engine/` slice (already owner-approved at
   evaluator-access scope, commit `6f127a64`) sufficient, or is a
   broader engine release required?

**Standing decision:** if required for award eligibility, producing
submission code is prepared for release under Apache License 2.0 —
*scope confirmed against applicable terms before any release.*
The evaluator slice stays at its approved access scope unless the
clarified terms require more.

## 4. Pre-share gates — status

| Gate | State |
|---|---|
| Secrets scan | run before any invite; V2D paths carry bucket URIs (sanitized in evaluator fixture only) — needs a repo-wide pass at share time |
| Data-leak check | participant/video-data content must not ship — verify repo contains only code+docs+sanitized fixtures |
| Third-party licenses | `THIRD_PARTY_NOTICES.md` exists in evaluator pkg; repo-level check needed pre-invite |
| Provenance lock | receipts/manifests preserved; audit docs current |
| License decision | blocked on §3 clarification |

## 4b. Independent-verifier protocol (bounded external review)

Scope offered to a non-contributing reviewer once the §4 gates pass —
the frozen evaluator package, not the whole campaign:

**Pinned review revisions (owner-approved pin strategy 2026-11-04 —
no merge, default branch unchanged):**

- **Submission repository**: branch `v2d-challenge`, **fixed pin** at
  `2469316accd29bcfafccb4497c24ee02e37f2c7e` — the selected review
  revision incorporating the requested fixes. Chosen once; does not
  follow the branch head. Later commits (e.g. checklist updates) land
  above the pin and are identified separately at share time.
- **Evaluator package** (a *separate artifact*, not part of the repo):
  frozen archive `stella_eval_repo_20261104.tar.gz` —
  **archive SHA-256**
  `e639a97b19226f6a7473d0eaf48ac721e66e7ae7e3bb5c7491847e9275f31a27`
  (identifies the exact file sent). Inside it, **stable-content
  identity** `1757fd7ed99a9263cc04a3127198ecb47ae500f5668e4933d6ff9c261a39f1d0`
  = SHA-256 of `SNAPSHOT_SHA256SUMS.txt`, covering the 21 listed
  stable files. Verify the manifest hash, then verify all listed file
  hashes. Generated outputs are checked separately by the semantic
  comparator; unlisted files and archive bytes are not covered.
  Extraction-verified 2026-11-04 (fresh dir, clean venv: manifest
  all-OK, FROZEN-COMPARE PASS, ACCEPTANCE PASS) — see
  `~/Desktop/stella_eval_repo_ARCHIVE_VERIFICATION_20261104.txt`.
- The two are **distinct deliverables**: the repo pin covers the
  campaign record/docs; the package hash covers the standalone
  evaluator. Do not describe one as containing the other.

- [ ] Hand over the exact frozen package + its hash + written
  instructions (README `./reproduce.sh`).
- [ ] Reviewer runs it in **their own** clean environment — no
  coaching through undocumented steps.
- [ ] Reviewer preserves: terminal log, output files, environment
  details, elapsed setup time, every question/intervention.
- [ ] Reviewer inspects at least one evidence→verdict example, not
  just the PASS line.
- [ ] If they get stuck: record the failure *before* helping; any
  corrected rerun identifies the changed version.
- [ ] Disclosure: relationship to author, contribution status, any
  financial interest — reported as "external reproduction by a
  non-contributing reviewer," not independent certification.

**Strongest falsifier of the usability claim:** they cannot reproduce
the advertised behavior without undocumented assistance.

Suggested short-report shape: package/version tested; contribution
disclosure; what was obtained vs. stated; assistance/modifications
required; what was inspected and confirmed; scope disclaimer (covers
evaluator execution + stated demo outputs — not robotics performance,
novelty, or production readiness).

## 5. Prepared actions awaiting owner approval

**⚠ Reviewer-revision gap (found 2026-11-04, external review):**
the reviewer-facing material is on branch `v2d-challenge`
(head `930de9e+`), while `main` sits at `b379fd4` — the repo's
default landing page shows the **older** state. Before sharing:
either (a) merge approved changes into `main`, or (b) hand the
reviewer the pinned revision `v2d-challenge@<current head>`.
**Decision required — no merge executed** (standing rule: v2d files
commit on `v2d-challenge`; main-branch policy for this repo is an
owner call).

- [ ] **Choose review-revision strategy**: merge to `main` OR pin
  `v2d-challenge` head for the reviewer (both valid per reviewer)
- [ ] Repository invitation to `Nvidia-V2D-Challenge` (target
  identified — **not sent**)
- [ ] Evaluator package handoff (validated, ready — **not sent**)
- [ ] Clarification request to organizers on release-scope questions §3
- [ ] Reproduction-container build decision (open obligation —
  separate scope from the lightweight evaluator)
