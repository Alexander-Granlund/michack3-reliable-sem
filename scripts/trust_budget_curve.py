"""Step 8: the budget curve. How good is our rule at different budgets?

Step 6 allowed slow photos for at most half of the regions. Here we repeat
the same fair test with different budgets: 0%, 25%, 50%, 75% and 100% of the
training regions. For each budget we report:
  - how many slow photos the rule actually bought on the hidden samples,
  - its average error,
  - the error of buying the SAME number of slow photos for random regions.
If our rule stays below random at every budget, the warning lights are useful
everywhere, not only at one lucky budget.

Run from the repository root:
    python scripts/trust_budget_curve.py
The table is also saved to results/trust_rule/budget_curve.csv
"""

import csv
import json
from pathlib import Path

import numpy as np

import measure_dark_smooth as dark_smooth
from measure_darkness import BAR_TO_BEAT, DATA, load_photo
from trust_rule import (
    choose_limits,
    choose_measurement_settings,
    describe_region,
    random_upgrade_error,
    result_of_rule,
)

BUDGETS = [0.0, 0.25, 0.5, 0.75, 1.0]  # share of training regions allowed a slow photo
OUTPUT = Path("results/trust_rule")


def main():
    regions = json.loads((DATA / "index.json").read_text())["regions"]
    samples = sorted({region["specimen"] for region in regions})

    print("Computing darkness and smoothness scores for 24 photos (fast + slow)...")
    fast_scores, slow_scores = {}, {}
    for region in regions:
        fast_scores[region["roi"]] = dark_smooth.make_scores(load_photo(region["roi"], "bse_low"))
        slow_scores[region["roi"]] = dark_smooth.make_scores(load_photo(region["roi"], "bse_high"))

    # The slow part: describe every region once per hidden sample (does not depend on the budget).
    folds = []
    for hidden_sample in samples:
        training = [r for r in regions if r["specimen"] != hidden_sample]
        testing = [r for r in regions if r["specimen"] == hidden_sample]
        settings = choose_measurement_settings(training, fast_scores, slow_scores)
        training_infos = [describe_region(r, settings, fast_scores, slow_scores) for r in training]
        testing_infos = [describe_region(r, settings, fast_scores, slow_scores) for r in testing]
        folds.append((training_infos, testing_infos))

    # The quick part: try every budget.
    rows = []
    for budget in BUDGETS:
        rule_errors, random_errors, total_slow = [], [], 0
        for training_infos, testing_infos in folds:
            n_limit, d_limit = choose_limits(training_infos, budget)
            error, slow_count = result_of_rule(testing_infos, n_limit, d_limit)
            rule_errors.append(error)
            random_errors.append(random_upgrade_error(testing_infos, slow_count))
            total_slow += slow_count
        rows.append([budget, total_slow, round(np.mean(rule_errors), 2), round(np.mean(random_errors), 2)])

    print(f"\nBudget curve (bar to beat: {BAR_TO_BEAT} pp)\n")
    print(f"  {'budget':>7} {'slow photos bought':>19} {'our rule':>9} {'random, same photos':>20}")
    for budget, total_slow, rule_error, random_error in rows:
        print(f"  {budget:>6.0%} {total_slow:>12} of 12 {rule_error:>7.2f} pp {random_error:>14.2f} pp")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT / "budget_curve.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["max_slow_share", "slow_photos", "rule_mae_pp", "random_mae_pp"])
        writer.writerows(rows)
    print(f"\nSaved {OUTPUT / 'budget_curve.csv'}")


if __name__ == "__main__":
    main()
