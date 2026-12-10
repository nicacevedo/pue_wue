# LB03 — Chiller domains, native replay and joint workload recoverability

2026-12-10 | Baseline project commit `8e09b86d853156bd6860798d9aaa3edec2921a1b`; prior research record LB02 `274b49933d4a0bbe5da731b2e09d6bdeb0922c4c`.

## Executive conclusion

The selected extensions support the research direction, but do **not** establish a physically validated complete plant. We have actual grouped chiller measurement tests, independent catalog-domain diagnostics, a byte-identical execution of WaterSplit's native cooling module, exact SOLhycool algebraic submodel replays, and joint workload/cooling projections under the existing numerical reference. Full native WaterSplit scheduling and the SOLhycool coupled thermal model remain blocked. No historical result or production model was overwritten.

## 1. Decisions and scope

- Retain full-hindsight nearest feasible projection as the methodological benchmark. Causal recovery is a separate future experiment, not a replacement. At time tau freeze executed commands and state (completed work, remaining arrivals/deadlines, water used, thermal/equipment states); only change remaining feasible decisions using forecasts known at tau. A suffix repair using realized future weather is a hindsight upper-information benchmark, not a causal controller. Restrict permissions by mechanism (cooling first, then workload if necessary), and use the same completed work and fixed design. Receding-horizon implementation, information availability and actual executed constraints are pending discussion/approval.
- Count interruptions, restarts, paused periods, equipment stage/mode/command changes. No assigned monetary costs, no new penalties or minimum dwell-time constraints. Training pre-horizon state assumed running, no post-horizon transition counted. CPU batch is an aggregate, not identifiable jobs; count changed CPU-batch periods rather than invented restart events.
- Operational repair keeps infrastructure y fixed and minimizes control distance D(d,d0) over F_r(y), then evaluator cost. If that set is empty, record no operational repair. Structural correction is a separate planning analysis: vary installed wet/dry equipment, grid capacity or lawful water allocation and report incremental quantities/Pareto frontier, not an operational success or an economically optimal design without CAPEX and reliability data. No new structural optimization performed in LB03; retain the LB01/PROJ01 power-water stress counterexample and propose a separate design sweep.
- Multi-evaluator robust/uncertain recovery is explicitly pending. Do not expand the benchmark to claim robust decisions yet.

## 2. Independent chiller measurement tests (RP-1043)

Source: the original project-supplied `DC Modeling.zip`, `DC Modeling/Chiller Data/` (also `DC Modeling/ASHRAE RP-1043.zip`). Screen 11 runs: normal, normal1, normal2, condenser reductions fwc10/20/30/40, evaporator reductions fwe10/20/30/40. 57,101 rows before filtering, 13,103 retained, 2,701 normal. Screen kW >10, Evap Tons>15, FWC/FWE>50 gpm, reported heat balance within 5%, outlet within 1 F of setpoint, and rolling 30-record stability thresholds for TCI, heat and power. Observations within runs are correlated. Hold out complete runs (11 grouped folds); no random record split. Deliberate flow faults are stress cases, not validated normal actuator commands.

Screened domain: leaving CHW 3.844–10.511 C, entering CW 15.117–29.789 C, cooling load 65.13–356.96 kW; CW 159.1–273.0 gpm; evaporator 134.6–218.6 gpm. No 12 C measurement, no claim of warm-CHWS validation.

| Model | Grouped holdout WAPE | MAE (kW) |
|---|---:|---:|
| constant EIR | 19.960% | 9.367 |
| empirical temperature/load EIR regression | 2.734% | 1.283 |
| empirical temperature/load/flow EIR regression | 2.342% | 1.099 |
| constrained effective lift, entering condenser temperature | 3.808% | 1.787 |
| constrained effective lift, with condenser temperature rise | 3.140% | 1.473 |

The temperature/load/flow regression has the best pooled holdout WAPE on these runs. It has worse normal-run grouped WAPE (2.923%) than the temperature/load model (2.821%); no blanket ranking. Normal-only calibration then held-out flow-reduction stress:

| Model | Condenser reductions | Evaporator reductions |
|---|---:|---:|
| empirical temperature/load | 3.442% | 2.252% |
| empirical temperature/load/flow | 14.736% | 15.819% |
| constrained lift entering | 4.941% | 3.714% |
| constrained lift with condenser rise | 3.299% | 3.391% |

The last model is a proposed diagnostic, not Gordon–Ng or a manufacturer fit. Let Q be thermal kW, P electrical kW, Te leaving evaporator-water C, Tc entering condenser-water C, Cw=m_dot,c cp in kW/K. For k=0 or 1 use

`P = p0 + a Q + b Q (Tc-Te + k (Q+P)/Cw)/(Te+273.15)`.

Solve explicitly for P (positive denominator), fit p0>=0, a>=0, b>=1 by constrained least squares on training runs. Q+P to CW is an approximate heat-routing assumption. Only condenser flow enters this structured model explicitly; it is not an evaporator-flow physics model. Constraining the response through energy balance transfers better to condenser-flow reductions than adding poorly identified empirical flow terms. It does not beat the empirical temperature/load-only model on evaporator-flow stress. The normal-only normal-row metric is in-sample and not a validation result.

## 3. Warm-water native-domain audit

Zhang et al. 2024, *Energy performance analysis of multi-chiller cooling systems for data centers concerning progressive loading throughout the lifecycle under typical climates*, DOI 10.1007/s12273-024-1167-9, Tables 4–5: York performance test input data for TRNSYS Type 142. Tabulated CHWS 7/10/12/15 C, entering cooling water 18/22/24/28/32 C, PLR 0.15–1.0. Paper's design is 4,200 kW per unit, CHWS 13 C, chilled water 544300 kg/h and cooling water 620000 kg/h; not the project equipment. Exact table entries retained. Full-load COP at CHWS 12 C: 9.729, 8.554, 7.964, 7.071, 6.208; old project extrapolation at the same temperatures: 9.527, 8.420, 7.939, 7.096, 6.383. Equal available capacity is assumed for this sensitivity, not native capacity or flow validation.

Air-cooled EnergyPlus v25.1.0 `datasets/AirCooledChiller.idf`, Git blob d9e90b3c9c0993b3c5e70250cd2c56f03b504021: scanned 111 catalog records. 19 cover CHWS 12 C; all are Carrier 30RB curves with dry bulb 29.44–48.89 C and CHWS 4.44–15.56 C. None cover dry bulb 12–45 C. Carrier 30RB90 example: 303.8 kW rated, COP 2.9, constant chilled-water flow 0.013 m3/s. At CHWS 12 C, DB 29.44 to 48.89 C, native curve available capacity 379.12 to 290.11 kW, COP 3.714 to 2.120. No silent re-rating or clamp outside input domain. This is catalog evaluation, not new field data.

Selected joint schedule audit (12 model-day plans, including reference; repetitions are scenario states, not independent measurements). Ignore refrigeration <=0.01 kW for event/domain counts to avoid numerical roundoff; optimization unchanged. Wet: 263/263 active branch-hours within new temperature grid, 250/263 within temperature+PLR. Dry: 112/279 active branch-hours within new temperature+PLR range. Mild: zero of 95 active dry states supported. Conditional matched available capacity/staging power differences relative to legacy on supported states: wet WAPE 2.41–2.65%, dry 1.76–2.19% (hot days only). These are model-to-model differences, NOT measured errors. Actual chiller flow through bypass/parallel units is not explicit in the old adapter; total loop or tower proxy is not per-unit evaporator/condenser flow. None of the new audits certify all required per-unit flows. Do not replace C3 or remove its domain flags yet. Required data: full native capacity, power and flow maps over actual selected supply, sink and part-load states; minimum/maximum flow and staging/operating restrictions; additional dry catalog coverage at cool outdoor temperatures.

## 4. Native literature replay

### WaterSplit

Exact original `hybrid_model.py` from https://github.com/LukeJYK/IPDPS26_WaterSplit, commit 504dd4b179de5f9f58345486487518ad56bc9480, source Git blob 8d09419996b863e4609ea7d11a27c544dec6700a; MIT license included. Executed directly without altering code for 192 common weather hours x 21 wet shares x 2 methods = 8,064 states. Prior LB01 adapter matches maximum absolute PUE error 8.88e-16 and WUE error 1.78e-15. This verifies exact mapping implementation, not the correctness of the physical calibration or paper's original job throughput. Zenodo artifact https://doi.org/10.5281/zenodo.21711036, `IPDPS26_WaterSplit.zip` (150.9 MB, MD5 a96442e463a041e37a7efb5b3fb92a85) publicly listed. Direct artifact download failed (DNS/network unavailable). GitHub checkout does not include required `profile_data` job energy/runtime arrays; full scheduler still blocked. Original WB-driven dry COP and WUE units remain open. No synthetic job profile substituted as original data.

### SOLhycool

Archived source `SOLhycool_modeling_subset_baaff50.zip` (commit baaff50), https://github.com/juan11iguel/SOLhycool, https://doi.org/10.1016/j.enconman.2025.120752. Native MATLAB R2024b package is present, but initialization under installed Python 3.13 returns `OSError Python 3.13 is not supported`; compatible MATLAB Runtime not available. Do not claim full thermal/ANN execution.

Executed exact algebraic flow split and fan/pump polynomials from source, using the 24 saved physical prediction inputs/temperature states. Branch flows and total saved electrical power reproduced to floating-point precision; compared with measured total power MAE 0.780 kW, WAPE 14.15%. This explains previously observed equality of saved cooler-only powers: replay of the command-driven fan polynomials, not proof of independent electrical validation.

Source `ratios_to_flows.m`: qd=qc(1-Rp), qwp=qc Rp, qws=qd Rs, qw=qwp+qws. In archived `combined_cooler_model.m`, final mixer called with qd and qw. Thus native flow summation counts series dry-to-wet stream twice. Reproduce saved final mixed temperature to 7.1e-15 C. Corrected diagnostic mixer: `( (qd-qws) Td + qw Tw )/qc`. Calculated total flow discrepancy (using native ratio-derived flows) 22.97% WAPE -> numerical zero, and measured condenser inlet temperature MAE with saved predicted branch temperatures 1.021 -> 0.726 C. Against saved condenser inlet, mismatch 0.942 -> 0.802 C; the system still has a thermal closure residual, so correction alone does not solve the coupled model. Equal density/cp mixing assumed. This identifies a source-version-specific topology issue, not a universal claim about all SOLhycool versions. Need native thermal execution with independently validated states, mass/enthalpy correction and re-solve; do not overwrite authors' model or saved results.

## 5. Joint projection of workload, power, cooling and water

3 representative 24-hour days (hot-dry, hot-humid, mild) from LB01. Model combinations P1-C1-W1, P2-C2-W2, P3-C3-W3, P3-C3-W4, P3-C3-W0. Legacy synthetic workloads/hardware from LB01; 3.6 CPU-fleet-load-hours with cumulative rounded arrivals and 12-hour deadline, 20 training pool-hours (fixed job, binary, 1,536 GPUs), immediate web/inference, 80% CPU headroom, 2,550 kW facility limit. 0.1 CPU batch steps (0–0.5), training on/off, 0.1 wet heat split, HX enable, 4 K tower approach. 264 actions per hour, 6,336 binary choice variables (invalid actions disabled); same installed 50/50 branches with total 1.2x peak design based on scenario peak IT 2,153.53 kW. Retains numerical C3 adapter, not byte-identical full legacy simulator and not elastic/multi-job training. Cost common electricity prices + 3.5 USD/m3 evaporated equivalent makeup/discharge tariffs; no scarcity term in constrained objective. Daily caps 34.8283/24.5892/15.3488 m3 from W_min + 0.35(W_unconstrained-W_min) per reference day (endogenous test design, not real permit). All models use same work and cap.

52 solves: 48 optimal to relative gap <=1e-6 and 4 proven infeasible (three P1-C1-W1 source problems, one cooling-only repair). No timeouts. Among nine returned approximate plans, 8 failed original evaluation. Cooling-only projection fixed batch and training, repaired 7/8; joint repaired all 8/8. All nine approximate plans (including one unchanged) have mean final regret 0.1233%, maximum 0.4148%. Among eight repaired, mean 0.1367%. No training execution period changed. Full hindsight; no real operating validation. All 24 selected C3 model-hour states per day flagged native curve domain in the adapter (legacy flags include negligible refrigeration).

Projection D=sum_t(|b-b0|/0.1 + |g-g0| + |s-s0|/0.1 + |z-z0|). Minimize D then evaluated cost; one choice per period, original workload/capacity/deadlines unchanged. These weights are conventions, not costs or measured disruption. Recompute all thermal quantities and water on each action. For already feasible plans keep original; unrestricted optimum separate.

Key mild P2-C2-W2: original planning predicted 15.3418 m3 and peak 2475.46 kW, evaluator 17.5161 m3 and 2594.85 kW (one power-limit hour and one plant-limit hour, union two), cap 15.3488. Cooling-only repair proved infeasible. Joint repair shifts 0.1 fleet-load-hour batch from hour 21 to hour 19; keeps training, completed batch, design fixed; changes six command-hours. Final 15.3342 m3, 2499.13 kW, evaluated cost $6121.59 vs reference $6096.31, regret 0.4148%. Raw evaluated infeasible cost $6090.57 (not admissible cost). Hot-dry P2-C2-W2: cooling-only regret .0679%, D=22; joint .0348%, D=20, five batch periods changed. All other repaired cases leave batch and training schedules intact.

### Event counts (no added costs)

Training on/off transitions counted relative to initial running assumption: each of 12 joint plans has one interruption, one restart, four paused hours; no change in training commands compared with originals. Distinguish plan correction hours from transitions in execution. Chiller unit count reconstructed from legacy least-power staging; reconstructed power differs by at most 4.32e-7 kW before 0.01 kW count screen. Between 23 adjacent-hour boundaries, count share changes, HX permission changes, achieved wet/dry economizer transitions, wet/dry active-unit-count changes, any cooling change, and minimum starts/stops from positive/negative differences of unit count. Counts do not identify equipment identities or within-hour cycling. Exclude unknown pre/post day cooling transitions. All joint plans have 8–16 cooling-change periods; minimum chiller starts 7–17 and stops 5–16. Mild P2-C2-W2 original vs joint: any cooling changes 12->15; wet active count change 8->10; dry 10->8; minimum starts 15->17, stops 14->16. Reference optimum 11 cooling change periods, min starts 9 and stops 8. Near-optimal cost can conceal greater operational churn. No costs or dwell constraints added.

## 6. Research status and next steps

| Priority | Status |
|---|---|
| Valid chiller performance at actual T and flows | Partial: measured grouped tests + new catalog temperature/PLR coverage; missing complete capacity/flow support, especially cool dry conditions |
| Causal limited operational repair | Discussed; pending decision on implementation; retain full-hindsight benchmark |
| Event counts without cost | Implemented in joint pilot, no added interruption/switch cost |
| Native WaterSplit/SOLhycool | Native WaterSplit cooling executed; SOLhycool algebraic replay completed; full scheduler and coupled thermal solver blocked by missing artifact/runtime |
| Full-chain projection | Initial coarse three-day pilot complete; extend 36/39 combinations, real weather and fine original workload grids after physical domain validation |
| Uncertain/multiple credible evaluators | Deferred explicitly |
| Infrastructure correction | Separate formulation proposed; quantify minimum design changes only in a separate run after approval; no new infrastructure cost assumed |

## 7. Reproducibility and evidence policy

Raw and summary output CSVs, exact scripts, source pins, requirements, and checksum manifest accompany this report. `joint_hourly.csv`, `event_hourly.csv`, `source_plan_eval.csv`, `domain_demand.csv` are scenario model outputs, not measured facility data. `rp1043_points.csv` and `flow_lift_predictions.csv` are screened derived research data from supplied archive, stored in local complete bundle; avoid redistribution until raw data rights checked. SOLhycool replay requires archived source CSVs; source archive and original model remain external. Native WaterSplit source under MIT included. Local full bundle includes all numeric outputs; remote core bundle intentionally omits large conditional input-derived RP1043 predictions and full WaterSplit pointwise checks, which can be generated from included scripts and inputs. No historical files modified.
