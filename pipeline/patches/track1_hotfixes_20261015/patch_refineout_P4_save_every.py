#!/usr/bin/env python3
"""P4 — expose save_every on mhr_opt_refineout (spot-resume enabler).

mhr_opt_refineout already checkpoints to --postopt-checkpoint (wired by
run_inference to <ep>/inference/refinement_checkpoint.pth) and resumes via
_load_checkpoint, but cfg.save_every is hardcoded at 500 — with the 300-step
default the ONLY save is the final one, so a preempted/crashed stage-07 loses
all steps. This patch adds --save-every with env fallback
MHR_POSTOPT_SAVE_EVERY so spot runners can checkpoint every N steps.

Two edits, both string-anchored:
  1. parser: + add_argument("--save-every", env-fallback default)
  2. cfg build: + save_every=args.save_every

Idempotent: skips if already applied. Takes a .pre_p4_patch backup.

Usage:
  python patch_refineout_P4_save_every.py /path/to/mhr_opt_refineout.py
"""
import hashlib
import shutil
import sys
from pathlib import Path

ARG_ANCHOR = '    parser.add_argument("--diagnostics-every", type=int, default=500)'
ARG_NEW = (
    ARG_ANCHOR
    + '\n    parser.add_argument("--save-every", type=int,'
    ' default=int(os.environ.get("MHR_POSTOPT_SAVE_EVERY", "500")))'
)

CFG_ANCHOR = "diagnostics_every=args.diagnostics_every, checkpoint_path=args.postopt_checkpoint"
CFG_NEW = (
    "diagnostics_every=args.diagnostics_every, save_every=args.save_every,"
    " checkpoint_path=args.postopt_checkpoint"
)


def main() -> int:
    path = Path(sys.argv[1])
    text = path.read_text()
    sha_before = hashlib.sha256(text.encode()).hexdigest()[:12]

    if 'save_every=args.save_every' in text:
        print(f"ALREADY_APPLIED sha={sha_before}")
        return 0
    if '"--save-every"' in text:
        print("PARTIAL_STATE arg present but cfg missing — aborting")
        return 2
    if text.count(ARG_ANCHOR) != 1:
        print(f"ARG_ANCHOR x{text.count(ARG_ANCHOR)} — aborting")
        return 2
    if text.count(CFG_ANCHOR) != 1:
        print(f"CFG_ANCHOR x{text.count(CFG_ANCHOR)} — aborting")
        return 2

    backup = path.with_suffix(path.suffix + ".pre_p4_patch")
    if not backup.exists():
        shutil.copy2(path, backup)

    text = text.replace(ARG_ANCHOR, ARG_NEW, 1)
    text = text.replace(CFG_ANCHOR, CFG_NEW, 1)
    path.write_text(text)

    sha_after = hashlib.sha256(text.encode()).hexdigest()[:12]
    print(f"PATCHED sha_before={sha_before} sha_after={sha_after} backup={backup}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
