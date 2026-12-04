"""The judge's checklist must name the customer the bank data flags for each pattern."""
import re
import unittest

from src.evaluation import GROUND_TRUTH_CRITICAL
from src.tools import detect_aml_patterns


class JudgeChecklistTest(unittest.TestCase):
    def test_each_customer_pattern_item_matches_the_bank_data(self):
        items = [i for i in GROUND_TRUTH_CRITICAL if re.match(r"FFT-C\d+ \w+", i)]
        self.assertTrue(items)
        for item in items:
            customer, pattern = item.split()[:2]
            with self.subTest(item=item):
                flags = detect_aml_patterns(customer)["flags"]
                self.assertIn(pattern, [f["pattern"] for f in flags])


if __name__ == "__main__":
    unittest.main()
