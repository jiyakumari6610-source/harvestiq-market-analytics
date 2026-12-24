import csv
import tempfile
import unittest
from pathlib import Path

from src.normalize_quantity_privacy import audit_privacy, clean_sample, write_csv


class SampleTest(unittest.TestCase):
    def test_quantity_conversion_and_private_columns(self):
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / "sample.csv"
            with source.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream).writerows([
                    ["QTY", "UNIT", "PARTY_CODE", "PARTY_NAME", "MOBILE", "VILLAGE"],
                    ["10", "Bags", "f001", "Fixture Farmer", "0000000000", "Fixture Village"],
                    ["3", "Qtl", "F001", "Fixture Farmer", "0000000000", "Fixture Village"],
                    ["2", "Qtl", "", "", "", ""],
                    ["1", "Crates", "F002", "", "", ""],
                ])
            clean, exceptions, units, private, _ = clean_sample(source)
            self.assertEqual(clean, [(1, "F001", "5", "Qtl"), (2, "F001", "3", "Qtl")])
            self.assertEqual(exceptions, [(3, "missing_or_invalid_party_code"), (4, "unsupported_unit")])
            self.assertEqual(units, {"bags": 1, "qtl": 1})
            output = Path(work) / "out.csv"
            write_csv(output, ("source_row", "party_code", "quantity_qtl", "quantity_unit"), clean)
            self.assertEqual(audit_privacy([output], private), 0)
            output.write_text("Fixture Farmer", encoding="utf-8")
            self.assertEqual(audit_privacy([output], private), 1)


if __name__ == "__main__":
    unittest.main()
