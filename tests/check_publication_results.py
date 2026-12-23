"""Verify a completed analysis against the 13 frozen publication CSVs.

Run after all_sites_analysis.py. Numeric tolerance permits floating-point
serialization differences, not changed counts, column names or row order.
"""
import argparse
from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SITES = ("meadow", "field", "forest")
CSV_FILES = ("features.csv", "summary.csv", "nearest_neighbour.csv", "ripley_L.csv")
PNG_FILES = ("detection_check.png", "area_histogram.png", "kde_intensity.png")
RTOL = 1e-10
ATOL = 1e-12


def check(results: Path, reference: Path) -> None:
    """Check all expected tables and ensure all ten PNGs are readable."""
    csv_paths = [Path("site_comparison.csv")] + [
        Path(site) / name for site in SITES for name in CSV_FILES
    ]
    png_paths = [Path("ripley_L_all_sites.png")] + [
        Path(site) / name for site in SITES for name in PNG_FILES
    ]
    for path in csv_paths:
        expected = pd.read_csv(reference / path)
        actual = pd.read_csv(results / path)
        pd.testing.assert_frame_equal(
            actual, expected, check_exact=False, rtol=RTOL, atol=ATOL,
            obj=str(path),
        )
        print(f"PASS {path} ({len(actual)} rows)")
    for path in png_paths:
        with Image.open(results / path) as figure:
            if figure.format != "PNG":
                raise ValueError(f"{path}: expected PNG")
            figure.verify()
        print(f"PASS {path} (readable PNG)")
    print(f"Verified {len(csv_paths)} CSV tables and {len(png_paths)} PNG figures.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "results")
    parser.add_argument("--reference", type=Path, default=ROOT / "publication_results")
    args = parser.parse_args()
    check(args.results, args.reference)
