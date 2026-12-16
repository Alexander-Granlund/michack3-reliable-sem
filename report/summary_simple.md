# Fast first, slow if unsure: knowing when a fast SEM photo is good enough

**Microscopy Hackathon 3, Problem 3.19 ("Know when to stop")** · Alexander Granlund, Bogdan Olsson · Chalmers University of Technology (student team)
**Code:** https://github.com/Alexander-Granlund/michack3-reliable-sem · **Video:** [YouTube link]

<!-- Simple version, written step by step with Alexander (Dec 16). Target: about 1,000 words + 1 table + 2 figures = 2 pages.
     Numbers come from figures/results_table.md. Worker 3's longer draft is report/summary.md (kept unchanged). -->

## Abstract

We measure the carbide area fraction in SEM images of high-chromium cast iron. For each spot we also decide whether the fast, noisy scan is good enough, or whether a slow, clean scan is worth its cost. On the fast scan, we measure darkness with a cut-off chosen per image (9.95 percentage points mean error, against 14.26 for guessing the training average). Two warning lights, computed from the fast scan alone, decide when to buy the slow scan. There we add a second clue, smoothness (4.52 points). Tested by holding out one specimen at a time, buying the slow scan only for the most worrying region of each specimen (3 of 12) gives 5.29 points, against 8.59 for random picks, at 28% of the beam time of always scanning slowly.

## 1. Problem and data

We use the challenge subset of the HCCI dataset (Bachmann et al.): 12 regions from 3 specimens of high-chromium cast iron (AsCast, Q980_0h_WC, Q980_9h_AC). Each region is seen at two zoom levels and with two etchings (Nital, Vilella), and photographed four ways: SE or BSE detector, fast (0.3-0.5 µs per pixel) or slow (10 µs). One expert mask per region marks the carbide.

In BSE photos, carbide is darker than the surrounding metal in all 12 regions. It contains light carbon atoms, which lowers the average atomic number, and lighter atoms bounce back fewer electrons (Goldstein et al., 2018). But the gray level shifts from specimen to specimen, so one fixed cut-off fails. The starter code's two methods lose to simply guessing the training average (Otsu 15.67 and fixed cut-off 20.06 vs 14.26 points), and its quality gate trusted the wrong photos most.

The Nital and Vilella regions are the same six spots, etched twice. So we always test on a whole specimen the method has never seen.

## 2. Method: fast first, slow if unsure

Every setting below is chosen on the two training specimens only.

*Fast measurement.* We blur the fast BSE photo strongly and let Otsu's method pick a cut-off for that photo alone, so specimen-to-specimen brightness shifts no longer matter. Darker than the cut-off counts as carbide.

*Slow measurement.* On the slow photo we add a second clue: carbide is smooth, while the metal is grainy. For every pixel we score darkness and smoothness, turn each score into a rank within the photo (0 = lowest, 1 = highest), mix the two ranks, and split the mix with Otsu. On fast photos the noise makes everything look grainy, so we use smoothness only on slow photos.

*Two warning lights,* computed from the fast photo alone. **Nudge:** move the cut-off a little (±0.04). If the carbide amount jumps, the split is shaky. **Disagree:** measure the fast photo with both methods. A big difference means one of them is wrong. The two lights catch different failures, so the **worry score** is the larger of the two.

*Deciding.* **Worry order:** each specimen buys the slow photo for its k most worrying regions (k = 1, 2, 3). **Trust rule:** decide one region at a time, and buy the slow photo if nudge > N or disagree > D. N and D are chosen on training, allowing at most half of the regions to be upgraded. Our method always reports a number. It never gives up.

---

**Parts 4-6 still to write: results, limits, credits.**

Handover notes for whoever continues:
- Planned parts: 3. Results (small table from `figures/results_table.md` + `figures/tradeoff.png`, random comparison with the same number of slow photos; trust rule 6.03 vs 7.61; worst error 48.4 → 13.0), 4. What didn't work (give-up / abstain, DECISIONS step 7; SE fix, DECISIONS "Worker 2, SE fix": third clue no gain, veto 3.06 not stable under the stress test), 5. Limits + credits (3 specimens / 6 spots; austenite blind spot: smooth, dark only in Q980_0h_WC, bright in AsCast; area numbers can hide cancelling mistakes; proxy cost; single microscope; credits: starter DL4EM/michack3-reliable-sem (MIT), HCCI dataset Bachmann et al. Zenodo 10.5281/zenodo.21931379 (CC BY 4.0), Goldstein et al. 2018, Otsu 1979, AI assistants Claude + Gemini).
- SE veto decision: assumed "keep it out, write it up" (Alexander had not tapped the card yet at 17:40).
- Pace: one part at a time; explain new words; check Alexander can say the key point back.
