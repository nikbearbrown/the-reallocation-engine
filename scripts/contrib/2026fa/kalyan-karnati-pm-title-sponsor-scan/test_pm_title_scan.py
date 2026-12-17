"""Unit tests for pm_title_scan.py. Standard library only; no data files, no network.

Run: python -m unittest discover -s scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan -v
"""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_title_scan import classify_lane, health_keyword_match, is_pm_title, titles


class HealthKeywordTest(unittest.TestCase):
    def test_mediamath_not_health_v2(self):
        self.assertFalse(health_keyword_match("MEDIAMATH INC", "v2"))

    def test_mediamath_matches_v1_defect(self):
        # Documents the run-1 defect v2 fixes: "med" inside "media".
        self.assertTrue(health_keyword_match("MEDIAMATH INC", "v1"))

    def test_cohere_health_is_health(self):
        self.assertTrue(health_keyword_match("COHERE HEALTH INC", "v1"))
        self.assertTrue(health_keyword_match("COHERE HEALTH INC", "v2"))

    def test_mediamath_not_health_v3(self):
        self.assertFalse(health_keyword_match("MEDIAMATH INC", "v3"))

    def test_nimble_rx_health_v3(self):
        self.assertTrue(health_keyword_match("NIMBLE RX INC", "v3"))
        self.assertFalse(health_keyword_match("NIMBLE RX INC", "v2"))

    def test_borderx_not_health_v3(self):
        # "rx" inside a word (the v1 BORDERX false positive) must not match \brx\b.
        self.assertFalse(health_keyword_match("BORDERX LAB INC", "v3"))

    def test_medical_word_matches_v2(self):
        self.assertTrue(health_keyword_match("SIRONA MEDICAL INC", "v2"))


class ClassifyLaneTest(unittest.TestCase):
    def test_mediamath_out_of_scope_v2(self):
        self.assertIsNone(classify_lane("Other", "MEDIAMATH INC", "mediamath.com", "v2"))

    def test_cohere_keyword_lane_v2(self):
        self.assertEqual(classify_lane("Other Technology", "COHERE HEALTH INC", "cohere-health.com", "v2"),
                         ("keyword-health", "model-inference"))

    def test_form_d_health_group_is_record(self):
        self.assertEqual(classify_lane("Biotechnology", "ANY CO", "", "v2"), ("form-d-health", "record"))

    def test_keyword_outside_keyword_groups_is_out_of_scope(self):
        self.assertIsNone(classify_lane("Banking & Financial Services", "ACME HEALTH INC", "", "v2"))


class PmTitleTest(unittest.TestCase):
    def test_associate_product_manager_v2(self):
        self.assertTrue(is_pm_title("Associate Product Manager", "v2"))

    def test_head_of_product_v2(self):
        self.assertTrue(is_pm_title("Head of Product, Auto", "v2"))

    def test_head_of_product_not_v1(self):
        self.assertFalse(is_pm_title("Head of Product, Auto", "v1"))

    def test_software_engineer_not_pm(self):
        self.assertFalse(is_pm_title("Software Engineer", "v2"))
        self.assertFalse(is_pm_title("Software Engineer", "v1"))


class TitlesTest(unittest.TestCase):
    def test_parses_list_literal(self):
        self.assertEqual(titles("['Product Manager', ' Data Scientist ']"), ["Product Manager", "Data Scientist"])

    def test_empty_and_unparseable(self):
        self.assertEqual(titles(""), [])
        self.assertEqual(titles("Product Manager"), ["Product Manager"])


if __name__ == "__main__":
    unittest.main()
