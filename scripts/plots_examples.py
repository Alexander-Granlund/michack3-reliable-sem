"""Examples figure: what our "fast first, slow if unsure" method does on 3 regions.

Our plan (DECISIONS.md, Dec 16): the first guess uses the fast BSE photo and
"darkness only" (step 2). If unsure, we ask for the slow BSE photo and use
"darkness + smoothness" (step 3). One row per possible ending:
  1. the first guess is far off and the slow photo fixes it  -> ask for another photo
  2. the first guess is already good                         -> accept (slow photo not needed)
  3. still wrong after the slow photo                        -> a case to abstain

Each row has three pictures:
  left:   the slow photo with the correct answer outlined (magenta)
  middle: the first guess, drawn on the fast photo
  right:  the guess after asking for the slow photo, drawn on the slow photo
Colors: correctly found carbide, missed carbide, and wrongly added pixels.

The masks are rebuilt with Alexander's own functions and the settings his
scripts chose (read from his result tables). The script checks that each
rebuilt mask gives the same percentage his script saved.

The middle picture also shows the "warning light" from Alexander's step 5a nudge
test (scripts/trust_nudge.py): how much the first guess moves when the cut-off is
nudged a little. Bigger = less sure. It is computed without the correct answer.

For row 3 it also counts which material the wrongly added pixels really are,
using the dataset's 7-class masks in data/raw/Masks/.

Run from the repository root (after measure_darkness.py and measure_dark_smooth.py,
each with bse_low and bse_high):
    python scripts/plots_examples.py

Saves figures/examples.png.
"""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save pictures to files instead of opening windows
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from PIL import Image
from scipy import ndimage

# Alexander's helpers, used as they are (not changed):
from measure_dark_smooth import make_scores
from reliable_sem.core import normalize, otsu
from trust_nudge import nudge_test

import plots_common as common

DATA = Path("data/processed")
RAW_MASKS = Path("data/raw/Masks")
OUTPUT = Path("figures/examples.png")
TOLERANCE_PP = 5.0

# The three example regions and the ending each one should show.
EXAMPLES = [
    ("AsCast_Detail_Nital", "slow_fixes_it"),
    ("Q980_9h_AC_Overview_Nital", "first_guess_good"),
    ("Q980_0h_WC_Overview_Nital", "still_wrong"),
]

# Colors for the error maps (the 3 colorblind-checked method colors).
CORRECT_COLOR = "#00b894"  # aqua: carbide, and the method found it
MISSED_COLOR = "#257de0"  # blue: carbide, but the method missed it
EXTRA_COLOR = "#f47230"  # orange: not carbide, but the method called it carbide
OUTLINE_COLOR = "#ff00ff"  # magenta: the dataset's own color for eutectic carbide

# The dataset's 7 classes and their colors (data/raw/Classes.txt).
CLASS_COLORS = {
    "Austenite_AsCast": (0, 0, 255),
    "FreshMartensite_AsCast": (0, 255, 255),
    "EutecticCarbides_all": (255, 0, 255),
    "TemperedMartensite_Q980_inclSecCarb": (135, 100, 65),
    "SecondaryCarbides_Q980": (0, 255, 0),
    "TemperedMartensite_Q980_pure": (255, 255, 0),
    "RetainedAustenite_Q980_0h": (247, 148, 29),
}
# Plain-language names for the figure (the class name stays in the printout).
READABLE_CLASS_NAMES = {
    "Austenite_AsCast": "austenite",
    "FreshMartensite_AsCast": "fresh martensite",
    "EutecticCarbides_all": "eutectic carbide",
    "TemperedMartensite_Q980_inclSecCarb": "tempered martensite with secondary carbides",
    "SecondaryCarbides_Q980": "secondary carbides",
    "TemperedMartensite_Q980_pure": "tempered martensite",
    "RetainedAustenite_Q980_0h": "retained austenite",
}


# --- Loading -------------------------------------------------------------------


def load_photo(region_name, view):
    return np.load(DATA / "images" / f"{region_name}__{view}.npy")


def load_answer(region_name):
    return np.load(DATA / "labels" / f"{region_name}.npy").astype(bool)


def load_settings(results_csv):
    """Read one of Alexander's result tables into {region name: row}."""
    table = {}
    with open(results_csv, newline="") as file:
        for row in csv.DictReader(file):
            table[row["region"]] = row
    return table


def load_class_mask(region):
    """The 7-class mask of a region, cut to the same 1024 x 1024 window as the photos."""
    file_id = region["views"]["bse_high"]["file_id"]
    full = np.array(Image.open(RAW_MASKS / f"{file_id}_Mask.png").convert("RGB"))
    top, left, height, width = region["crop_yxhw"]
    return full[top:top + height, left:left + width]


# --- Rebuilding the masks (same steps as Alexander's measure functions) -----------


def darkness_mask(photo, blur):
    """Step 2, as in measure_darkness.measure_carbide_percent, but keep the mask."""
    blurred = ndimage.gaussian_filter(normalize(photo), blur)
    return blurred < otsu(blurred)


def dark_smooth_mask(photo, blur, darkness_weight):
    """Step 3, as in measure_dark_smooth.measure_carbide_percent, but keep the mask."""
    darkness, smoothness = make_scores(photo)
    mix = darkness_weight * darkness[blur] + (1 - darkness_weight) * smoothness
    return mix > otsu(mix)


def check_same_as_saved(mask, saved_row, label):
    """Stop if the rebuilt mask does not give the percentage Alexander's script saved."""
    rebuilt = 100 * mask.mean()
    saved = float(saved_row["guess_pct"])
    if abs(rebuilt - saved) > 0.051:  # the saved value is rounded to 0.1
        raise ValueError(f"{label}: rebuilt {rebuilt:.2f}% but the saved result says {saved}%")


# --- Drawing ------------------------------------------------------------------


def hex_to_rgb(color):
    return np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def error_map(photo, guess, answer):
    """Dimmed gray photo with colored pixels: found, missed, wrongly added."""
    gray = normalize(photo) * 0.6 + 0.2  # dim it, so the colors stand out
    picture = np.stack([gray, gray, gray], axis=-1)
    layers = [
        (guess & answer, CORRECT_COLOR, 0.45),
        (answer & ~guess, MISSED_COLOR, 0.75),
        (guess & ~answer, EXTRA_COLOR, 0.75),
    ]
    for where, color, strength in layers:
        picture[where] = strength * hex_to_rgb(color) + (1 - strength) * picture[where]
    return picture


def photo_with_outline(photo, answer):
    """Gray photo with the edge of the correct answer in magenta."""
    gray = normalize(photo)
    picture = np.stack([gray, gray, gray], axis=-1)
    edge = answer & ~ndimage.binary_erosion(answer, iterations=3)
    picture[edge] = hex_to_rgb(OUTLINE_COLOR)
    return picture


def show(ax, picture, title):
    ax.imshow(picture, interpolation="antialiased")
    ax.set_title(title, fontsize=9, color=common.TEXT_COLOR, loc="left")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def guess_title(name, guess, answer):
    error = abs(100 * guess.mean() - 100 * answer.mean())
    return f"{name}\nguess {100 * guess.mean():.1f}%, off by {error:.1f} pp", error


# --- Row stories --------------------------------------------------------------


def row_story(ending, first_error, slow_error, cost_ratio):
    """Text above each row, and a check that the numbers still tell that story."""
    if ending == "slow_fixes_it":
        ok = first_error > TOLERANCE_PP and slow_error <= TOLERANCE_PP
        text = "First guess far off; the slow photo fixes it.  Right decision: ask for another photo"
    elif ending == "first_guess_good":
        ok = first_error <= TOLERANCE_PP
        text = (f"First guess already within {TOLERANCE_PP:g} pp.  Right decision: accept "
                f"(the slow photo costs {cost_ratio:.0f}x more beam time)")
    else:
        ok = slow_error > TOLERANCE_PP
        text = "Still off after the slow photo.  Right decision: abstain"
    if not ok:
        print(f"WARNING: the numbers no longer match the story '{text}'. Pick another example.")
    return text


def wrongly_added_materials(guess, answer, class_mask):
    """Share of the wrongly added pixels per material, largest first."""
    extra = guess & ~answer
    shares = []
    for name, color in CLASS_COLORS.items():
        is_class = np.all(class_mask == color, axis=-1)
        count = np.count_nonzero(extra & is_class)
        if count:
            shares.append((count / np.count_nonzero(extra), name))
    return sorted(shares, reverse=True)


def main():
    regions = {r["roi"]: r for r in json.loads((DATA / "index.json").read_text())["regions"]}
    first_settings = load_settings("results/darkness/bse_low.csv")
    slow_settings = load_settings("results/dark_smooth/bse_high.csv")

    # "constrained" layout packs the pictures and titles tightly without overlaps.
    # Strips from top to bottom: header text, one strip per example, footer (legend + credit).
    figure = plt.figure(figsize=(12, 13.8), layout="constrained")
    strips = figure.subfigures(len(EXAMPLES) + 2, 1,
                               height_ratios=[0.5] + [4.1] * len(EXAMPLES) + [0.75])
    header, rows, footer = strips[0], strips[1:-1], strips[-1]

    for row_figure, (name, ending) in zip(rows, EXAMPLES):
        region = regions[name]
        answer = load_answer(name)
        fast_photo = load_photo(name, "bse_low")
        slow_photo = load_photo(name, "bse_high")

        # Rebuild both guesses with the settings Alexander's scripts chose for this region.
        first = first_settings[name]
        first_guess = darkness_mask(fast_photo, float(first["blur"]))
        check_same_as_saved(first_guess, first, f"{name} first guess")
        slow = slow_settings[name]
        slow_guess = dark_smooth_mask(slow_photo, int(slow["blur"]), float(slow["darkness_weight"]))
        check_same_as_saved(slow_guess, slow, f"{name} after slow photo")

        # Alexander's warning light for the first guess (no correct answer used).
        nudge_guess, warning = nudge_test(fast_photo, int(first["blur"]))
        if abs(nudge_guess - 100 * first_guess.mean()) > 1e-9:
            raise ValueError(f"{name}: the nudge test measured a different first guess")

        fast_dwell = region["views"]["bse_low"]["dwell_s"] * 1e6
        slow_dwell = region["views"]["bse_high"]["dwell_s"] * 1e6
        first_title, first_error = guess_title(
            f"First guess: fast photo ({fast_dwell:g} µs), darkness", first_guess, answer)
        first_title += f"\nwarning light (step 5a): {warning:.1f} pp"
        slow_title, slow_error = guess_title(
            f"After slow photo ({slow_dwell:g} µs): darkness + smoothness", slow_guess, answer)

        axes = row_figure.subplots(1, 3)
        show(axes[0], photo_with_outline(slow_photo, answer),
             f"Correct answer (outlined)\n{100 * answer.mean():.1f}% carbide")
        show(axes[1], error_map(fast_photo, first_guess, answer), first_title)
        show(axes[2], error_map(slow_photo, slow_guess, answer), slow_title)

        story = row_story(ending, first_error, slow_error, slow_dwell / fast_dwell)
        row_figure.suptitle(f"{name}.  {story}", x=0.0, ha="left", fontsize=10.5,
                            color=common.TEXT_COLOR)

        # For the "still wrong" row: what material are the wrongly added pixels really?
        if ending == "still_wrong":
            shares = wrongly_added_materials(slow_guess, answer, load_class_mask(region))
            top_share, top_class = shares[0]
            axes[2].set_xlabel(f"{100 * top_share:.0f}% of the orange pixels are "
                               f"{READABLE_CLASS_NAMES[top_class]}\n(dataset's 7-class mask)",
                               fontsize=8.5, color=common.SECONDARY_TEXT_COLOR)
            print(f"{name}: wrongly added pixels after the slow photo, by material:")
            for share, class_name in shares:
                print(f"  {100 * share:5.1f}%  {class_name}")

        print(f"{name}: first guess off by {first_error:.1f} pp (warning light {warning:.1f} pp), "
              f"after slow photo {slow_error:.1f} pp")

    header.text(0.0, 0.95, "Examples of our plan: fast photo first, slow photo if unsure (specimen held out)",
                va="top", fontsize=12.5, color=common.TEXT_COLOR)
    header.text(0.0, 0.05,
                "The trust rule that should make these decisions is not finished yet: the 'right decision' is judged "
                "with the correct answer. Warning light = step 5a nudge test, bigger = less sure.",
                va="bottom", fontsize=9, color=common.SECONDARY_TEXT_COLOR)

    # One legend for the whole figure.
    legend_items = [
        Patch(color=CORRECT_COLOR, label="Carbide, found"),
        Patch(color=MISSED_COLOR, label="Carbide, missed"),
        Patch(color=EXTRA_COLOR, label="Not carbide, wrongly added"),
        Line2D([], [], color=OUTLINE_COLOR, linewidth=2.5, label="Edge of the correct answer"),
    ]
    footer.legend(handles=legend_items, loc="upper left", bbox_to_anchor=(0.0, 1.0),
                  ncol=4, frameon=False, fontsize=9.5, borderaxespad=0)
    credit = ("Settings chosen on the two other specimens (specimen held out).\n"
              "Photos and masks: HCCI dataset, Bachmann, Stiefel, Müller & Mücklich, "
              "Zenodo 10.5281/zenodo.21931379 (CC BY 4.0), central 1024 x 1024 crop.")
    footer.text(0.0, 0.02, credit, va="bottom", fontsize=8, color=common.SECONDARY_TEXT_COLOR)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT, dpi=100)
    plt.close(figure)
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
