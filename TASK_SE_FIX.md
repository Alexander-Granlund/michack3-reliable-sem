# Task: can the SE photo fix our austenite blind spot?

Written Dec 16 by Alexander + Claude (Worker 1) for Worker 2's Claude Code.
Read `TEAM.md` (how we work), `README.md` "Our method", and the bottom half of `DECISIONS.md`
(steps 3, 6, 7 and 8) before you start. This file is the whole brief.

## The problem in plain words

Our best measurement is **darkness + smoothness on the slow BSE photo** (`scripts/measure_dark_smooth.py`, 4.52 pp
held-out MAE). Its two biggest misses come from the same mistake: **smooth austenite is counted as carbide.**

| Region | Slow answer error | What went wrong (DECISIONS.md, 7-class mask check and step 7b) |
|---|---:|---|
| Q980_0h_WC_Overview_Nital | 13.0 pp | 86.9% of wrongly added pixels are retained austenite |
| AsCast_Detail_Vilella | 10.6 pp | 64.6% of wrongly added pixels are austenite; smoothness overrules darkness |

Diagnostic from step 7b (`scripts/check_austenite_se.py`, uses the 7-class masks, so diagnostic only):
- **Q980_0h_WC:** austenite is clearly brighter than carbide in **SE** (Overview_Nital se_low 0.57 vs 0.34,
  se_high 0.56 vs 0.22), more than in BSE.
- **AsCast:** BSE already separates them (austenite 0.67-0.88 vs carbide 0.38-0.65); SE barely does, and in
  AsCast_Detail_Vilella it reverses.

So SE looks like a promising fix for Q980_0h_WC-like material, but nobody has tested it as a measurement.
The 4 photos of a region are aligned (DECISIONS.md, "Answer masks line up in all 12 regions"), so pixels match across SE and BSE.

## The question

Does adding SE help, **when tested fairly**? Try one or two simple ideas, for example:
1. **A third clue:** mix darkness rank + smoothness rank + SE-darkness rank (same rank trick as step 3), weights picked on training specimens.
2. **A veto:** start from the step 3 carbide mask, then remove pixels that are bright in SE (cut-off picked on training specimens).

Start with whichever is simpler. One idea done well beats three half-done.

## Rules (important)

- **Fair test only: leave one specimen out.** For each of the 3 specimens, pick every setting (weights, cut-offs, blur)
  using only the other 2, then measure the held-out one. Report MAE per held-out specimen, then the average of the 3,
  exactly like step 3. Never use the masks of the held-out specimen to choose anything.
- **The 7-class masks** (austenite as its own class) may be used for diagnosis and for choosing settings on training
  specimens only, never on the held-out one. Say clearly when you use them.
- **Expect the honest trap:** SE seems to help mainly in Q980_0h_WC. When Q980_0h_WC is held out, the settings come from
  AsCast + Q980_9h_AC, where SE may not help, so the fair test may show no gain. That is a real result; report it.
- **Compare against step 3 on the same photos:** slow BSE darkness+smoothness = 4.52 (AsCast 5.05, Q980_0h_WC 5.31,
  Q980_9h_AC 3.21). Use se_high with bse_high (both slow) first; se_low is optional.
- **Only new files.** Put code in `scripts/se_fix_*.py`, results in `results/se_fix/` (ignored by git), and one dated
  note at the bottom of `DECISIONS.md`. Do **not** edit existing scripts, `src/`, `README.md` or the figures.
  Import helpers from the existing scripts instead (`measure_darkness.py`, `measure_dark_smooth.py`).
- **Beginner code** (see TEAM.md): plain loops, clear names, short functions, a comment above each part.
  No new libraries (numpy, scipy, Pillow, matplotlib only).
- **No invented numbers.** Every number comes from running the code.
- **Budget:** stop and report when you reach about $60 of API credit, even if unfinished.

## What to hand back (by about 19:00)

1. `scripts/se_fix_*.py` that runs from the repo root, e.g. `python scripts/se_fix_third_clue.py`.
2. A short table in the DECISIONS.md note: method | AsCast | Q980_0h_WC | Q980_9h_AC | average, with step 3 as the first row.
   Also the two problem regions' errors before and after.
3. Two or three sentences in plain words: did it help, where, and why or why not. Mention the honest trap above.
4. Commit and push. Alexander pulls at 19:00.

If the fix helps fairly, Worker 1 decides whether it goes into the trust rule. If not, it goes in the write-up as a tested idea.
