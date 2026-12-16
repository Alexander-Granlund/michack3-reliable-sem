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

## 3. Results

Errors are in percentage points ("points"). In the table they are averaged within each held-out specimen, then over the three. "Random" buys the same number of slow photos per specimen but picks the regions blindly. A *wrong stop* is an answer more than 5 points off.

| Policy | Slow photos | Beam time (µs/pixel) | Mean error | Random picks | Wrong stops |
|---|---:|---:|---:|---:|---:|
| Starter (Otsu), always fast | 0 / 12 | 0.40 | 15.67 | – | 75% |
| Ours, always fast | 0 / 12 | 0.40 | 9.95 | – | 58% |
| **Worry order, 1 per specimen** | **3 / 12** | **2.90** | **5.29** | **8.59** | **50%** |
| Worry order, 2 per specimen | 6 / 12 | 5.40 | 4.61 | 7.24 | 33% |
| Trust rule | 7 / 12 | 6.23 | 6.03 | 7.61 | 50% |
| Ours, always slow | 12 / 12 | 10.40 | 4.52 | – | 17% |

*The warning lights find the big mistakes.* Our two largest fast-photo errors were both ranked most worrying in their specimen. The slow photo cut them from 48.4 to 2.1 points and from 23.7 to 13.0. That is why three slow photos are enough to reach 5.29 points. The luckiest of 20 random runs reached 5.97.

*Deciding one region at a time is harder.* The trust rule beats random on average (6.03 against 7.61), but not every random run (best: 5.05).

*The lights miss the medium mistakes.* With three slow photos, half of the answers are still wrong stops, about the same as for random picks (48%). For the trust rule, random does better here (38% against 50%).

![Figure 1](../figures/tradeoff.png)
*Figure 1. Mean error against beam time. Blue: ours. Orange: starter. Diamonds and shaded band: random picks.*

## 4. What did not work, and limits

*Blind spot: smooth austenite.* Austenite is another form of the metal. It is smooth like carbide, so it fools our smoothness clue. Two answers stay more than 10 points off even with the slow photo (13.0 and 10.6). In those two, 86.9% and 64.6% of the pixels we wrongly count as carbide are austenite.

*A fix we tested and left out.* We erased the pixels that are brightest in the SE photo from the carbide map. With slow photos everywhere, the error fell from 4.52 to 3.06 points. But with one training region removed, the gain was gone (4.89 against 4.51 without the fix). In two of three specimens, an SE photo put in the wrong place worked about as well.

*No way to give up.* We tested two warning signs for a slow answer that is still wrong. Neither worked: the loudest warning was for an answer only 2.1 points off. So our method always gives a number, even a wrong one.

*Little data.* We have three specimens, one microscope and six spots etched twice. Differences of a few points can be luck. We also looked at numbers from all 12 regions while designing the method, so our results may be a little optimistic.

*What the numbers hide.* Mistakes can cancel. In one AsCast region we wrongly add 17.3% of the photo and miss 12.7%, yet land only 4.6 points off. Our cost counts only scan time, not total microscope time.

## Credits

Our code is a fork of the challenge starter DL4EM/michack3-reliable-sem (MIT). We reuse its data downloader, `normalize`, `otsu` and `summarize`. The photos and masks come from the HCCI dataset by Bachmann, Stiefel, Müller and Mücklich (Zenodo, DOI 10.5281/zenodo.21931379, CC BY 4.0). AI assistants (Claude, Gemini) helped write the code, figures and text.

**References.** Goldstein et al., *Scanning Electron Microscopy and X-Ray Microanalysis*, Springer, 2018. Otsu, *A Threshold Selection Method from Gray-Level Histograms*, IEEE Trans. Systems, Man, and Cybernetics 9(1), 62–66, 1979.
