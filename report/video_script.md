> **OLD DRAFT. Do not use this file.** The final video script is [`video_script_simple.md`](video_script_simple.md). This first draft (Worker 3) is kept only as a record and is not kept up to date.

# Video Pitch Script & 6-Slide Blueprint (DRAFT for Team Review)

- **Target runtime:** **2:15 – 2:30** *(MicHack3 limit: 2–3 minutes max; YouTube Public or Unlisted)*
- **Spoken length:** ~335 words (~2:20 at a calm, clear 140 words/minute — plenty of breathing room!)
- **Format:** Screen recording of **6 visual slides** (~80% SEM images & plots, ~20% short labels) + dual voiceover split 50/50 between **Bogdan** and **Alexander** *(swap roles anytime — both of you can also reuse these exact 6 slides if Chalmers has a local wrap-up tomorrow!)*
- **Quick pronunciation notes:** **Austenite** (*"AWS-ten-ite"*), **Otsu** (*"OHT-soo"*), **Nital** (*"NYE-tal"*), **Vilella** (*"vee-LEL-ah"*), **BSE** (*"B-S-E"*).

---

## Slide-by-Slide Script & Visual Cues

### Slide 1 (`0:00 – 0:20`) — Title & The Hook ("Confidently Wrong")
- **On screen:**
  - Title: **Fast First, Slow If Unsure** — *Reliable SEM Carbide Measurement (Problem 3.19)*
  - Subtitle: Alexander Granlund & Bogdan Olsson · Chalmers University of Technology (Student Team)
  - Big visual: `AsCast_Detail_Nital` fast BSE crop (from `results/views/AsCast_Detail_Nital.png` or left-top panel of `figures/examples.png`) with a bold callout badge: **`Starter Otsu: 51.1 pp error — Starter Gate Risk: 0.0 pp`**
- **Speaker 1 (Bogdan) (~45 words):**
  > "Can a scanning electron microscope tell when a fast image is good enough—and when it needs a slower, cleaner scan? In Challenge 3.19, we measure eutectic-carbide area fraction in cast iron. The starter quality gate gets fooled backwards—calling this fifty-one-percentage-point disaster zero risk."

---

### Slide 2 (`0:20 – 0:45`) — The SEM Physics (Why Simple Cut-Offs Fail)
- **On screen:**
  - Two small side-by-side visuals:
    1. `AsCast_Overview_Vilella` SE vs. BSE crop *(highlighting the dark SE carbon contamination box invisible in BSE)*
    2. Quick 3-label physics strip: **BSE beats SE** (light carbon in $M_7C_3$ → lower average $Z$ → darker) · **3 Physical Traps:** *etched black trenches · fine secondary carbides · smooth austenite*
- **Speaker 1 (Bogdan) (~60 words):**
  > "Looking closely at all twelve regions showed why simple thresholds fail. First, we measure on backscattered electrons—not secondary electrons—because carbides contain light carbon, making them darker in every single region, while secondary electrons pick up surface contamination boxes. Second, fast scans are full of shot noise, and different heat treatments introduce black etched outlines, tiny secondary carbides, and smooth austenite."

---

### Slide 3 (`0:45 – 1:15`) — Our "Fast First, Slow If Unsure" Pipeline
- **On screen:**
  - Clean 3-box flowchart (big font, colorblind-safe blue accents):
    `1. Fast BSE (0.3–0.5 µs)` → `Darkness only (blur + Otsu)` → **`2. Two Warning Lights`** (`Nudge ±0.04` **OR** `Disagree: darkness vs. dark+smooth`)
    - Branch A (Calm): **Accept fast answer**
    - Branch B (Worried): **`3. Slow BSE (10 µs)` → `Darkness + Smoothness Ranks`**
  - Tiny physics caption below: *All settings chosen strictly on the 2 training specimens in each fold.*
- **Speaker 2 (Alexander) (~70 words):**
  > "Our method stays completely transparent and physics-grounded. First, we blur the cheap fast BSE scan and run Otsu—already beating the starter's 14.26-point blind-guess bar at 9.95 points. Next, two label-free warning lights inspect that same fast scan: a threshold nudge test, and how much darkness-only disagrees with darkness-plus-smoothness. When worried, we buy the slow BSE scan—where shot noise vanishes so rank-based darkness plus smoothness cuts error down to 4.52 points."

---

### Slide 4 (`1:15 – 1:40`) — Headline Results: Error vs. Cost
- **On screen:**
  - **Full-screen `figures/tradeoff.png`**
  - *(Pointer cue: trace along the blue worry-order curve from `9.95` → `5.29` → `4.61`, then point to the hollow random diamond at `8.59` and the blue star at `6.03`.)*
- **Speaker 2 (Alexander) (~65 words):**
  > "Here is the held-out error-versus-cost curve across all three specimens. Every starter baseline stays stuck above the 14.26-point blind-guess line. Ranking regions by the larger of our two warnings, upgrading just three of twelve regions—one per specimen, around twenty-eight percent of full scan time—drops error to 5.29 points versus 8.59 for random upgrades, beating even the luckiest of twenty random seeds. Deciding one region at a time reaches 6.03 versus 7.61 random."

---

### Slide 5 (`1:40 – 2:05`) — Seeing It Work — And Where It Honestly Fails
- **On screen:**
  - **Full-screen `figures/examples.png`**
  - *(Pointer cue: sweep left column → middle column → right column as you speak.)*
- **Speaker 1 (Bogdan) (~55 words):**
  > "Here is what our sequential rule actually decides on held-out specimens. On the left, black etched trenches trick darkness-only by forty-eight points—our disagree light catches it, buys the slow scan, and fixes it to 2.1 points. In the middle, both lights stay calm and save twenty-times scan time at one-point error. On the right, we buy the slow scan, yet it stays thirteen points off—because eighty-seven percent of those orange pixels are smooth retained austenite."

---

### Slide 6 (`2:05 – 2:25`) — Honest Limits, Negative Result & Open Code
- **On screen:**
  - 4 crisp short bullets (clean icons or bold lead-ins):
    - **Honest negative result (abstention):** Post-slow warnings fired loudest on our *best* rescued scan (`2.1 pp`) — we kept 100% coverage rather than overfit 3 specimens.
    - **Known physical blind spot:** Smooth austenite mimics carbide smoothness.
    - **Dataset limits:** 3 specimens (6 re-etched spots), approximate masks, dwell proxy cost, single 10 kV SEM.
    - **100% reproducible:** `github.com/Alexander-Granlund/michack3-reliable-sem` · HCCI Dataset DOI `10.5281/zenodo.21931379` (CC BY 4.0)
- **Speaker 2 (Alexander) (~45 words):**
  > "We also tested giving up after the slow scan—an honest negative result, since post-slow disagreement flagged our best rescued image, and with only three specimens we refused to overfit a one-region fix. All code, physics notes, and figures are open on GitHub to reproduce every result. Thank you!"

---

## Quick Recording & Upload Checklist (Thursday)
1. **Build the 6 slides** in Google Slides / PowerPoint / Canva — drop in `figures/tradeoff.png` (Slide 4) and `figures/examples.png` (Slide 5) untouched at full sharpness.
2. **Do one timed dry run** (aim for `2:15–2:30`; never rush!).
3. **Record screen + mic** in OBS Studio, PowerPoint Record, or a solo Zoom session (quiet room, close to mic; optionally keep a small webcam corner on Slides 1 & 6).
4. **Upload to YouTube** as **Public or Unlisted** (never Private!).
5. **Fix auto-captions** (takes 2 minutes): verify spelling of *austenite*, *Otsu*, *Nital*, *Vilella*, *BSE*, and *HCCI*.
6. **Paste the YouTube link** into `report/summary.md` (Google Doc header) and the MicHack3 submission form (`Problem 3.19`, tags `SEM/TEM/STEM` + `Student team*`, site `Chalmers University of Technology`).
