"""Video scene 4, "Knowing when to worry": one region, AsCast_Detail_Nital.

Left:   the starter's answer on the fast photo. It is far off, and the starter's
        own risk score says "no risk".
Middle: our two warning lights for the same fast photo. A light is red when
        its value is above its limit.
Right:  our answer on the slow photo that the red light made us buy.

Blue = what the computer calls carbide. Green outline = the real carbide (answer mask).

Where the numbers come from. They are numbers of ONE region, so they are not in
figures/results_table.md. They are the numbers of figures/region_table.md:
    starter:  results/public_otsu/roi_results.csv    (policy always_low: error and risk score)
    ours:     results/trust_rule_full/decisions.csv  (fast and slow error, nudge, disagree, limits)
The script rebuilds both carbide maps with the starter's and Alexander's
functions and stops if a map does not give the saved carbide %.

Run from the repository root (the two results folders must exist, see figures/README.md):
    python scripts/plots_video_scene4.py
Saves figures/video_scene4.png
"""

from pathlib import Path

from matplotlib.patches import Circle

# The starter's own classes, and Alexander's loader.
from reliable_sem.core import Dataset, ThresholdModel
from measure_darkness import DATA, load_photo

from plots_common import SECONDARY_TEXT_COLOR, TEXT_COLOR, load_roi_rows
from plots_examples import DECISIONS, check_same_as_saved, dark_smooth_mask, load_decisions
from plots_video_common import (MEDIUM_TEXT, SMALL_TEXT, add_box, colour_in, load_answer, new_picture, outline,
                                save_picture, show_picture, write)

OUTPUT = Path("figures/video_scene4.png")
STARTER_RESULTS = Path("results/public_otsu")
REGION = "AsCast_Detail_Nital"

CALM_COLOR = "#2fb344"   # green light
ALARM_COLOR = "#e03131"  # red light

PHOTO_SIZE = 4.6      # inches: side of each square photo
PHOTO_BOTTOM = 3.55
LEFT_PHOTO = 0.5      # inches from the left edge
RIGHT_PHOTO = 10.9
NUMBER_TEXT = 34      # points: the big line under each photo


def starter_answer(region_name, hidden_sample):
    """The starter's Otsu answer on the fast photo, trained on the other two samples (as in its benchmark)."""
    dataset = Dataset(DATA)
    training = [region for region in dataset.regions if region["specimen"] != hidden_sample]
    model = ThresholdModel("otsu").fit(training, dataset.image, dataset.label)
    return model.predict(dataset.image(region_name, "bse_low"), "bse_low").mask


def draw_light(ax, x, y, is_alarm, name):
    """One warning light: a coloured circle, its name, and its state in words (not colour alone)."""
    ax.add_patch(Circle((x, y), 0.55, facecolor=ALARM_COLOR if is_alarm else CALM_COLOR,
                        edgecolor=TEXT_COLOR, linewidth=4))
    ax.text(x + 0.95, y + 0.24, name, fontsize=MEDIUM_TEXT, fontweight="bold", color=TEXT_COLOR, ha="left", va="center")
    ax.text(x + 0.95, y - 0.34, "ALARM" if is_alarm else "calm", fontsize=SMALL_TEXT + 2,
            color=TEXT_COLOR, ha="left", va="center")


def main():
    # Our numbers for this region (made by scripts/plots_trust_rule.py with Alexander's functions).
    ours = load_decisions(DECISIONS)[REGION]
    hidden_sample = ours["hidden_sample"]
    nudge_alarm = float(ours["nudge_pp"]) > float(ours["n_limit"])
    disagree_alarm = float(ours["disagree_pp"]) > float(ours["d_limit"])

    # The starter's numbers for this region: its answer on the fast photo.
    starter = None
    for row in load_roi_rows(STARTER_RESULTS):
        if row["roi"] == REGION and row["policy"] == "always_low":
            starter = row
    if starter is None:
        raise ValueError(f"{REGION} / always_low is not in {STARTER_RESULTS}")

    # Rebuild the two carbide maps and check them against the saved carbide %.
    answer = load_answer(REGION)
    starter_map = starter_answer(REGION, hidden_sample)
    check_same_as_saved(starter_map, 100 * starter["prediction_fraction"], "starter, fast photo")
    slow_photo = load_photo(REGION, "bse_high")
    our_map = dark_smooth_mask(slow_photo, int(ours["slow_blur"]), float(ours["slow_weight"]))
    check_same_as_saved(our_map, float(ours["slow_guess_pct"]), "ours, slow photo")

    fig = new_picture()
    title_y = PHOTO_BOTTOM + PHOTO_SIZE + 0.4

    # Left: the starter on the fast photo.
    ax = add_box(fig, LEFT_PHOTO, PHOTO_BOTTOM, PHOTO_SIZE, PHOTO_SIZE)
    show_picture(ax, colour_in(load_photo(REGION, "bse_low"), starter_map))
    outline(ax, answer)
    middle = LEFT_PHOTO + PHOTO_SIZE / 2
    write(fig, middle, title_y, "Starter, fast photo", size=MEDIUM_TEXT - 2, weight="bold")
    write(fig, middle, 2.75, f"{starter['error_pp']:.0f} points off", size=NUMBER_TEXT, weight="bold")
    write(fig, middle, 1.85, f"its risk score: {float(starter['low_risk_score_pp']):.0f}", size=MEDIUM_TEXT)

    # Middle: our two warning lights. Inside this box, positions are in inches from its bottom-left corner.
    box_left = LEFT_PHOTO + PHOTO_SIZE + 0.2
    box_width = RIGHT_PHOTO - 0.2 - box_left
    ax = add_box(fig, box_left, PHOTO_BOTTOM, box_width, PHOTO_SIZE)
    ax.set_xlim(0, box_width)
    ax.set_ylim(0, PHOTO_SIZE)
    ax.axis("off")
    draw_light(ax, 1.2, 3.55, nudge_alarm, "Nudge")
    draw_light(ax, 1.2, 2.05, disagree_alarm, "Disagree")
    if nudge_alarm or disagree_alarm:
        ax.text(box_width / 2, 0.55, "Buy the slow photo  →", fontsize=MEDIUM_TEXT - 2, fontweight="bold",
                color=TEXT_COLOR, ha="center", va="center")
    write(fig, box_left + box_width / 2, title_y, "Our warning lights", size=MEDIUM_TEXT - 2, weight="bold")

    # Right: our answer on the slow photo.
    ax = add_box(fig, RIGHT_PHOTO, PHOTO_BOTTOM, PHOTO_SIZE, PHOTO_SIZE)
    show_picture(ax, colour_in(slow_photo, our_map))
    outline(ax, answer)
    middle = RIGHT_PHOTO + PHOTO_SIZE / 2
    write(fig, middle, title_y, "Ours, slow photo", size=MEDIUM_TEXT - 2, weight="bold")
    write(fig, middle, 2.75, f"{float(ours['fast_error_pp']):.0f} → {float(ours['slow_error_pp']):.0f} points off",
          size=NUMBER_TEXT, weight="bold")
    write(fig, middle, 1.85, "fast photo → slow photo", size=SMALL_TEXT + 2, color=SECONDARY_TEXT_COLOR)

    # One small line that explains the two colours.
    write(fig, 8, 0.6, "Blue = the computer's answer.   Green outline = real carbide.",
          size=SMALL_TEXT, color=SECONDARY_TEXT_COLOR)

    save_picture(fig, OUTPUT)


if __name__ == "__main__":
    main()
