"""Measure carbide with two clues: carbide is DARK and SMOOTH.

The big idea, in plain words
----------------------------
In BSE photos, carbide grains are darker than the metal around them, and they
look smooth while the metal looks grainy. So for every pixel we ask two
questions:

1. How dark is it?            -> the "darkness map"
2. How smooth is the area?    -> the "smoothness map"

Why "ranks"? Some photos are lighter overall than others. That is what broke
the starter code: it learned one fixed gray value. So we do not use the raw
gray values. Instead we give every pixel a rank inside its own photo:
0 = the darkest/lowest pixel in this photo, 1 = the highest. Ranks do not
change if a whole photo is a bit lighter or darker.

Then we mix the two maps into one score and let Otsu (a classic method) pick
the best split into "carbide" and "not carbide" for this photo.

Words used below
----------------
- image : a 2D grid of numbers, one number per pixel (its brightness)
- mask  : a 2D grid of True/False, True = "this pixel is carbide"
- blur  : averaging each pixel with its neighbours, which removes noise.
          A bigger blur number means a stronger blur.
- weight: how much we trust darkness versus smoothness (0.75 = 75% darkness).
"""

import numpy as np
from scipy import ndimage

from .core import normalize, otsu

# The blur strengths and mixing weights we are allowed to try.
# The best ones are picked using only the training samples.
BLUR_CHOICES = [1.0, 2.0, 4.0, 8.0]
WEIGHT_CHOICES = [0.75, 0.5, 0.25]
# Note: weights 1.0 and 0.0 are left out on purpose. A single rank map has
# every value equally common, so Otsu has nothing to split. For "darkness
# only" we use measure_darkness_only() below instead.


# ---------------------------------------------------------------------------
# Small building blocks
# ---------------------------------------------------------------------------


def blur(image, strength):
    """Blur the image. Removes pixel noise; bigger strength = more blur."""
    return ndimage.gaussian_filter(image, strength)


def rank_within_image(values):
    """Replace every pixel by its rank in this image, from 0 (lowest) to 1 (highest)."""
    flat = values.ravel()
    order = np.argsort(flat, kind="stable")  # positions sorted from low to high
    ranks = np.empty(flat.size, dtype=np.float32)
    ranks[order] = np.linspace(0.0, 1.0, flat.size, dtype=np.float32)
    return ranks.reshape(values.shape)


def roughness_map(image):
    """How grainy the area around each pixel is (bigger = grainier).

    1. Keep only middle-sized detail: a light blur minus a stronger blur.
       Flat areas give about 0, grainy areas give big ups and downs.
    2. Square it (so ups and downs both count as positive).
    3. Average over a 15 x 15 pixel window.
    4. Take the square root to get back to brightness units.
    """
    detail = blur(image, 1.0) - blur(image, 4.0)
    average_wiggle = ndimage.uniform_filter(detail**2, size=15)
    average_wiggle = np.clip(average_wiggle, 0, None)  # tiny negative rounding errors -> 0
    return np.sqrt(average_wiggle)


# ---------------------------------------------------------------------------
# Method 1: darkness only (for comparison)
# ---------------------------------------------------------------------------


def measure_darkness_only(image, blur_strength):
    """Blur the photo, let Otsu pick a gray cut-off, call the darker side carbide."""
    photo = normalize(image)  # stretch brightness to 0..1
    smooth_photo = blur(photo, blur_strength)
    cut_off = otsu(smooth_photo)
    return smooth_photo < cut_off  # True where darker than the cut-off


# ---------------------------------------------------------------------------
# Method 2: darkness + smoothness
# ---------------------------------------------------------------------------


def prepare_maps(image):
    """Compute the darkness maps (one per blur) and the smoothness map once.

    These take a moment to compute, so we make them once per photo and reuse
    them while trying different settings.
    """
    photo = normalize(image).astype(np.float32)
    darkness = {}
    for strength in BLUR_CHOICES:
        # Minus sign: darker pixels should get a HIGHER rank.
        darkness[strength] = rank_within_image(-blur(photo, strength))
    # Minus sign: smoother pixels should get a HIGHER rank.
    smoothness = rank_within_image(-roughness_map(photo))
    return {"darkness": darkness, "smoothness": smoothness}


def measure_dark_and_smooth(maps, blur_strength, weight):
    """Mix darkness and smoothness into one score, split it with Otsu."""
    darkness = maps["darkness"][blur_strength]
    smoothness = maps["smoothness"]
    score = weight * darkness + (1.0 - weight) * smoothness
    cut_off = otsu(score)
    return score > cut_off  # True where the pixel is dark and smooth enough


# ---------------------------------------------------------------------------
# Picking the settings on training samples
# ---------------------------------------------------------------------------


def fraction_error(mask, true_mask):
    """How far off the carbide fraction is (0.10 = 10 percentage points)."""
    return abs(mask.mean() - true_mask.mean())


def choose_blur_for_darkness_only(training_images, training_truths):
    """Try every blur on the training photos; keep the one with the smallest average error."""
    best_blur, best_error = None, None
    for strength in BLUR_CHOICES:
        errors = []
        for image, truth in zip(training_images, training_truths):
            mask = measure_darkness_only(image, strength)
            errors.append(fraction_error(mask, truth))
        average_error = np.mean(errors)
        if best_error is None or average_error < best_error:
            best_blur, best_error = strength, average_error
    return best_blur


def choose_settings_for_dark_and_smooth(training_maps, training_truths):
    """Try every (blur, weight) pair on the training photos; keep the best pair."""
    best_settings, best_error = None, None
    for strength in BLUR_CHOICES:
        for weight in WEIGHT_CHOICES:
            errors = []
            for maps, truth in zip(training_maps, training_truths):
                mask = measure_dark_and_smooth(maps, strength, weight)
                errors.append(fraction_error(mask, truth))
            average_error = np.mean(errors)
            if best_error is None or average_error < best_error:
                best_settings, best_error = (strength, weight), average_error
    return best_settings
