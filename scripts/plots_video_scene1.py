"""Video scene 1, the title: the fast and the slow BSE photo of the same spot, side by side.

Both photos show the same cut-out (the middle of one region) on the same gray
scale, so the only difference is how long the beam stayed on each pixel.
The labels "fast 0.3 µs" and "slow 10 µs" are the dwell times of these two
photos, read from data/processed/index.json.

Run from the repository root:
    python scripts/plots_video_scene1.py
Saves figures/video_scene1.png
"""

import json
from pathlib import Path

# Alexander's loader from step 2.
from measure_darkness import DATA, load_photo

from plots_common import SECONDARY_TEXT_COLOR
from plots_video_common import MEDIUM_TEXT, SMALL_TEXT, add_box, new_picture, save_picture, show_photo, write

OUTPUT = Path("figures/video_scene1.png")

TITLE = "Fast first, slow if unsure"
NAMES = "Alexander Granlund & Bogdan Olsson"
TEAM_LINE = "Chalmers  ·  Student team  ·  Problem 3.19"

REGION = "Q980_0h_WC_Overview_Nital"
FIRST_PIXEL = 256   # we show the middle 512 x 512 pixels, so the noise is easy to see in a video
LAST_PIXEL = 768

PHOTO_SIZE = 4.8    # inches: side of each square photo
GAP = 0.5           # inches between the two photos
PHOTO_BOTTOM = 2.75


def dwell_label(region, view):
    """The dwell time of one photo in microseconds, for example "0.3 µs"."""
    seconds = region["views"][view]["dwell_s"]
    return f"{seconds * 1e6:g} µs"


def main():
    # Find our region in the list of regions, to get the dwell times of its photos.
    regions = json.loads((DATA / "index.json").read_text())["regions"]
    region = None
    for candidate in regions:
        if candidate["roi"] == REGION:
            region = candidate

    fig = new_picture()
    write(fig, 8, 8.3, TITLE, size=54, weight="bold")

    # The fast photo on the left, the slow photo of the same spot on the right.
    left = (16 - 2 * PHOTO_SIZE - GAP) / 2
    for word, view in [("fast", "bse_low"), ("slow", "bse_high")]:
        photo = load_photo(REGION, view)[FIRST_PIXEL:LAST_PIXEL, FIRST_PIXEL:LAST_PIXEL]
        ax = add_box(fig, left, PHOTO_BOTTOM, PHOTO_SIZE, PHOTO_SIZE)
        show_photo(ax, photo)
        write(fig, left + PHOTO_SIZE / 2, PHOTO_BOTTOM - 0.45, f"{word} {dwell_label(region, view)}",
              size=MEDIUM_TEXT, weight="bold")
        left += PHOTO_SIZE + GAP

    write(fig, 8, 1.3, NAMES, size=MEDIUM_TEXT)
    write(fig, 8, 0.6, TEAM_LINE, size=SMALL_TEXT + 2, color=SECONDARY_TEXT_COLOR)

    save_picture(fig, OUTPUT)


if __name__ == "__main__":
    main()
