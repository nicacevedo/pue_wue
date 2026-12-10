# LB01-PROJ01 — feasible-plan projection pilot

2026-12-10. New analysis of the exact saved LB01 fixed-IT inputs and action grid; original benchmark files not modified. The included `benchmark/` subset contains the original project adapter, weather and hard-cap baseline CSV. C3-W0 is a numerical evaluator, not empirical ground truth. No repository or presentation update in this pilot.

## Run

Python 3 with NumPy, pandas, SciPy (tested SciPy 1.17.0). From the extracted directory:

```
python run_projection.py benchmark
python power_cap_stress.py benchmark
```

The pilot reconstructs each model's 24-hour plan using the original tariff ($3.50 per m³ evaporation equivalent at COC=4, no scarcity charge in capped run), 1 MW fixed IT, 4 K approach, 5 percentage-point allocation steps and original daily water caps. All 30 original project plan costs and predicted water values reproduce to floating-point precision. Compare five models in six positive-cap days against C3-W0, and all ordered model pairs in hot-dry. No equivalence map is assumed across unrelated architectures. C1 lacks HX-enable commands; moving to C1 may require disabling HX. `raw_mapped=false` means unsupported command, not a numerical water prediction.

## Metrics

Raw feasibility and violation magnitude are retained. Primary repair is lexicographic: minimize sum of integer wet-share step changes plus HX permission changes, then minimize evaluator cost within the minimum distance. Identity for a feasible original command. Distances: one unit per 0.05 share adjustment or HX bit change (not a measured switching cost). Hamming and HX weight sensitivity tested hot-dry only. Reoptimization is lower bound, not repair metric. Budgeted repair minimizes evaluator cost under a distance bound. Full hindsight and no implementation penalty; not a deployable controller. No changes to useful work, installed equipment, prices or cap. Original estimated costs, evaluator raw costs (even when inadmissible), repaired costs, evaluator optimum, correction distance and hourly commands are saved. 128 MILPs returned status 0 and gap 0; wall time reported for solves only. Raw plan evaluation is not a realizable bill if infeasible.

21/24 nonreference plans violate raw cap; all 21 repaired numerically, mean repaired regret 0.129%, max 0.825%; mean absolute hourly wet-share change 2.083 percentage points among violating plans. Mean/maximum regret are not unconditional field performance. Baseline all 30 reproduced. Strict native chiller-domain filter leaves zero available actions in each of the 144 positive-cap hours at 12 C CHWS; do not claim physical feasibility. Combined power/water stress: 1.45 MW hot-dry power cap, water budget 7.922 m³, C3-W4 min 7.905 m³ vs C3-W0 min 11.228 m³: no feasible reference repair. Stress test enumerates minimum water at each hourly power cap, exact for independent hourly choices at fixed load; no new job or dynamic constraints. No original paper-native plans projected.

## Outputs

`projection_results.csv`: nearest, evaluator optimum, limited-distance cost runs; directed source→target. `hourly_repairs.csv`: base distance repairs to C3-W0. `baseline_reproduction.csv`: original-vs-rerun cost/water check. `solver_log.csv`: solver statuses/gaps/timing. `domain_screen.csv`: no-action hours after strict curve-domain filter. `power_cap_stress.csv`: minimum attainable daily evaporation under simultaneous power caps. `benchmark/` includes provenance inputs copied from LB01. For the full original package see literature_model_comparison.zip.

Theory connection: Hu, Lee & Lee (2022), Predict+Optimize for Packing and Covering LPs with Unknown Parameters in Constraints, https://arxiv.org/abs/2209.03668; Mandi et al. (NeurIPS 2025), Feasibility-Aware Decision-Focused Learning for Predicting Parameters in the Constraints, https://papers.nips.cc/paper_files/paper/2025/hash/ef158a0d4f5364741a571b8d1d44fb1b-Abstract-Conference.html. Projection/repair is established methodology; application to architecture-aware electricity/water constraints is the research question.
