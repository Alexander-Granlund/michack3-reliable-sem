# How to pick this up

Read this first if you are joining the project, or if you are an AI assistant
(Gemini, Claude, ...) helping a team member. You do not need any other context.

## The goal in 3 lines

1. Microscope (SEM) images of cast iron show hard grains called carbides. We measure what percentage of each image is carbide.
2. Our method must also say how much it trusts each measurement: **accept** it, **ask for another photo** of the same spot, or **abstain**.
3. Hackathon challenge 3.19 "Know when to stop", MicHack3. Finish Thursday Dec 17 evening (deadline Fri Dec 18, 05:59 Swedish time): open code, a 1–2 page summary and a 2-minute video.

**Our day-by-day plan is in [PLAN.md](PLAN.md).**

The full task is in [README.md](README.md) and [docs/challenge.md](docs/challenge.md).

## Who does what

We work as three "workers". Each one owns its own files, so nobody edits the same file and we avoid merge conflicts.

| Worker | Works on | Owns these files |
|---|---|---|
| **1. Alexander + Claude Code** | The core: the measurement (how we compute the carbide %) and the trust rule (accept / ask for another photo / abstain) | `src/`, `scripts/` (except `plots_*.py`), `tests/` |
| **2. Teammate + Claude Code (API credits)** | Support code: scripts that make plots and figures, a results table, and a check that runs the method on all 12 regions | `figures/`, `scripts/plots_*.py` |
| **3. Teammate + Gemini** | Research and words: physics notes from the dataset paper and SEM sources (SE vs BSE, dwell time, etching), written observations of all 12 regions (where carbides are bright or dark, which images are noisy, odd spots), the 1–2 page summary, and the video script | `notes/`, `report/` |

Worker 2 *uses* the code in `src/` but does not change it. If something there needs changing, ask Alexander.
Only code work spends API credits; reading and writing go to Gemini.
`DECISIONS.md` is shared by everyone (add notes at the bottom, never rewrite others' entries).

We sync twice a day: Wednesday at lunch and Wednesday evening.

## Rules

- **Pull before you start, push when you stop.** `git pull` first, then `git add`, `git commit -m "what you did"`, `git push` at the end.
- **[DECISIONS.md](DECISIONS.md) is our shared memory.** Read it before starting. Add a short dated note when you decide or discover something.
- **Never make up numbers or microscopy facts.** Every number comes from running the code; every physics claim names its source.
- **Never put API keys, passwords or the dataset in the repo.** (`data/raw/`, `data/processed/` and `results/` are already ignored by git.)
- Credit any outside code or text you use, and always cite the dataset (see the bottom of README.md).

## How we write code (for people and AI assistants)

We are first-year CS students with no machine-learning experience.
- Keep it simple and easy to read. Plain loops and clear steps, not clever one-liners.
- Clear variable and function names; short functions.
- A short comment above each part saying what it does and why.
- After writing code, explain each part in plain language.
- If a simpler approach is almost as good, use it and say what we give up.
- Don't invent numbers or facts. If unsure, say so.

## Set up and run the baseline (Windows PowerShell)

You need Python 3.10 or newer and Git.

```powershell
git clone https://github.com/Alexander-Granlund/michack3-reliable-sem.git
cd michack3-reliable-sem
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Get the data (12 regions x 4 views, cropped to 1024 x 1024). Either download just the needed part (~290 MB):

```powershell
python scripts/download_data.py
```

or, if you already have the full 4.3 GB `HCCI Dataset.zip`:

```powershell
python scripts/download_data.py --archive "C:\path\to\HCCI Dataset.zip"
```

Run the baseline and look at images:

```powershell
python scripts/run_baseline.py --data data/processed --output results/public --abstain
python scripts/run_baseline.py --data data/processed --output results/public_otsu --method otsu --abstain
python scripts/show_views.py
python scripts/show_views.py --rois AsCast_Overview_Vilella Q980_9h_AC_Overview_Nital
```

`show_views.py` saves one picture per region in `results/views/`: the 4 photos (BSE and SE, fast and slow scan) next to the correct carbide mask.
The baseline numbers you get should match [docs/baseline-results.md](docs/baseline-results.md) (also copied into DECISIONS.md).
Region names are listed in `data/processed/index.json`.

## Where we are

See the newest entry in [DECISIONS.md](DECISIONS.md).
