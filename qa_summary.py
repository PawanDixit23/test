"""Print a QA test summary. Run: python qa_summary.py 3 1 2  or  python qa_summary.py --test"""

import argparse
import sys
import unittest


def summary(passed: int, failed: int, skipped: int = 0) -> str:
    """Compute the pass rate using only tests that ran."""
    if any(type(n) is not int or n < 0 for n in (passed, failed, skipped)):
        raise ValueError("Test counts must be non-negative integers")
    executed = passed + failed
    rate = f"{passed / executed:.1%}" if executed else "N/A"
    return (
        f"{executed + skipped} total | {passed} passed | {failed} failed | "
        f"{skipped} skipped | Pass rate: {rate}"
    )


class SummaryTests(unittest.TestCase):
    def test_skips_not_in_pass_rate(self):
        self.assertEqual(summary(3, 1, 2), "6 total | 3 passed | 1 failed | 2 skipped | Pass rate: 75.0%")

    def test_no_executions(self):
        self.assertTrue(summary(0, 0, 5).endswith("Pass rate: N/A"))

    def test_invalid_counts(self):
        for value in (-1, 2.5, True):
            with self.assertRaises(ValueError):
                summary(value, 0, 0)

    def test_all_passed(self):
        self.assertTrue(summary(5, 0, 0).endswith("Pass rate: 100.0%"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        unittest.main(argv=[sys.argv[0]])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("passed", type=int)
    parser.add_argument("failed", type=int)
    parser.add_argument("skipped", type=int, nargs="?", default=0)
    args = parser.parse_args()
    try:
        print(summary(args.passed, args.failed, args.skipped))
    except ValueError as error:
        parser.error(str(error))
