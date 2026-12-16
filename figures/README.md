# Figures and tables (worker 2)

Everything in this folder is made by a script in `scripts/plots_*.py`. Do not edit the
files by hand: change the script and rerun it. All numbers come from results folders
written by `scripts/run_baseline.py` (or by our own method, see "What our method must write").

## Make everything again

From the repository root, with the virtual environment active, after the two baseline runs
from TEAM.md (`results/public` and `results/public_otsu`):

```powershell
python scripts/plots_tradeoff.py
python scripts/plots_regions.py
python scripts/plots_random_seeds.py
```

Each script takes `--results <folder> <folder> ...` (at most 3 folders, one per method) and
`--names "Name 1" "Name 2" ...`. Without them they use the two starter runs.

## What is here

| File | Made by | Shows |
|---|---|---|
| `tradeoff.png`, `tradeoff_table.md` | `plots_tradeoff.py` | **The main figure the challenge asks for**: error vs cost and error vs coverage, one point per policy. The table also has per-specimen MAE, IoU and wrong stops. |
| `regions.png`, `region_table.md` | `plots_regions.py` | All 12 regions: error with the fast scan vs the slow scan, plus the starter gate's predicted risk (to spot confident errors). |
| `random_seeds_table.md` | `plots_random_seeds.py` | Random-upgrade control for seeds 0-19 (docs/evaluation.md point 10), rebuilt from saved results in a second instead of 20 benchmark runs. Checked: reproduces the benchmark's own seed exactly. |

Worker 3's figure plan (`notes/04_hackathon_rubric_and_figure_plan.md`, section 3) maps onto this: Figures 1 + 2 = the two panels of `tradeoff.png`, Figure 3 = `regions.png`, Table 1 = `tradeoff_table.md`, Figure 4 (examples gallery) = still to do.

`plots_common.py` holds the shared parts (reading files, colors, chart style).
Colors were checked with a colorblind-safety validator; at most 3 methods per figure.

## What our method must write (so these scripts work unchanged)

The same two files as the starter, in one folder per method:

- `roi_results.csv`, one row per (region, policy), with at least the columns
  `held_out_specimen, specimen, roi, policy, prediction_fraction, reference_fraction, error_pp, iou, accepted, cost_proxy, requested, low_risk_score_pp`.
  Policies `always_low` and `always_high` are needed for `plots_regions.py`.
  `plots_random_seeds.py` also needs `random_upgrade` and `quality_gate`, because the starter
  gives the random control the same budget as the quality gate. If our runner matches the random
  control to *our* policy's budget instead, the script must be told which policy that is (not built yet).
- `summary.json` with `method`, `seed` and `policies` → `{name: {mae_pp, coverage, cost_proxy, iou, wrong_stop_fraction_of_all, per_specimen}}`,
  exactly as `summarize()` in `src/reliable_sem/benchmark.py` builds it.

Easiest way: reuse `summarize()` and the row format from `benchmark.py`. A new policy name
(for example `trust_rule`) is fine: it gets its own marker shape automatically.

## Still to do (worker 2)

1. **Examples figure**: photo + reference outline + predicted mask for one *confident error*
   (AsCast_Detail_Nital: gate risk 0.0 pp, real error 51 pp) and one *helpful extra view*
   (Q980_9h_AC_Overview_Nital, Otsu: 13.1 → 1.9 pp with the slow scan). Redo with our method's masks once it exists.
2. **Several budgets** (docs/evaluation.md point 10): runs with `--upgrade-fraction 0.25 / 0.5 / 0.75`,
   drawn as a line per method in `tradeoff.png`.
3. Rerun everything on our method's results folder, and give it the first color.
4. Known limit: a new policy gets no sideways shift in `tradeoff.png`, so it can sit on top of
   random upgrade (same cost). Add it to `POLICY_SHIFT_POINTS` when we know its name.
