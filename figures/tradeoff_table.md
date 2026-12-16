| Method | Policy | MAE (pp) | MAE AsCast | MAE Q980_0h_WC | MAE Q980_9h_AC | Coverage (%) | Cost (µs/pixel) | IoU | Wrong stops (% of all) | Wrong stops (% of accepted) |
|---|---|---|---|---|---|---|---|---|---|---|
| Starter fitted threshold | Always slow scan | 20.97 | 16.71 | 33.72 | 12.48 | 100 | 10.40 | 0.50 | 83 | 83 |
| Starter fitted threshold | Always fast scan | 20.06 | 17.66 | 29.61 | 12.90 | 100 | 0.40 | 0.45 | 75 | 75 |
| Starter fitted threshold | Quality gate | 22.35 | 19.69 | 33.67 | 13.69 | 100 | 5.40 | 0.47 | 92 | 92 |
| Starter fitted threshold | Quality gate + abstain | 50.90 | 50.90 | – | – | 8 | 5.40 | 0.13 | 8 | 100 |
| Starter fitted threshold | Random upgrade | 19.48 | 14.68 | 30.07 | 13.69 | 100 | 5.40 | 0.48 | 67 | 67 |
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
