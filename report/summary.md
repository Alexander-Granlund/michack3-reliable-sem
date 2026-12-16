> **OLD DRAFT. Do not use this file.** The final summary is [`summary_simple.md`](summary_simple.md). This first draft (Worker 3) is kept only as a record and is not kept up to date.

<!--
DRAFT FOR TEAM REVIEW (Worker 3) — Ready for Alexander & Bogdan to check before copying into Google Docs.
Formatting tip for Google Docs (2-page target, Letter/A4, 1-inch margins, 10 pt sans-serif):
- Insert figures/tradeoff.png and figures/examples.png at 6.5 in width (Image options -> Size -> Width 6.5 in).
- Delete this HTML comment block before exporting/sharing ("Anyone with the link can view").
-->

# Fast First, Slow If Unsure: Physics-Guided Adaptive Acquisition for Reliable SEM Carbide Measurement

**Microscopy Hackathon 3 — Problem 3.19 ("Know when to stop")** | December 15–17, 2026  
**Team (Student Team):** Alexander Granlund, Bogdan Olsson — Chalmers University of Technology (Gothenburg, Sweden)  
**Code:** `https://github.com/Alexander-Granlund/michack3-reliable-sem` | **Video:** `[Insert YouTube link before submission]`

---

### Abstract
Automated measurement of eutectic-carbide area fraction in high-chromium cast iron (HCCI) SEM images frequently fails silently across specimens and etching states: the challenge starter's fitted-threshold (`20.06 pp`) and Otsu (`15.67 pp`) baselines both lose to ignoring the image (`14.26 pp` training-mean guess), and its learned quality gate ranks held-out errors backwards (Spearman `-0.69` on Otsu). Grounded in SEM backscattered-electron (BSE) physics and a 12-region visual audit, we build a transparent **"fast first, slow if unsure"** workflow: measure fast BSE (`0.3–0.5 µs/px`) with blurred Otsu darkness (`9.95 pp` MAE), compute two complementary label-free warning lights from that fast scan (**nudge sensitivity** and **darkness-vs.-smoothness disagreement**), and acquire slow BSE (`10 µs/px`) with rank-based darkness + smoothness (`4.52 pp` always-slow) only when worried. Across strict 3-fold specimen-held-out evaluation, upgrading just **3 of 12 regions** (1 per specimen; ~28% of full scan time) achieves **5.29 pp MAE** (IoU `0.74`) versus **8.59 pp** for equal-budget random upgrades (beating even the best of 20 random seeds, `5.97–10.24 pp`), while a sequential per-region rule achieves **6.03 pp** versus **7.61 pp** random (7 slow scans). Testing post-slow abstention yielded an honest negative result, exposing **smooth austenite** as the primary physical blind spot.

---

## 1. Scientific Problem & SEM Physics Audit

In HCCI, hard eutectic $M_7C_3$ carbides sit inside a metallic matrix whose phase makeup depends strongly on heat treatment (`AsCast`: austenite + fresh martensite; `Q980_0h_WC`: martensite + fine secondary carbides + retained austenite; `Q980_9h_AC`: tempered martensite + coarsened secondary carbides). The public subset contains **12 central `1024 × 1024` crops** across these 3 specimens imaged at 10 kV on a Helios NanoLab SEM (`Overview` 600× vs. `Detail` 3,250×, ~5.4× pixel-scale jump; `data/selection.csv` and `Metadata_All_Samples.xlsx`). Visual inspection of all 48 views and full-frame 7-class masks confirmed that **all 6 Nital and Vilella pairs are the same 6 physical specimen locations re-etched**, directly proving why strict **specimen-held-out folds** (train on 2 specimens, test on the 3rd) are mandatory to prevent data leakage.

Three physical observations guided our design:
1. **Why BSE beats SE for measurement:** Eutectic $M_7C_3$ carbides contain ~8–9 wt.% light carbon ($Z=6$) plus Cr ($Z=24$) and Fe ($Z=26$), yielding a lower mean atomic number than the Fe-rich matrix ($Z=26$) and therefore consistently darker BSE contrast across all 12 regions [Goldstein et al., 2018]. By contrast, shallow secondary electrons (~1–10 nm escape depth) suffer from beam-history carbon contamination rectangles (`AsCast_Overview_Vilella`), bright-SE/dark-BSE spots consistent with charging surface contaminants, and contrast inversion (`AsCast_Detail_Vilella`).
2. **Why fast dwell (`0.3–0.5 µs/px`) breaks texture cues:** All 6 Nital fast scans were acquired at `0.3 µs/px` (Vilella at `0.5 µs/px`). Heavy Poisson shot noise makes smooth carbides appear grainy, whereas `10 µs/px` slow BSE supplies 20–33× more electrons per pixel and resolves smooth eutectic carbides from rough martensite + secondary carbides.
3. **Why the starter quality gate failed backwards:** Fitting a 4-weight linear risk model on 2 training specimens inverted its ranking on held-out specimens (Spearman `-0.69` for Otsu). On `AsCast_Detail_Nital`, thick pitch-black etched boundary trenches (~11–14% of pixels) sit far below both gray carbides (62%) and bright matrix, so Otsu isolates only the trenches (`51.1 pp` error) while threshold nudging barely moves the outline—causing the starter gate to score our worst region at `0.0 pp` risk and pushing abstention MAE to `35.33–50.90 pp`.

---

## 2. Method: Fast First, Slow If Unsure

```
Fast BSE (0.3-0.5 us/px) -> Darkness only (blur + Otsu) -> 2 Warning Lights -> Calm:    Accept fast answer
                                                           (Nudge, Disagree) -> Worried: Buy slow BSE (10 us/px)
                                                                                         -> Darkness + Smoothness ranks
```

Every tunable setting (`blur`, `weight`, and limits `N`, `D`) is chosen strictly on the 2 training specimens in each fold; held-out masks are never used for decisions or tuning.

- **Fast-scan measurement (`scripts/measure_darkness.py`):** Percentile-stretch brightness (`normalize`), apply Gaussian blur (`sigma = 8` chosen on all 3 training folds, averaging out shot noise and fine matrix speckles), and apply per-image Otsu thresholding (`9.95 pp` MAE). Because thick black etched trenches still survive `sigma = 8`, `AsCast_Detail_Nital` remains `48.4 pp` off.
- **Slow-scan measurement (`scripts/measure_dark_smooth.py`):** Compute two per-photo `[0, 1]` percentile-rank maps: blurred **darkness** and local **smoothness** (negative local RMS of Difference-of-Gaussians `gaussian(1) - gaussian(4)` averaged over a `15 × 15` pixel window). Average both ranks (`darkness_weight = 0.5` chosen on all 3 folds; `blur = 2` for AsCast, `4` for Q980) and split with Otsu (`4.52 pp` MAE; 10/12 regions within 5 pp). **Physical mechanism:** Ranking removes the large intensity cliff created by pitch-black trenches (rescuing `AsCast_Detail_Nital` from `48.4 → 2.1 pp`), while smoothness suppresses rough secondary carbides and etched martensite. On fast scans, shot noise corrupts `gaussian(1) - gaussian(4)` (`11.37 pp` MAE; `15.0–27.4 pp` off across `Q980_9h_AC`), which motivates using smoothness only after purchasing a slow scan.
- **Two complementary warning lights (from `bse_low` only):**
  1. **Nudge sensitivity (`scripts/trust_nudge.py`):** Shift `otsu(blurred)` by `±0.04` and record the resulting carbide-% swing (pp). Catches ambiguous histograms (`Q980_0h_WC_Overview_Nital`: `24.1 pp` warning, `23.7 pp` error) but is fooled by `AsCast_Detail_Nital`'s clean-looking wrong trench split (`2.6 pp` warning, `48.4 pp` error).
  2. **Two-method disagreement (`scripts/trust_disagree.py`):** Compute `|darkness_only − dark_smooth|` on the same fast scan. Catches `AsCast_Detail_Nital` loudly (`33.7 pp`, top warning), though it misses `Q980_0h_WC_Overview_Nital` (`6.9 pp`) and gives false alarms on `Q980_9h_AC` (where fast smoothness degrades).
- **Decision policies:** Combining both lights via `worry = max(nudge, disagree)` improves rank correlation with real fast-scan error from `+0.14` (either light alone) to `+0.31`. We evaluate both **batch worry-order budgets** (`worry_top1–3`: upgrade the top `k` most worrying regions per specimen) and a **sequential per-region trust rule** (`scripts/trust_rule.py`: upgrade if `nudge > N` OR `disagree > D`, with `N, D` picked on training specimens under a `≤50%` training upgrade budget).

---

## 3. Held-Out Results & Honest Negative Result on Abstention

*Insert **[Figure 1: `figures/tradeoff.png`](../figures/tradeoff.png)** here at 6.5 in width. Caption: Held-out fraction MAE vs. cumulative beam-time cost (µs/px) across all 3 specimens. Blue triangles show worry-order budgets (1, 2, 3 slow scans per specimen); blue star shows the sequential trust rule; hollow diamonds and shaded bands show exact random averages and 20-seed ranges (`0–19`) at matched per-specimen budgets.*

| Policy (all held-out; 12 regions, 3 specimens) | Slow scans | Cost (µs/px) | MAE (pp) | AsCast / 0h_WC / 9h_AC | Cov. (%) | Wrong stops all / acc (%) | IoU | Random exact avg (seeds 0–19) |
|---|---:|---:|---:|---|---:|---|---:|---|
| Training-mean guess *(bar to beat)* | 0 | 0.40 | 14.26 | 17.91 / 8.33 / 16.53 | 100 | 100 / 100 | – | – |
| Starter Otsu: Always fast / Always slow | 0 / 12 | 0.40 / 10.40 | 15.67 / 14.41 | 15.41 / 18.87 / 12.72 *(fast)* | 100 | 75 / 75 *(fast)* | 0.48 / 0.57 | – |
| Starter Otsu: Quality gate / + Abstain | 6 / 6 | 5.40 / 5.40 | 15.09 / 35.33 | 15.28 / 18.18 / 11.81 *(gate)* | 100 / 33 | 75 / 75 · 33 / 100 | 0.52 / 0.30 | 15.04 (14.43–15.62) |
| **Ours: Always fast** *(darkness only)* | 0 | 0.40 | 9.95 | 16.30 / 10.17 / 3.38 | 100 | 58 / 58 | 0.70 | – |
| **Ours: Worry order, 1/specimen (`worry_top1`)** | **3** | **2.90** | **5.29** | **4.74 / 7.51 / 3.63** | **100** | **50 / 50** | **0.74** | **8.59** (5.97–10.24) · *oracle 4.96* |
| **Ours: Worry order, 2/specimen (`worry_top2`)** | **6** | **5.40** | **4.61** | **2.94 / 6.33 / 4.55** | **100** | **33 / 33** | **0.70** | **7.24** (4.99–9.26) · *oracle 3.73* |
| **Ours: Sequential trust rule (`trust_rule`)** | **7** | **6.23** | **6.03** | **7.38 / 7.51 / 3.21** | **100** | **50 / 50** | **0.71** | **7.61** (5.05–9.71) · *oracle 4.55* |
| **Ours: Worry order, 3/specimen (`worry_top3`)** | 9 | 7.90 | 4.81 | 5.57 / 5.04 / 3.81 | 100 | 25 / 25 | 0.69 | 5.88 (4.24–8.50) · *oracle 3.24* |
| **Ours: Always slow** *(darkness + smoothness)* | 12 | 10.40 | 4.52 | 5.05 / 5.31 / 3.21 | 100 | 17 / 17 | 0.66 | – |

*Table 1: Summary results from `figures/results_table.md` (`summarize()` tolerance = 5 pp; starter fitted threshold omitted for space: `20.06` fast, `22.35` gate, `50.90` abstain at `8%` coverage).*

- **Strong cost-accuracy trade-off:** Buying just **1 slow scan per specimen** (`worry_top1`, total scan time `34.8` vs. `124.8 µs/px` across 12 crops — **~28% of full scan time**) cuts MAE from `9.95 → 5.29 pp` (worst single error `48.4 → 13.0 pp`; peak IoU `0.74`), beating exact random (`8.59 pp`) and even the luckiest of 20 random seeds (`5.97 pp`), only `0.33 pp` behind the hindsight oracle (`4.96 pp`). At 2 slow scans per specimen (`worry_top2`), MAE reaches `4.61 pp` vs. `7.24 pp` random (again beating all 20 seeds).
- **Sequential rule (`trust_rule`):** Deciding one region at a time achieves `6.03 pp` vs. `7.61 pp` random on average (7 slow scans: 2 AsCast, 1 Q980_0h_WC, 4 Q980_9h_AC). Its gap to `4.55 pp` oracle stems from one swap in `AsCast` (`Detail_Vilella` upgraded `0.1 → 10.6 pp` while `Overview_Vilella` stayed fast at `10.1 pp`) plus 3 conservative fast-smoothness false alarms on `Q980_9h_AC` (costing beam time rather than accuracy).

*Insert **[Figure 2: `figures/examples.png`](../figures/examples.png)** here at 6.5 in width. Caption: Sequential trust-rule outcomes on three held-out regions (green = true positive, blue = missed carbide, orange = false positive): (left) `AsCast_Detail_Nital` rescued by slow scan (`48.4 → 2.1 pp`); (center) `Q980_0h_WC_Overview_Vilella` correctly accepted fast (`1.0 pp`); (right) `Q980_0h_WC_Overview_Nital` still `13.0 pp` off after slow scan (`87%` of orange pixels are retained austenite).*

- **Honest negative result on abstention (`Step 7`):** Testing two post-slow warning lights (`|darkness − dark+smooth|` on `bse_high`, and `|slow − fast|` revision jump) failed safely: both fired loudest (`50.6 pp`) on `AsCast_Detail_Nital`, whose slow measurement is actually accurate (`2.1 pp`), because disagreement signals that *one* method failed, not *which* one. Checking the 7-class masks diagnostically proved that **86.9%** of wrongly added slow-scan pixels in `Q980_0h_WC_Overview_Nital` (`13.0 pp` off) and **64.6%** in `AsCast_Detail_Vilella` (`10.6 pp` off) are **smooth austenite**, which mimics eutectic-carbide smoothness. While SE is brighter on austenite than carbide in `Q980_0h_WC` (`0.56` vs. `0.22` in `se_high`), SE contrast reverses in `AsCast_Detail_Vilella`. Rather than overfit a 1-region SE rule on 3 specimens, we keep **100% coverage** (`accept` vs. `acquire`) and document smooth austenite as a physical blind spot.

---

## 4. Limitations, Honesty & Credits

- **Small sample size & design optimism:** Only **3 physical specimens** (12 crops from 6 re-etched spots) exist; differences of a few pp sit within small-sample spread, so we claim improvement *on average* rather than universally. Although all numeric parameters were fit strictly on held-out training folds, we inspected the 12 regions while selecting blur and smoothness features (mild design-level optimism).
- **Area fraction vs. segmentation IoU & wrong stops:** Always-slow darkness + smoothness cuts MAE (`9.42 → 4.52 pp`) while IoU dips slightly (`0.72 → 0.66`) because cancelling pixel errors still lower area-fraction MAE (`worry_top1` retains the highest IoU, `0.74`). Likewise, `worry_top1` keeps low average error (`5.29 pp`) yet still produces 50% wrong stops (`>5 pp` off, mostly `5–10 pp`).
- **Approximate masks, proxy cost & single microscope:** Reference masks come from WEKA + expert editing; our overlay audit confirmed zero shifted masks, but noted outer boundary trenches counted as carbide in `AsCast_Detail_Nital`, core-shell $M_7C_3/M_{23}C_6$-like outer rims in `Q980_9h_AC` Overview, and inconsistent labeling of dark-BSE/bright-SE spots. Dwell-based proxy cost omits stage/focus time, simultaneous SE/BSE acquisition, and carbon contamination; 2D crop fraction is not bulk 3D volume fraction; generalization beyond the 10 kV Helios NanoLab SEM remains untested.
- **Credits & AI disclosure:** Forked from `DL4EM/michack3-reliable-sem` (MIT; reuses downloader, `normalize`, `otsu`, `summarize`). Dataset: Bachmann, Stiefel, Müller & Mücklich, *HCCI Dataset*, Zenodo v1, DOI `10.5281/zenodo.21931379` (CC BY 4.0). References: Goldstein et al., *Scanning Electron Microscopy and X-Ray Microanalysis* (Springer, 2018); Otsu, *IEEE Trans. SMC* 9(1), 62–66 (1979). All measurement, trust-rule, plotting, and analysis files were developed during MicHack3 with AI assistants (Claude, Gemini); no pre-hackathon solution code was used.
