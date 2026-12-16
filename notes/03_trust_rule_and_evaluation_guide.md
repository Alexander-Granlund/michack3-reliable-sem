# Trust-Rule Design, Uncertainty Concepts, and Evaluation Guide

> **Author:** Worker 3 (Research & Words) — written for Wednesday afternoon's trust-rule work.
> **Purpose:** Explain in plain language how `src/reliable_sem/benchmark.py` scores every method, why the starter `QualityGate` fails so badly, what real computer-science concepts (selective prediction, Otsu separability) apply here, and which simple, physics-grounded trust signals Alex can test in code. **Zero code changes here — pure concepts and math.**

---

## 1. How the Challenge Actually Scores You (`benchmark.py` & `docs/evaluation.md`)

Understanding every number in `summary.json` and `roi_results.csv` prevents hidden evaluation mistakes.

### A. Specimen-held-out cross-validation (3 folds)
- There are 3 specimens (`AsCast`, `Q980_0h_WC`, `Q980_9h_AC`), each with 4 regions (12 regions total).
- Each fold **trains on 2 specimens (8 regions)** and **tests on the 3rd specimen (4 regions)** — repeating 3 times so every specimen is tested unseen once.
- **Strict no-leakage rule (`docs/evaluation.md` #2):** Held-out answer masks may **never** be used to pick thresholds, blur sizes, weights, polarity, risk-gate weights, or accept/abstain cut-offs. The `Replay` class enforces this at test time by storing no labels.
- **Macro-averaging (`benchmark.py` lines 30–83):** Metrics are averaged across the 4 regions *inside* each specimen first, and then averaged equally across the 3 specimens. Always keep per-specimen scores visible too!

### B. Every metric you must report
| Metric | Formula / Meaning | Why it matters |
|---|---|---|
| **Fraction MAE (pp)** | `100 × |predicted_fraction - reference_fraction|`, averaged over **accepted** regions | Main measurement accuracy in percentage points. Bar to beat: **14.26 pp** (training-mean guess). |
| **Segmentation IoU** | `(pred ∩ truth) / (pred ∪ truth)` on binary masks (0 to 1; higher is better) | Checks that the method actually found the right carbide pixels, not just a lucky cancelling fraction! (`null` for training-mean guess.) |
| **Accepted Coverage** | `(# accepted regions) / (# total regions)` | Fraction of regions where the method accepts its answer instead of abstaining. Without coverage, rejecting 11/12 regions could fake a low MAE! |
| **Wrong-stop rate (of ALL)** | `(# accepted regions with error > tolerance) / (# all regions)` | Out of all regions presented, how often did the workflow stop confidently with an unacceptable error (> 5 pp default)? |
| **Wrong-stop rate (of ACCEPTED)** | `(# accepted regions with error > tolerance) / (# accepted regions)` | Out of the measurements the user was told to *trust*, what fraction were actually wrong (> 5 pp)? **You must report BOTH denominators** (`docs/evaluation.md` #9). |
| **Proxy Cost** | `sum(dwell_µs × 1,024 × 1,024)` across **every distinct view requested** (re-reading a cached view is free) | Remember: upgrading pays for **both** low and high! Dividing by `1,048,576` pixels (as Worker 2 does in `plots_common.py`) turns this into **µs per pixel**, which is much easier to read: `0.3–0.5 µs/px` (low only) vs. `10.3–10.5 µs/px` (low + high). |

### C. Four sneaky evaluation rules in `docs/evaluation.md` you MUST NOT miss
1. **Multi-seed random baseline (`#10`):** Never compare your upgrade rule only against a single random seed (like default `seed=17`)! Run `budget_matched_random` over **20 fixed seeds (`0–19`)** and report the **mean + range/std** of random upgrades at the **exact same extra cost**.
2. **Multiple budgets (`#10`):** Don't evaluate at only one budget (`upgrade_fraction = 0.5`). Sweep across budgets (e.g., upgrading 0, 1, 2, 3, 4 regions per specimen, or varying your trust threshold) to plot the full **error–cost–coverage tradeoff**.
3. **Batch vs. Sequential policy (`#5`):**
   - The starter `QualityGate` is a **batch policy**: it collects `bse_low` for all 4 regions first, ranks them, and upgrades the top `k` regions.
   - A **sequential (per-image) policy** looks at *one* region at a time and decides immediately ("accept / request another view / abstain") using a cut-off learned *only* on the 2 training specimens. `docs/evaluation.md` specifically notes that a sequential controller is a welcome extension—and warns **never** to call a batch ranker a "per-frame stopping controller."
4. **Honest empty-fold handling (`#9`):** If your abstention rule rejects *all 4 regions* of one held-out specimen, `summarize()` skips that empty specimen when averaging `mae_pp`! Always check per-specimen coverage so an empty fold never hides behind a good average.

---

## 2. Why the Starter `QualityGate` Failed So Badly (Plain-Language Diagnosis)

Looking at `src/reliable_sem/core.py` (lines 77–88 and 179–214) and `benchmark.py` (lines 142–144), there are **three concrete reasons** the starter quality gate scored *worse* than random upgrades (`22.35 pp` vs `19.48 pp` fitted; `15.09 pp` vs `14.43 pp` Otsu) and catastrophically failed abstention (`50.90 pp` at 1/12 accepted!):

1. **Fitting 4 regression weights on tiny cross-specimen data (only 2 training specimens = 8 ROIs):**
   - `QualityGate.fit()` extracts 3 features from `bse_low`:
     - `stability`: how much the predicted carbide fraction changes if you nudge the threshold by `±0.04`.
     - `noise`: standard deviation of `(image - gaussian_filter(image, 1))`.
     - `contrast`: `std(image)` after 1st–99th percentile stretching.
   - It cross-fits between the 2 training specimens (train on specimen A → predict specimen B's error, and vice versa) and fits a linear equation: $\text{risk} = w_0 + w_1 \cdot \text{stability} + w_2 \cdot \text{noise} + w_3 \cdot \text{contrast}$.
   - With only 2 training specimens, linear weights easily pick up the wrong sign when extrapolated to a 3rd specimen with a different heat treatment!
2. **How it gave `AsCast_Detail_Nital` a `0.0 pp` risk score while missing by `51 pp`!**
   - In `AsCast_Detail_Nital`, the pitch-black boundary trenches are sharply separated from the gray carbides and white matrix. Nudging Otsu's threshold by `±0.04` around those pitch-black trenches barely changes the ~11% outline area (`stability` looks super low!), so the linear model predicts a **negative** error, which line 214 clips with `max(0.0, ...)` → **`0.0 pp` risk!**
   - As a result, `quality_gate_abstain` **accepted** `AsCast_Detail_Nital` (51 pp error!) and **rejected** the 3 other AsCast regions that were only 2–4 pp off!
3. **Stale risk score after upgrading (`benchmark.py` line 142–144):**
   - Even after spending `10.5M` cost units to acquire `bse_high`, the starter's `quality_gate_abstain` **still checks the old `bse_low` risk score** (`scores[i] * 100 > tolerance_pp`) to decide whether to accept or abstain! So it literally pays for a slow scan and then throws the clean answer away anyway. A proper trust rule must **re-evaluate confidence on the newly acquired view**!

---

## 3. Core CS Concepts Behind This Problem (For Your Learning!)

### Concept 1: Selective Prediction & Risk–Coverage Curves
In machine learning, letting a system say *"I'm not sure — I abstain"* instead of forcing a wild guess is formally called **selective prediction** (or **classification with a reject option**, introduced by Chow [1957] and popularized for modern vision models by Geifman & El-Yaniv [2017, 2019]).
- Every selective system has a **prediction function** $f(x)$ (our carbide % estimate) and a **confidence / risk score** $g(x)$ (how trustworthy the estimate is).
- By sliding a cut-off $\tau$ on $g(x)$ (accept only when risk $\le \tau$), you sweep out a **Risk–Coverage Curve**:
  - At **100% coverage** (accept all 12 regions), risk = overall MAE.
  - As you tighten $\tau$ (lower coverage, e.g., 83%, 67%, 50%), a **good** trust score rejects the *worst* errors first, so **conditional MAE drops smoothly downward**.
  - A **broken** trust score (like the starter gate!) rejects the *good* predictions and keeps the *bad* ones, so conditional MAE actually goes **UP** as coverage drops (from 22.35 pp to 50.90 pp!).

### Concept 2: Otsu's Built-In Separability Score $\eta$ (and Why 3-Population Histograms Break 2-Class Otsu)
In Nobuyuki Otsu's original 1979 paper (*IEEE Trans. SMC*, 1979), Otsu didn't just invent the threshold $k^*$—he also defined a **goodness / separability measure $\eta$**:
$$\eta(k^*) = \frac{\sigma_B^2(k^*)}{\sigma_T^2} \in [0, 1]$$
where $\sigma_B^2$ is the **between-class variance** (how far apart the two groups' average brightnesses are) and $\sigma_T^2$ is the **total variance** of all pixels in the image.
- **Plain-language meaning:**
  - $\eta$ near **1.0** means the image cleanly splits into two tight, well-separated brightness peaks (easy bimodal histogram!).
  - Low $\eta$ means the brightnesses are smeared together in one blob or have heavy overlap (noisy fast scan or heavily speckled matrix!).
- **Watch out for the 3-peak trap (`AsCast_Detail_Nital`):** If an image has *three* distinct peaks — pitch-black boundary trenches (11%), medium-gray carbides (62%), bright matrix (27%) — 2-class Otsu can still get a decent $\eta$ while splitting "black trenches vs. everything else," **unless** you blur/suppress the thin trenches first (or check whether the "dark" class is mostly thin edges vs. solid blobs!).

### Concept 3: The Cost Geometry of Our 4 Views (A Big Strategic Insight!)
Look at the exact replay costs for a `1024 × 1024` crop (`data/selection.csv` & `docs/evaluation.md`):
- **`bse_low`** (always paid first): **0.3 or 0.5 µs/px** (`0.31M` or `0.52M` cost units)
- **`se_low`** (optional cheap second view!): **0.3 or 0.5 µs/px** (**same tiny cost** as `bse_low` — **20× to 33× cheaper** than `bse_high`!)
- **`bse_high`** (expensive clean view): **10.0 µs/px** (`10.49M` cost units)
- **`se_high`** (expensive topographic view): **10.0 µs/px** (`10.49M` cost units)

**What this means strategically:**
- Requesting `bse_high` is a **big** investment (~21× to 34× the initial cost), so you only want to request it on regions where `bse_low` is genuinely unreliable *and* `bse_high` is likely to help (like noisy 0.3 µs scans or images where texture/smoothness is needed to separate secondary carbides from eutectic carbides!).
- Meanwhile, requesting `se_low` costs almost nothing extra (~+1× the initial cost). Even if SE is too weak to measure carbide % directly, it is cheap to test whether `se_low` helps as a **sanity check** (e.g., checking whether predicted carbide edges line up with bright SE edge halos, or detecting charging dust blobs!).

---

## 4. Concrete, Simple Trust Signals for Alex to Test (Wednesday Afternoon Menu)

All of these are **physics-grounded, beginner-friendly, zero-ML (or 1-threshold) ideas** that avoid fitting unstable multi-feature regressions on 2 specimens. Every single one uses **only the acquired image(s)** and can be evaluated fairly in the 3-fold specimen-held-out loop:

### Stage 1: Deciding on `bse_low` — *Accept now, or Request `bse_high`?*

| Idea | How it works (in plain words) | Why it makes physical sense | Potential weakness to check |
|---|---|---|---|
| **1. Fast-scan noise / streaking detector** | Measure high-frequency pixel noise on `bse_low` (and/or compare horizontal vs. vertical pixel differences to spot scan-line streaking). If noise > cut-off, request `bse_high`. | Directly catches the noisy **0.3 µs** Nital fast scans (`AsCast_Overview_Nital`, `Q980_9h_AC_Overview_Nital`, `Q980_0h_WC_Overview_Nital`) where shot noise blurs carbides and breaks smoothness! | Doesn't catch clean-looking `0.5 µs` Vilella images where **secondary carbides** fool darkness-only measurement (`Q980_9h_AC_Detail_Vilella`!). |
| **2. Multi-scale / blur disagreement on `bse_low`** | Run your fast measurement at two blur levels (e.g., small blur vs. medium blur, or raw Otsu vs. blurred Otsu). Compute `|frac_small_blur - frac_large_blur|`. Big jump = unreliable! | **Think about `AsCast_Detail_Nital` and `Q980_9h_AC_Detail_Vilella`!** On `AsCast_Detail_Nital`, raw Otsu gets 11% (black trenches) while blurred Otsu jumps massively toward ~60%! On `Q980_9h_AC_Detail_Vilella`, fine speckled secondary carbides change a lot under blurring! A clean, easy image barely changes when blurred! | Must verify on all 12 regions whether easy regions stay stable while hard ones jump! |
| **3. Darkness-only vs. Darkness+Smoothness disagreement** | Compare the fraction from *blurred darkness* against the fraction from *darkness + smoothness* (or check how strongly darkness and smoothness correlate across pixels). | In clean `AsCast`, dark pixels are smooth. In `Q980` (speckled martensite + secondary carbides) or noisy 0.3 µs scans, darkness and smoothness disagree strongly — signaling *"we need `bse_high` so smoothness works reliably!"* | Remember: on noisy 0.3 µs Nital `bse_low`, smoothness is corrupted by shot noise — which actually *creates* a big disagreement, potentially flagging exactly the right regions to upgrade! Worth testing! |
| **4. Mask "blobbiness" / edge-to-area sanity check** | Check what fraction of predicted "carbide" pixels are near an edge (thin outlines or tiny scattered speckles vs. solid monolithic grains). | Physically, eutectic carbides are **solid blobs**, NOT thin outlines (`AsCast_Detail_Nital` starter Otsu = 11% thin rings!) and NOT scattered dust (`Q980_9h_AC_Detail_Vilella` secondary carbides!). High perimeter-to-area ratio screams *"threshold caught trenches or matrix speckles, NOT eutectic carbides!"* | Overview carbides are naturally thinner than Detail carbides (5.4× scale difference!), so check Overview vs. Detail carefully. |

### Stage 2: After `bse_high` (or on accepted `bse_low`) — *Accept, or Abstain?*

| Idea | How it works (in plain words) | Why it makes physical sense |
|---|---|---|
| **A. Cross-view revision jump (`|frac_low - frac_high|`)** | After requesting `bse_high`, compare the new `bse_high` answer to the old `bse_low` answer. If they agree closely → high confidence (**accept**). Wait: be careful! Sometimes `bse_low` was genuinely wrong (noisy) and `bse_high` *fixed* it (`Q980_9h_AC_Overview_Nital`: 33.9% → 18.9% vs. 20.9% truth!). | **Subtle trap to learn!** A big jump between `bse_low` and `bse_high` does *not* automatically mean `bse_high` is bad — it often means `bse_high` *rescued* a bad `bse_low`! Instead, judge final abstention from uncertainty **on `bse_high` itself**! |
| **B. Post-upgrade uncertainty on `bse_high` (Darkness vs. Smoothness conflict!)** | On `bse_high`, compute the carbide % using *darkness alone* vs. *darkness + smoothness* (or check threshold sensitivity / Otsu separability $\eta$ on the combined score map). | **Think about the two biggest exploratory misses!** In `Q980_0h_WC_Overview_Nital` (smooth retained austenite) and `AsCast_Detail_Vilella` (smooth as-cast austenite), there is a third smooth-but-brighter phase that makes the combined darkness+smoothness histogram less cleanly bimodal and more sensitive to the weight/threshold! Testing whether that sensitivity flags those hard cases is a super clean hypothesis! |
| **C. Optional SE agreement check (`se_low` or `se_high`)** | Check whether the predicted carbide boundary pixels line up with bright edges / gradients in SE. | Physically, eutectic carbides sit raised in relief after etching, creating crisp SE edges right on the carbide perimeter. If a predicted "carbide" mask cuts randomly through flat regions with no SE edge (like smooth austenite or dark matrix speckles), boundary alignment with SE will be weak! |

---

## 5. Step-by-Step Sanity Checklist Before Claiming a Result

When Alex runs any new measurement or trust-rule experiment, check these 6 questions before writing the result into `DECISIONS.md`:

1. **No test leakage?** Were *all* parameters (blur radius, smoothness weight, upgrade cut-off, abstain cut-off) chosen using **only the 2 training specimens** in each fold?
2. **Beats 14.26 pp?** Does our measurement beat the training-mean guess (14.26 pp) on held-out specimens—and does segmentation **IoU** improve too (proving it found real carbides, not lucky cancelling errors)?
3. **Beats equal-budget random upgrades across 20 seeds (`0–19`)?** Does our trust rule pick better regions to upgrade than choosing randomly at the exact same cost?
4. **Honest coverage?** When abstaining, does conditional MAE genuinely drop *while keeping useful coverage* (e.g., accepting 60–90% of regions, not rejecting almost everything), and are **all 3 specimens** represented?
5. **Both wrong-stop rates reported?** Did we report wrong-stop fraction of **all** regions *and* of **accepted** regions?
6. **Honest caveats documented?** Remember: only 3 specimens exist, and we inspected the 12 regions while designing the features (so report design-level optimism openly, just as Alexander already did in `DECISIONS.md`!).

---

## 6. References
- N. Otsu, *A Threshold Selection Method from Gray-Level Histograms*, IEEE Transactions on Systems, Man, and Cybernetics, 9(1), 62–66 (1979).
- C. K. Chow, *An optimum character recognition system using decision functions*, IRE Transactions on Electronic Computers, EC-6(4), 247–254 (1957).
- Y. Geifman and R. El-Yaniv, *Selective Classification for Deep Neural Networks*, NeurIPS (2017); *SelectiveNet: A Deep Neural Network with an Integrated Reject Option*, ICML (2019).
- Repo evaluation spec: [docs/evaluation.md](../docs/evaluation.md), [docs/challenge.md](../docs/challenge.md), [src/reliable_sem/benchmark.py](../src/reliable_sem/benchmark.py), [src/reliable_sem/core.py](../src/reliable_sem/core.py).
