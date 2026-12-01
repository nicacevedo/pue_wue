# Power cost vs water: trade-off across model combinations

Tower-only boundary; the 39 combinations (36 + P1–P3 × W4 × C3) and the reference with the fan decision; 5 synthetic days and NYC May 13–17, 2024. Built by `Tradeoff_figs/tradeoff.py` (`run syn`, `run nyc`, then `plot`).

## Method

- **Objectives:** electricity cost $E=\sum_t c_{e,t}P^{fac}_t$ (\$) and water consumed $W=\sum_t W^{cons}_t$ (m³). Every water cost in the model is proportional to $W^{cons}$ (withdrawal = 4/3, discharge = 1/3 of it), so minimizing water cost = minimizing water consumed.
- **Normalized weighted sum:** $J(\lambda)=\lambda\,\hat E+(1-\lambda)\,\hat W$, with $\hat E=\frac{E-E^*}{E^N-E^*}$, $\hat W=\frac{W-W^*}{W^N-W^*}$.
  - Utopia $(E^*,W^*)$: each objective's own minimum.
  - Nadir $(E^N,W^N)$: each objective's value at the other's optimum.
  - Both come from the reference P3-W0-C3 at $\lambda=1$ and $\lambda=0$, and are shared by all combinations, so every combination optimizes the same preference.
  - $\lambda=0$ and $1$ put a weight of $10^{-4}$ on the other objective, to break ties toward non-dominated points.
- **Same as a water price:** shifts and scalings don't change the optimum, so $J$ is minimized by $E+p_W W$ with $p_W=\frac{1-\lambda}{\lambda}\frac{E^N-E^*}{W^N-W^*}$ (\$/m³).
  - The base runs charge \$13.5/m³ (intake \$2.0 × 4/3, discharge \$2.5 × 1/3, scarcity \$10).
- **What each combination optimizes:** the workload schedule (exact DP), and every hour the HX on/off (plus the tower approach with the fan decision), all for $J(\lambda)$ with its own models.
- **Real outcome:** the combination's schedule re-scored with P3-W0-C3. The reference re-picks the hourly HX choice under the same $J$.
- **Regret:** $J_{real}-J^*_{ref}$, in points of the normalized range (100 = the whole utopia-to-nadir range).

## Normalization (reference P3-W0-C3)

| Dataset | $E^*$ (\$) | $E^N$ (\$) | Range $E$ | $W^*$ (m³) | $W^N$ (m³) | Range $W$ | 1 regret point | $\lambda$ at the base tariff |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| Synthetic (5 days) | 25,149 | 26,986 | 1,837 (7.3%) | 268.8 | 274.8 | 5.98 (2.2%) | \$18.37 or 0.060 m³ | 0.96 |
| NYC May 13-17 2024 | 19,243 | 19,364 | 121 (0.6%) | 232.1 | 234.1 | 1.98 (0.9%) | \$1.21 or 0.020 m³ | 0.82 |

## Key insights

1. **Scheduling alone trades little.** Between the power-only and water-only optima, electricity cost varies by 7.3% (synthetic) / 0.6% (NYC), and water by only 2.2% / 0.9%. Normalized numbers magnify these small ranges, so read regrets together with the point values in the table above.
2. **Equal weights are not equal money.** $\lambda=0.5$ means a water price of \$307/m³ (synthetic) / \$61/m³ (NYC). The base tariff (\$13.5/m³) corresponds to $\lambda\approx$0.96 / 0.82: realistic prices sit near the power-only end.
3. **The fan decision moves the whole frontier.** With hourly tower-approach choice, water reaches -7.2% / -1.9% below the schedule-only water minimum $W^*$. At $\lambda=0.9$ it changes water by -7.1% / -1.4% and electricity cost by +0.3% / -0.3% vs schedule-only control. It is better on both objectives at λ = 0.1, 0.25 (synthetic) and 0, 0.1, 0.25, 0.5, 0.75, 0.9 (NYC). Operating the tower is the larger lever; shifting work is the smaller one.
4. **Which model layer matters depends on the weight.** Water-weighted ($\lambda\le0.25$): W1/W2 have the largest regret (21/21 vs W3 7, W4 6 points, synthetic; 90/90 vs 19, 18, NYC). Their water per kWh doesn't change with weather, so they can't steer the schedule to water-cheap hours. Power-weighted ($\lambda\ge0.75$): P1 dominates regret (4 vs P3 0 synthetic; 64 vs 1 NYC). C1/C2 add less.
5. **W3 and W4 are the safe water models across all weights.** W4's decisions with the fan decision land on almost the same real frontier as W0's (dotted vs dashed in Fig. 1).
6. **Every combination is feasible at every weight** (0 infeasible runs).

## Figures

![Frontier](../../Tradeoff_figs/frontier.png)

*Fig. 1. Real electricity cost vs water consumed, 5 days. Blue: reference, schedule-only control. Orange: with the fan decision. Green: decisions made with W4 (with the fan decision), scored with W0; not measured data. Dotted box: the normalization. Star = utopia, i.e. the λ=1 cost and the λ=0 water; X = nadir, i.e. the λ=0 cost and the λ=1 water (both schedule-only, so the fan-decision curves fall below the box).*

- **Shape:** the schedule-only curve is an L. Most of the water saving comes from $\lambda$ near 1 (cheap), and further cuts cost much more electricity.
- **Fan decision:** adding it shifts the curve down by several m³ at almost no extra cost.

![By layer](../../Tradeoff_figs/frontier_by_layer.png)

*Fig. 2. Real normalized frontiers, one model layer varied at a time around the reference (thick). Closer to the star is better.*

- **P1:** its curve sits right of and above the reference, most of all in NYC, where it misses the cheap hours.
- **W2:** its curve folds back at low $\lambda$: asking it for more water savings gives *more* real water and more cost. Its weather terms are additive, so its water per kWh doesn't respond to weather, and its schedule shifts don't match the real water.
- **W3 and W4:** on top of the reference.

![Regret heatmap](../../Tradeoff_figs/regret_heatmap.png)

*Fig. 3. Regret for every combination and weight (points of the normalized range).*

- **Pattern:** read down a column for one weight. The dark band moves from the W1/W2 rows (water-weighted) to the P1 rows (power-weighted).
- **NYC scale:** NYC points are larger because its range is tiny: 1 point = \$1.26 or 0.019 m³.

## Trial summaries (reference)

### Synthetic (5 days)

| λ | Water price (\$/m³) | Electricity cost (\$) | Water (m³) | Energy (MWh) | HX hours | Ê | Ŵ | Fan decision: cost (\$) | Fan decision: water (m³) | Fan decision: mean approach (K) | Median / max regret (worst) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | ∞ | 26,986 | 268.8 | 212.4 | 33 | 1.00 | 0.00 | 27,005 | 249.5 | 7.7 | 15.6 / 66.2 (P1-W2-C1) |
| 0.1 | 2,763 | 26,185 | 269.0 | 212.4 | 33 | 0.56 | 0.03 | 26,029 | 249.6 | 7.5 | 9.7 / 52.8 (P1-W1-C1) |
| 0.25 | 921 | 25,704 | 269.2 | 212.4 | 34 | 0.30 | 0.07 | 25,653 | 249.9 | 7.5 | 5.4 / 38.5 (P1-W1-C2) |
| 0.5 | 307 | 25,415 | 269.7 | 212.5 | 34 | 0.14 | 0.14 | 25,504 | 250.2 | 7.5 | 3.0 / 21.9 (P1-W2-C2) |
| 0.75 | 102 | 25,299 | 270.3 | 212.5 | 36 | 0.08 | 0.26 | 25,394 | 250.8 | 7.4 | 3.8 / 9.0 (P1-W3-C1) |
| 0.9 | 34 | 25,195 | 272.1 | 213.0 | 39 | 0.02 | 0.55 | 25,276 | 252.8 | 7.0 | 0.4 / 4.0 (P1-W3-C1) |
| 1 | 0 | 25,149 | 274.8 | 213.1 | 55 | 0.00 | 1.00 | 25,135 | 270.8 | 4.5 | 0.0 / 3.4 (P1-W3-C1) |

Mean regret by layer (points; each model averaged over the other two layers):

| λ | P1 | P2 | P3 | W0 | W1 | W2 | W3 | W4 | C1 | C2 | C3 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 30.7 | 9.3 | 7.9 | 8.1 | 25.7 | 25.7 | 7.3 | 6.9 | 21.0 | 11.3 | 15.7 |
| 0.1 | 28.0 | 6.8 | 5.1 | 7.4 | 20.6 | 20.4 | 7.2 | 6.0 | 16.3 | 13.0 | 11.1 |
| 0.25 | 23.0 | 5.0 | 2.5 | 5.6 | 15.7 | 16.0 | 5.2 | 4.7 | 11.5 | 11.1 | 8.4 |
| 0.5 | 15.4 | 6.0 | 1.4 | 4.5 | 11.4 | 11.4 | 4.4 | 3.7 | 8.8 | 7.9 | 6.4 |
| 0.75 | 7.5 | 3.7 | 0.7 | 3.6 | 4.3 | 4.5 | 3.8 | 2.8 | 4.3 | 4.3 | 3.4 |
| 0.9 | 2.8 | 0.4 | 0.2 | 1.3 | 1.0 | 1.0 | 1.3 | 0.8 | 1.3 | 1.5 | 0.7 |
| 1 | 2.0 | 0.0 | 0.0 | 0.8 | 0.7 | 0.6 | 0.8 | 0.1 | 0.9 | 1.1 | 0.1 |

### NYC May 13-17 2024

| λ | Water price (\$/m³) | Electricity cost (\$) | Water (m³) | Energy (MWh) | HX hours | Ê | Ŵ | Fan decision: cost (\$) | Fan decision: water (m³) | Fan decision: mean approach (K) | Median / max regret (worst) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | ∞ | 19,364 | 232.1 | 220.2 | 17 | 1.00 | 0.00 | 19,361 | 227.7 | 6.2 | 44.4 / 161.1 (P1-W1-C3) |
| 0.1 | 547 | 19,360 | 232.1 | 220.1 | 17 | 0.97 | 0.00 | 19,344 | 227.7 | 6.3 | 53.8 / 131.6 (P1-W1-C1) |
| 0.25 | 182 | 19,334 | 232.2 | 220.1 | 15 | 0.76 | 0.05 | 19,314 | 227.8 | 6.3 | 46.7 / 107.4 (P1-W1-C1) |
| 0.5 | 61 | 19,281 | 232.8 | 220.0 | 15 | 0.32 | 0.36 | 19,233 | 228.6 | 6.4 | 17.0 / 76.2 (P1-W1-C1) |
| 0.75 | 20 | 19,246 | 233.7 | 220.0 | 15 | 0.03 | 0.79 | 19,200 | 229.5 | 6.2 | 11.8 / 68.1 (P1-W0-C1) |
| 0.9 | 7 | 19,245 | 233.8 | 220.0 | 16 | 0.01 | 0.86 | 19,187 | 230.5 | 5.9 | 11.3 / 67.3 (P1-W1-C1) |
| 1 | 0 | 19,243 | 234.1 | 220.0 | 17 | 0.00 | 1.00 | 19,183 | 231.5 | 5.8 | 12.4 / 68.3 (P1-W0-C1) |

Mean regret by layer (points; each model averaged over the other two layers):

| λ | P1 | P2 | P3 | W0 | W1 | W2 | W3 | W4 | C1 | C2 | C3 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 84.0 | 49.2 | 46.4 | 17.8 | 108.9 | 108.9 | 17.8 | 17.9 | 68.4 | 38.4 | 70.2 |
| 0.1 | 81.9 | 41.1 | 37.8 | 19.6 | 93.7 | 93.7 | 19.2 | 18.5 | 59.5 | 48.3 | 53.2 |
| 0.25 | 74.1 | 28.0 | 24.3 | 22.3 | 66.4 | 66.4 | 21.2 | 18.9 | 47.9 | 42.7 | 37.1 |
| 0.5 | 66.0 | 14.0 | 8.1 | 25.7 | 34.9 | 34.9 | 24.7 | 21.3 | 32.5 | 31.2 | 25.4 |
| 0.75 | 62.9 | 11.6 | 1.8 | 25.3 | 26.3 | 26.3 | 24.6 | 22.7 | 27.1 | 27.0 | 22.8 |
| 0.9 | 63.5 | 12.1 | 0.5 | 25.6 | 25.5 | 25.5 | 25.6 | 23.3 | 26.4 | 27.5 | 22.8 |
| 1 | 65.1 | 13.1 | 0.3 | 26.4 | 26.4 | 26.4 | 26.4 | 23.6 | 27.0 | 28.5 | 23.6 |

## Which decisions matter (ablation)

Reference P3-W0-C3. Each curve removes **one** decision and re-optimizes. Gray: all decisions; colour: without that decision. Diamond: the base-tariff optimum (min electricity cost + \$13.5/m³ × water).
- **What each removal means.**
  - Fan decision: approach fixed at 4 K.
  - Free cooling always on: on in every hour where it can physically help.
  - Training: the 20 job-hours fixed at the earliest (hours 0–19) or latest (hours 4–23) slot.
  - Tower share: needs the two-plant setup (tower + dry plant, full facility boundary), compared with its own all-decisions curve.

![Ablation](../../Tradeoff_figs/ablation.png)

| Dataset | Decision fixed | Total cost at tariff Δ (\$) | Electricity Δ (\$) | Water Δ (m³) | Feasible |
|---|---|---:|---:|---:|---|
| Synthetic (5 days) | Training fixed: hours 4–23 | +1,713 (+5.98%) | +1,677 (+6.66%) | +2.7 (+1.0%) | yes |
| Synthetic (5 days) | Training fixed: hours 0–19 | +896 (+3.13%) | +882 (+3.50%) | +1.1 (+0.4%) | yes |
| Synthetic (5 days) | Free cooling fixed: off | +564 (+1.97%) | +524 (+2.08%) | +3.0 (+1.2%) | yes |
| Synthetic (5 days) | Tower share fixed: 0.5 (two-plant) | +467 (+1.48%) | -117 (-0.39%) | +43.2 (+43.7%) | yes |
| Synthetic (5 days) | Fan fixed: 4 K approach | +190 (+0.66%) | -41 (-0.16%) | +17.1 (+6.7%) | yes |
| Synthetic (5 days) | Free cooling fixed: always on | +0 (+0.00%) | +0 (+0.00%) | +0.0 (+0.0%) | yes |
| NYC May 13-17 2024 | Tower share fixed: 0.5 (two-plant) | +526 (+2.20%) | -333 (-1.45%) | +63.6 (+99.8%) | yes |
| NYC May 13-17 2024 | Training fixed: hours 4–23 | +193 (+0.87%) | +172 (+0.89%) | +1.6 (+0.7%) | yes |
| NYC May 13-17 2024 | Fan fixed: 4 K approach | +104 (+0.47%) | +52 (+0.27%) | +3.9 (+1.7%) | yes |
| NYC May 13-17 2024 | Free cooling fixed: off | +86 (+0.38%) | +64 (+0.33%) | +1.6 (+0.7%) | yes |
| NYC May 13-17 2024 | Training fixed: hours 0–19 | +64 (+0.29%) | +54 (+0.28%) | +0.7 (+0.3%) | yes |
| NYC May 13-17 2024 | Free cooling fixed: always on | +0 (+0.00%) | +0 (+0.00%) | +0.0 (+0.0%) | yes |

**What each decision is worth** (change in total cost at the base tariff when it is fixed; synthetic / NYC):

1. **Free cooling on/off is not a real decision here.** Always on, wherever it can physically help, is optimal at every λ (zero loss). Turning it off costs +564 / +86 \$.
2. **Training timing is the largest electricity lever.** Fixing it costs +896 to +1,713 \$ (+3.1% to +6.0%) / +64 to +193 \$, almost all of it electricity: the optimizer moves the 20 training hours away from high-price hours.
3. **Tower share is the largest water lever** (two-plant setup). Fixing it at 0.5 adds +43 / +64 m³ (+44% / +100%) while saving a little electricity (-117 / -333 \$). Sending heat to the dry plant when water is valued is what the optimizer uses most.
4. **The fan decision is the water lever inside the tower.** Fixing it adds +17.1 / +3.9 m³ (+6.7% / +1.7%) for +190 / +104 \$.
5. **Summary of the levers.** Workload timing mainly saves electricity; tower share and fan setting mainly save water. Free cooling should simply run whenever it can.
- **Caveats.**
  - Tower-share results use the two-plant setup (full facility boundary, 50/50 capacity), so compare them within their own panel.
  - CPU batch timing, the other workload decision, was not fixed separately.
  - All outcomes use W0 physics.

## Notes and caveats

- **Supported points only.** A weighted sum finds only points on the convex hull of the frontier. With seven weights the curve between them is interpolated, not computed.
- **Equal weights depend on the normalization.** $E^N-E^*$ and $W^N-W^*$ come from this reference and these 5 days. Another period or model gives other ranges, so the same λ means a different water price.
- **Real values use W0 physics.** As in the other summaries, the reference model defines the outcome. Regret measures decision quality if the reference is right.
- **Fan decision normalization.** Its curve uses the schedule-only normalization, so its Ŵ is negative: it beats the schedule-only water minimum.
- **Illustrative inputs.** Synthetic days, one week in NYC, assumed equipment curves: read the shapes and orderings, not the absolute values.
- **Data:** `Tradeoff_figs/tradeoff_syn.csv` / `tradeoff_nyc.csv` (per day), `Tradeoff_figs/tradeoff_totals.csv` (5-day totals with Ê, Ŵ, J, regret).
