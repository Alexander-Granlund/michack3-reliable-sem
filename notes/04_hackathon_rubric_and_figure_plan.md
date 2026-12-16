# MicHack3 Deliverables, Judging Rubric & Worker 2 Figure Plan

> **Author:** Worker 3 (Research & Words).
> **Purpose:** Keep our whole team aligned on what Microscopy Hackathon 3 actually grades us on, what figures Worker 2 (`scripts/plots_*.py`) should prepare once Worker 1's method is ready, and what honesty/limits checks we must include. *(We will NOT draft the final 1–2 page summary or 2-minute video script until our real final results are ready on Thursday!)*

---

## 1. Official MicHack3 Deliverables & Deadline

Source: [Microscopy Hackathon 3 (`kaliningroup.github.io/mic_hackathon_3`)](https://kaliningroup.github.io/mic_hackathon_3/) and [TEAM.md](../TEAM.md).

- **Hard deadline:** Friday, Dec 18, 05:59 Swedish time (team target: **finish Thursday Dec 17 evening**).
- **Required submissions:**
  1. **Open-source code repository** (GitHub link — runnable, clean, properly citing the starter repo & dataset).
  2. **1–2 page written summary** (Google Docs preferred — concise scientific report with error–cost–coverage plot, concrete visual examples, and honest limits).
  3. **~2-minute video** explaining the problem, physics-guided approach, key results, and limitations.

---

## 2. How the Judges Grade Us (And Why Our Approach Fits It Well!)

The MicHack3 panel uses a non-disclosed rubric built around **three core pillars** [kaliningroup.github.io/mic_hackathon_3]:

| Judging Pillar | What judges look for | What we already have (and what we still need) |
|---|---|---|
| **1. Domain Understanding** | Genuine grasp of the microscopy & materials problem (not treating SEM images as generic black-box JPEGs). | **Already strong:** Verified BSE atomic-number ($Z$) contrast of $M_7C_3$ vs. Fe matrix, SE topography vs. BSE depth, 3 heat-treatment states (`AsCast`, `Q980_0h_WC`, `Q980_9h_AC`), eutectic vs. secondary carbides, $M_7C_3/M_{23}C_6$ core-shell rim in `Q980_9h_AC` Overview, 5.4× Overview/Detail scale jump, and 3 SEM artifacts (carbon boxes, dark-BSE/bright-SE charging-debris spots, etched boundary trenches). |
| **2. Physical Significance** | Method design and failure analysis grounded in real imaging physics—explaining *why* something works or fails, not just chasing a leaderboard score. | **In progress today:** Linking our measurement features (darkness + smoothness + blur) and trust rule directly to SEM/HCCI physics—explaining *which* regions improve with high dwell (noisy 0.3 µs scans, fine secondary carbides) and *which* remain hard (smooth retained/as-cast austenite, core-shell rims). |
| **3. Solution Robustness & Practical Impact** | Fair specimen-held-out evaluation, honest negative/abstain cases, clean reproducible code, proper credits/licenses. | **Needed Wed–Thu:** Clean held-out measurement beating 14.26 pp + honest trust rule compared against **20-seed random upgrades**, clear coverage & wrong-stop reporting, reproducible `roi_results.csv` / `summary.json`, and transparent statement of limits (3 specimens, approximate masks, proxy cost). |

> **Key strategic insight for a first-year CS team:** Because the rubric explicitly rewards **domain understanding, physical significance, and honest robustness** rather than complex deep learning, a **simple, transparent, physics-grounded method** with crystal-clear failure analysis and rigorous evaluation can score very strongly!

---

## 3. Recommended Figure & Table Plan for Worker 2 (`scripts/plots_*.py`)

Aligned with [scripts/plots_common.py](../scripts/plots_common.py) (colorblind-safe palette `#257de0`, `#f47230`, `#00b894`; max 3 methods per chart; cost displayed as **µs per pixel**) and the deliverables in [README.md](../README.md) & [docs/challenge.md](../docs/challenge.md):

1. **Figure 1 — Error vs. Cost Trade-Off Curve (`plots_tradeoff.py`):**
   - **X-axis:** Average acquisition cost in **µs per pixel** (from `0.4 µs/px` always-low to `10.4 µs/px` always-high).
   - **Y-axis:** Held-out fraction **MAE (pp)** (with horizontal dashed reference line at **14.26 pp** training-mean baseline).
   - **Series (max 3):** Starter Otsu, Our Method (budget sweep / trust rule), and **20-seed Random Upgrade band** (mean + min–max or ±1 std shaded region).
   - *Directly fulfills the main deliverable in `README.md`.*

2. **Figure 2 — Risk–Coverage / Abstention Trade-Off (`plots_coverage.py`):**
   - **X-axis:** Accepted Coverage (`0%` to `100%`, or `# accepted / 12`).
   - **Y-axis:** Conditional MAE (pp) on accepted regions (and/or wrong-stop rate among accepted regions).
   - **Message:** Contrast the starter quality gate (error *explodes* up to 35–51 pp as it abstains!) against our trust rule (error *drops* as hard cases are abstained, while keeping healthy coverage across all 3 specimens).

3. **Figure 3 — Per-Specimen & Per-Region Breakdown (`plots_per_specimen.py`):**
   - Paired fast-BSE (`#84b9f3`) → slow-BSE (`#1757ac`) errors grouped by the 3 held-out specimens (`AsCast`, `Q980_0h_WC`, `Q980_9h_AC`)—making per-specimen generalization immediately visible (`docs/evaluation.md` #8) and showing which individual regions benefited from high dwell vs. didn't.

4. **Figure 4 — Visual Gallery: Helpful Upgrade, Confident Baseline Error, and Honest Abstention (`plots_examples.py`):**
   - Side-by-side panels (BSE low, BSE high, SE high, predicted mask vs. pink reference mask outline) for 3–4 hero regions from `notes/02_region_observations.md`:
     - **Confidently wrong baseline:** `AsCast_Detail_Nital` (starter Otsu 51.1 pp error at 0.0 pp risk → fixed by handling black boundary trenches).
     - **Helpful high-dwell upgrade:** `Q980_9h_AC_Overview_Nital` (0.3 µs noisy scan rescued by 10 µs high dwell).
     - **Physics trap / honest hard case:** `Q980_0h_WC_Overview_Nital` (smooth retained austenite) or `Q980_9h_AC_Detail_Vilella` (secondary carbides).
     - *(Optional 4th)* **Why BSE beats SE / SE artifact check:** `AsCast_Overview_Vilella` (carbon contamination rectangle) or `Q980_0h_WC_Detail_Nital` (dark-BSE/bright-SE charging-debris spots).

5. **Table 1 — Summary Results Table (for 1–2 page report):**
   - Rows: Training mean, Starter Fitted, Starter Otsu, Our Always-Low, Our Always-High, Our Trust Rule (at equal budget vs. 20-seed random), Our Trust Rule + Abstain.
   - Columns: Macro MAE (pp), Per-specimen MAE (`AsCast` / `0h_WC` / `9h_AC`), Mean IoU, Avg Cost (µs/px), Coverage, Wrong-Stop (of all), Wrong-Stop (of accepted).

---

## 4. Mandatory Honesty & Limitations Checklist (For Thursday's Write-Up)

Per [README.md](../README.md), [docs/evaluation.md](../docs/evaluation.md), [data/README.md](../data/README.md), and our visual audit, our final write-up **must** keep these 6 limits clearly visible:

1. **Only 3 specimens (12 cropped ROIs from 6 physical spots):** Nital and Vilella pairs come from the same 6 physical locations re-etched; all 4 ROIs of each specimen stay together in held-out folds. Do not claim statistical significance across pixels.
2. **Approximate reference masks:** Created via WEKA + expert editing; our alignment audit (`results/alignment/`) confirmed zero shifted masks, *but* showed annotation edge cases: outer black trenches counted as carbide in `AsCast_Detail_Nital`, inconsistent treatment of dark-BSE/bright-SE spots (`Q980_9h_AC_Detail_Nital` & `Overview_Nital` included vs. `Q980_0h_WC_Detail_Nital` lower-left excluded), and core-shell rims in `Q980_9h_AC` Overview.
3. **Replay cost is a proxy, not physical time or dose:** `dwell_µs × 1024²` omits stage/focus overhead, detector switching, simultaneous SE/BSE capture on real SEMs, drift, and beam-induced carbon contamination.
4. **2D crop area fraction ≠ bulk 3D volume fraction or wear life:** We measure 2D eutectic-carbide area fraction on the central `1024 × 1024` crop only (`README.md`).
5. **Single microscope / single voltage (10 kV Helios NanoLab):** Transfer to other SEMs (`VEGA3 XMH`, `Zeiss Gemini`, `Helios G4`) or voltages (`5 kV`, `20 kV`) is untested unless we run a separate Thursday stress-test!
6. **Design-level optimism caveat:** Because we inspected the 12 regions while designing our physics cues (blur, smoothness), even strict held-out parameter fitting across 3 specimens can still carry mild design optimism.
7. **Attribution:** Always credit `DL4EM/michack3-reliable-sem` (MIT) and Bachmann, Stiefel, Müller & Mücklich, Zenodo DOI `10.5281/zenodo.21931379` (CC BY 4.0).
