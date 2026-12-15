"""Fair test of the dark-and-smooth measurement.

For each specimen: learn the 2 settings on the other two specimens, then
measure the held-out one. Errors are averaged within each specimen, then over
the 3 specimens (same scoring as the starter's docs/baseline-results.md).

    python scripts/run_dark_smooth.py --views bse_low bse_high

Runs two methods: "darkness" (blur + Otsu) and "dark_smooth" (darkness and
smoothness ranks mixed, then Otsu), so we can see what smoothness adds.
"""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from reliable_sem.core import Dataset
from reliable_sem.dark_smooth import DarknessOnlyModel, DarkSmoothModel, maps


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", default="data/processed")
    p.add_argument("--output", type=Path, default=Path("results/dark_smooth"))
    p.add_argument("--views", nargs="+", default=["bse_low", "bse_high"])
    args = p.parse_args()

    ds = Dataset(args.data)
    regions = json.loads((Path(args.data) / "index.json").read_text())["regions"]
    specimens = sorted({r["specimen"] for r in regions})
    truth = {r["roi"]: ds.label(r["roi"]) for r in regions}
    args.output.mkdir(parents=True, exist_ok=True)
    rows, summary = [], {}

    methods = {
        "darkness": (DarknessOnlyModel, DarknessOnlyModel.masks),
        "dark_smooth": (DarkSmoothModel, maps),
    }
    for (method, (Model, prepare)), view in (
        (m, v) for v in args.views for m in methods.items()
    ):
        cache = {r["roi"]: prepare(ds.image(r["roi"], view)) for r in regions}
        per_specimen = {}
        for held_out in specimens:
            train = [r["roi"] for r in regions if r["specimen"] != held_out]
            test = [r for r in regions if r["specimen"] == held_out]
            model = Model().fit(
                [cache[n] for n in train], [truth[n] for n in train]
            )
            for r in test:
                _, fraction = model.predict(cache[r["roi"]])
                ref = float(truth[r["roi"]].mean())
                error = abs(fraction - ref) * 100
                per_specimen.setdefault(held_out, []).append(error)
                rows.append(
                    {
                        "method": method,
                        "view": view,
                        "held_out_specimen": held_out,
                        "roi": r["roi"],
                        "blur": model.blur,
                        "weight_darkness": model.weight,
                        "prediction_pct": round(fraction * 100, 2),
                        "reference_pct": round(ref * 100, 2),
                        "error_pp": round(error, 2),
                    }
                )
        mae = float(np.mean([np.mean(v) for v in per_specimen.values()]))
        key = f"{method}/{view}"
        summary[key] = {
            "mae_pp": round(mae, 2),
            "per_specimen_mae_pp": {k: round(float(np.mean(v)), 2) for k, v in per_specimen.items()},
        }
        print(f"{key}: MAE {mae:.2f} pp  (training-mean guess: 14.26 pp)")
        for k, v in summary[key]["per_specimen_mae_pp"].items():
            print(f"   held out {k}: {v:.2f} pp")

    with (args.output / "roi_results.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote {args.output}/roi_results.csv and summary.json")


if __name__ == "__main__":
    main()
