# LB02 — Decision recoverability and literature cross-evaluation

**2026-12-10 | Computational benchmark; numerical feasibility, not physical certification.** Continues LB01 and its projection pilot (PROJ01), preserving all earlier outputs. Project baseline `8e09b86d853156bd6860798d9aaa3edec2921a1b`.

## Decision evaluation protocol (adopt for future optimization experiments)

For a source model m, let d_m be its optimum and F_r the evaluator's feasible set on the same supported physical control space, equipment, workload and resource limits. Evaluate d_m unchanged first. Record original feasibility, each violation (units and severity), cost and domain flags. An unsupported or undefined action is distinct from a constraint violation; do not impute zero or a finite cost. For valid feasible d_m preserve it exactly. Otherwise:

$$D^* = \min_{d\in F_r} D(d,d_m), \qquad \hat d=\arg\min_{d\in F_r,\ D(d,d_m)\le D^*} J_r(d).$$

$$R^{proj}_{m\to r}=100\frac{J_r(\hat d)-J_r(d_r^*)}{J_r(d_r^*)},\qquad \Delta J^{repair}=J_r(\hat d)-J_r(d_m).$$

Report absolute dollars as well if the optimum is zero or near zero; the percentage assumes a positive nonzero optimum. The raw cost of an infeasible plan is a counterfactual model evaluation, not an admissible bill. Repair delta can be negative. The epsilon frontier minimizes evaluator cost subject to D <= epsilon. Use unrestricted reoptimization only as a lower bound, not a repair metric. Record no source solution, unsupported command, no evaluator solution (proven infeasible vs solver timeout), no repair within recourse restrictions, and unknown domain separately. Preserve installed capacities and equivalent useful work; distinguish local fast controls, workload changes, and infrastructure changes. Distance uses physical units or explicitly normalized weights, not arbitrary cross-architecture command mapping. Operational implementation costs and causal/rolling-horizon recourse are future tests; present pilot is full hindsight. For measured validation, only use reference-model domains supported by data. Related methods: [Hu, Lee & Lee (2022)](https://arxiv.org/abs/2209.03668), post-hoc regret/correction for uncertain constraints; [Mandi et al. (2025)](https://papers.nips.cc/paper_files/paper/2025/hash/ef158a0d4f5364741a571b8d1d44fb1b-Abstract-Conference.html), feasibility-aware decision-focused learning. No novelty claim for the general projection operation.

## PROJ01 — original five-model pilot

30/30 baseline plans reproduced; 128 MILPs optimal. Of 24 non-reference plans, 21 exceeded the reference water cap, all 21 repaired numerically. Mean regret among those repaired: 0.129%; maximum 0.825%. The normalized distance is the sum of 0.05 wet-share steps plus HX permission changes; cost tie-break within minimum distance. The reported mean share change averages absolute changes over 24 hours.

| Planning model | Violating days / 6 | Mean repaired regret | Max repaired regret | Mean share change |
|---|---:|---:|---:|---:|
| C1-W1 | 5 | 0.159% | 0.482% | 4.17 pp |
| C2-W2 | 6 | 0.250% | 0.825% | 1.46 pp |
| C3-W3 | 4 | 0.050% | 0.168% | 0.99 pp |
| C3-W4 | 6 | 0.036% | 0.096% | 1.70 pp |

Hot-dry, 7.922 m3 cap: W4 predicts a plan that uses 9.555 m3 under Braun. Repair to 7.907 m3 changes 3 hours, costs $18.22 more than the raw inadmissible objective, and only $1.31 above the evaluator optimum. With a simultaneous 1.45 MW facility power cap, W4's minimum water is 7.905 m3, Braun's is 11.228 m3: the evaluator has no admissible plan. Do not represent this as an expensive but successful repair. Under a strict native chiller-domain filter at 12 C CHWS there are no valid actions in 144/144 hours of the original six positive-cap days. This is a deficiency of our equipment model support, not proof a physical facility cannot operate. All cost claims here are conditional on the numerical evaluator.

## LB02-A — additional independent water formulations

Source equations inspected in archived originals: [Qureshi–Zubair (2006), Eqs. 8–10](https://doi.org/10.1080/01457630600846372), and [An et al. (2026), Eqs. 6–8](https://doi.org/10.1016/j.energy.2026.143205). Let R = T_in - T_out, D = T_db - T_wb, M = T_in - T_wb (K). QZ percentage of circulating mass: E8 = -0.02982 + 0.1665 R - 0.006334 M + 0.009501 D; E9 = -0.00849 + 0.1544 R; E10 = R/(7 - D^1.1/M). Rate L/h = 10 * flow_m3/h * E_percent (water density approximately 1 kg/L). An85 evaporation = 0.85 * 3600 Q_kW / (2500.9 - 2.36 T_mean_C), L/h. The factor 0.85 was calibrated by An's site tests, not universal. Exclude undefined or negative positive-load predictions, including nonpositive E10 denominator/lift; zero heat gives zero water. This algebraic guard is not a demonstrated experimental domain.

Test the four formulas on exactly the 24 measured SOLhycool operating points already used in LB01, with no refitting. Measured heat is reconstructed from measured flow and temperature difference; target is reported total water loss, not isolated evaporation. Thus this is a conditional cross-site component check, not an end-to-end replication or a perfectly matched evaporation measurement.

| Formula | WAPE | MAE (L/h) | Signed bias (L/h) |
|---|---:|---:|---:|
| QZ8 | 6.630% | 11.489 | -9.830 |
| QZ9 | 7.519% | 13.029 | -9.824 |
| QZ10 | 6.501% | 11.266 | -8.000 |
| An85 | 9.818% | 17.013 | -16.207 |
| Prior all-latent | 9.816% | 17.010 | +11.514 |

QZ10 reproduces the earlier LB01 predictions to relative tolerance 1e-10. QZ8 and QZ10 are close; the difference is too small to rank universally. An85 and all-latent have nearly identical absolute errors but opposite bias, suggesting very different risk of underpredicting resource demand. A cap-focused validation should report signed bias and upper-tail underprediction as well as WAPE. Original An annual reconstruction/forecast optimization is not reproduced; its raw site records are unavailable. No independent new measured data were acquired in this round. SOLhycool source: https://github.com/juan11iguel/SOLhycool (archived baaff50, Apache 2.0), https://doi.org/10.1016/j.enconman.2025.120752.

## LB02-B — directed projections between literature models

Five numerical configurations: C3-W0 (Braun), C3-QZ10 and C3-An85 (same C3 state, only water mapping changed), and WaterSplit m1/m2 (source equations, commit 504dd4b179de5f9f58345486487518ad56bc9480). Six LB01 positive-cap days, fixed 1 MW IT, 24 h, 21 wet shares, mechanical-only so share has common meaning. Original daily caps from LB01, same hourly prices and $3.50/m3 evaporation-equivalent water cost at COC4. No scarcity penalty in hard-cap objective. Project plant uses LB01 WaterSplit electrical-overhead alignment and 4 K approach; WaterSplit native 3 K, different equipment, thermal boundaries, no explicit equipment capacity constraints. This is a control-interface comparison, not identical plant physics. WaterSplit's native water quantity is treated as evaporation only for common comparison; calibration/boundary unresolved. The two W variants are injected into C3, not full native source simulations. QZ uses C3 computed tower inlet/outlet/range and water flow; An uses same Q and mean water T. No HX action or job timing in LB02-B. Strict native chiller domains still invalid for every selected C3 hour, and WaterSplit source validity is unknown. No facility capacity limit added beyond source constraints.

Distance is sum of absolute changes in integer wet-share steps (5 pp per hour). Every ordered model pair tested: 150 day-pairs incl. 30 self checks; 120 cross-pairs. 154 MILP solves optimal (maximum reported gap 2.1e-16). 58/120 cross-pairs unchanged, 62 repaired: 60 ordinary numerical cap exceedances, two unsupported QZ10 states with no raw water/cost estimate. All repaired within cap on evaluator grid. Repaired-only mean regret 0.361%, max 2.313%; no physical certification. Source and target optima exist on all six days.

| Source → evaluator | Repaired days / 6 | Max regret over all six | Mean correction steps over all six |
|---|---:|---:|---:|
| QZ10 → Braun | 0 | 0.124% | 0 |
| Braun → QZ10 | 6 | 0.009% | 1.83 |
| An85 → Braun | 5 | 0.130% | 11.67 |
| Braun → An85 | 1 | 1.248% | 0.33 |
| WaterSplit m1 → Braun | 0 | 2.673% | 0 |
| Braun → WaterSplit m1 | 6 | 0.534% | 36.00 |
| WaterSplit m2 → Braun | 1 | 1.506% | 0.17 |
| WaterSplit m2 → QZ10 | 2 (unsupported) | 1.492% | 0.83 |
| WaterSplit m2 → m1 | 6 | 0.804% | 25.17 |
| WaterSplit m1 → m2 | 0 | 4.769% | 0 |

Hot-dry: An85 plan has 12.058 m3 under Braun against 7.922 m3 cap; 30 share steps across 4 hours restore 7.919 m3, add $57.14 to raw evaluated cost and leave 0.130% regret. Braun plan under QZ10 exceeds cap by 0.136 m3; one share step restores feasibility and only 0.00085% regret. WaterSplit m1's original plan is already feasible under Braun but uses 3.610 m3 and costs 2.557% above Braun optimum; a conservative model need not be economically adequate. WaterSplit m2 → QZ10 in hot-dry and Phoenix encounters unsupported raw states; do not count them as zero water violations. Repaired QZ10 states satisfy numerical guards but not independent empirical validity.

## Findings / decisions

- LB-F11: Corrected cost and minimum correction distinguish small economic errors from unacceptable unmodified decisions. Preserve all three axes; never hide violation frequency behind repair success.
- LB-F12: Cross-model transfer is directed. QZ10 and Braun give close decision economics on the shared C3 cooling chain, while An85 underpredicts Braun in five of six selected days. This is relative to evaluators, not proof Braun is more physically accurate.
- LB-F13: Conservative plans can be feasible yet expensive (WaterSplit m1); exact zero-repair is not evidence of good economics. Conversely low repaired regret may require substantial command changes.
- LB-F14: A plan with no supported raw evaluation and an empty evaluator feasible set are separate outcomes. Projection cannot overcome a fixed infrastructure/load infeasibility; strict domain filtering can remove certifiability without proving actual physical infeasibility.
- LB-F15: Additional published water models give similar WAPE with different bias (An85 vs all-latent); signs matter under resource limits. No universal rank based on 24 correlated test states.

Next: validate chiller temperature/flow maps before treating any numerical repair as physically certified; recover full WaterSplit/An native inputs; expand to P1–P4 with equal useful work and restart/SLO constraints; same architecture only, test limited/causal recourse and realistic implementation costs; robust or scenario-based evaluator ensembles; network-design repair kept separate from operation. No historical code or results overwritten. The current benchmark does not apply the new metric retroactively to every historical experiment.
