# E2 evaluation notes

- Input: `SPECpower_ALL_single_node.csv`; **923 complete published sweeps**, 754 distinct hardware groups; 10153 rows.
- Train load levels: [0, 10, 30, 50, 70, 90, 100]; test-only levels: [20, 40, 60, 80].
- Split source: generated NEW deterministic hardware-group split (seed 2026). A newly generated FINAL split **is not the same** as the user's earlier 75/25 split. Any previously examined FINAL set is no longer truly untouched for new model selection.
- Each server fitted independently, never pooling its coefficients across manufacturers.
- Temperature input is published **minimum** inlet temperature, not a controlled setting. M2/M3/M4 report only observational conditional fits. Blank skipped temperature models indicate no identifiable variation or ill-conditioning.
- M4 has 5 fitted parameters and only 7 training points per sweep: especially vulnerable to overfit. `MQ+T` is the important exploratory ablation: does temperature improve *after* adding q²? Compare it against MQ on matching eligible servers (`E2_temperature_incremental.csv`).
- `MQ_monotone` constrains dP/dq at q=0 and q=1 to be >=0, sufficient for monotonicity on [0,1] for a quadratic.
- The test-only secants derive from held-out values at 20,40,60,80% (three slopes); they are informative diagnostics but correlated with held-out MAE. For temperature models, compare fitted *path secants* across varying observed T, not conditional dP/dq.
- Bootstrap 95% intervals resample independent hardware groups, not 11 workload rows. They describe uncertainty of group medians, **not** per-server coefficient or derivative measurement uncertainty. Repeated experimental runs would be required for the latter.
- Hardware grouping: vendor and CPU family. Small group sizes must not be interpreted as evidence of family-wide performance.
- Model-form selection should use DEV only. FINAL is for one pre-registered confirmation, not choosing whichever of six models has lowest FINAL error.
