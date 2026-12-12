# Validation and implementation roadmap

Priority: independent component benchmarking before broad architecture optimization. No generic literature search campaign; target missing measurements and equipment domains.

| ID | Experiment | Inputs, split, comparator and output |
|---|---|---|
| E00 | Freeze baseline | Reproduce legacy P3–W0–C3, 36 combinations; zero-load, single branch, balance, domain, fixed-point residual, discretization and regression tests. |
| E01 | Workload/power | SPECpower sweep holdouts and unseen CPU groups; GPU batch/architecture/family/hardware/session splits, MLPerf inference, H100/B200 and NLR wall-power/throughput where available. Fix MFU normalization before split; compare observed vs forecast features, train/test and idle/active. S1→S2→S3 equal useful work, checkpoint and scale efficiency. |
| E02 | Heat transport | Frontier/Eagle/ESIF/Summit loop-specific fluid, flow and T; reconcile sensor boundaries and auxiliary heat, measured vs calculated heat. Test air/liquid partition. |
| E03 | Tower | Almeria disjoint original campaigns and SOLhycool; W1–W6 vs W-QZ, W-An, Braun, Poppe, Navarro, Serrano, Gheni thermal comparator. Temperature, evaporation/loss target, fan/flow and independent forward vs measured conditional test. Calibration separate from literature coefficients. |
| E04 | Chillers | RP-1043 raw healthy/flow fault runs; held-out run AND condition groups. C1–C3 vs Gordon/flow and native EIR; compare power, COP, capacity, matched response to flow and temperatures, fault transfer. Use native dry curves and seek wet warm-CHWS maps. Distinguish faults from normal control. |
| E05 | Coupled hybrid | SOLhycool 24 points, series/parallel flow, mixing, fan/pump independent outputs; execute original MATLAB/Poppe or faithful port, verify saved predictions without measured target injection. |
| E06 | Controls | Fan/Grahovac Modelica; same equipment/load/weather, staging, full/partial free, ramps/thermal states, fan/pump response; compare steady-state vs dynamic. |
| E07 | End-to-end | Matched work, architecture, hourly weather incl pressure and extremes, known and unseen sites; measure whole-site P/heat/water where possible. Original Prineville only after topology/meter reconciliation. |
| E08 | Decision fidelity | Level/marginal/feasible-set error, fixed control vs recourse vs repair, same completed work; explicit cap MILP or resource DP against price sweep with dual bounds. Rolling horizon, restart, calibrated uncertainty. |
| E09 | Planning | Site and capacity sensitivity; regional/marginal grid water, source/return, municipal/agricultural competition and groundwater model. Start prototype once site interfaces stable. |

## Metrics and acceptance gates

Prediction: MAE in physical units, WAPE=sum abs error/sum abs target, bias, upper-tail underprediction, per-group and pooled metrics with denominators. COP plus power/capacity separately. Sensitivity: controlled matched changes or finite differences; report sign, magnitude, marginal error and regime changes; observational gradients are not causal controls unless controlled. For derivatives propagate actual dependencies (e.g. dPch/dv=(1/COP)dQch/dv-Qch/COP^2*dCOP/dv). Validate zero/off, nonnegativity, conservation, domain, convergence, capacity/temperature/flow constraints and sensor uncertainty. Compare feasible sets, unmet work, constraint violations, corrective actions, cost regret conditional on feasibility, runtime and solver gap. Use held-out calibration for margins. No universal 5% error threshold.

## Reproducibility

Use config/data/experiment IDs and immutable results directories. Each manifest: git commit, hashes and source/license, measurement boundaries, unit transformations, grouping/splits, model equations and parameters (measured/catalog/fitted/assumed), input availability, seeds, solver/grid/tolerance, domain flags, exclusions, output hashes. Keep raw source archives outside Git unless licensed and appropriately sized; acquisition links and checksums in registry; no duplicate binaries. Preserve older experiments and record rejected hypotheses/corrections. Figures generated from immutable outputs.

## Critical outstanding evidence

Synchronized data-center wall power, IT throughput, cooling states, water makeup; GPU wall power and useful progress; verified raw RP-1043 calibration; wet chiller maps at warm CHWS; complete SOLhycool/Poppe and Modelica executions; site-specific water chemistry and returns; dispatch and groundwater coupling. Neither new slide equations nor cross-model agreement substitutes for empirical tests.

## LB01 update

[Integrated comparison report and priorities](LITERATURE_BENCHMARK_LB01.md) now records initial progress on E03/E05/E07/E08. Native replay coverage remains incomplete. Before expanding scenarios, address WaterSplit input/calibration provenance, C3 native-domain constraints (164/192 flagged hours), SOLhycool hydraulic graph and native execution, Sánchez annual weather, Lei native PUE mismatch, then FlexCoolDC/Karimi/Modelica. Retain comparable information sets and original results. E01 useful work/throughput, E04 independent chiller calibration, E09 network coupling remain open.

## LB02 — decision recoverability (extend E08)

Adopt directed evaluation, original violations, minimum-distance feasible projection, evaluator-cost tie-break, signed repair delta, projected regret and repair frontier. Preserve useful work, design and supported commands; track undefined actions, no source optimum, evaluator infeasibility, timeout, numerical domain and repair restrictions distinctly. Do not conflate unrestricted reoptimization with repair. Full-hindsight pilot only; next causal/limited recourse, implementation cost and uncertainty, equal useful work, and independent equipment domains. See [LB02 report](LB02_recoverability/LB02/REPORT.md). All old runs retain original metrics until rerun.

## LB03 agreed scope

[LB03](LB03_equipment_joint_repair/REPORT.md) adds equipment diagnostics and joint projection. Next priority: equipment-specific warm capacity/flow calibration and low-ambient dry curve; obtain complete WaterSplit artifact/job profiles and MATLAB runtime for SOLhycool. Count interruptions/restarts/staging only; no costs or constraints yet. Keep hindsight; discuss causal remaining-horizon and infrastructure correction separately, not implemented. Uncertain/multiple evaluators explicitly pending. Coarse joint pilot not all historical runs.

### LB03 follow-up

The actual-state catalog audit provides a targeted equipment acquisition specification: warm wet temperature coverage is available but missing capacity/flow and low-PLR support; low-ambient dry coverage missing (167/279 active dry branch-hours outside the new catalog domain). Obtain per-chiller flow and operating maps before replacing C3. Keep count-only events (no costs); extend joint repair after validation. Causal suffix/forecast and structural design correction discussed, not implemented. Multi-evaluator uncertainty deferred. Full original WaterSplit scheduler and SOLhycool thermal solver remain blocked; no invented native reproduction.

### LB04 audit update

Use strict floor/ceil cumulative bounds for discrete workload arrivals/due work (with numerical tolerance), and independently re-score schedules. For no-source-plan cases report a minimum modeled resource-limit relaxation at fixed design/workload, explicitly identifying the relaxed constraint; do not present a diagnostic as a structural investment recommendation. For equipment evidence, screen all candidate states and complete intertemporal schedules, not just selected operating points; distinguish undefined/unsupported states from demonstrated physical infeasibility. LB04 confirms the missing low-ambient dry-chiller domain is decision-critical, in addition to missing capacity and flow maps. Native full WaterSplit/SOLhycool reproduction, causal recourse, structural design correction and uncertain/multiple evaluators remain pending per LB03 scope. Event costs/dwell constraints remain deferred.
