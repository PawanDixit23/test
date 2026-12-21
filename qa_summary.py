"""Print a QA test summary. Run: python qa_summary.py 3 1 2 [--json]  or  python qa_summary.py --test"""

import argparse
import json
import sys
import unittest


def summary(passed: int, failed: int, skipped: int = 0, *, as_json: bool = False) -> str:
    """Compute the pass rate using only tests that ran."""
    if any(type(n) is not int or n < 0 for n in (passed, failed, skipped)):
        raise ValueError("Test counts must be non-negative integers")
    executed = passed + failed
    percent = round(passed / executed * 100, 1) if executed else None
    if as_json:
        return json.dumps({
            "total": executed + skipped,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_rate_percent": percent,
        })
    rate = f"{percent:.1f}%" if percent is not None else "N/A"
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

    def test_json_counts_and_rate(self):
        report = json.loads(summary(2, 1, 4, as_json=True))
        self.assertEqual(report, {
            "total": 7, "passed": 2, "failed": 1, "skipped": 4,
            "pass_rate_percent": 66.7,
        })

    def test_json_no_executions(self):
        self.assertIsNone(json.loads(summary(0, 0, 3, as_json=True))["pass_rate_percent"])

    def test_json_zero_passed(self):
        self.assertEqual(json.loads(summary(0, 2, as_json=True))["pass_rate_percent"], 0.0)

    def test_all_passed(self):
        self.assertTrue(summary(5, 0, 0).endswith("Pass rate: 100.0%"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        unittest.main(argv=[sys.argv[0]])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("passed", type=int)
    parser.add_argument("failed", type=int)
    parser.add_argument("skipped", type=int, nargs="?", default=0)
    parser.add_argument("--json", action="store_true", help="Emit JSON; rate is null if no tests ran")
    args = parser.parse_args()
    try:
        print(summary(args.passed, args.failed, args.skipped, as_json=args.json))
    except ValueError as error:
        parser.error(str(error))
