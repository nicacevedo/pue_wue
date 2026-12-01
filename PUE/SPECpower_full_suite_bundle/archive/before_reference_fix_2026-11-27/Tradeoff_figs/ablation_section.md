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
