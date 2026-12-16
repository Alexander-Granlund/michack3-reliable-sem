# Figures and tables (worker 2)

Everything in this folder is made by a script in `scripts/plots_*.py`. Do not edit the
files by hand: change the script and rerun it. All numbers come from results folders
written by `scripts/run_baseline.py` (starter) or by Alexander's `scripts/measure_*.py` (ours).

## Make everything again

From the repository root, with the virtual environment active.
First the results (the `results/` folder is not in git, so every computer makes its own):

```powershell
# starter baselines (from TEAM.md), about 2 minutes each
python scripts/run_baseline.py --data data/processed --output results/public --abstain
python scripts/run_baseline.py --data data/processed --output results/public_otsu --method otsu --abstain
# our step 2 and step 3, fast and slow BSE (under a minute each)
python scripts/measure_darkness.py
python scripts/measure_darkness.py bse_high
python scripts/measure_dark_smooth.py
python scripts/measure_dark_smooth.py bse_high
```

Then the figures:

```powershell
python scripts/plots_tradeoff.py       # step 3 vs step 2 vs starter Otsu
python scripts/plots_regions.py        # same three methods
python scripts/plots_random_seeds.py   # starter fitted + Otsu (needs their random upgrade)
python scripts/plots_examples.py       # 3 example regions, step 2 first guess vs step 3 after slow photo
python scripts/plots_warnings.py       # do Alexander's warning lights (5a, 5c) flag the bad first guesses?
```

Each script takes `--results <folder> <folder> ...` (at most 3 folders, one per method) and
`--names "Name 1" "Name 2" ...`. A folder can be a `run_baseline.py` output or a `measure_*.py`
output. The second kind is translated first by `plots_convert.py` into
`<folder>/starter_format/` (every time, so the figures never show old numbers).
The starter-only comparison from Dec 16 is still one command away:
`python scripts/plots_tradeoff.py --results results/public results/public_otsu`.

## What is here

| File | Made by | Shows |
|---|---|---|
| `tradeoff.png`, `tradeoff_table.md` | `plots_tradeoff.py` | **The main figure the challenge asks for**: error vs cost and error vs coverage, one point per policy. The table also has per-specimen MAE, IoU and wrong stops. |
| `regions.png`, `region_table.md` | `plots_regions.py` | All 12 regions: error with the fast scan vs the slow scan, plus the starter gate's predicted risk (to spot confident errors). |
| `examples.png` | `plots_examples.py` | Our plan "fast photo first, slow photo if unsure" on 3 regions, one per ending: the slow photo fixes it (AsCast_Detail_Nital), the first guess is already good (Q980_9h_AC_Overview_Nital), still wrong after the slow photo (Q980_0h_WC_Overview_Nital). Colors show found, missed and wrongly added carbide. Masks rebuilt with Alexander's functions and the settings his scripts chose; the script checks they give his saved percentages. Also says what material the wrongly added pixels are (7-class mask). |
| `warnings.png`, `warnings_table.md` | `plots_warnings.py` | Check of Alexander's warning lights for the first guess (step 5a nudge test, step 5c two methods disagree) on all 12 regions: each light against the real error, and "accept the calmest regions first" vs perfect and random order. Rebuilt with his functions; checked against his saved guesses. A diagnostic that looks at all 12 answers: the fair threshold belongs in step 5b (training specimens only). |
| `random_seeds_table.md` | `plots_random_seeds.py` | Random-upgrade control for seeds 0-19 (docs/evaluation.md point 10), rebuilt from saved results in a second instead of 20 benchmark runs. Checked: reproduces the benchmark's own seed exactly. |

Worker 3's figure plan (`notes/04_hackathon_rubric_and_figure_plan.md`, section 3) maps onto this: Figures 1 + 2 = the two panels of `tradeoff.png`, Figure 3 = `regions.png`, Table 1 = `tradeoff_table.md`, Figure 4 (examples gallery) = `examples.png`.

`plots_common.py` holds the shared parts (reading files, colors, chart style).
`plots_convert.py` translates `measure_*.py` tables into the starter format (details below).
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

**Until then, `plots_convert.py` bridges the gap.** It reads `bse_low.csv` and `bse_high.csv`
from a `measure_*.py` folder and writes two policies: `always_low` (cost: fast photo) and
`always_high` (cost: fast + slow photo, as the starter charges). Every region counts as accepted
(no trust rule yet), IoU is empty (no masks saved) and there is no risk score. The averages come
from the starter's own `summarize()`. The measure scripts round to 0.1, so an MAE can differ from
the script's printed value by a few hundredths of a pp.

## Still to do (worker 2)

1. ~~Examples figure~~ Done (`examples.png`, with steps 2 and 3). When the trust rule exists: show what it
   actually decided for each row, instead of the "right decision" judged with the correct answer.
   The examples are picked by name in `EXAMPLES` at the top of `plots_examples.py`; the script warns if
   the numbers stop matching a row's story.
2. **Several budgets** (docs/evaluation.md point 10): runs with `--upgrade-fraction 0.25 / 0.5 / 0.75`,
   drawn as a line per method in `tradeoff.png`.
3. ~~Rerun everything on our method's results folder, and give it the first color.~~ Done for steps 2 and 3
   (step 3 has the first color). Redo when the trust rule exists.
4. Known limit: a new policy gets no sideways shift in `tradeoff.png`, so it can sit on top of
   random upgrade (same cost). Add it to `POLICY_SHIFT_POINTS` when we know its name.
