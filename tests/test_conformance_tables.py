"""Run the conformance table checker and the plan section 8 reference example."""
import json
import sys
import unittest
from pathlib import Path

TABLES = Path(__file__).resolve().parents[1] / "conformance" / "tables"
sys.path.insert(0, str(TABLES))
import check_tables


class ConformanceTables(unittest.TestCase):
    def test_tables_validate(self):
        errors, counts = check_tables.check_all(TABLES)
        self.assertEqual(errors, [])
        self.assertEqual(counts, {"110A": 11, "110B": 25, "110D": 80})

    def test_600l_reference_example(self):
        # one hour of 600 bps at BER 1e-5: 2,160,000 bits, 21 errors or fewer
        row = next(r for r in json.loads((TABLES / "110B.json").read_text())["rows"]
                   if r["id"] == "110B-600L-2f-2ms-1hz")
        self.assertEqual(row["max_ber"], 1.0e-5)
        bits, errors = check_tables.max_errors(row["rate_bps"], 3600, row["max_ber"])
        self.assertEqual((bits, errors), (2160000, 21))
        self.assertEqual((row["min_duration_s"], row["min_bits"], row["max_errors_at_min_bits"]),
                         (3600, 2160000, 21))

    def test_checker_rejects_bad_row(self):
        row = json.loads((TABLES / "110A.json").read_text())["rows"][0]
        row["kind"] = "bogus"
        errs = []
        check_tables.check_row(row, "110A", errs)
        self.assertTrue(errs)


if __name__ == "__main__":
    unittest.main()
