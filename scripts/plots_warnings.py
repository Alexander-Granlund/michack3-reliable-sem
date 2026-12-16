"""Check Alexander's warning lights on all 12 regions: do they flag the bad first guesses?

A warning light is a number computed WITHOUT the correct answer. Bigger = less sure.
A good one is big when the first guess (fast BSE photo, darkness only) is far off.
We check two of Alexander's warning lights:
  nudge test (step 5a, scripts/trust_nudge.py):
      how much the guess moves when the cut-off is nudged a little
  two methods disagree (step 5c, scripts/trust_disagree.py):
      how far "darkness only" and "darkness + smoothness" are apart on the same fast photo

Three panels:
  1-2. each warning light against the real error of the first guess, one dot per region
  3.   "accept the calmest regions first": if we accept only the k calmest regions,
       how big is the error of the accepted ones? Lower and flatter is better.
       Two reference lines: perfect order (cheats: sorts by the real error) and random order.

The real error is only used to CHECK the warning lights, never to compute them.
Careful: this looks at all 12 regions at once. A fair trust rule must pick its
threshold on the training specimens only (Alexander's step 5b).

Run from the repository root (after measure_darkness.py and measure_dark_smooth.py on bse_low):
    python scripts/plots_warnings.py

Saves figures/warnings.png and figures/warnings_table.md.
"""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save pictures to files instead of opening windows
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr

# Alexander's functions, used as they are (not changed):
import measure_dark_smooth as dark_smooth
import measure_darkness as darkness
from trust_nudge import nudge_test

import plots_common as common

DATA = Path("data/processed")
OUTPUT = Path("figures")
TOLERANCE_PP = 5.0
LABEL_IF_ERROR_ABOVE = 10.0  # only name the regions whose first guess is badly off

SIGNALS = [
    ("nudge", "Nudge test (step 5a)", common.METHOD_COLORS[0]),
    ("disagree", "Two methods disagree (step 5c)", common.METHOD_COLORS[1]),
]


def load_table(path):
    """Read one of Alexander's result tables into {region name: row}."""
    table = {}
    with open(path, newline="") as file:
        for row in csv.DictReader(file):
            table[row["region"]] = row
    return table


def check_close(rebuilt, saved, label):
    """Stop if a rebuilt guess differs from the saved (rounded to 0.1) result."""
    if abs(rebuilt - float(saved)) > 0.051:
        raise ValueError(f"{label}: rebuilt {rebuilt:.2f}% but the saved result says {saved}%")


def measure_all_regions():
    """For every region: first guess, the two warning lights, and the real error."""
    regions = json.loads((DATA / "index.json").read_text())["regions"]
    darkness_table = load_table("results/darkness/bse_low.csv")
    dark_smooth_table = load_table("results/dark_smooth/bse_low.csv")

    results = []
    for region in regions:
        name = region["roi"]
        photo = darkness.load_photo(name, "bse_low")
        a_row = darkness_table[name]  # settings chosen with this specimen held out
        b_row = dark_smooth_table[name]

        # Method A = darkness only (the first guess), method B = darkness + smoothness.
        guess_a = darkness.measure_carbide_percent(photo, int(a_row["blur"]))
        scores = dark_smooth.make_scores(photo)
        guess_b = dark_smooth.measure_carbide_percent(scores, int(b_row["blur"]),
                                                      float(b_row["darkness_weight"]))
        check_close(guess_a, a_row["guess_pct"], f"{name} darkness")
        check_close(guess_b, b_row["guess_pct"], f"{name} darkness + smoothness")

        _, nudge_warning = nudge_test(photo, int(a_row["blur"]))
        truth = darkness.true_carbide_percent(name)
        results.append({
            "region": name,
            "specimen": region["specimen"],
            "guess_a": guess_a,
            "guess_b": guess_b,
            "truth": truth,
            "error": abs(guess_a - truth),
            "nudge": nudge_warning,
            "disagree": abs(guess_a - guess_b),
        })
        print(f"{name:<28} error {abs(guess_a - truth):5.1f} pp | nudge {nudge_warning:5.1f} | "
              f"disagree {abs(guess_a - guess_b):5.1f}")
    return results


def accepted_error_curve(errors_in_order):
    """Mean error of the first k regions, for k = 1 .. all (accept the calmest first)."""
    curve = []
    total = 0.0
    for k, error in enumerate(errors_in_order, start=1):
        total += error
        curve.append(total / k)
    return curve


def draw_scatter(ax, results, key, title, color):
    """One dot per region: warning light (x) against real error of the first guess (y)."""
    warnings = [r[key] for r in results]
    errors = [r["error"] for r in results]
    rank_agreement = spearmanr(warnings, errors).statistic

    ax.plot(warnings, errors, "o", markersize=8, color=color,
            markeredgecolor="white", markeredgewidth=1.2, zorder=3)
    # Name only the regions where the first guess is badly off.
    for r in results:
        if r["error"] > LABEL_IF_ERROR_ABOVE:
            ax.annotate(r["region"], xy=(r[key], r["error"]), xytext=(6, 0),
                        textcoords="offset points", va="center", fontsize=8,
                        color=common.TEXT_COLOR)
    ax.axhline(TOLERANCE_PP, color=common.SECONDARY_TEXT_COLOR, linewidth=1.2,
               linestyle=(0, (4, 3)), zorder=1)
    ax.annotate(f"{TOLERANCE_PP:g} pp tolerance", xy=(1.0, TOLERANCE_PP), xycoords=("axes fraction", "data"),
                xytext=(0, 3), textcoords="offset points", ha="right", va="bottom",
                fontsize=8, color=common.SECONDARY_TEXT_COLOR)
    ax.set_title(f"{title}\nrank agreement with real error: {rank_agreement:+.2f} (12 regions)",
                 loc="left", fontsize=10)
    ax.set_xlabel("Warning light (pp), bigger = less sure")
    ax.set_ylabel("Real error of the first guess (pp)")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    common.style_axes(ax)
    return rank_agreement


def draw_accept_calmest(ax, results):
    """Accept the k calmest regions; plot the mean error of the accepted ones."""
    count = len(results)
    coverage = [100 * k / count for k in range(1, count + 1)]
    overall_error = np.mean([r["error"] for r in results])

    for key, title, color in SIGNALS:
        in_order = sorted(results, key=lambda r: r[key])  # calmest first
        curve = accepted_error_curve([r["error"] for r in in_order])
        ax.plot(coverage, curve, "-o", color=color, linewidth=2, markersize=5,
                markeredgecolor="white", markeredgewidth=1, label=title, zorder=3)

    # Reference lines: perfect order (cheats) and random order (no information).
    perfect = accepted_error_curve(sorted(r["error"] for r in results))
    ax.plot(coverage, perfect, color=common.SECONDARY_TEXT_COLOR, linewidth=1.2,
            linestyle=(0, (1, 2)), zorder=2)
    ax.annotate("perfect order (uses the answers)", xy=(coverage[5], perfect[5]), xytext=(0, -10),
                textcoords="offset points", fontsize=8, color=common.SECONDARY_TEXT_COLOR)
    ax.axhline(overall_error, color=common.SECONDARY_TEXT_COLOR, linewidth=1.2,
               linestyle=(0, (4, 3)), zorder=1)
    ax.annotate(f"random order: {overall_error:.2f} pp", xy=(0.0, overall_error),
                xycoords=("axes fraction", "data"), xytext=(4, 3), textcoords="offset points",
                fontsize=8, color=common.SECONDARY_TEXT_COLOR)

    ax.set_title("Accept the calmest regions first\n(all 12 regions pooled; lower is better)",
                 loc="left", fontsize=10)
    ax.set_xlabel("Coverage: regions accepted (%)")
    ax.set_ylabel("Error of the accepted first guesses (MAE, pp)")
    ax.set_xlim(0, 105)
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0.0, 0.9))
    common.style_axes(ax)


def write_table(results, rank_agreements, output_file):
    """Markdown table: one row per region, sorted from worst to best first guess."""
    lines = [
        "| Region | Specimen | Reference (%) | First guess, darkness (%) | Darkness + smoothness (%) "
        "| Real error of first guess (pp) | Nudge warning (pp) | Disagree warning (pp) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(results, key=lambda r: r["error"], reverse=True):
        lines.append(f"| {r['region']} | {r['specimen']} | {r['truth']:.1f} | {r['guess_a']:.1f} | "
                     f"{r['guess_b']:.1f} | {r['error']:.1f} | {r['nudge']:.1f} | {r['disagree']:.1f} |")
    lines += [
        "",
        "Rank agreement (Spearman) between each warning light and the real error, 12 regions: "
        + ", ".join(f"{title} {rank_agreements[key]:+.2f}" for key, title, _ in SIGNALS) + ".",
        "+1 = the warning light orders the regions exactly like their real errors; 0 = no relation.",
        "Warning lights are computed without the answers; settings come from the specimen-held-out runs.",
        "Made by scripts/plots_warnings.py. Do not edit by hand; rerun the script.",
    ]
    output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Saved {output_file}")


def main():
    results = measure_all_regions()

    figure, axes = plt.subplots(1, 3, figsize=(16, 5.4), layout="constrained")
    rank_agreements = {}
    for ax, (key, title, color) in zip(axes[:2], SIGNALS):
        rank_agreements[key] = draw_scatter(ax, results, key, title, color)
    draw_accept_calmest(axes[2], results)
    figure.suptitle("Do the warning lights flag the bad first guesses? (fast BSE, darkness only; specimen held out)",
                    x=0.0, ha="left", fontsize=12, color=common.TEXT_COLOR)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT / "warnings.png", dpi=150)
    plt.close(figure)
    print(f"Saved {OUTPUT / 'warnings.png'}")
    write_table(results, rank_agreements, OUTPUT / "warnings_table.md")


if __name__ == "__main__":
    main()
