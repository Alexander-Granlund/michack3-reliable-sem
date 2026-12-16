"""Error-cost-coverage figure and results table.

The challenge asks for one main picture: how wrong is each policy (error),
how much beam time does it spend (cost), and how often does it give an
answer instead of giving up (coverage). This script draws that picture
from one or more results folders and also writes the same numbers as a table.

Every point is one policy, for example "always fast scan" or "quality gate".
The dashed line is the training-mean guess, the bar every method must beat.

Run from the repository root:
    python scripts/plots_tradeoff.py
    python scripts/plots_tradeoff.py --results results/public results/public_otsu

Default: step 3 (results/dark_smooth), step 2 (results/darkness) and the starter's
Otsu run (results/public_otsu). A results folder can be a run_baseline.py output or a
measure_*.py output (it is translated first, see plots_convert.py).

Saves figures/tradeoff.png and figures/tradeoff_table.md.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save pictures to files instead of opening windows
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.transforms import offset_copy

import plots_common as common
from plots_random_seeds import SEEDS, seed_results

# One marker shape per policy, so policies can be told apart without color.
# This order is also the order in the legend.
POLICY_MARKERS = {
    "always_low": "o",
    "random_upgrade": "D",
    "quality_gate": "^",
    "always_high": "s",
    "quality_gate_abstain": "v",
}
# Shapes for policies we do not know yet (for example from our own method).
SPARE_MARKERS = ["P", "X", "*", "h", "p"]

# Small sideways shift per policy, in points on the page (1 point = 1/72 inch).
# Random upgrade and quality gate always have the same cost, and many policies
# have 100% coverage, so without this shift some markers hide others.
# The shift is the same in both panels and is mentioned under the figure.
POLICY_SHIFT_POINTS = {
    "always_low": -13.5,
    "random_upgrade": -4.5,
    "quality_gate": 4.5,
    "always_high": 13.5,
}


def marker_for(policy_code, markers_in_use):
    """Return the marker for a policy; give new policies the next spare shape."""
    if policy_code not in markers_in_use:
        if policy_code in POLICY_MARKERS:
            markers_in_use[policy_code] = POLICY_MARKERS[policy_code]
        else:
            already_used = len([p for p in markers_in_use if p not in POLICY_MARKERS])
            markers_in_use[policy_code] = SPARE_MARKERS[already_used % len(SPARE_MARKERS)]
    return markers_in_use[policy_code]


def random_seed_range(folder, name, data_folder):
    """Lowest and highest random-upgrade error over seeds 0-19, or None if unknown."""
    try:
        result = seed_results(folder, data_folder)
    except (KeyError, ValueError) as problem:
        print(f"No seed range for {name}: {problem}")
        return None
    return (result["min"], result["max"])


def collect_points(results_folders, names, pixels, data_folder):
    """Turn each summary.json into a list of points: one point per policy.

    The training-mean guess is not a point; it becomes the dashed line.
    The random upgrade also gets its range over seeds 0-19.
    """
    points = []
    training_mean_errors = []
    for folder, name in zip(results_folders, names):
        summary = common.load_summary(folder)
        for policy_code, result in summary["policies"].items():
            if policy_code == "training_mean":
                training_mean_errors.append(result["mae_pp"])
                continue
            if result["mae_pp"] is None:
                print(f"Skipping {name} / {policy_code}: it accepted no region, so it has no error")
                continue
            points.append(
                {
                    "method": name,
                    "policy": policy_code,
                    "error_pp": result["mae_pp"],
                    "coverage_percent": 100 * result["coverage"],
                    "cost_us_per_pixel": result["cost_proxy"] / pixels,
                    "result": result,
                    "seed": summary.get("seed"),
                }
            )
            if policy_code == "random_upgrade":
                points[-1]["seed_range"] = random_seed_range(folder, name, data_folder)
    return points, training_mean_errors


def draw_bar_to_beat(ax, error_pp, show_label):
    """Dashed line for the training-mean guess, with its name and number."""
    ax.axhline(
        error_pp,
        color=common.SECONDARY_TEXT_COLOR,
        linewidth=1.2,
        linestyle=(0, (4, 3)),
        zorder=1,
    )
    if show_label:
        ax.annotate(
            f"Training-mean guess: {error_pp:.2f} pp (bar to beat)",
            xy=(0.88, error_pp),
            xycoords=("axes fraction", "data"),
            xytext=(0, -4),
            textcoords="offset points",
            ha="right",
            va="top",
            fontsize=8.5,
            color=common.SECONDARY_TEXT_COLOR,
        )


def draw_points(ax, points, x_key, method_colors, markers_in_use, label_low_coverage):
    """Draw every point; optionally write the coverage next to points below 100%."""
    for point in points:
        # Shift the marker sideways on the page (not in the data) by its policy's amount.
        shift = POLICY_SHIFT_POINTS.get(point["policy"], 0)
        shifted = offset_copy(ax.transData, fig=ax.figure, x=shift, y=0, units="points")
        # Random upgrade: a thin line from its best to its worst seed.
        if point.get("seed_range"):
            lowest, highest = point["seed_range"]
            ax.plot([point[x_key], point[x_key]], [lowest, highest], transform=shifted,
                    color=method_colors[point["method"]], linewidth=1.5,
                    marker="_", markersize=9, markeredgewidth=1.5,  # short caps at both ends
                    clip_on=False, zorder=2)
        ax.plot(
            point[x_key],
            point["error_pp"],
            transform=shifted,
            marker=marker_for(point["policy"], markers_in_use),
            markersize=8,
            color=method_colors[point["method"]],
            markeredgecolor="white",  # thin white ring keeps overlapping dots readable
            markeredgewidth=1.2,
            linestyle="none",
            clip_on=False,  # a marker shifted past the axis edge is still drawn in full
            zorder=3,
        )
        if label_low_coverage and point["coverage_percent"] < 99.5:
            ax.annotate(
                f"{point['coverage_percent']:.0f}% accepted",
                xy=(point[x_key], point["error_pp"]),
                xytext=(7 + shift, 0),
                textcoords="offset points",
                va="center",
                fontsize=8.5,
                color=common.SECONDARY_TEXT_COLOR,
            )


def draw_figure(points, training_mean_errors, method_colors, output_file):
    """Two panels side by side that share the error axis."""
    figure, (cost_ax, coverage_ax) = plt.subplots(1, 2, figsize=(12, 5.2), sharey=True)
    markers_in_use = {}

    # Left panel: error against cost.
    draw_points(cost_ax, points, "cost_us_per_pixel", method_colors, markers_in_use, True)
    cost_ax.set_xlabel("Cost: beam time per pixel, summed over all photos taken (µs)")
    cost_ax.set_ylabel("Error on accepted regions (MAE, pp)")
    cost_ax.set_title("Error vs cost", loc="left", fontsize=11)
    # Set the range by hand: matplotlib does not count shifted markers when it picks one.
    highest_cost = max(point["cost_us_per_pixel"] for point in points)
    cost_ax.set_xlim(0, highest_cost * 1.08)

    # Right panel: error against coverage.
    draw_points(coverage_ax, points, "coverage_percent", method_colors, markers_in_use, False)
    coverage_ax.set_xlabel("Coverage: regions where the policy accepts its answer (%)")
    coverage_ax.set_title("Error vs coverage", loc="left", fontsize=11)
    coverage_ax.set_xlim(0, 105)

    # The bar to beat, in both panels (label it once).
    if training_mean_errors:
        draw_bar_to_beat(cost_ax, training_mean_errors[0], show_label=True)
        draw_bar_to_beat(coverage_ax, training_mean_errors[0], show_label=False)

    highest_error = max(point["error_pp"] for point in points)
    cost_ax.set_ylim(0, highest_error * 1.12)
    for ax in (cost_ax, coverage_ax):
        common.style_axes(ax)

    # Two legends under the plots: color = method, shape = policy.
    method_handles = [
        Line2D([], [], marker="o", linestyle="none", markersize=8, color=color, label=name)
        for name, color in method_colors.items()
    ]
    # Known policies first, in the order of POLICY_MARKERS; then any new ones.
    policy_order = [code for code in POLICY_MARKERS if code in markers_in_use]
    policy_order += [code for code in markers_in_use if code not in POLICY_MARKERS]
    policy_handles = [
        Line2D([], [], marker=markers_in_use[code], linestyle="none", markersize=8,
               color=common.SECONDARY_TEXT_COLOR, label=common.policy_label(code))
        for code in policy_order
    ]
    figure.legend(handles=method_handles, title="Method (color)", loc="lower left",
                  bbox_to_anchor=(0.06, 0.04), ncol=1, frameon=False, fontsize=9)
    figure.legend(handles=policy_handles, title="Policy (shape)", loc="lower left",
                  bbox_to_anchor=(0.32, 0.04), ncol=3, frameon=False, fontsize=9)

    # Title, subtitle and a note about the sideways shift.
    figure.text(0.06, 0.95, "Error, cost and coverage per policy (specimen held out; lower error is better)",
                fontsize=12, color=common.TEXT_COLOR)
    figure.text(0.06, 0.905,
                "MAE: averaged within each held-out specimen, then over the 3 specimens. "
                "Each point is one policy run on all 12 regions.",
                fontsize=8.5, color=common.SECONDARY_TEXT_COLOR)
    figure.text(0.06, 0.01,
                f"Random upgrade: marker = seed used by the benchmark, line = range over seeds {SEEDS[0]}-{SEEDS[-1]}. "
                "Markers are shifted sideways a little per policy so none hide each other. "
                "Numbers: figures/tradeoff_table.md.",
                fontsize=8, color=common.SECONDARY_TEXT_COLOR)

    # Place the two panels by hand: room on top for the title, at the bottom for the legends.
    figure.subplots_adjust(left=0.06, right=0.98, top=0.82, bottom=0.33, wspace=0.08)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_file, dpi=200)
    plt.close(figure)
    print(f"Saved {output_file}")


def format_number(value, decimals=2):
    """Show a number with fixed decimals, or a dash if there is no value."""
    if value is None:
        return "–"
    return f"{value:.{decimals}f}"


def write_table(points, training_mean_errors, output_file):
    """Write the plotted numbers as a Markdown table (also the results table)."""
    specimens = []
    for point in points:
        for entry in point["result"]["per_specimen"]:
            if entry["specimen"] not in specimens:
                specimens.append(entry["specimen"])

    header = ["Method", "Policy", "MAE (pp)"]
    header += [f"MAE {name}" for name in specimens]
    header += ["Coverage (%)", "Cost (µs/pixel)", "IoU", "Wrong stops (% of all)", "Wrong stops (% of accepted)"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]

    for point in points:
        result = point["result"]
        error_by_specimen = {e["specimen"]: e["mae_pp"] for e in result["per_specimen"]}
        wrong_stops = result["wrong_stop_fraction_of_all"]
        wrong_stops_accepted = result["wrong_stop_fraction_of_accepted"]
        cells = [point["method"], common.policy_label(point["policy"]), format_number(point["error_pp"])]
        cells += [format_number(error_by_specimen.get(name)) for name in specimens]
        cells += [
            format_number(point["coverage_percent"], 0),
            format_number(point["cost_us_per_pixel"], 2),
            format_number(result["iou"]),
            format_number(None if wrong_stops is None else 100 * wrong_stops, 0),
            format_number(None if wrong_stops_accepted is None else 100 * wrong_stops_accepted, 0),
        ]
        lines.append("| " + " | ".join(cells) + " |")

    notes = [
        "",
        f"Bar to beat (training-mean guess): {format_number(training_mean_errors[0] if training_mean_errors else None)} pp.",
        "MAE is over accepted regions only: averaged within each held-out specimen, then over specimens.",
        "Wrong stops: accepted regions with error above the tolerance (5 pp), as a share of all regions / of accepted regions.",
        "Made by scripts/plots_tradeoff.py. Do not edit by hand; rerun the script.",
    ]
    # Mention the random seed only if a random-upgrade policy is in the table.
    for point in points:
        if point["policy"] == "random_upgrade":
            notes.insert(-1, f"Random upgrade is shown for seed {point['seed']}; "
                             "seeds 0-19 are in figures/random_seeds_table.md.")
            break
    output_file.write_text("\n".join(lines + notes) + "\n", encoding="utf-8")
    print(f"Saved {output_file}")
    print("\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", nargs="+", type=Path,
                        default=[Path("results/dark_smooth"), Path("results/darkness"), Path("results/public_otsu")],
                        help="results folders, run_baseline.py or measure_*.py output (max 3)")
    parser.add_argument("--names", nargs="+", help="display names, one per results folder")
    parser.add_argument("--data", type=Path, default=Path("data/processed"))
    parser.add_argument("--output", type=Path, default=Path("figures"))
    args = parser.parse_args()

    # Check the inputs before doing any work.
    if len(args.results) > len(common.METHOD_COLORS):
        parser.error("At most 3 results folders: more colors would be hard to tell apart")
    if args.names and len(args.names) != len(args.results):
        parser.error("Give exactly one name per results folder")

    # Translate measure_*.py folders into the starter's format if needed.
    folders = [common.ready_results_folder(folder, args.data) for folder in args.results]
    names = args.names or [common.method_name(folder) for folder in folders]

    # Color follows the method, in the order the folders were given.
    method_colors = {}
    for index, name in enumerate(names):
        method_colors[name] = common.METHOD_COLORS[index]

    pixels = common.pixels_per_region(args.data)
    points, training_mean_errors = collect_points(folders, names, pixels, args.data)

    # Every folder should report the same training-mean error (same data, same folds).
    if len({round(e, 6) for e in training_mean_errors}) > 1:
        print(f"Warning: training-mean errors differ between folders: {training_mean_errors}")

    draw_figure(points, training_mean_errors, method_colors, args.output / "tradeoff.png")
    write_table(points, training_mean_errors, args.output / "tradeoff_table.md")


if __name__ == "__main__":
    main()
