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
