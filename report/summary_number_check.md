# Number check of `report/summary_simple.md`

Worker 2 (Bogdan + Claude Code), Wed Dec 16 2026, for Alexander (worker 1).

**What this is:** a fix list for the summary. Every number and every statement that can be checked was compared with our results files and code. **I did not change the summary.**

**Status, Thu Dec 17 (worker 1):** 9 of the 13 points are fixed in the summary and marked FIXED below. Still open, all optional: B6, B8, B9 and B10. **Update Thu Dec 17 12:50 (worker 1, judge pass):** B6, B8 (section 1), B9 and B10 (short form, "with the smoothness clue") are now in the summary too; it still fits 2 pages. The "Now:" quotes are from the old text.

**Checked again, Thu Dec 17 (worker 2):** I compared the 9 FIXED points with the summary of commit `4826593` (after the three last cuts). All 9 are done: the old wording is gone and the new wording is there. Each has a "Done" line with the reason. None is still open. Part D (the video script and the README) has nothing open either: its two last points are marked FIXED there.

## Short answer

- **Every number is right.** All six table rows and every number in the text match `figures/results_table.md`, the results folders or `DECISIONS.md`.
- **2 sentences are wrong** (part A).
- **11 places have right numbers but give the reader the wrong idea** (part B, most important first).
- Each point has a suggested sentence. Use it, change it or ignore it.
- **Length:** the summary is now about 1,020 words of text (about 1,160 with the table and the figure lines), and the target is about 1,000. All suggestions together add about 210 words. If there is room for only a few: A1, A2 (with B11), B1, B2 and B3 matter most (together about 95 words).

## How it was checked

- The text of commit `8a3ef0e` (18:09) was cut into 4 parts. For each part, one checker listed every number and statement with its source (104 in total). A second, independent checker then tried to overturn the first one, and re-checked the "fine" ones from a different file.
- I re-ran the main findings myself. Where a number below comes only from a checker's own measurement, I left it out.
- Afterwards I compared with the newer text. Every "Now:" quote below is word for word in the current text (commit `17462d1`, 19:05).
- Two more checkers then read this list and recomputed its numbers. They found no wrong number, and I softened a few sentences after their remarks.
- Read-only: no file in the repo was changed by the check.

## A. Wrong (2)

**A1. FIXED (commit `3f69f91`). Section 1: regions and specimens are mixed up.**
- Now: "Each region is seen at two zoom levels and with two etchings (Nital, Vilella), and photographed four ways"
- True: it is each *specimen*. One region is one zoom level and one etching. That is what makes 4 regions per specimen (`data/README.md`: "Four ROIs per specimen: Overview/Detail × Nital/Vilella etching"). As written it would be 12 × 2 × 2 × 4 = 192 photos; we have 48.
- Also: "0.3-0.5 µs" sounds like a range. There are only two values: 0.3 (the Nital regions) and 0.5 (the Vilella regions).
- Suggested: "Each specimen is seen at two zoom levels (overview and detail) and with two etchings (Nital, Vilella). That gives 4 regions per specimen. Each region is photographed four ways: SE or BSE detector, fast (0.3 or 0.5 µs per pixel) or slow (10 µs)."
- Done (checked Dec 17): section 1 now says "Each specimen has 4 regions: two zoom levels times two etchings (Nital, Vilella)" and "fast (0.3 or 0.5 µs per pixel)".

**A2. FIXED (commit `3f69f91`). Section 2: "smoothness only on slow photos" contradicts the next paragraph.**
- Now: "On fast photos the noise makes everything look grainy, so we use smoothness only on slow photos."
- True: we also run darkness + smoothness on the fast photo. That is the Disagree light (`scripts/trust_rule.py`; column `fast_ds_guess_pct` in `results/trust_rule_full/decisions.csv`). The next paragraph says so itself: "measure the fast photo with both methods". Only the *answer* from a fast photo uses darkness alone.
- Suggested: "So the answer from a fast photo uses darkness only. We still run the two-clue method on the fast photo, but only as a warning light (Disagree, below)."
- Use it together with B11: first the B11 sentence, then this one. Together they replace the "Now" sentence.
- Done (checked Dec 17): the old sentence is gone. Section 2 now says "So the fast answer uses darkness only", and the Disagree light is described "as a warning only".

## B. Right numbers, wrong idea (11)

**B1. FIXED (commit `3f69f91`). Section 2: "at most half" sounds like a limit on what the trust rule buys.**
- Now: "N and D are chosen on training, allowing at most half of the regions to be upgraded."
- True: the limit only holds while N and D are picked on the training specimens. On the tested specimens the rule bought 7 of 12 slow photos (2, 1 and 4 of 4). Our own table says 7 / 12, and `DECISIONS.md` says "budget only applies when choosing N, D on training".
- Suggested: "N and D are chosen on training, where at most half of the training regions may be upgraded. This limit does not hold on the tested specimens: in total the rule bought 7 of 12 slow photos (2, 1 and 4 of 4)."
- Done (checked Dec 17): section 2 now says "The held-out specimens have no such limit: there the rule bought 7 of 12 slow photos (2, 1 and 4 of 4)."

**B2. FIXED (commit `3f69f91`). Section 3: "the luckiest of 20 random runs" are really only 4 different runs.**
- Now: "The luckiest of 20 random runs reached 5.97."
- True: the starter's random procedure uses the same seed for every specimen, so the three picks are tied together. The 20 seeds give only 4 different results: 5.97, 8.97, 9.19 and 10.24. If we try *all* 64 ways to pick one region per specimen, the errors go from 4.96 to 11.23, and **2 of the 64 are better than our 5.29**.
- These numbers are now in `figures/results_table.md` (three random columns at the right, made by the script).
- Suggested: "Of all 64 ways to pick one region per specimen at random, only 2 give a lower error than our pick."
- Abstract, same topic. Now: "while random picks give 8.59". Suggested: "while random picks give 8.59 on average".
- Figure 1, same topic (updated Dec 16, 19:50). You chose option B, so since commit `7571094` the shaded band and the thin bars show all possible random picks, from the luckiest to the unluckiest. Our line is inside the band, in its lower part. The caption "Diamonds and shaded band: random picks." is true as it is. **Do not use the caption I suggested here before** ("Shaded band: the 20 random seeds ..."): it was written for the old figure and would now be wrong.
- With the new figure this point matters more: the band now goes down to 4.96 at this place, so the "5.97" of the sentence is no longer in Figure 1.
- Done (checked Dec 17): the "5.97" sentence is gone. Section 3 now says "Of the 64 ways to pick one region per specimen, only 2 do better than ours", the abstract says "8.59 on average", and the caption says "Shaded band: all possible random picks, from lowest to highest error".

**B3. FIXED (commit `3f69f91`). Section 3: "not every random run" sounds like a few exceptions.**
- Now: "The trust rule beats random on average (6.03 against 7.61), but not every random run (best: 5.05)."
- True: 9 of the 20 seeds beat the trust rule. If we try all possible random picks with the same number of slow photos per specimen, there are 24 (6 × 4 × 1, because the rule bought 2, 1 and 4 slow photos in the three specimens), and 8 of them are better (best: 4.55). `figures/results_table.md`: "8 of 24".
- Suggested: "The trust rule beats random on average (6.03 against 7.61), but 8 of the 24 possible random picks do better."
- With the new figure: the thin bar next to the trust rule now goes down to 4.55, so the "best: 5.05" of the sentence is no longer in Figure 1.
- Done (checked Dec 17): section 3 now says "but 8 of the 24 possible random picks do better", and "best: 5.05" is gone.

**B4. FIXED (commit `3f69f91`). Section 4: "stay more than 10 points off" is true for only one of the two.**
- Now: "Two answers stay more than 10 points off even with the slow photo (13.0 and 10.6)."
- True: Q980_0h_WC_Overview_Nital does stay off (23.7 fast, 13.0 slow). AsCast_Detail_Vilella was 0.1 points off with the fast photo; the slow photo made it 10.6 (`figures/region_table.md`; `DECISIONS.md`: "got worse with the slow photo (0.1 → 10.6, smooth austenite)").
- Suggested: "Even with the slow photo, two answers are more than 10 points off (13.0 and 10.6). One of them was only 0.1 points off with the fast photo, so there the slow measurement, with its smoothness clue, made the answer worse."
- Done (checked Dec 17): section 4 now says "The first was only 0.1 points off with the fast photo: smoothness made the slow answer worse."

**B5. FIXED (commit `3f69f91`). Section 4: austenite fools the smoothness clue in one region, the darkness clue in the other.**
- Now: "It is smooth like carbide, so it fools our smoothness clue."
- True for the 10.6 region (AsCast_Detail_Vilella): on the slow photo darkness alone is 0.1 off, and adding smoothness makes it 10.6. Not true for the 13.0 region (Q980_0h_WC_Overview_Nital): there darkness alone is 22.4 off, and adding smoothness *lowers* it to 13.0 (`results/darkness/bse_high.csv`). In that specimen the austenite is fairly dark (`notes/05_video_script_fact_check.md` says the same).
- Suggested: "In AsCast it is smooth like carbide, so it fools our smoothness clue. In Q980_0h_WC it is also fairly dark, so there it mostly fools the darkness clue."
- Done (checked Dec 17): section 4 now names both cases: "In AsCast it is smooth like carbide and fools the smoothness clue. In Q980_0h_WC it is fairly dark and mostly fools the darkness clue."

**B6. Section 4: the SE photo in the wrong place.**
- Now: "In two of three specimens, an SE photo put in the wrong place worked about as well."
- True: the count is right, but it was 2 of 7 tries in AsCast, 0 of 7 in Q980_0h_WC and 5 of 7 in Q980_9h_AC (`DECISIONS.md`, SE fix entry). In AsCast the other 5 tries were clearly worse.
- Suggested: "In two of three specimens, some SE photos put in the wrong place worked as well as the real one (2 of 7 tries in AsCast, 5 of 7 in Q980_9h_AC)."

**B7. FIXED (commit `3f69f91`). Abstract: the blur is missing, and the blur is the whole difference to the starter.**
- Now: "On the fast photo we use darkness: the computer picks a cut-off for each photo, and darker pixels count as carbide. This is 9.95 percentage points off"
- True: that sentence also describes the starter's Otsu method, which section 1 says loses to guessing. I ran our fast method without blur: 15.67, exactly the starter's number. With blur 1, 2, 4, 8 it is 12.85, 12.11, 11.28, 9.95. Section 2 does say "We blur the fast BSE photo strongly"; the abstract does not.
- Suggested: "On the fast photo we use darkness: we blur the photo strongly, the computer picks a cut-off for each photo, and darker pixels count as carbide."
- Done (checked Dec 17): the abstract now says "we blur the photo strongly, the computer picks a cut-off for each photo".

**B8. Abstract, section 1 and section 2: "never seen" and "every setting" (three sentences).**
- Now: "a specimen the method has never seen" (abstract), "a whole specimen the method has never seen" (section 1) and "Every setting below is chosen on the two training specimens only." (section 2)
- True for the numbers we tune (blur, how the two clues are mixed, N and D). The checkers rebuilt the whole test with their own code and found no leak, and your new test `tests/test_our_method.py` checks the same thing. But the ±0.04 nudge and the "half" limit are fixed by hand, and the method itself was designed after looking at all 12 regions (`DECISIONS.md`: "I designed the method ... after looking at step-1 numbers from all 12 regions").
- Your sentence in section 4 ("We also looked at numbers from all 12 regions ...") already says this. With it, this point is small.
- Suggested for section 2: "The numbers we tune (how strong the blur is, how we mix the two clues, the limits N and D) are chosen on the two training specimens only."
- For "never seen": either keep it and rely on the section 4 sentence, or write "a specimen that was held out while we tuned those numbers".

**B9. Section 1: what the mask is.**
- Now: "One expert mask per region marks the carbide."
- True: the mask marks only the *eutectic* carbide, the large grains (`data/README.md`: target `EutecticCarbides_all`). Small secondary carbides do not count. The masks were made "using WEKA segmentation and expert correction" (`data/README.md`), not drawn by an expert from nothing. Worker 3's fact-check made the same remark for the video.
- Suggested: "One reference mask per region marks the eutectic carbide, the large carbide grains. It was made by a segmentation program and then corrected by an expert. Small secondary carbides do not count."

**B10. Section 3: most of the gain on the two big mistakes comes from the smoothness clue on the slow photo, not from the cleaner photo alone.**
- Now: "The slow photo cut them from 48.4 to 2.1 points and from 23.7 to 13.0."
- True: with darkness alone, the slow photo gives 48.4 and 22.4 for these two regions (`results/darkness/bse_high.csv`), so the cleaner photo alone changes almost nothing. With both clues on the fast photo they are 14.7 and 16.8 (`results/dark_smooth/bse_low.csv`). So the second clue gives most of the gain, and the cleaner photo the rest.
- Suggested: "Measured again on the slow photo with the smoothness clue, they fell from 48.4 to 2.1 points and from 23.7 to 13.0."

**B11. FIXED (commit `3f69f91`). Section 2: "makes everything look grainy" is too strong.**
- Now: "On fast photos the noise makes everything look grainy"
- True: on the fast photo, darkness + smoothness is worse on average (11.37 against 9.95), but better in two of the three specimens (AsCast 7.06 against 16.30, Q980_0h_WC 5.84 against 10.17) and much worse in the third (Q980_9h_AC 21.23 against 3.38). All in `figures/results_table.md`.
- Suggested: "On fast photos the noise makes the carbide look grainy too, so the smoothness clue is less reliable there: it helps in two specimens but fails badly in the third."
- Done (checked Dec 17): section 2 now says "the noise makes the carbide look grainy too: smoothness helps in two specimens but fails badly in the third".

## C. Checked and fine (a selection)

- **The table:** every cell (slow photos, beam time, mean error, random picks, wrong stops) equals `figures/results_table.csv`.
- **"28% of the beam time":** 2.90 ÷ 10.40 = 27.9%.
- **"carbide is darker ... in all 12 regions":** true in 12 of 12, on both scans.
- **"its quality gate trusted the wrong photos most":** the region the starter trusts most (risk score 0.0) is AsCast_Detail_Nital, its worst answer (51 points off).
- **"the same six spots, etched twice":** `DECISIONS.md` and `notes/02_region_observations.md`.
- **"Our two largest fast-photo errors were both ranked most worrying":** 48.4 and 23.7, both rank 1 in their specimen (`results/trust_rule_full/decisions.csv`).
- **"86.9% and 64.6%":** 86.86% and 64.59% (`scripts/plots_examples.py`, `DECISIONS.md`).
- **"17.3% ... 12.7% ... 4.6 points":** AsCast_Overview_Nital, 17.27 / 12.70 / 4.57 (`results/se_fix/veto_check_se_high_regions.csv`).
- **SE fix numbers** 4.52, 3.06, 4.89, 4.51: `results/se_fix/logs/`.
- **"the loudest warning was for an answer only 2.1 points off":** AsCast_Detail_Nital, `DECISIONS.md` step 7.
- **"The starter's quality gate uses the same ±0.04 idea, mixed with two other inputs"** (new at 19:05): `src/reliable_sem/core.py` lines 82-87, `stability` with ±0.04, one of three features. Ours: `NUDGE = 0.04` in `scripts/trust_nudge.py`, on the blurred photo.
- **Credits:** our scripts import `normalize`, `otsu` and `summarize` from the starter, as the text says.

## D. Same topics in other files

`report/video_script_simple.md` (text of commit `05c9d51`, 19:44). Already fixed by you and fine: the scene 2 text, the scene 5 picture, "3.6 times", and the scene 5 source line (now "of all 64 possible random picks, only 2 are better than ours"). Two points were still open then. Both are fixed now (Thu Dec 17):
- **Scene 3, voice. FIXED (commit `38b1a3c`):** "On the noisy fast photo, everything looks grainy." is the B11 sentence. A short safe version: "On the noisy fast photo, this clue is less reliable."
  - Done (checked Dec 17): the voice now says "On the noisy fast photo, this clue is less reliable."
- **Scenes 1, 3, 4 and 6, "On screen". FIXED (commits `414045d` and `e84adfb`):** there is a finished picture for each of them too (`figures/video_scene1.png`, `video_scene3.png`, `video_scene4.png`, `video_scene6.png`). Scene 6 still names the right panel of `figures/examples.png`.
  - Done (checked Dec 17): the "On screen" note of every scene now names its picture (`figures/video_scene1.png` to `video_scene6.png`). Scene 6 no longer names `figures/examples.png`.

`README.md`, "Known limits": fixed by you in commit `05c9d51` (which clue austenite fools, 13.0 and 10.6, 2 of 64 and 8 of 24 random picks). I checked the new sentences against the results table; nothing is left here.

## What was not checked

- Physics and literature claims (for example the Goldstein sentence). Worker 3's `notes/05_video_script_fact_check.md` covers those.
- The Credits part was written after the check. I only compared it with `README.md` and with what the scripts import.
