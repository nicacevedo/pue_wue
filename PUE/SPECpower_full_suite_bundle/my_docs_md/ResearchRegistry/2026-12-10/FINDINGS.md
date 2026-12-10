# Findings and evidence registry

Status: baseline slides and repository equations inspected; December numerical audit results below are transcribed from earlier review sessions. Original audit scripts/results are not mounted in this session, so these are **reported prior analyses pending executable archival/reproduction**, not newly executed tests. No results are silently promoted to field validation. Values rounded as reported.

| ID | Evidence / result | Interpretation and limitation |
|---|---|---|
| F01 | Baseline GPU pool: idle 106.60 kW; active P1 611.33, P2 571.79, P3 600.13 kW (assumed host factor included) | Binary scheduler evaluates only idle/active endpoints. Training energy fixed per model at 20 h. No claim of nonlinear GPU scheduling response. |
| F02 | Prior SPECpower 923 sweeps: median held-out load WAPE P1/P2/P3 4.28/3.06/1.60% | Within known hardware; validate held-out hardware separately. Deck uses 4.2/3.0/1.6% historical values; don't mix aggregation protocols. |
| F03 | Prior H100/B200 archive: 32 distinct eight-GPU sessions after dedup; GPU-only telemetry. Leave-run-out pooled P3 WAPE 31.48/27.61%; family-conditioned P3 27.71/23.93%; family activity+memory 9.24/10.83% | Observed activity conditional prediction; not prospective prediction; no host wall-power or useful-work validation. |
| F04 | GPU cross-family holdout P3 vs activity+memory: H100 LLM 38.50→16.90%, diffusion 65.48→33.89%; B200 LLM 37.15→16.01%, diffusion 44.78→23.40% | More meaningful challenge than batch-size holdout. Workload family and telemetry matter more than polynomial order. |
| F05 | GPU session-average power ranges: H100 diffusion 1.396–3.236 kW, LLM 2.137–4.422; B200 diffusion 2.489–5.033, LLM 2.997–5.885 (8 GPUs) | Board power, not node wall power. Active intensity varies. |
| F06 | Frontier 2023: 49,869 records, 49,737 valid; mean IT 11.63 MW, captured heat 9.12 MW, accessories 0.599 MW, PUE 1.052; heat/IT 78.4% | Loop boundary not entire facility. Glycol rho=1060 kg/m3, cp=3.5 kJ/kg/K reconstructs reported heat 0.045% WAPE vs pure water 12.69%; numerical verification of derived heat, not independent calorimetry. |
| F07 | Frontier chronological accessory test proportional WAPE 12.14%, affine 8.33% | Fixed load meaningful, coefficients site-specific. |
| F08 | SOLhycool 24 combined points: published saved physical predictions MAE dry outlet 0.46 C, wet outlet 0.97 C, condenser inlet 0.53 C, water 19.40 L/h, system power 0.78 kW; ANN water 24.25 L/h | Recomputed saved predictions, not independent execution. Cooler-only electrical predicted column exactly matched measured; investigate input leakage. |
| F09 | SOLhycool heat balance discrepancy 3.27%, mean ~5.44 kW; naive sum branch flows vs condenser flow 23.3% mean absolute discrepancy | Series/parallel topology and pump heat matter. No naive independent branch summation. |
| F10 | QZ no-local-fit on 147 unique Almeria points: WAPE 5.80%, MAE 9.34 L/h; all-latent 11.23%, ASHRAE simple 14.02%. Conditional measured flow/T/heat, target reported loss. | Deduplicate campaigns; not end-to-end evaporation validation. |
| F11 | Upstream Almeria 17-point holdout, 130 training: heat-only 10.26% WAPE, QZ 3.22%, weather intensity 2.93%, fan-aware 2.57%, fan+flow 2.16% | Small holdout; candidate W5 needs more tests; original campaign overlap matters. |
| F12 | SOLhycool conditional QZ 6.58% WAPE vs latent 8.79%; saved physical system predictions 11.2% | Not like-for-like inputs; QZ receives measured temperatures/flows. |
| F13 | EnergyPlus v25.1.0 AirCooledChiller.idf: 111 records, 19 cover 12 C CHWS with 35 and 45 C DB; 11 rated 250–800 kW. Carrier 30RB150 example 595.1→517.6 kW capacity and COP 3.13→2.31 | Catalog-curve calculation, not field verification. Keep native ratings/limits. 162 inspected water-cooled curves did not cover entire 12 C / 18–32 C sink test range. |
| F14 | Sanchez code six weather states: at 42 C / 25% RH original WUE 1.479, compressor heat included 1.701, alternative temperature/lift assumptions 2.795 L/kWh IT | Assumed sensitivity scenario, not calibration or annual reproduction; several changes jointly. |
| F15 | USGS W1/W2/W3 unseen-plant WAPE 12.5/17.4/1.8%, future years 12.9/13.2/1.9% | Modeled thermoelectric targets, not measured DC evaporation. |
| F16 | Original deck results: P2 51/75 failed plans vs P1 0/75; C1 five no-plan, C2 fifteen power violations; W1/W2/W3 cap violations 56/70/51% (returned plans as reported) | Numerical reference P3–W0–C3, not measured ground truth. No universal ranking. |
| F17 | Original water scarcity sweep: 45–61% direct savings in four changed climates, 59–76 kWh extra per m3 saved | Architecture-specific. NY average factors 0.24 L/kWh consumed, 36.6 withdrawn; attributed total consumption decreases, withdrawal may increase. Not marginal dispatch or universal dry penalty. |
| F18 | Literature: Fan et al. partial economization can increase electricity; NREL warm-water thermosyphon demonstration ~half on-site water reduction while efficient | Mechanism already established; compare architectures and actual control decisions. |
| F19 | RP-1043 legacy workbooks: original healthy/fault tests accessible in prior review via native FreeXL; no complete verified metrics retained | Recover raw runs, condition IDs and test logs; do not invent completed COP benchmark or quote absent scores. |
| F20 | Prineville original direct evaporative-air/misting architecture, not tower; meter totals without synchronized IT power | Useful aggregate water context, not tower-model validation. |

## Claims policy

Keep existing simulation findings as historical case results. Reject universal claims that dry cooling always uses more electricity, higher accuracy guarantees feasible decisions, all latent is an upper bound, or binary job state equals GPU utilization. Separate estimation accuracy, out-of-sample generalization, physical/decision sensitivities and actual feasibility. For every future claim record dataset hash, split, model ID, exact inputs, units, code SHA, solver/tolerance, residuals, metric aggregation and evidence class. Include failed/excluded runs.

## New integrated benchmark

See [LB01 findings LB-F01–LB-F10](LITERATURE_BENCHMARK_LB01.md). Unlike earlier transcribed F01–F20 observations, the LB01 registry update checked the saved numerical outputs and SHA-256 manifest. It did not independently rerun the simulations; exact executable package upload pending.

## LB02 findings

[LB-F11–LB-F15 and results](LB02_recoverability/LB02/REPORT.md): 21/21 original violations numerically repaired; 62/120 new directed cross-pairs required repair (60 cap exceedances, two unsupported raw evaluations), all repaired numerically. QZ10→Braun 0/6 repairs, An85→Braun 5/6; conservative WaterSplit m1→Braun 0/6 but max 2.673% cost regret. Similar WAPE can hide opposite signed bias. No physical certification: current C3 curve domains invalid for selected states. No historical results replaced.

## LB03 findings

[LB03 report](LB03_equipment_joint_repair/REPORT.md): F16 RP1043 run-holdout WAPE constant/load-temperature/flow 19.96/2.73/2.34%; healthy-only flexible flow fails transfer; physically constrained effective lift more stable. F17 Zhang warm wet COP and native dry map cover some intended temperatures but not all flow/capacity domains. F18 exact WaterSplit cooling module 8064 states and 480 source policy rows match adapter; full job profiles absent. F19 SOLhycool component replay reproduces stored electrical outputs, native mixer double-counts series flow in archived version; full MATLAB runtime blocked. F20 joint projection 7/8 cooling-only and 8/8 joint repairs; max .415% numerical regret, no training hours changed. All C3 states still domain-flagged. F21 count-only disruption, 1 interrupt/restart, 4 pause hours, 8–18 cooling-change periods per joint plan; starts/stops lower bounds. No physical certification.

### LB03 follow-up: LB-F21–LB-F23

- LB-F21: New catalog audit on 12 selected joint plans, threshold 0.01 kW for non-negligible refrigeration: York temperature domain supports 263/263 active wet branch-hours, temperature+PLR supports 250/263; Carrier supports 112/279 dry branch-hours and none of 95 mild dry states. Same-capacity power model differences on supported subsets 1.76–2.65% WAPE, not measured error; per-unit flow/capacity support still missing.
- LB-F22: Mild P2 plan predicted 15.3418 m3 and peak 2475.46 kW; C3-W0 evaluates 17.5161 m3 and 2594.85 kW (one power and one plant violation hour). Fixed-workload repair infeasible, joint repair changes two batch periods (0.1 fleet-load-h shifted), not training; final 15.3342 m3, peak 2499.13 kW, regret 0.4148%. All numerical only.
- LB-F23: All 12 selected joint plans have one training interruption/restart, four paused hours. With load-gated modes and 0.01 kW count threshold, cooling changes 8–16 hourly boundaries; minimum active-unit starts 7–17, stops 5–16. Mild P2 original -> joint: 12->15 cooling changes, 15->17 min starts, 14->16 min stops. No cost or dwell constraint assigned. See [expanded report](LB03_equipment_joint_repair/REPORT_EXPANDED.md).

## LB04 — LB-F24–LB-F26

- **LB-F24 (numerical verification):** 47/47 LB03 schedules match reference feasibility, power/water to 4.55e-13 kW/L/h and cost exactly; all satisfy unrounded cumulative arrivals and due work. Fifteen strict-bound source reoptimizations preserve all source outcomes and costs (12 optimal, three P1 infeasible, max cost difference $6.60e-8). Equal training goodput not validated.
- **LB-F25 (numerical limit diagnostic):** P1-C1-W1 minimum peak without water limit 2551.592 kW vs 2550 cap on all three days. With respective water caps, peak minima 2551.592/2551.592/2677.198 kW (hot-dry/hot-humid/mild). No-source-plan severity depends on coupled constraints, not just the failure count. Not true infrastructure sizing.
- **LB-F26 (catalog support screen):** legacy C3-W0 action counts 3284/3314/3507, retained by new temperature and PLR proxy domains 1934/1978/172. Each hour has at least one supported action but no whole-day full-workload schedule under the 2550 kW cap, even without the water cap. With complete CPU work and both caps, maximum training pool-hours 12/10/no full CPU schedule. Missing evidence, not proof of physical infeasibility; reducing workload is not admissible repair. Exact results in [LB04](LB04_numerical_audit/REPORT.md).
