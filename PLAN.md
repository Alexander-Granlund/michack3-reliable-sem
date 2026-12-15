# Plan

Written Tuesday Dec 15. Finish Thursday Dec 17 evening (hard deadline Friday Dec 18, 05:59 Swedish time).
Words in **bold** are explained in the glossary at the bottom.

## What we know so far

1. **The task.** For each picture region, guess what percentage of the area is **carbide**.
   Then decide: **accept** the guess, **re-image** (look at another photo of the same spot), or **give up** (abstain).
2. **The data is complete.** 3 metal samples, 12 regions, 4 photos of each region
   (**BSE** and **SE**, each with a fast and a slow scan), and 1 correct answer (**mask**) per region.
3. **The bar to beat.** Ignoring the image and always guessing the average from the training samples is off by
   **14.26 percentage points** (**pp**) on average. That simple guess beats every image method in the starter code.
   Any method we build must beat 14.26 pp to be worth anything.
4. **Why the starter fails.** In BSE photos, carbides are *darker* than the metal around them in all 12 regions.
   But how dark "dark" is shifts from sample to sample. The starter learns one fixed **cut-off** gray value,
   and that value is wrong for the sample it has not seen.
5. **BSE gives the number, SE is a second opinion.** BSE shows carbides clearly. SE contrast is weak and sometimes
   even goes the other way, so we use SE only to double-check.
6. **Who does what:** see [TEAM.md](TEAM.md).

## Today (Tuesday)

- Look through the 12 region pictures (`python scripts/show_views.py`, output in `results/views/`).
- Do microscopy lesson 2 (why SE and BSE images look different).
- Check in with your teammate: did they get the repo running and read TEAM.md?
- Rest. Tomorrow is the main coding day.

## Wednesday morning: a better measurement

- Instead of one fixed cut-off for all images, pick a **cut-off per image** (for example **Otsu**).
- Compare it against the 14.26 pp **baseline**, using the same **held-out** test as the starter.
- Write the result in DECISIONS.md, whatever it is (a method that does not help is also a result).

## Wednesday lunch: sync

Pull each other's work and update DECISIONS.md together.

## Wednesday afternoon: the trust rule

- Measure on the fast BSE photo first.
- Compare with a second view (slow BSE or SE). If they agree, accept. If they disagree, re-image or give up.
- Report the error *and* the **coverage**, so giving up on everything cannot look good.

## Wednesday evening: sync

Same as lunch.

## Thursday

- Optional extra: smarter choice of *which* extra photo to request, weighing its **cost**.
- Figures, the 1–2 page summary, and the 2-minute video. Finish by the evening.

## Glossary

- **Carbide**: very hard grains inside the cast iron. In BSE photos they look like smooth, darker patches.
- **Matrix**: the metal around the carbides. Usually lighter and grainy-looking.
- **SEM**: scanning electron microscope. It builds a picture by sweeping a beam of electrons over the surface.
- **BSE** (backscattered electrons): one kind of detector signal. Mostly shows differences in material.
- **SE** (secondary electrons): the other detector signal. Mostly shows surface shape and edges.
- **Dwell time**: how long the beam stays on each pixel. Short (fast scan, 0.3–0.5 µs) is noisy; long (slow scan, 10 µs) is cleaner but costs more time.
- **Mask**: the correct answer image, where every pixel is marked carbide or not. Made by people, so approximately right.
- **pp (percentage points)**: the plain difference between two percentages. Guessing 30% when the truth is 40% is 10 pp off.
- **MAE** (mean absolute error): the average of how many pp we are off, ignoring the sign.
- **Baseline**: the simple method we compare against. Ours is "always guess the training average", 14.26 pp.
- **Cut-off (threshold)**: a gray value; pixels darker than it are called carbide.
- **Otsu**: a classic way to pick a cut-off for each image on its own, by splitting the image's gray values into two groups.
- **Held-out test**: we train on two samples and test on the third, which the method has never seen, then rotate. This checks the method works on new material.
- **Coverage**: the share of regions where the method accepts its answer instead of giving up.
- **Cost**: in this challenge, extra photos cost more the longer their dwell time.
