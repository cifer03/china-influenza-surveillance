"""Data-free checks using deterministic arrays and temporary files."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from src.peaks import build
from src.boot import fit, harmonic


class Methods(unittest.TestCase):
    def test_peak_week_assignment(self):
        # ISO week 2020-W27 spans June and July.
        frame = pd.DataFrame({
            "week": range(202024, 202031), "region": "North",
            "tested": 100, "positive": 10, "H1": 10, "H3": 0,
            "B": 0, "residual": 0,
        })
        args = (frame, 3, 10, 5, [6, 7, 8], 7, [], "test")
        _, thursday = build(*args)
        _, monday = build(*args, day=0)
        self.assertEqual(thursday.loc[3, "block"], 2020)
        self.assertEqual(monday.loc[3, "block"], 2019)
        pd.testing.assert_frame_equal(thursday, build(*args, day=3)[1])

    def test_harmonics(self):
        design = harmonic(36)
        self.assertEqual(design.shape, (36, 6))
        self.assertEqual(np.linalg.matrix_rank(design), 6)
        np.testing.assert_allclose(design[:12, 2:], design[12:24, 2:], atol=1e-12)

    def test_residual_correlation(self):
        d = harmonic(36)
        x = np.cos(np.arange(36) * 0.8)
        for sign in [1, -1]:
            y = d @ np.arange(6) + sign * x
            self.assertAlmostEqual(fit(d, np.column_stack([x, y])), sign)

    def test_reject_modified_input(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "panel.csv").write_text("unexpected version")
            result = subprocess.run(
                [sys.executable, str(root / "run.py"), tmp, "--check-only"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Unexpected input version", result.stderr)


if __name__ == "__main__":
    unittest.main()
