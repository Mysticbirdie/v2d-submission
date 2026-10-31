#!/usr/bin/env python3
"""Guard the curated 2026-10-31 evidence receipts.

These tests do not rerun the measurements. They verify the shipped summary
retains the load-bearing facts: Tier-2 storage completeness is separated from
eligibility, the six wrong-tier inputs are visible, the official packer
failure is preserved, and ep18's completed variant is not upgraded into a
recipe pass or submission candidate.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPTS = ROOT / "receipts" / "20261031"


def load(name):
    return json.loads((RECEIPTS / name).read_text())


class Tier2Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("tier2_evidence_summary.json")

    def test_full_output_inventory_but_not_eligibility(self):
        audit = self.data["independent_audit"]
        self.assertEqual(audit["episodes_expected"], 30)
        self.assertEqual(audit["episodes_with_basic_integrity_and_recorded_coverage"], 30)
        self.assertEqual(len(self.data["episode_output_sha256"]), 30)
        caveats = " ".join(audit["caveats"])
        self.assertIn("diagnostic_only=true", caveats)
        self.assertIn("submission_eligibility_verified=false", caveats)

    def test_packer_failure_is_explicit(self):
        packer = self.data["official_packer_result"]
        self.assertEqual(packer["exit_code"], 1)
        self.assertFalse(packer["artifact_written"])
        self.assertEqual(packer["rejected_episodes"], [6, 7, 12, 13, 28, 29])

    def test_wrong_tier_episodes_are_visible(self):
        origin = self.data["input_origin"]
        self.assertEqual(origin["tier1_matching_episodes"], [6, 7, 12, 13, 28, 29])
        self.assertEqual(len(origin["tier2_matching_episodes"]), 24)
        self.assertEqual(origin["neither"], [])


class Ep18Variant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("ep18_variant_summary.json")

    def test_failed_variant_stays_failed(self):
        metrics = self.data["prescribed_world0_metrics"]
        self.assertLess(metrics["sustained_pelvis_fall_frame"], metrics["stability_guard_frame"])
        self.assertGreater(metrics["object_position_mean_m"], 0.413)
        self.assertFalse(self.data["verdict"]["submission_ready"])

    def test_configuration_deviation_is_preserved(self):
        deviations = " ".join(self.data["configuration_comparison"]["deviations_from_selected_recipe"])
        self.assertIn("immediate first-frame reset probability recorded as 0", deviations)
        self.assertIn("reset_voc_scale recorded as 0", deviations)
        self.assertIn("nine-stage curriculum", deviations)

    def test_object_lineage_is_bounded(self):
        lineage = self.data["object_lineage_check"]
        self.assertTrue(lineage["full_unique_frame_index"])
        self.assertEqual(lineage["frames"], 858)
        self.assertFalse(lineage["eligibility_certified"])
        self.assertIn("does not prove human-stream origin", lineage["scope"])


class AuditScorecard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("audit_scorecard.json")

    def test_counts_are_internally_consistent(self):
        counts = self.data["counts"]
        entries = self.data["entries"]
        self.assertEqual(counts["entries"], len(entries))
        by_class = {"system_catch": 0, "human_catch": 0, "resource_note": 0}
        for entry in entries:
            self.assertIn(entry["class"], by_class)
            by_class[entry["class"]] += 1
        self.assertEqual(counts["system_catches"], by_class["system_catch"])
        self.assertEqual(counts["human_caught_misses"], by_class["human_catch"])
        self.assertEqual(counts["resource_notes"], by_class["resource_note"])

    def test_misses_cannot_be_laundered_to_zero(self):
        human_misses = [
            e for e in self.data["entries"]
            if e["class"] == "human_catch" and e.get("missed_by")
        ]
        self.assertGreater(len(human_misses), 0)

    def test_limitations_block_overclaiming(self):
        limitations = " ".join(self.data["limitations"])
        self.assertIn("not a counterfactual measurement", limitations)
        self.assertIn("does not certify", limitations)


class ReceiptSurface(unittest.TestCase):
    def test_curated_files_are_present_and_json(self):
        for name in (
            "tier2_evidence_summary.json",
            "ep18_variant_summary.json",
            "review_index.json",
            "audit_scorecard.json",
        ):
            data = load(name)
            self.assertTrue(data["schema"].startswith("v2d.curated"))

    def test_review_index_is_metadata_only(self):
        review = load("review_index.json")
        self.assertEqual(review["responses"], 13)
        self.assertEqual(review["independent_reviewers"], 12)
        self.assertIn("raw prompts", review["not_included"])
        self.assertIn("private governance and unrelated internal material", review["not_included"])


if __name__ == "__main__":
    unittest.main()
