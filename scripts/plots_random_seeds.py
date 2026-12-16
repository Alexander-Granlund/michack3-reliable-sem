"""Random-upgrade control for seeds 0-19, without rerunning the benchmark.

The "random upgrade" control picks, in each held-out specimen, a random set of
regions that get the slow scan. One run of scripts/run_baseline.py uses one
seed (17 by default), but the rules (docs/evaluation.md, point 10) ask us to
report the spread over several seeds, e.g. 0-19, not one lucky or unlucky seed.

A full benchmark run takes almost 2 minutes, so 20 seeds would take 40.
We do not need that: roi_results.csv already holds every region's error with
the fast scan (policy always_low) and with the slow scan (policy always_high).
A random upgrade only decides which of the two errors each region gets.
So we pick the regions with the starter's own function (budget_matched_random,
used, not changed) and rebuild the score. Seed 17 must give exactly the number
in summary.json; the script stops with an error if it does not.

Run from the repository root:
    python scripts/plots_random_seeds.py
    python scripts/plots_random_seeds.py --results results/public results/public_otsu

Saves figures/random_seeds_table.md.
"""

import argparse
from pathlib import Path

import numpy as np
from reliable_sem.benchmark import budget_matched_random

import plots_common as common

SEEDS = list(range(20))  # seeds 0-19, as suggested in docs/evaluation.md


def errors_by_policy(rows, policy):
    """Return {region name: error in pp} for one policy."""
    errors = {}
    for row in rows:
        if row["policy"] == policy:
            errors[row["roi"]] = row["error_pp"]
    return errors


def random_upgrade_error(rows, regions, seed):
    """Rebuild the random-upgrade MAE for one seed, the same way the benchmark does.

    For each held-out specimen: take its regions in index.json order, find which
    of them the quality gate upgraded (the random control must spend the same
    budget), let the starter's function pick the random set, then average.
    """
    fast_errors = errors_by_policy(rows, "always_low")
    slow_errors = errors_by_policy(rows, "always_high")
    gate_rows = {row["roi"]: row for row in rows if row["policy"] == "quality_gate"}

    specimen_errors = []
    specimens = sorted({region["specimen"] for region in regions})
    for specimen in specimens:
        test_regions = [r for r in regions if r["specimen"] == specimen]

        # Cost of a slow scan for each region, and which ones the gate upgraded.
        costs = []
        upgraded_by_gate = set()
        for position, region in enumerate(test_regions):
            height, width = region["crop_yxhw"][-2:]
            costs.append(region["views"]["bse_high"]["dwell_s"] * 1e6 * height * width)
            if "bse_high" in gate_rows[region["roi"]]["requested"]:
                upgraded_by_gate.add(position)

        # Same function and same inputs as the benchmark, so the same choice.
        upgraded = budget_matched_random(costs, upgraded_by_gate, seed)

        region_errors = []
        for position, region in enumerate(test_regions):
            if position in upgraded:
                region_errors.append(slow_errors[region["roi"]])
            else:
                region_errors.append(fast_errors[region["roi"]])
        specimen_errors.append(np.mean(region_errors))

    # Average within each specimen first, then over specimens (like the benchmark).
    return float(np.mean(specimen_errors))


def seed_results(results_folder, data_folder):
    """Random-upgrade MAE for every seed in SEEDS, checked against summary.json."""
    rows = common.load_roi_rows(results_folder)
    regions = common.load_regions(data_folder)
    summary = common.load_summary(results_folder)

    # Check: the seed the benchmark used must give exactly its own number.
    benchmark_seed = summary["seed"]
    benchmark_error = summary["policies"]["random_upgrade"]["mae_pp"]
    rebuilt_error = random_upgrade_error(rows, regions, benchmark_seed)
    if not np.isclose(rebuilt_error, benchmark_error, rtol=0, atol=1e-9):
        raise ValueError(
            f"{results_folder}: rebuilt seed {benchmark_seed} gives {rebuilt_error}, "
            f"benchmark says {benchmark_error}. The rebuild is wrong; do not use it."
        )

    errors = [random_upgrade_error(rows, regions, seed) for seed in SEEDS]
    return {
        "benchmark_seed": benchmark_seed,
        "benchmark_error": benchmark_error,
        "errors": errors,
        "min": min(errors),
        "median": float(np.median(errors)),
        "max": max(errors),
        "distinct_outcomes": len({round(e, 9) for e in errors}),
    }


def write_table(results_folders, names, all_results, output_file):
    """Write a small Markdown table: one row per method."""
    lines = [
        f"| Method | Seed used by benchmark | MAE at that seed (pp) | Min | Median | Max | Different outcomes in {len(SEEDS)} seeds |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, result in zip(names, all_results):
        lines.append(
            f"| {name} | {result['benchmark_seed']} | {result['benchmark_error']:.2f} | "
            f"{result['min']:.2f} | {result['median']:.2f} | {result['max']:.2f} | "
            f"{result['distinct_outcomes']} |"
        )
    lines.append("")
    lines.append(f"Random-upgrade MAE (pp) for seeds {SEEDS[0]}-{SEEDS[-1]}, per method:")
    lines.append("")
    for name, result in zip(names, all_results):
        values = ", ".join(f"{e:.2f}" for e in result["errors"])
        lines.append(f"- {name}: {values}")
    lines.append("")
    lines.append(
        "Rebuilt from roi_results.csv with the starter's budget_matched_random; "
        "the benchmark's own seed is reproduced exactly (checked by the script)."
    )
    lines.append("Made by scripts/plots_random_seeds.py. Do not edit by hand; rerun the script.")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Saved {output_file}")
    print("\n".join(lines[:2 + len(names)]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", nargs="+", type=Path,
                        default=[Path("results/public"), Path("results/public_otsu")])
    parser.add_argument("--names", nargs="+", help="display names, one per results folder")
    parser.add_argument("--data", type=Path, default=Path("data/processed"))
    parser.add_argument("--output", type=Path, default=Path("figures"))
    args = parser.parse_args()
    if args.names and len(args.names) != len(args.results):
        parser.error("Give exactly one name per results folder")
    names = args.names or [common.method_name(folder) for folder in args.results]

    all_results = [seed_results(folder, args.data) for folder in args.results]
    write_table(args.results, names, all_results, args.output / "random_seeds_table.md")


if __name__ == "__main__":
    main()
