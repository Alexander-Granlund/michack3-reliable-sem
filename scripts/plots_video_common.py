"""Shared helpers for the video pictures (scripts/plots_video_scene*.py).

The pictures are shown in a video, so each one is 1920 x 1080 pixels (16:9)
with big text and few words.

No number is typed in by hand. The overall numbers are read from
figures/results_table.csv (the same table as figures/results_table.md).
"""

import csv
from pathlib import Path

import matplotlib.patheffects as patheffects
import matplotlib.pyplot as plt
import numpy as np

# Alexander's step 2 script knows where the data is.
from measure_darkness import DATA
from plots_common import TEXT_COLOR

RESULTS_TABLE = Path("figures/results_table.csv")

FIGURE_SIZE = (16, 9)  # inches
DPI = 120              # 16 x 120 = 1920 pixels wide, 9 x 120 = 1080 pixels high

# Text sizes in points. On a 1080-pixel-high picture, 44 points is about 73 pixels.
BIG_TEXT = 44
MEDIUM_TEXT = 30
SMALL_TEXT = 22

# Two colours with one meaning each, the same in every video picture.
CARBIDE_COLOR = "#00b894"  # aqua outline: the real carbide (the answer mask)
ANSWER_COLOR = "#257de0"   # blue fill: what the computer calls carbide


def table_error(block, policy):
    """Average error (MAE in pp) of one row of figures/results_table.csv."""
    with open(RESULTS_TABLE, newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if row["Block"] == block and row["Policy"] == policy:
                return float(row["MAE (pp)"])
    raise ValueError(f"No row '{block}' / '{policy}' in {RESULTS_TABLE}")


def load_answer(region_name):
    """The answer mask as a map: True where the pixel really is carbide."""
    return np.load(DATA / "labels" / f"{region_name}.npy").astype(bool)


def new_picture():
    """An empty white 16:9 picture."""
    return plt.figure(figsize=FIGURE_SIZE, dpi=DPI, facecolor="white")


def add_box(fig, left, bottom, width, height):
    """Add a drawing area. All four numbers are in INCHES from the bottom-left corner."""
    return fig.add_axes([left / FIGURE_SIZE[0], bottom / FIGURE_SIZE[1],
                         width / FIGURE_SIZE[0], height / FIGURE_SIZE[1]])


def show_photo(ax, photo):
    """Show a photo in gray. Always the same gray scale (0 = black, 255 = white)."""
    ax.imshow(photo, cmap="gray", vmin=0, vmax=255)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)


def outline(ax, pixel_map, color=CARBIDE_COLOR, width=3):
    """Draw a line around the True areas of a map, with a thin dark edge so it shows on any gray."""
    lines = ax.contour(pixel_map, levels=[0.5], colors=[color], linewidths=width)
    lines.set_path_effects([patheffects.withStroke(linewidth=width + 2, foreground="#191919")])


def write(fig, x, y, text, size=MEDIUM_TEXT, color=TEXT_COLOR, weight="normal", align="center"):
    """Write text on the picture. x and y are in INCHES from the bottom-left corner."""
    fig.text(x / FIGURE_SIZE[0], y / FIGURE_SIZE[1], text, fontsize=size, color=color,
             fontweight=weight, ha=align, va="center")


def save_picture(fig, path):
    """Save the picture as a PNG of exactly 1920 x 1080 pixels."""
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"Saved {path}")


def colour_in(photo, pixel_map, color=ANSWER_COLOR, strength=0.6):
    """Return the photo as a colour picture, with the True pixels of a map tinted in one colour."""
    gray = photo.astype(float) / 255
    picture = np.stack([gray, gray, gray], axis=-1)
    red, green, blue = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    tint = np.array([red, green, blue])
    picture[pixel_map] = (1 - strength) * picture[pixel_map] + strength * tint
    return picture


def show_picture(ax, picture):
    """Show a colour picture (from colour_in) without axes."""
    ax.imshow(picture)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
