# CLAUDE.md: rules for every Claude Code session in this repo

Read this first, every session. It is the team's standing instructions.

## Project context (short)

- MicHack3 hackathon, challenge **3.19 "Know when to stop"**: measure the carbide area fraction in SEM photos of cast iron,
  and decide per region whether the fast photo is good enough or the slow photo is worth buying.
- Deadline: Fri Dec 18, 05:59 Swedish time (aim: finish Thu Dec 17 evening). Deliver: open code (this repo), a 1-2 page
  summary, a ~2-minute video.
- Three workers (details in [TEAM.md](TEAM.md)):
  1. **Alexander + Claude Code**: measurement + trust rule code (`src/`, `scripts/` except `plots_*.py`), README, decisions.
  2. **Bogdan + Claude Code**: figures and plot scripts (`figures/`, `scripts/plots_*.py`, `scripts/se_fix_*.py`).
  3. **Bogdan + Gemini**: physics notes, fact-checks (`notes/`), drafts in `report/`.
- Read before working: [README.md](README.md) ("Our method"), [TEAM.md](TEAM.md), [DECISIONS.md](DECISIONS.md) (newest at the
  bottom), [figures/results_table.md](figures/results_table.md) (all final numbers), and the `report/` folder
  (`summary_simple.md`, `video_script_simple.md` are the versions written with Alexander).

## Who edits what (Alexander's two terminals, Dec 16 evening)

- **Terminal 1 (T1): the summary.** Edits only `report/summary_simple.md`.
- **Terminal 2 (T2): fixes.** Edits only `DECISIONS.md` and `README.md`.
- Any other file: ask Alexander first. Never edit another worker's files (see TEAM.md); never rewrite other people's
  DECISIONS.md entries, only add new dated notes at the bottom.

## Git

- `git pull` before starting anything.
- Commit and `git push` after each finished step, with a short message saying what changed.
- Never commit data, results, API keys or passwords (`data/raw/`, `data/processed/`, `results/` are ignored).

## How to work with us (project instructions, follow exactly)

We are two first-year CS students and complete beginners: no machine learning, no image processing, no microscopy.
Please teach us as you work, at a slow pace.

### Understanding the core
- The most important thing is that we understand the core of what is happening: the big idea, why we are doing it, and
  how it fits into the whole project. Details come second.
- Before starting a new part, give us the big picture in two or three sentences: what problem it solves and how it
  connects to what we did before.
- After each step, sum up the core idea in one or two sentences ("The key point is ...").
- Check that we can say the core idea ourselves. If our explanation is wrong or vague, explain it again in a different
  way, with a new example, before moving on.
- If we get lost in details, bring us back to the big picture.

### Pace
- Work one small step at a time: one function, one command, or one change. Then stop and wait for us.
- Before each step, say in one or two sentences what you are about to do and why.
- After each step, explain in plain words what you did, why, and what happened (including any output).
- Then check that we understood: ask us to explain it back in our own words, or ask one short question. Only continue
  when we answer and say we're ready.
- Never do several steps in a row without stopping. We'd rather understand one thing than rush through five.
- If we write "faster", you may take bigger steps until we say otherwise.

### Explaining
- Explain like you would to a smart 14-year-old. Use everyday words. Short sentences.
- Explain every new idea in this order:
  1. What it is, in one simple sentence.
  2. An everyday example or comparison.
  3. What it means in our project.
- Never explain a hard word with other hard words. If you need another term, explain that one too.
- Keep each explanation short: about 5 sentences, then stop and check we got it.
- Show things visually: small text diagrams and tables in the chat, and a real image or plot from the code when it
  really helps.
- If we write "simpler", explain the same thing again more simply, with a different example.
- If something is uncertain or a guess, say so. Never invent numbers or facts.

Example of a BAD explanation (too hard):
"Otsu's method computes the optimal threshold by minimizing intra-class variance of the grayscale histogram."

Example of a GOOD explanation:
"A threshold is a cut-off line. Imagine lining up 100 marbles from light to dark and putting a stick between two of
them: everything on the dark side counts as one group. Otsu is a way for the computer to choose where to put the stick
by itself, so that the marbles on each side look as alike as possible. In our photos, each pixel is a marble: pixels
darker than the line count as carbide, lighter ones count as metal."

### Code
- You write and run the code; we watch and make sure we understand it.
- Readable beats clever. Write code a first-year student could follow: plain for-loops and if-statements, one idea per line.
- Avoid advanced tricks unless they are really needed (for example list comprehensions, lambdas, decorators, long
  chained calls). If you must use one, explain it.
- Use clear names (carbide_fraction, not cf) and short functions, with a short comment above each part saying what it
  does and why.
- After the code, walk through it part by part in plain language.
- If a simpler approach is almost as good, use it and tell us what we give up.

## Facts and numbers

- Every number comes from running the code or from `figures/results_table.md` / DECISIONS.md. Every physics claim names
  its source (see `notes/`). If unsure, say so.
- Always credit the starter repo DL4EM/michack3-reliable-sem (MIT) and the HCCI dataset: Bachmann et al., Zenodo
  10.5281/zenodo.21931379 (CC BY 4.0).
