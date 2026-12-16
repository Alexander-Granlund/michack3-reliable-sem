| Method | Policy | MAE (pp) | MAE AsCast | MAE Q980_0h_WC | MAE Q980_9h_AC | Coverage (%) | Cost (µs/pixel) | IoU | Wrong stops (% of all) | Wrong stops (% of accepted) |
|---|---|---|---|---|---|---|---|---|---|---|
| Darkness + smoothness (step 3) | Always slow scan | 4.52 | 5.05 | 5.30 | 3.22 | 100 | 10.40 | – | 17 | 17 |
| Darkness + smoothness (step 3) | Always fast scan | 11.38 | 7.07 | 5.83 | 21.25 | 100 | 0.40 | – | 58 | 58 |
| Darkness only (step 2) | Always slow scan | 9.43 | 14.80 | 9.70 | 3.80 | 100 | 10.40 | – | 50 | 50 |
| Darkness only (step 2) | Always fast scan | 9.96 | 16.32 | 10.18 | 3.38 | 100 | 0.40 | – | 58 | 58 |
| Starter Otsu | Always slow scan | 14.41 | 15.28 | 18.54 | 9.40 | 100 | 10.40 | 0.57 | 67 | 67 |
| Starter Otsu | Always fast scan | 15.67 | 15.41 | 18.87 | 12.72 | 100 | 0.40 | 0.48 | 75 | 75 |
| Starter Otsu | Quality gate | 15.09 | 15.28 | 18.18 | 11.81 | 100 | 5.40 | 0.52 | 75 | 75 |
| Starter Otsu | Quality gate + abstain | 35.33 | 51.05 | 19.61 | – | 33 | 5.40 | 0.30 | 33 | 100 |
| Starter Otsu | Random upgrade | 14.43 | 14.84 | 19.23 | 9.21 | 100 | 5.40 | 0.55 | 58 | 58 |

Bar to beat (training-mean guess): 14.26 pp.
MAE is over accepted regions only: averaged within each held-out specimen, then over specimens.
Wrong stops: accepted regions with error above the tolerance (5 pp), as a share of all regions / of accepted regions.
Random upgrade is shown for seed 17; seeds 0-19 are in figures/random_seeds_table.md.
Made by scripts/plots_tradeoff.py. Do not edit by hand; rerun the script.
