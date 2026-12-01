# Model combinations: results summary

All 36 combinations of the three model layers, plus W4 (3 more, with C3) and the fan decision, on two 5-day datasets. Built by `Combos_figs/make_combos_figs.py` (rerun to refresh, ~7 s).

## Setup

| Layer | Models |
|---|---|
| P: IT power | P1 linear · P2 + curvature · P3 + kink at 10% load and curvature |
| W: tower water | W0 physical tower (Braun, reference) · W1 heat only · W2 heat + weather · W3 heat × weather (W1–W3: USGS fits) |
| C: cooling | C1 constant COP, no free cooling · C2 weather COP + free cooling, fixed 4 K approach · C3 Braun tower, chiller staging and part load |
| New: fan decision | C3 chooses the tower approach every hour (2–10 K; fan speed follows), `--joint-tower` runs |
| New: W4 | measured-tower water model with fan speed (Almería pilot), ÷1.119 to evaporation basis; fan = C3's Braun airflow fraction. In the optimizer with C3 only (C1/C2 have no fan state: n/a) |

- **Boundary:** tower only (IT + chiller + tower-water pump + tower fan).
- **Datasets:** 5 synthetic days (hot-dry, hot-humid, mild, shoulder, cold) and NYC May 13–17, 2024 (real weather, price and load traces).
- **Predicted:** each combination's own numbers for the schedule it chose.
- **Real:** that schedule re-scored with the reference P3-W0-C3.
- **Bias:** predicted vs real (positive = over-predicts).
- **Regret:** extra real cost vs the reference's own optimum.

## Key insights

1. **Every combination is feasible, and decisions are robust.** Regret is at most 0.22% (synthetic) and 0.39% (NYC). Model choice changes predicted totals far more than it changes the schedule.
2. **The cooling layer drives energy error.** C1 over-predicts facility energy by +8.9 to +11.9% (synthetic) and +8.2 to +10.9% (NYC), because it has no free cooling and a constant COP (PUE ≈ 1.19 against ≈ 1.09). C2 is within -0.6 to +2.2% / -0.5 to +1.9%.
3. **The IT layer drives regret.** P1 has the largest regret, 0.11–0.22% (synthetic) and 0.35–0.39% (NYC), and about +2% energy error. P2 and P3 are almost the same.
4. **W1 is not reliable.** It ignores weather, and its error flips sign with climate (with C2/C3): -13.8 to -11.2% (synthetic) against +3.9 to +6.8% (NYC). W2/W3 are within -4.7 to -1.7% / +0.0 to +3.4%. W3 with P2/P3 is closest in NYC (+0.0 to +0.2%).
5. **The fan decision is as large as the biggest modelling error.** Choosing the tower approach every hour changes energy by +0.3%, water by **-5.3%** and cost by -0.49% (synthetic); NYC: -0.1%, -1.2%, -0.23%. The cost saving exceeds every combination's regret on the synthetic days, and is below P1's regret in NYC (0.23% vs 0.35–0.39%).
   - **What it picks.** Warmer water and less fan, in 52 of 78 chiller hours and 9 of 42 free-cooling hours (synthetic); 87 of 105 and 1 of 15 (NYC). It never picks colder water (below 4 K): 0 hours. It trades a little electricity for water.
6. **W4 (real-data model with fan speed) changes the water level and the size of the fan saving, not the decisions.** P3-W4-C3 predicts -7.3% / -7.0% water vs W0 (W3: -4.0% / +0.2%). With the fan decision it picks colder water than W0 in 61 / 89 of 120 hours, and predicts a water saving of only -2.7% / -0.1% (W0: -5.3% / -1.2%). Scored with W0, its choices save the same (-5.2% / -1.2%), with regret ≤ 0.01%: cost is flat across approaches. (Synthetic / NYC.)

## Final quantities

![Totals heatmaps](../../Combos_figs/totals_heatmaps.png)

*Rows: P×C. Columns: W. Left and middle: prediction error (red = over-predicts, blue = under). Right: regret.*

- **Energy error** depends on C and P, not W: each row is nearly constant across the W columns.
- **Water error** is dominated by W1 (the W1 column). C1 adds an over-prediction on top: its constant COP and missing free cooling put more compressor heat into the tower.
- **Regret** follows P: the P1 rows are darkest, most of all in NYC.

## Over time

![Synthetic hourly](../../Combos_figs/time_syn.png)

![NYC hourly](../../Combos_figs/time_nyc.png)

*Each panel varies one layer around the reference. Dashed lines are the new pieces.*

- **Vary P:** P1 predicts more power at high load, and it moves work to different hours (the sharp dips in NYC). That different schedule is where its regret comes from.
- **Vary W:** facility power is the same for every W, since water doesn't feed back into power. W1's water is nearly flat: it misses the hot-dry peaks and the cold-day lows that W0, W2 and W3 show. W4 (dashed) follows W0's shape about 7% lower.
- **Vary C:** C1 sits 150–250 kW too high and misses the free-cooling dips on the mild and cold days. The fan decision cuts the hot-dry afternoon water peak by 22% (4.1 → 3.2 m³/h), with facility power almost unchanged.

## W4 inside the simulation

W4 now runs as P1–P3 × W4 × C3, with and without the fan decision. The earlier after-the-fact numbers are kept for comparison.

| | Synthetic | NYC |
|---|---:|---:|
| After the fact on W0's states, raw (earlier) | +4.0% | +4.4% |
| After the fact, ÷1.119 (evaporation basis) | -7.1% | -6.7% |
| **In the optimizer:** P3-W4-C3 predicted water vs P3-W0-C3 | -7.3% | -7.0% |
| Water bias vs W0 scoring of its own schedule | -7.2% | -7.0% |
| Energy bias | -0.0% | +0.0% |
| Regret | 0.01% | 0.00% |
| Hours with the same HX on/off as W0 | 92% | 95% |
| Hours with the same workload schedule as W0 | 73% | 51% |
| **Fan decision:** hours with the same approach as W0 | 44% | 22% |
| Fan decision: real water change of W4's choices (W0 physics) | -5.2% | -1.2% |
| Fan decision: W0's own water change | -5.3% | -1.2% |
| Fan decision: water change W4 itself predicts | -2.7% | -0.1% |
| Fan decision: hours where W4 picks colder water than W0 | 61 of 120 | 89 of 120 |
| Fan decision: W4 regret vs W0 + fan decision | 0.00% | 0.01% |

- **After the fact vs in the optimizer:** the earlier +4% was on total-loss basis. On the evaporation basis (÷1.119) W4 is -7.1% / -6.7% on W0's own states. Letting W4 choose its own schedule and HX hours moves that by only -0.2 / -0.3 points.
- **Why the fan choices differ.** W4's fan term (−0.280 + 0.0592·D L/kWh per unit fan) grows with dryness D and is negative when D < 4.7 K: in humid air, more fan means *less* water per kWh. So W4 sees less to gain from warm water, and in humid hours sometimes picks 2–3 K. W0 never goes below 4 K.
- **What "real" means here:** it uses W0 physics, so regret measures whether W4's decisions are good if W0 is right. It does not measure W4's accuracy, which only the pilot data test (6.0 vs 9.5 L/h for W3 on an independent campaign).


## Table: Synthetic (5 days)

| Combo | Energy (MWh) | Water (m³) | Cost ($) | PUE | Energy bias | Water bias | Regret | Feasible |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| P1-W0-C1 | 237.7 | 299.6 | 32,159 | 1.189 | +11.8% | +10.0% | 0.22% | yes |
| P1-W0-C2 | 217.1 | 280.1 | 29,455 | 1.085 | +2.1% | +2.9% | 0.22% | yes |
| P1-W0-C3 | 217.3 | 278.3 | 29,430 | 1.087 | +2.3% | +2.2% | 0.14% | yes |
| P1-W1-C1 | 237.7 | 264.3 | 31,681 | 1.189 | +11.9% | -3.0% | 0.12% | yes |
| P1-W1-C2 | 217.1 | 241.3 | 28,929 | 1.085 | +2.1% | -11.4% | 0.20% | yes |
| P1-W1-C3 | 217.2 | 241.7 | 28,932 | 1.086 | +2.3% | -11.2% | 0.11% | yes |
| P1-W2-C1 | 237.7 | 288.5 | 32,008 | 1.189 | +11.9% | +6.0% | 0.11% | yes |
| P1-W2-C2 | 217.1 | 265.8 | 29,260 | 1.085 | +2.2% | -2.4% | 0.19% | yes |
| P1-W2-C3 | 217.2 | 266.3 | 29,264 | 1.086 | +2.3% | -2.2% | 0.11% | yes |
| P1-W3-C1 | 237.7 | 290.8 | 32,039 | 1.189 | +11.8% | +6.8% | 0.22% | yes |
| P1-W3-C2 | 217.1 | 267.4 | 29,282 | 1.085 | +2.1% | -1.8% | 0.22% | yes |
| P1-W3-C3 | 217.3 | 267.7 | 29,284 | 1.086 | +2.3% | -1.7% | 0.13% | yes |
| P1-W4-C3 | 217.3 | 259.1 | 29,170 | 1.086 | +2.3% | -4.8% | 0.15% | yes |
| P2-W0-C1 | 231.1 | 291.7 | 31,347 | 1.189 | +8.9% | +7.2% | 0.03% | yes |
| P2-W0-C2 | 211.0 | 273.0 | 28,717 | 1.085 | -0.5% | +0.3% | 0.03% | yes |
| P2-W0-C3 | 211.3 | 271.1 | 28,688 | 1.087 | -0.5% | -0.4% | 0.07% | yes |
| P2-W1-C1 | 231.1 | 256.9 | 30,877 | 1.189 | +8.9% | -5.5% | 0.03% | yes |
| P2-W1-C2 | 211.0 | 234.6 | 28,197 | 1.085 | -0.6% | -13.8% | 0.03% | yes |
| P2-W1-C3 | 211.2 | 235.0 | 28,197 | 1.086 | -0.5% | -13.7% | 0.07% | yes |
| P2-W2-C1 | 231.1 | 281.2 | 31,206 | 1.189 | +8.9% | +3.4% | 0.03% | yes |
| P2-W2-C2 | 211.0 | 259.2 | 28,529 | 1.085 | -0.6% | -4.7% | 0.03% | yes |
| P2-W2-C3 | 211.2 | 259.6 | 28,530 | 1.086 | -0.5% | -4.6% | 0.07% | yes |
| P2-W3-C1 | 231.1 | 282.8 | 31,227 | 1.189 | +8.9% | +4.0% | 0.03% | yes |
| P2-W3-C2 | 211.0 | 260.1 | 28,542 | 1.085 | -0.5% | -4.4% | 0.03% | yes |
| P2-W3-C3 | 211.2 | 260.4 | 28,540 | 1.086 | -0.5% | -4.3% | 0.07% | yes |
| P2-W4-C3 | 211.2 | 251.6 | 28,424 | 1.086 | -0.5% | -7.5% | 0.07% | yes |
| P3-W0-C1 | 232.0 | 292.6 | 31,360 | 1.189 | +9.3% | +7.6% | 0.03% | yes |
| P3-W0-C2 | 211.8 | 273.7 | 28,726 | 1.085 | -0.2% | +0.6% | 0.03% | yes |
| **P3-W0-C3** | 212.1 | 272.0 | 28,711 | 1.087 | +0.0% | +0.0% | 0.00% | yes |
| P3-W1-C1 | 232.0 | 257.9 | 30,892 | 1.189 | +9.3% | -5.2% | 0.03% | yes |
| P3-W1-C2 | 211.8 | 235.5 | 28,208 | 1.085 | -0.2% | -13.4% | 0.03% | yes |
| P3-W1-C3 | 212.0 | 235.8 | 28,220 | 1.086 | -0.0% | -13.3% | 0.01% | yes |
| P3-W2-C1 | 232.0 | 282.2 | 31,220 | 1.189 | +9.3% | +3.8% | 0.03% | yes |
| P3-W2-C2 | 211.8 | 260.1 | 28,540 | 1.085 | -0.2% | -4.4% | 0.03% | yes |
| P3-W2-C3 | 212.0 | 260.4 | 28,553 | 1.086 | -0.0% | -4.2% | 0.01% | yes |
| P3-W3-C1 | 232.0 | 283.7 | 31,241 | 1.189 | +9.3% | +4.3% | 0.03% | yes |
| P3-W3-C2 | 211.8 | 261.0 | 28,552 | 1.085 | -0.2% | -4.0% | 0.03% | yes |
| P3-W3-C3 | 212.0 | 261.2 | 28,563 | 1.086 | -0.0% | -4.0% | 0.01% | yes |
| P3-W4-C3 | 212.0 | 252.2 | 28,445 | 1.087 | -0.0% | -7.2% | 0.01% | yes |
| *P3-W0-C3 + fan decision* | 212.7 | 257.6 | 28,571 | 1.090 | | | | |
| *P3-W4-C3 + fan decision* | 212.4 | 245.3 | 28,368 | 1.088 | | | | |

## Table: NYC May 13-17 2024

| Combo | Energy (MWh) | Water (m³) | Cost ($) | PUE | Energy bias | Water bias | Regret | Feasible |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| P1-W0-C1 | 242.4 | 258.1 | 24,656 | 1.189 | +10.9% | +11.2% | 0.37% | yes |
| P1-W0-C2 | 222.8 | 237.4 | 22,669 | 1.092 | +1.9% | +2.3% | 0.37% | yes |
| P1-W0-C3 | 223.7 | 237.4 | 22,754 | 1.097 | +2.4% | +2.3% | 0.37% | yes |
| P1-W1-C1 | 242.4 | 269.5 | 24,810 | 1.189 | +10.9% | +16.0% | 0.39% | yes |
| P1-W1-C2 | 222.8 | 247.6 | 22,806 | 1.092 | +1.9% | +6.6% | 0.37% | yes |
| P1-W1-C3 | 223.7 | 248.0 | 22,896 | 1.097 | +2.4% | +6.8% | 0.37% | yes |
| P1-W2-C1 | 242.4 | 261.3 | 24,699 | 1.189 | +10.9% | +12.5% | 0.39% | yes |
| P1-W2-C2 | 222.8 | 239.8 | 22,699 | 1.092 | +1.9% | +3.2% | 0.37% | yes |
| P1-W2-C3 | 223.7 | 240.1 | 22,790 | 1.097 | +2.4% | +3.4% | 0.37% | yes |
| P1-W3-C1 | 242.4 | 258.7 | 24,665 | 1.189 | +10.9% | +11.5% | 0.36% | yes |
| P1-W3-C2 | 222.8 | 237.9 | 22,676 | 1.092 | +1.9% | +2.5% | 0.36% | yes |
| P1-W3-C3 | 223.7 | 238.1 | 22,764 | 1.097 | +2.4% | +2.7% | 0.37% | yes |
| P1-W4-C3 | 223.8 | 220.8 | 22,535 | 1.097 | +2.4% | -4.8% | 0.35% | yes |
| P2-W0-C1 | 235.9 | 251.4 | 24,011 | 1.189 | +8.3% | +8.6% | 0.13% | yes |
| P2-W0-C2 | 216.8 | 231.1 | 22,077 | 1.092 | -0.5% | -0.1% | 0.15% | yes |
| P2-W0-C3 | 217.7 | 231.2 | 22,156 | 1.097 | -0.1% | -0.1% | 0.18% | yes |
| P2-W1-C1 | 235.8 | 262.2 | 24,156 | 1.189 | +8.3% | +13.1% | 0.11% | yes |
| P2-W1-C2 | 216.8 | 241.0 | 22,207 | 1.092 | -0.5% | +4.0% | 0.14% | yes |
| P2-W1-C3 | 217.7 | 241.3 | 22,292 | 1.097 | -0.1% | +4.2% | 0.16% | yes |
| P2-W2-C1 | 235.9 | 254.1 | 24,047 | 1.189 | +8.3% | +9.6% | 0.12% | yes |
| P2-W2-C2 | 216.8 | 233.2 | 22,102 | 1.092 | -0.5% | +0.7% | 0.14% | yes |
| P2-W2-C3 | 217.7 | 233.5 | 22,186 | 1.097 | -0.1% | +0.8% | 0.16% | yes |
| P2-W3-C1 | 235.9 | 251.8 | 24,017 | 1.189 | +8.3% | +8.8% | 0.12% | yes |
| P2-W3-C2 | 216.8 | 231.5 | 22,081 | 1.092 | -0.5% | +0.1% | 0.14% | yes |
| P2-W3-C3 | 217.7 | 231.8 | 22,164 | 1.097 | -0.1% | +0.1% | 0.18% | yes |
| P2-W4-C3 | 217.8 | 214.9 | 21,941 | 1.097 | -0.1% | -7.1% | 0.19% | yes |
| P3-W0-C1 | 235.5 | 251.1 | 23,984 | 1.189 | +8.2% | +8.6% | 0.07% | yes |
| P3-W0-C2 | 216.4 | 231.0 | 22,055 | 1.092 | -0.5% | -0.1% | 0.08% | yes |
| **P3-W0-C3** | 217.4 | 231.1 | 22,140 | 1.097 | +0.0% | +0.0% | 0.00% | yes |
| P3-W1-C1 | 235.4 | 261.8 | 24,126 | 1.189 | +8.2% | +13.0% | 0.09% | yes |
| P3-W1-C2 | 216.4 | 240.6 | 22,182 | 1.092 | -0.5% | +3.9% | 0.08% | yes |
| P3-W1-C3 | 217.3 | 240.8 | 22,271 | 1.097 | +0.0% | +4.1% | 0.02% | yes |
| P3-W2-C1 | 235.4 | 253.7 | 24,017 | 1.189 | +8.2% | +9.5% | 0.09% | yes |
| P3-W2-C2 | 216.4 | 232.8 | 22,077 | 1.092 | -0.5% | +0.5% | 0.08% | yes |
| P3-W2-C3 | 217.3 | 233.0 | 22,166 | 1.097 | +0.0% | +0.7% | 0.02% | yes |
| P3-W3-C1 | 235.5 | 251.5 | 23,990 | 1.189 | +8.2% | +8.7% | 0.07% | yes |
| P3-W3-C2 | 216.4 | 231.3 | 22,059 | 1.092 | -0.5% | +0.0% | 0.07% | yes |
| P3-W3-C3 | 217.4 | 231.6 | 22,147 | 1.097 | +0.0% | +0.2% | 0.00% | yes |
| P3-W4-C3 | 217.4 | 215.0 | 21,926 | 1.097 | +0.0% | -7.0% | 0.00% | yes |
| *P3-W0-C3 + fan decision* | 217.2 | 228.3 | 22,089 | 1.096 | | | | |
| *P3-W4-C3 + fan decision* | 217.4 | 214.8 | 21,921 | 1.097 | | | | |

## Notes and caveats

- **Illustrative inputs.** The synthetic days are designed profiles, NYC is one week in May, and equipment curves are assumed. Read the directions and relative sizes, not the absolute values.
- **Real values depend on the reference.** Bias and regret are measured against P3-W0-C3. If the reference is wrong, these numbers inherit its error.
- **The fan decision's water saving rests on W0's dryness effect.** Pilot data confirm the direction (water per kWh rises with fan speed), but not the size at data-center water temperatures. Approaches are capped at 32 °C condenser water.
- **W4 needs care.**
  - It is fitted on total measured water loss (about 1.12× evaporation, likely drift and blowdown). In the simulation it is divided by 1.119, the pilot's measured-loss / Braun-evaporation ratio.
  - It assumes the fan frequency fraction equals C3's airflow fraction. At the pilot they differ: about 0.6 airflow at half frequency.
  - It is fitted on a different, smaller tower.
  - Its result tables are W0-scored: "real" water and regret use W0 physics, so they test W4's decisions, not its accuracy.
- **Documentation.** Model equations: [Chiller to Flow to Heat to Power](../Chiller%20to%20Flow%20to%20Heat%20to%20Power.md); earlier results: [Tower-Only Cooling - Results](../Tower-Only%20Cooling%20-%20Results.md).
