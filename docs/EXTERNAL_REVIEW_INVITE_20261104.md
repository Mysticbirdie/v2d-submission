# DRAFT — external review invitation (NOT SENT — send only after §4
# sharing checks pass and owner approves; fill bracketed fields)

Hi [name] — thanks for being willing to look at this. I'm preparing a
submission for a robotics-challenge innovation award, and the most
useful thing you could do is a small, bounded review: **can someone
who didn't build this package follow its instructions and confirm the
outputs support its stated demonstration claims?**

## What you're getting

- A frozen evaluator package in a private repo I'll invite you to:
  `github.com/Mysticbirdie/v2dvalidation`, pinned at commit
  `85af6edb43dec712a4fb4e5d381871317c50ccfd`. It's a self-contained
  demo (Python + NumPy only) of a memory system's artifact-suitability
  retrieval: four reuse questions, controls on/off, two
  missing-evidence checks. A deterministic checker — not the memory
  system — emits accept / reject / unknown verdicts.
- Package stable-content identity: SHA-256 of
  `SNAPSHOT_SHA256SUMS.txt` =
  `1757fd7ed99a9263cc04a3127198ecb47ae500f5668e4933d6ff9c261a39f1d0`
  — after cloning, `shasum -a 256 -c SNAPSHOT_SHA256SUMS.txt` verifies
  all 21 listed files.
- (If I also send repo access for campaign context: repo
  `v2d-submission`, branch `v2d-challenge`, pinned commit
  `2469316accd29bcfafccb4497c24ee02e37f2c7e` — the selected review
  revision. The repo and the evaluator package are *separate
  deliverables*; the package does not depend on the repo.)

## What to do

1. Use your own clean environment (fresh clone, your own Python/venv —
   NumPy is the only dependency; `reproduce.sh` installs it if
   missing).
2. `git clone <repo>`, check out the pinned commit, then run
   `./reproduce.sh` from the package root.
3. Then inspect **one evidence→verdict example** in the output — not
   just the PASS lines. Pick a query and check whether the retrieved
   evidence supports the checker's verdict as described in the README.
4. Record everything: terminal log, environment details, setup time,
   every question you had, every place you got stuck.
5. **If you get stuck, write down the failure before asking me.**
   The first unaided attempt is the result that matters — preserve it
   even if it fails. If we fix anything, note the changed version.

## What I'd like back

A short report covering:

- Package/version tested, your environment, elapsed setup time.
- Your relationship to me and whether you contributed to this project
  (you haven't — but say so; also note any financial interest — there
  is none expected).
- What ran, what failed, what required help, and what you inspected.
- Whether the one evidence→verdict example you looked at supports its
  stated claim.

Please scope it honestly: this review covers whether the package runs
and its stated demo outputs reproduce. It does **not** establish
robotics performance, novelty, or production readiness — and it
should be labeled "external reproduction by a non-contributing
reviewer," not independent certification.

## What this isn't

- Not a test of you — unclear instructions or missing steps are
  package defects, and reporting them is the valuable part.
- Not a request to review the whole robotics campaign — just this
  bounded evaluator.

If anything's unclear before you start, ask and I'll add it to the
docs — but once you run it, try to get as far as you can on the
written instructions alone.
