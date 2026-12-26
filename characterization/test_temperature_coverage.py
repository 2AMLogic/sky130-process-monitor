"""Check the coverage claims in analog.md against the frozen row 4 records."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
RECORDS = (
    "sim/solve/records/2026-11-05-rows1-4.json",
    "sim/pex/records/2026-11-22-grade-extracted-frequencies-rows234-schematic.json",
    "sim/pex/records/2026-11-22-grade-extracted-frequencies-rows234-extracted.json",
    "sim/pex/records/2026-12-23-grade-extracted-frequencies-rows234-schematic.json",
    "sim/pex/records/2026-12-23-grade-extracted-frequencies-rows234-extracted.json",
)


def graded_cells(path):
    """Corner-only {gradable: false} entries do not represent V/T points."""
    row = json.loads((ROOT / path).read_text(encoding="utf-8"))["row4"]
    return (
        {key for key, cell in row["cells"].items() if "p99_abs_err_c" in cell},
        row["cells_total"],
        row["cells_graded"],
    )


class TemperatureCoverage(unittest.TestCase):
    def test_report_counts_only_cells_with_temperature_results(self):
        report = " ".join(
            (ROOT / "characterization/analog.md").read_text(encoding="utf-8").split()
        )
        for path in RECORDS:
            with self.subTest(record=path):
                cells, total, stored = graded_cells(path)
                self.assertTrue(cells)
                self.assertIn(f"`{path}`", report)
                self.assertIn(f"**{len(cells)} of {total}** | {stored} |", report)


if __name__ == "__main__":
    unittest.main()
