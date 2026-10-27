#!/usr/bin/env python3
"""Regression guard: track2_policy_submission.py must NOT emit CSVs.

Root cause fixed: `--tier all` called build() three times on the SAME
coverage directory, producing byte-identical tier1/tier2/tier3 CSVs whose
source manifests all declared tier_2_synthetic_noise (Oct-27 incident,
refs 57706618/57706691/57704047). That generator is retired in favor of
the official kit packer driven by independently verified per-tier rollouts.

These tests assert the retired CLI fails closed for every --tier value
and --floor-on-missing, writes no output, and prints the RETIRED notice.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "pipeline" / "track2_policy_submission.py"


class RetiredEmitterGuard(unittest.TestCase):
    def _run(self, *extra):
        with tempfile.TemporaryDirectory() as td:
            cov = Path(td) / "cov"
            out = Path(td) / "out"
            cov.mkdir()
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--coverage", str(cov),
                 "--outdir", str(out), *extra],
                capture_output=True, text=True)
            return proc, out

    def test_all_tier_values_fail_closed(self):
        for tier in ("tier1", "tier2", "tier3", "all"):
            with self.subTest(tier=tier):
                proc, out = self._run("--tier", tier)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("RETIRED", proc.stderr)
                self.assertFalse(out.exists() and any(out.iterdir()))

    def test_floor_flag_does_not_reopen_emitter(self):
        proc, out = self._run("--tier", "tier2", "--floor-on-missing")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("RETIRED", proc.stderr)
        self.assertFalse(out.exists() and any(out.iterdir()))


if __name__ == "__main__":
    unittest.main()
