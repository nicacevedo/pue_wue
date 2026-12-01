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
| Synthetic (5 days) | 25,035 | 27,033 | 1,998 (8.0%) | 267.3 | 273.1 | 5.74 (2.1%) | \$19.98 or 0.057 m³ | 0.96 |
| NYC May 13-17 2024 | 19,019 | 19,145 | 126 (0.7%) | 229.5 | 231.4 | 1.90 (0.8%) | \$1.26 or 0.019 m³ | 0.83 |

## Key insights

1. **Scheduling alone trades little.** Between the power-only and water-only optima, electricity cost varies by 8.0% (synthetic) / 0.7% (NYC), and water by only 2.1% / 0.8%. Normalized numbers magnify these small ranges, so read regrets together with the point values in the table above.
2. **Equal weights are not equal money.** $\lambda=0.5$ means a water price of \$348/m³ (synthetic) / \$66/m³ (NYC). The base tariff (\$13.5/m³) corresponds to $\lambda\approx$0.96 / 0.83: realistic prices sit near the power-only end.
3. **The fan decision moves the whole frontier.** With hourly tower-approach choice, water reaches -6.9% / -1.6% below the schedule-only water minimum $W^*$. At $\lambda=0.9$ it changes water by -6.5% / -0.9% and electricity cost by +0.5% / -0.1% vs schedule-only control. It is better on both objectives at λ = 0, 0.1 (synthetic) and 0.75, 0.9 (NYC). Operating the tower is the larger lever; shifting work is the smaller one.
4. **Which model layer matters depends on the weight.** Water-weighted ($\lambda\le0.25$): W1/W2 have the largest regret (24/24 vs W3 7, W4 7 points, synthetic; 88/88 vs 20, 23, NYC). Their water per kWh doesn't change with weather, so they can't steer the schedule to water-cheap hours. Power-weighted ($\lambda\ge0.75$): P1 dominates regret (4 vs P3 1 synthetic; 55 vs 7 NYC). C1/C2 add less.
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
| 0 | ∞ | 27,033 | 267.3 | 211.4 | 32 | 1.00 | 0.00 | 27,021 | 249.0 | 7.8 | 16.6 / 67.0 (P1-W2-C1) |
| 0.1 | 3,135 | 26,155 | 267.5 | 211.3 | 32 | 0.56 | 0.02 | 26,056 | 249.2 | 7.8 | 12.5 / 54.3 (P1-W2-C1) |
| 0.25 | 1,045 | 25,573 | 267.8 | 211.3 | 33 | 0.27 | 0.07 | 25,612 | 249.4 | 7.7 | 8.5 / 39.7 (P1-W1-C2) |
| 0.5 | 348 | 25,290 | 268.1 | 211.3 | 33 | 0.13 | 0.14 | 25,479 | 249.6 | 7.6 | 4.7 / 23.0 (P1-W1-C2) |
| 0.75 | 116 | 25,187 | 268.7 | 211.4 | 34 | 0.08 | 0.24 | 25,352 | 250.3 | 7.2 | 4.4 / 9.1 (P1-W1-C2) |
| 0.9 | 39 | 25,085 | 270.3 | 211.8 | 38 | 0.03 | 0.51 | 25,208 | 252.6 | 6.6 | 1.0 / 3.8 (P1-W3-C1) |
| 1 | 0 | 25,035 | 273.1 | 212.1 | 49 | 0.00 | 1.00 | 25,024 | 273.2 | 4.1 | 0.4 / 2.9 (P1-W3-C1) |

Mean regret by layer (points; each model averaged over the other two layers):

| λ | P1 | P2 | P3 | W0 | W1 | W2 | W3 | W4 | C1 | C2 | C3 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 33.1 | 11.3 | 9.9 | 7.9 | 30.1 | 30.3 | 7.4 | 8.4 | 21.8 | 11.5 | 20.4 |
| 0.1 | 29.6 | 8.9 | 7.0 | 7.5 | 24.0 | 24.2 | 7.6 | 7.2 | 17.7 | 13.6 | 14.4 |
| 0.25 | 24.7 | 6.9 | 4.9 | 6.4 | 18.8 | 18.8 | 6.6 | 6.3 | 13.5 | 12.6 | 10.9 |
| 0.5 | 16.2 | 6.7 | 2.5 | 5.1 | 12.5 | 12.6 | 4.9 | 4.7 | 9.3 | 8.6 | 7.7 |
| 0.75 | 8.0 | 4.7 | 1.5 | 3.9 | 5.7 | 5.7 | 4.2 | 3.5 | 5.2 | 4.9 | 4.3 |
| 0.9 | 3.1 | 1.3 | 0.5 | 1.7 | 1.6 | 1.5 | 1.7 | 1.5 | 1.7 | 1.7 | 1.5 |
| 1 | 2.1 | 0.4 | 0.2 | 1.0 | 0.9 | 0.9 | 1.0 | 0.7 | 1.0 | 1.2 | 0.7 |

### NYC May 13-17 2024

| λ | Water price (\$/m³) | Electricity cost (\$) | Water (m³) | Energy (MWh) | HX hours | Ê | Ŵ | Fan decision: cost (\$) | Fan decision: water (m³) | Fan decision: mean approach (K) | Median / max regret (worst) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | ∞ | 19,145 | 229.5 | 217.7 | 18 | 1.00 | 0.00 | 19,183 | 225.8 | 5.8 | 43.1 / 155.5 (P1-W1-C3) |
| 0.1 | 596 | 19,139 | 229.5 | 217.6 | 17 | 0.96 | 0.00 | 19,169 | 225.8 | 5.7 | 46.9 / 130.1 (P1-W1-C3) |
| 0.25 | 199 | 19,111 | 229.6 | 217.5 | 16 | 0.73 | 0.05 | 19,137 | 225.9 | 5.8 | 50.5 / 109.0 (P1-W1-C3) |
| 0.5 | 66 | 19,061 | 230.1 | 217.4 | 15 | 0.33 | 0.32 | 19,067 | 226.6 | 5.7 | 26.5 / 70.0 (P1-W2-C1) |
| 0.75 | 22 | 19,022 | 231.0 | 217.4 | 15 | 0.02 | 0.78 | 19,017 | 227.7 | 5.3 | 19.9 / 58.6 (P1-W1-C1) |
| 0.9 | 7 | 19,020 | 231.1 | 217.4 | 15 | 0.01 | 0.84 | 19,001 | 228.9 | 5.1 | 21.6 / 56.5 (P1-W2-C1) |
| 1 | 0 | 19,019 | 231.4 | 217.4 | 15 | 0.00 | 1.00 | 18,996 | 230.1 | 5.0 | 22.0 / 56.0 (P1-W2-C1) |

Mean regret by layer (points; each model averaged over the other two layers):

| λ | P1 | P2 | P3 | W0 | W1 | W2 | W3 | W4 | C1 | C2 | C3 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 81.9 | 43.2 | 42.7 | 18.6 | 99.0 | 99.0 | 18.7 | 21.6 | 70.3 | 38.5 | 58.4 |
| 0.1 | 79.8 | 42.3 | 38.1 | 19.5 | 92.5 | 92.4 | 19.9 | 21.6 | 60.9 | 48.5 | 51.3 |
| 0.25 | 74.3 | 33.8 | 27.3 | 22.4 | 71.4 | 71.6 | 21.9 | 24.6 | 49.5 | 43.2 | 43.2 |
| 0.5 | 62.9 | 23.4 | 13.8 | 27.8 | 39.9 | 40.0 | 27.9 | 26.8 | 35.7 | 33.5 | 31.4 |
| 0.75 | 55.3 | 21.2 | 8.4 | 28.6 | 29.2 | 29.3 | 26.7 | 26.8 | 29.2 | 29.0 | 27.1 |
| 0.9 | 54.1 | 22.4 | 7.0 | 27.9 | 27.9 | 28.0 | 27.8 | 26.9 | 27.9 | 28.5 | 27.2 |
| 1 | 54.8 | 23.3 | 6.5 | 28.3 | 28.2 | 28.2 | 28.2 | 28.0 | 27.9 | 28.8 | 28.1 |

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
| Synthetic (5 days) | Training fixed: hours 4–23 | +1,691 (+5.92%) | +1,655 (+6.59%) | +2.7 (+1.0%) | yes |
| Synthetic (5 days) | Training fixed: hours 0–19 | +897 (+3.14%) | +880 (+3.51%) | +1.3 (+0.5%) | yes |
| Synthetic (5 days) | Tower share fixed: 0.5 (two-plant) | +549 (+1.77%) | -31 (-0.10%) | +43.0 (+43.0%) | yes |
| Synthetic (5 days) | Free cooling fixed: off | +450 (+1.57%) | +415 (+1.65%) | +2.6 (+1.0%) | yes |
| Synthetic (5 days) | Fan fixed: 4 K approach | +140 (+0.49%) | -54 (-0.22%) | +14.4 (+5.6%) | yes |
| Synthetic (5 days) | Free cooling fixed: always on | +0 (+0.00%) | +0 (+0.00%) | +0.0 (+0.0%) | yes |
| NYC May 13-17 2024 | Tower share fixed: 0.5 (two-plant) | +653 (+2.83%) | -194 (-0.87%) | +62.8 (+98.6%) | yes |
| NYC May 13-17 2024 | Training fixed: hours 4–23 | +200 (+0.91%) | +177 (+0.93%) | +1.7 (+0.8%) | yes |
| NYC May 13-17 2024 | Free cooling fixed: off | +67 (+0.30%) | +48 (+0.25%) | +1.4 (+0.6%) | yes |
| NYC May 13-17 2024 | Training fixed: hours 0–19 | +66 (+0.30%) | +55 (+0.29%) | +0.8 (+0.3%) | yes |
| NYC May 13-17 2024 | Fan fixed: 4 K approach | +51 (+0.23%) | +13 (+0.07%) | +2.8 (+1.2%) | yes |
| NYC May 13-17 2024 | Free cooling fixed: always on | +0 (+0.00%) | +0 (+0.00%) | +0.0 (+0.0%) | yes |

**What each decision is worth** (change in total cost at the base tariff when it is fixed; synthetic / NYC):

1. **Free cooling on/off is not a real decision here.** Always on, wherever it can physically help, is optimal at every λ (zero loss). Turning it off costs +450 / +67 \$.
2. **Training timing is the largest electricity lever.** Fixing it costs +897 to +1,691 \$ (+3.1% to +5.9%) / +66 to +200 \$, almost all of it electricity: the optimizer moves the 20 training hours away from high-price hours.
3. **Tower share is the largest water lever** (two-plant setup). Fixing it at 0.5 adds +43 / +63 m³ (+43% / +99%) while saving a little electricity (-31 / -194 \$). Sending heat to the dry plant when water is valued is what the optimizer uses most.
4. **The fan decision is the water lever inside the tower.** Fixing it adds +14.4 / +2.8 m³ (+5.6% / +1.2%) for +140 / +51 \$.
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
