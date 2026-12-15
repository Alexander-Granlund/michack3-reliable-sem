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
- In the AsCast image the carbide regions look *brighter* than the matrix in BSE, while in the two
  Q980 images the large carbide region looks *darker* than its surroundings in BSE.
  A threshold learned on some specimens can therefore point the wrong way on a held-out one.
  This is our own visual observation from 3 regions, not yet checked on all 12.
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
