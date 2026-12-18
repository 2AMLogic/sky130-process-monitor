"""Check the coverage claims in analog.md against the frozen row 4 records."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PEX = "sim/pex/records/2026-11-22-grade-extracted-frequencies-rows234-"


def graded_cells(path):
    """Corner-only {gradable: false} entries do not represent V/T points."""
    row = json.loads((ROOT / path).read_text(encoding="utf-8"))["row4"]
    return {key for key, cell in row["cells"].items()
            if "p99_abs_err_c" in cell}, row["cells_total"]


class TemperatureCoverage(unittest.TestCase):
    def test_report_counts_only_cells_with_temperature_results(self):
        report = " ".join((ROOT / "characterization/analog.md").read_text(
            encoding="utf-8").split())
        for label, path in (
            ("November 5 solve", "sim/solve/records/2026-11-05-rows1-4.json"),
            ("November 22 schematic", PEX + "schematic.json"),
            ("November 22 extracted", PEX + "extracted.json"),
        ):
            with self.subTest(record=path):
                cells, total = graded_cells(path)
                self.assertTrue(cells)
                self.assertIn(f"{label} | {len(cells)}/{total} |", report)


if __name__ == "__main__":
    unittest.main()
