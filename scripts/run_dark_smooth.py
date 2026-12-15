"""Fair test of our two carbide measurements.

How the fair test works ("held-out specimen"):
    We have 3 metal samples. For each one in turn we pretend it is new:
    we pick the settings using only the OTHER two samples, then measure the
    held-out one and see how far off we are. This tells us how well the method
    works on material it has never seen.

How the score is computed (same as the starter's docs/baseline-results.md):
    error per region = |our carbide % - true carbide %|   (percentage points, pp)
    average the errors inside each sample, then average the 3 samples.
    The bar to beat is 14.26 pp (always guessing the training average).

Run from the repository root:
    python scripts/run_dark_smooth.py
Results go to results/dark_smooth/ (roi_results.csv and summary.json).
"""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from reliable_sem.core import Dataset
from reliable_sem.dark_smooth import (
    choose_blur_for_darkness_only,
    choose_settings_for_dark_and_smooth,
    measure_dark_and_smooth,
    measure_darkness_only,
    prepare_maps,
)

TRAINING_MEAN_ERROR = 14.26  # the bar to beat, from docs/baseline-results.md


def test_darkness_only(data, regions, view):
    """Fair test of method 1. Returns one result row per region."""
    rows = []
    samples = sorted({r["specimen"] for r in regions})
    for held_out in samples:
        training = [r for r in regions if r["specimen"] != held_out]
        testing = [r for r in regions if r["specimen"] == held_out]

        # 1. Pick the blur using the training samples only.
        training_images = [data.image(r["roi"], view) for r in training]
        training_truths = [data.label(r["roi"]) for r in training]
        best_blur = choose_blur_for_darkness_only(training_images, training_truths)

        # 2. Measure the held-out sample with that blur.
        for r in testing:
            mask = measure_darkness_only(data.image(r["roi"], view), best_blur)
            rows.append(make_row("darkness", view, held_out, r, mask, data, best_blur, None))
    return rows


def test_dark_and_smooth(data, regions, view):
    """Fair test of method 2. Returns one result row per region."""
    # Prepare the maps once per region (this is the slow part).
    maps = {r["roi"]: prepare_maps(data.image(r["roi"], view)) for r in regions}

    rows = []
    samples = sorted({r["specimen"] for r in regions})
    for held_out in samples:
        training = [r for r in regions if r["specimen"] != held_out]
        testing = [r for r in regions if r["specimen"] == held_out]

        # 1. Pick blur and weight using the training samples only.
        training_maps = [maps[r["roi"]] for r in training]
        training_truths = [data.label(r["roi"]) for r in training]
        best_blur, best_weight = choose_settings_for_dark_and_smooth(
            training_maps, training_truths
        )

        # 2. Measure the held-out sample with those settings.
        for r in testing:
            mask = measure_dark_and_smooth(maps[r["roi"]], best_blur, best_weight)
            rows.append(
                make_row("dark_smooth", view, held_out, r, mask, data, best_blur, best_weight)
            )
    return rows


def make_row(method, view, held_out, region, mask, data, blur, weight):
    """One line of the results table."""
    predicted = mask.mean() * 100
    true = data.label(region["roi"]).mean() * 100
    return {
        "method": method,
        "view": view,
        "held_out_specimen": held_out,
        "roi": region["roi"],
        "blur": blur,
        "weight_darkness": weight,
        "prediction_pct": round(float(predicted), 2),
        "reference_pct": round(float(true), 2),
        "error_pp": round(float(abs(predicted - true)), 2),
    }


def average_error(rows):
    """Average inside each sample first, then over the samples."""
    per_sample = {}
    for row in rows:
        per_sample.setdefault(row["held_out_specimen"], []).append(row["error_pp"])
    sample_averages = {name: float(np.mean(errors)) for name, errors in per_sample.items()}
    return float(np.mean(list(sample_averages.values()))), sample_averages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/processed")
    parser.add_argument("--output", type=Path, default=Path("results/dark_smooth"))
    parser.add_argument("--views", nargs="+", default=["bse_low", "bse_high"])
    args = parser.parse_args()

    data = Dataset(args.data)
    regions = json.loads((Path(args.data) / "index.json").read_text())["regions"]

    all_rows, summary = [], {}
    for view in args.views:
        for method, test in [("darkness", test_darkness_only), ("dark_smooth", test_dark_and_smooth)]:
            rows = test(data, regions, view)
            overall, per_sample = average_error(rows)
            name = f"{method}/{view}"
            summary[name] = {
                "mae_pp": round(overall, 2),
                "per_specimen_mae_pp": {k: round(v, 2) for k, v in per_sample.items()},
            }
            print(f"{name}: average error {overall:.2f} pp (bar to beat: {TRAINING_MEAN_ERROR} pp)")
            for sample, error in per_sample.items():
                print(f"   held out {sample}: {error:.2f} pp")
            all_rows += rows

    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "roi_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Saved {args.output}/roi_results.csv and summary.json")


if __name__ == "__main__":
    main()
