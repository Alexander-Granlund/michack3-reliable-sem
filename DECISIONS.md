# Decisions log

Short notes on what we chose and why, newest at the bottom. Anyone on the
team (or Gemini) should be able to read this and know where we are.

## 2026-12-15: Stage 0, setup and baseline

**What we did**
- Forked `DL4EM/michack3-reliable-sem` so the original authors are credited automatically.
- Used the full HCCI archive we already downloaded (`HCCI Dataset.zip`, published MD5 verified)
  with `python scripts/download_data.py --archive "../HCCI Dataset.zip"`.
  This prepares 12 regions x 4 views (BSE/SE x low/high dwell), centre-cropped to 1024 x 1024.
- Ran both starter baselines:
  `python scripts/run_baseline.py --data data/processed --output results/public --abstain`
  and the same with `--method otsu`.

**Result: our numbers match `docs/baseline-results.md`** (fraction MAE, percentage points)

| Policy | Fitted threshold | Otsu |
|---|---:|---:|
| Training mean | 14.26 | 14.26 |
| Always low | 20.06 | 15.67 |
| Always high | 20.97 | 14.41 |
| Random upgrade (seed 17) | 19.48 | 14.43 |
| Quality gate | 22.35 | 15.09 |
| Quality gate + abstain | 50.90 at 1/12 accepted | 35.33 at 4/12 accepted |

So the setup works, and the starting point is: simply guessing the training average beats
every image-based method in the starter.

**What we saw in the images** (`python scripts/show_views.py`, writes `results/views/`)
- Detail_Nital regions, fitted threshold, always-low:
  AsCast predicted 11.1% vs reference 62.0%; Q980_0h_WC 66.3% vs 41.7%; Q980_9h_AC 23.8% vs 27.8%.
- ~~In the AsCast image the carbide regions look brighter ... in Q980 darker.~~ **Wrong, corrected below (all 12 regions checked): I misread the mask.**
- Some views contain round spots that are dark in BSE and bright in SE. The mask does not
  label them as carbide.

**Decisions**
- Run locally on our laptops; Colab only as a backup.
- Plan order: reproduce (done) -> better measurement -> uncertainty + accept/abstain ->
  (bonus) request another view -> write-up and video on Thursday.
- Simple methods before machine learning; an easier problem done well beats an unfinished ambitious one.

**Data credit**: Bachmann, Stiefel, Müller and Mücklich, HCCI dataset, Zenodo, DOI 10.5281/zenodo.21931379 (CC BY 4.0).

## 2026-12-15: Team split

Three workers, each owning its own files (details in [TEAM.md](TEAM.md)):
1. Alexander + Claude Code: measurement code and trust rule (`src/`, `scripts/`, `tests/`).
2. Teammate + Claude Code (sponsor API credits): plots, figures, results table, all-regions check (`figures/`, `scripts/plots_*.py`).
3. Teammate + Gemini: physics research, image observations, summary, video script (`notes/`, `report/`).
Why: each tool does what it is best at, API credits go only to coding, and nobody edits the same files.

## 2026-12-15: All 12 regions checked (corrects the Stage 0 note)

`python scripts/show_views.py --rois <all 12 names>` and a per-view brightness check
(mean pixel value inside vs outside the reference mask).

**Carbides are darker than the matrix in BSE in all 12 regions, all 3 specimens, both dwells.**
There is no bright/dark flip between specimens. Raw BSE means (carbide / matrix, 0-255):
AsCast 100-168 / 155-213, Q980_0h_WC 62-108 / 136-145, Q980_9h_AC 105-133 / 153-208.

**Why the fitted threshold still fails across specimens:** the *level* moves, not the direction.
The starter stretches each image (1st-99th percentile to 0-1) and then learns one cut-off,
"darker than ~0.45-0.55 is carbide". After stretching, the average carbide brightness in
`bse_low` is 0.24-0.34 in Q980_0h_WC but 0.38-0.64 in AsCast, and the matrix is 0.53-0.57 in
Q980_0h_WC. So:
- AsCast_Detail_Nital (held out, cut-off 0.45): carbide averages 0.64, mostly above the cut-off,
  so it predicts 11.1% instead of 62.0%.
- Q980_0h_WC_Detail_Nital (held out, cut-off 0.55): matrix averages 0.54, so much of the matrix
  is counted as carbide, 66.3% instead of 41.7%.
A cut-off chosen per image (e.g. Otsu) or a feature that does not depend on absolute level
should transfer better. That is a hypothesis to test, not a result yet.

**SE views:** carbides are usually also darker, but the contrast is weaker and not reliable:
in AsCast_Detail_Vilella SE the carbide is slightly *brighter* (+0.19 std), and in
AsCast_Overview_Vilella SE there is almost no difference (-0.11 std). So SE alone is a poor
first measurement; it may still help as a second opinion on edges.

**Other things that stand out (by eye):**
- Carbides look smooth and flat; the matrix looks grainy/textured. Texture could be a second cue.
- In AsCast BSE, carbides have thin very dark outlines.
- Some SE images contain rectangular patches of different brightness (e.g. AsCast_Overview_Vilella
  se_low/se_high, Q980_9h_AC_Overview_Nital se_high). We have not checked what causes them.
- Round dark spots in BSE (bright in SE) appear in several regions; the mask does not count them as carbide.
- Low-dwell images are visibly noisier, especially SE low.

## 2026-12-15: BSE first, and what starter Otsu gets wrong

- Alexander looked at all 12 regions: **BSE is almost always clearer than SE.** Decision: measure on BSE; SE is only a second opinion.
- The starter's Otsu mode already picks a cut-off per image. On fast BSE it scores 15.67 pp, still worse than the 14.26 pp training-mean guess.
  Per region (prediction / reference / error, %): AsCast_Detail_Nital 11.0 / 62.0 / 51.1 is the one huge miss;
  AsCast others 3.3-4.0 pp; Q980_0h_WC 12.1-27.0 pp, always too high; Q980_9h_AC 5.7-20.6 pp, always too high.
- By eye, the likely reasons (to be tested): in Q980 the grainy matrix has many dark specks that get counted as carbide;
  in AsCast_Detail_Nital the thin black outlines are the darkest thing, so Otsu splits "black outline vs everything else".
