"""Video scene 3, "How we measure": one fast photo in 3 steps.

    photo  ->  blurred  ->  carbide coloured in

These are the steps of Alexander's step 2 (scripts/measure_darkness.py): blur
the photo, let Otsu pick a cut-off for THIS photo, call every darker pixel
carbide. The blur strength is the one the fair test used for this region
(results/trust_rule_full/decisions.csv). The script stops if its carbide % is
not exactly the one Alexander's function gives.

Text on the picture, read from figures/results_table.csv:
    Fast photo, darkness:               the row "Darkness only (step 2) on the fast scan"
    Slow photo, darkness + smoothness:  the row "Darkness + smoothness (step 3) on the slow scan"

Run from the repository root (results/trust_rule_full must exist, see figures/README.md):
    python scripts/plots_video_scene3.py
Saves figures/video_scene3.png
"""

from pathlib import Path

from scipy import ndimage

# The starter's helpers and Alexander's step 2 functions.
from reliable_sem.core import normalize, otsu
from measure_darkness import load_photo, measure_carbide_percent

from plots_common import SECONDARY_TEXT_COLOR
from plots_examples import DECISIONS, load_decisions
from plots_video_common import (BIG_TEXT, MEDIUM_TEXT, add_box, colour_in, new_picture, save_picture, show_photo,
                                show_picture, table_error, write)

OUTPUT = Path("figures/video_scene3.png")
REGION = "Q980_9h_AC_Detail_Vilella"  # the third photo of scene 2
VIEW = "bse_low"                      # the fast BSE photo

PHOTO_SIZE = 4.4   # inches: side of each square picture
GAP = 0.9          # inches between two pictures (room for an arrow)
PHOTO_BOTTOM = 3.6
MEASUREMENTS = "Ours: measurement only (no decisions)"  # the block of the results table we read from


def main():
    photo = load_photo(REGION, VIEW)
    blur_strength = int(load_decisions(DECISIONS)[REGION]["fast_blur"])

    # Alexander's step 2, one line at a time, so that we can show the picture after each step.
    stretched = normalize(photo)                                  # brightness from 0 to 1
    blurred = ndimage.gaussian_filter(stretched, blur_strength)   # step 1: blur
    is_carbide = blurred < otsu(blurred)                          # step 2: darker than this photo's cut-off

    # Check: our three lines must give exactly the carbide % of Alexander's function.
    if is_carbide.mean() * 100 != measure_carbide_percent(photo, blur_strength):
        raise ValueError("The steps shown are not the same as measure_darkness.measure_carbide_percent")

    fig = new_picture()
    total_width = 3 * PHOTO_SIZE + 2 * GAP
    left = (16 - total_width) / 2
    titles = ["1  Fast photo", "2  Blur it", "3  Dark = carbide"]
    for step, title in enumerate(titles):
        ax = add_box(fig, left, PHOTO_BOTTOM, PHOTO_SIZE, PHOTO_SIZE)
        if step == 0:
            show_photo(ax, photo)
        elif step == 1:
            show_photo(ax, blurred * 255)   # back to the 0-255 gray scale of the photo
        else:
            show_picture(ax, colour_in(photo, is_carbide))
        write(fig, left + PHOTO_SIZE / 2, PHOTO_BOTTOM + PHOTO_SIZE + 0.45, title, size=MEDIUM_TEXT, weight="bold")
        if step < 2:   # an arrow to the next step
            write(fig, left + PHOTO_SIZE + GAP / 2, PHOTO_BOTTOM + PHOTO_SIZE / 2, "→", size=60,
                  color=SECONDARY_TEXT_COLOR)
        left += PHOTO_SIZE + GAP

    # The two results. The video script says "10" for the fast photo: the table value rounded to a whole number.
    fast_error = table_error(MEASUREMENTS, "Darkness only (step 2) on the fast scan")
    slow_error = table_error(MEASUREMENTS, "Darkness + smoothness (step 3) on the slow scan")
    write(fig, 4.3, 2.45, "Fast photo, darkness", size=MEDIUM_TEXT)
    write(fig, 4.3, 1.35, f"{fast_error:.0f} points off", size=BIG_TEXT + 8, weight="bold")
    write(fig, 11.55, 2.45, "Slow photo, darkness + smoothness", size=MEDIUM_TEXT)
    write(fig, 11.55, 1.35, f"{slow_error:.1f} points off", size=BIG_TEXT + 8, weight="bold")

    save_picture(fig, OUTPUT)


if __name__ == "__main__":
    main()
