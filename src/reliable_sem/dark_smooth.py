"""Carbide = dark AND smooth.

Plain-language idea
-------------------
In BSE images carbides are darker than the metal around them, and they look
smooth while the metal looks grainy. We turn each image into two maps:

* darkness:   how dark each pixel is after a light blur (blur removes noise)
* smoothness: how little the brightness wiggles in a small patch

Both maps are converted to *ranks within the image* (0 = lowest pixel in this
image, 1 = highest). Ranks do not care whether the whole image is lighter or
darker than another one, which is exactly what broke the starter's fixed
cut-off. We mix the two maps with a weight and split the mix into two groups
with Otsu, so the final cut-off is also chosen per image.

Only two settings are learned: the blur amount and the mixing weight. They are
picked on the training specimens only (see ``fit``), never on the test one.
"""

from __future__ import annotations

import itertools

import numpy as np
from scipy import ndimage as ndi

from .core import normalize, otsu

BLURS = (1.0, 2.0, 4.0, 8.0)
# Weight on darkness; the rest goes to smoothness. 1.0 and 0.0 are left out on
# purpose: a single rank map is perfectly flat (every value equally common), so
# Otsu has nothing to split. Use DarknessOnlyModel for a darkness-only measurement.
WEIGHTS = (0.75, 0.5, 0.25)


def to_rank(values):
    """Rank of every pixel inside its own image, scaled to 0..1."""
    flat = values.ravel()
    order = np.argsort(flat, kind="stable")
    rank = np.empty(flat.size, dtype=np.float32)
    rank[order] = np.linspace(0.0, 1.0, flat.size, dtype=np.float32)
    return rank.reshape(values.shape)


def roughness(image, fine=1.0, coarse=4.0, window=15):
    """How much brightness wiggles around each pixel (bigger = grainier).

    We keep only middle-sized detail (fine blur minus coarse blur), square it,
    average it over a small window and take the square root.
    """
    detail = ndi.gaussian_filter(image, fine) - ndi.gaussian_filter(image, coarse)
    return np.sqrt(np.clip(ndi.uniform_filter(detail**2, window), 0, None))


def maps(image):
    """Return (darkness rank for each blur, smoothness rank). Computed once per image."""
    a = normalize(image).astype(np.float32)
    dark = {b: to_rank(-ndi.gaussian_filter(a, b)) for b in BLURS}
    smooth = to_rank(-roughness(a))
    return dark, smooth


def segment(dark, smooth, blur, weight):
    score = weight * dark[blur] + (1.0 - weight) * smooth
    return score > otsu(score)


class DarkSmoothModel:
    def __init__(self):
        self.blur = None
        self.weight = None

    def fit(self, cached_maps, truths):
        """Pick blur and weight with the smallest mean fraction error on training regions."""
        best = None
        for blur, weight in itertools.product(BLURS, WEIGHTS):
            errors = [
                abs(segment(d, s, blur, weight).mean() - truth.mean())
                for (d, s), truth in zip(cached_maps, truths)
            ]
            score = float(np.mean(errors))
            if best is None or score < best[0]:
                best = (score, blur, weight)
        _, self.blur, self.weight = best
        return self

    def predict(self, dark_smooth):
        dark, smooth = dark_smooth
        mask = segment(dark, smooth, self.blur, self.weight)
        return mask, float(mask.mean())


class DarknessOnlyModel:
    """Comparison method: blur, then Otsu cut-off per image, carbide = darker side.

    No ranks and no smoothness. The blur amount is picked on training regions.
    """

    def __init__(self):
        self.blur = None
        self.weight = 1.0

    @staticmethod
    def masks(image):
        a = normalize(image).astype(np.float32)
        out = {}
        for b in BLURS:
            s = ndi.gaussian_filter(a, b)
            out[b] = s < otsu(s)
        return out

    def fit(self, cached_masks, truths):
        self.blur = min(
            BLURS,
            key=lambda b: np.mean(
                [abs(m[b].mean() - t.mean()) for m, t in zip(cached_masks, truths)]
            ),
        )
        return self

    def predict(self, masks):
        mask = masks[self.blur]
        return mask, float(mask.mean())
