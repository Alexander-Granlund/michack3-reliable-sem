# Fresh laptop check

Worker 2 (Bogdan + Claude Code), Wed Dec 16 2026, 17:21-17:55.

**The question:** if a stranger clones our repository and follows `README.md`, does it work, and do they get our numbers?

**Nothing in `README.md` was changed.** This file only lists what I found.

## Short answer

- **Every command that our README and TEAM.md give for our repository ran without an error** (table below).
- **The numbers match.** After running the scripts, every table *and every picture* in `figures/` came out exactly the same as the committed files, byte for byte (`git status` was empty). That includes `figures/results_table.md`.
- **But a stranger can still get stuck in 3 places** (section "Problems"). The biggest: the only `git clone` line in the README fetches the *starter*, not our repository, and our scripts are not in it.

## How I tested

- New empty folder `C:\Users\Bogda\fresh_clone_check` (outside the working repo and outside OneDrive). New clone, new `.venv`, data downloaded again from Zenodo. Nothing was copied from the working repo.
- Windows 11, Windows PowerShell 5.1, Git 2.55.0, Python 3.14.7 (started with `py`).
- Tested commit: `7c6b88e` (step 21: `5930f1c`). Between those two commits `README.md`, `TEAM.md`, `figures/README.md`, `requirements.txt` and `src/` did not change, and the only scripts that changed are the video picture scripts of step 21 (checked with `git diff --stat`).
- I ran the commands one at a time, in one PowerShell window, in the order below, and saved all output to a log file (it is on Bogdan's laptop, not in the repository).

What is **not** fresh about this test (same laptop):

- Python and Git were already installed.
- pip already had most packages in its cache (202 "Using cached" lines, 4 "Downloading"). A really new laptop has to download them, so the install takes longer than my 5 minutes.
- This laptop already allows PowerShell scripts. A brand-new Windows does not (Problem 3).
- My test script set `PYTHONIOENCODING=utf-8` so the log file gets special characters right. I checked afterwards: every printed line can also be written in Windows' own encoding (cp1252), so this setting should not have hidden an error.

## Every step

"Where" = the file that tells you to run it.

| # | Command | Where | Result | Time |
|---|---|---|---|---:|
| 1 | `git clone https://github.com/Alexander-Granlund/michack3-reliable-sem.git` | TEAM.md | OK | 2 s |
| 2 | `py -m venv .venv` | TEAM.md, README | OK | 24 s |
| 3 | `.venv\Scripts\Activate.ps1` | TEAM.md, README | OK here; **blocked on a brand-new Windows** (Problem 3) | 0 s |
| 4 | `python -m pip install -r requirements.txt` | TEAM.md, README | OK, 105 packages | 307 s |
| 5 | `python scripts/download_data.py` | README, TEAM.md | OK, 98 files, 289.6 MiB, "Prepared 12 ROIs / 48 images" | 215 s |
| 6 | `python scripts/measure_darkness.py` | README "Run it" | OK, 9.95 pp | 17 s |
| 7 | `python scripts/measure_dark_smooth.py bse_high` | README "Run it" | OK, 4.52 pp | 31 s |
| 8 | `python scripts/trust_rule.py` | README "Run it" | OK, 6.03 pp with 7 slow photos | 85 s |
| 9 | `python scripts/trust_budget_curve.py` | README "Run it" | OK, 5.29 / 4.61 / 4.81 pp | 120 s |
| 10 | `python scripts/save_trust_results.py` | README "Run it" | OK | 122 s |
| 11 | `python scripts/run_baseline.py --data data/processed --output results/public --abstain` | README "Public data" | OK | 70 s |
| 12 | `python scripts/run_baseline.py --data data/processed --output results/public_otsu --method otsu` | README "Public data" | Runs, **but one row of the results table goes missing** (Problem 2) | 68 s |
| 13 | `python scripts/make_demo.py` | README "Run locally" | OK | 1 s |
| 14 | `python scripts/run_baseline.py --data data/demo --output results/demo --abstain` | README "Run locally" | OK | 5 s |
| 15 | `python scripts/plots_trust_rule.py` | figures/README.md | OK, "Checked: every row equals results/trust_rule/roi_results.csv" | 142 s |
| 16 | `python scripts/plots_results_table.py` | figures/README.md | OK | 1 s |
| 17 | the same as 12 but with `--abstain` at the end | TEAM.md, figures/README.md | OK | 52 s |
| 18 | the other 5 `plots_*.py` scripts (tradeoff, examples, regions, warnings, random_seeds) | figures/README.md | OK | 30 s |
| 19 | `python scripts/show_views.py` (both forms) | TEAM.md | OK, pictures in `results/views/` | 7 s |
| 20 | `python -m pytest -q` | nowhere | OK, 22 passed | 13 s |
| 21 | the 5 `plots_video_scene*.py` scripts | nowhere at test time (now in figures/README.md) | OK, pictures identical to the committed ones | 21 s |

Steps 1 to 18 and 20 took 22 minutes in total. The folder is 832 MB at the end (`.venv` 491 MB, `data` 322 MB).

The notebook line in the README (`jupyter lab notebooks/01_getting_started.ipynb`) opens a browser, so I could not follow it exactly. I ran the same notebook without a browser instead (`jupyter nbconvert --execute`): all cells ran, no error, 32 s.

## Do the numbers match?

Yes.

**The README table against what the scripts print:**

| README row | README says | Printed by | Printed |
|---|---|---|---|
| Training-average guess | 14.26 | `measure_darkness.py` ("bar to beat"), `run_baseline.py` (`training_mean`) | 14.26 |
| Always fast, darkness only | 9.95, wrong stops 58% | `measure_darkness.py`, `save_trust_results.py` (`always_low`) | 9.95, 58% |
| Slow photo for the most worrying region of each specimen | 5.29 (random 8.59), wrong stops 50% | `trust_budget_curve.py` (row "3 of 12"), `save_trust_results.py` (`worry_top1`) | 5.29, random 8.59, 50% |
| Always slow, darkness + smoothness | 4.52, wrong stops 17% | `measure_dark_smooth.py bse_high`, `save_trust_results.py` (`always_high`) | 4.52, 17% |

**`figures/results_table.md`:**

- With the commands from `figures/README.md` (Otsu baseline with `--abstain`): the remade table is **identical** to the committed one. So are all the other tables and pictures in `figures/`.
- With the commands from `README.md` only (Otsu baseline without `--abstain`): the remade table has **one row fewer**. Everything else in it is identical. See Problem 2.
- The other numbers the scripts print also agree with the table: trust rule 6.03 (7 slow photos, random 7.61), worry order 4.61 and 4.81 (random 7.24 and 5.88), best possible 4.96 / 3.73 / 3.24, starter fitted threshold 20.06 (always fast), starter Otsu 15.67 (always fast).

## Problems (a stranger gets stuck or gets a different result)

### Problem 1: the README's own `git clone` line fetches the starter, not our repository

- README, "Run locally": `git clone https://github.com/DL4EM/michack3-reliable-sem.git`. That is the challenge starter. The only place with *our* address is TEAM.md.
- I ran that line. The clone has only 3 scripts (`download_data.py`, `make_demo.py`, `run_baseline.py`). The first "Run it" command then fails:
  `can't open file '...\scripts\measure_darkness.py': [Errno 2] No such file or directory`
- The **Open in Colab** badge at the top has the same problem: its link opens the DL4EM notebook, and the notebook itself clones DL4EM (`REPOSITORY_URL` in its first code cell). I read this from the link and the notebook code; I did not click the badge.
- So both "Start here" routes in the README run the starter only. Our method is in neither.

### Problem 2: the README's Otsu command has no `--abstain`, so one table row goes missing

- README, "Public data": `... --output results/public_otsu --method otsu`
- TEAM.md and figures/README.md: the same line with `--abstain` at the end.
- With the README's line, `plots_results_table.py` still runs, with no warning, but the row "Starter: Otsu threshold, Quality gate + abstain" (MAE 35.33, coverage 33%) is missing from `figures/results_table.md` and `.csv`.
- I only remade the results table in this state. I did not check what the other figure scripts do without that row.

### Problem 3: on a brand-new Windows, the activate step is blocked

- `.venv\Scripts\Activate.ps1` worked on this laptop, because this laptop already allows PowerShell scripts.
- A new Windows laptop does not: its default setting is "Restricted" (source: Microsoft's PowerShell documentation, "about_Execution_Policies"). I copied that setting for one single PowerShell process (nothing on the laptop was changed) and got:
  `Activate.ps1 cannot be loaded because running scripts is disabled on this system.`
- After that, `python` is not the environment's Python. On this laptop it then says `Python was not found; run without arguments to install from the Microsoft Store`, so every later step fails.
- Neither README nor TEAM.md mentions this. One way around it that I tested: use the old command window (`cmd`) and run `.venv\Scripts\activate.bat` instead.

## Unclear things (it works, but a stranger has to guess)

1. **Two different setups in one README.** "Our method, Run it" says "after the setup in TEAM.md". Further down, "Run locally" has a second setup, which is the starter's (see Problem 1). The README introduces TEAM.md as the file for "Team members and AI assistants", so a judge may not think it is meant for them.
2. **The README does not say how to remake `figures/`.** The five "Run it" commands are not enough: the results table also needs the two starter baselines and `plots_trust_rule.py`. All of that is in `figures/README.md`, but the README only links to the folder.
3. **No waiting times.** Install 5 minutes, download 3.5 minutes, the five "Run it" commands 6 minutes. `trust_rule.py`, `trust_budget_curve.py` and `save_trust_results.py` each print one line ("Computing darkness and smoothness scores...") and then stay silent for 1.5 to 2 minutes. It looks like they hang.
4. **The names in the output are not the names in the README table.** `always_low` = always fast, `always_high` = always slow, `worry_top1` = "slow photo for the most worrying region of each specimen" (3 of 12). The README says "step 8", `figures/` says "step 8b". "Photo" and "scan" are both used for the same thing.
5. **The starter's output uses other units.** It prints `MAE=20.058671633402508 pp` and `cost=419430`. Our table says 20.06 and 0.40 µs per pixel. (419430 ÷ 1,048,576 pixels = 0.40, so they agree, but nobody tells you to divide.)
6. **The starter's "random" number is not the one in our table's main rows.** `run_baseline.py` prints 19.48 and 14.43 (one fixed seed, 17). Our table's random rows show 20.52 and 15.04 (average over all random picks). The table's footnotes explain it; the README does not.
7. **Python on Windows.** Before the environment is active, `python` and `python3` on this laptop are only Microsoft Store shortcuts. `py` works, and that is what TEAM.md uses. The README's main code block uses `python3` and `source`, with the Windows version in one sentence below it.
8. **The install is big.** `requirements.txt` also installs JupyterLab and pytest: 105 packages, 491 MB. None of our scripts imports them (checked with a search), but I did not test an install without them.
9. **There are tests, but no file says so.** `python -m pytest -q` gives "22 passed".
10. **FIXED (18:01, commit `580f9a5`): the video pictures were not in `figures/README.md`.** At test time the five video pictures (`video_scene1`, `2`, `3`, `4` and `6`) and their `plots_video_scene*.py` scripts were not listed there. Now that file has a section "Pictures for the video" and the five commands under "Make everything again".

## What I could not test

- A laptop with no Python or no Git installed.
- macOS or Linux (the README's `python3 -m venv` and `source .venv/bin/activate` lines).
- Google Colab.
- JupyterLab in the browser (I ran the notebook without the browser instead).
- The `--archive` way of `download_data.py` (using a 4.3 GB zip you already have).
- A slow or blocked internet connection.

## The key point

Our code and our numbers are reproducible: same commands, same tables, same pictures. What is weak is the *way in*: the README still points to the starter's address in two places, hides our setup in TEAM.md, and has one command that differs from the one our table needs.
