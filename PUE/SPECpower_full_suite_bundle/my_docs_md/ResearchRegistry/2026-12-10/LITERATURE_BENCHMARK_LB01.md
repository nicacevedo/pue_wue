# Integrated literature benchmark — research status and findings (2026-12-10)

Run ID: LB01. Baseline project commit 8e09b86d853156bd6860798d9aaa3edec2921a1b. This supplement records the new executable cross-model benchmark, after checking its saved outputs, source manifest and source adapters. It supersedes neither historical F01–F20 nor the original simulator. No simulations were rerun during this registry update.

## Evidence and completion
| Study | Completed | Missing / qualification |
|---|---|---|
| Sánchez (2026) | Original Python executed at 192 common weather hours × 4 selector settings; adapter mode/PUE/WUE exact match 768/768; saved annual results match 11/11 published Table 4 rounded entries | Original Madrid/Texas climate inputs absent; no independent annual reproduction |
| WaterSplit (Jiang et al., 2026) | Equation-faithful MIT source transcription; exact discrete one-choice optimizer reduction; 48 source WB/EWIF hours (California and Northern Italy) × 2 methods × 5 policies | Original job energy/runtime profiles and arrival traces/seeds not recovered; no original job throughput/latency reproduction. WB/EWIF excerpt only, not independently reconstructed grid mix. WUE units/boundary and dry COP calibration unresolved |
| Lei–Masanet (2022) | Approximate 36-input demo: PUE 1.44474 vs 1.33916; WUE 2.41744 vs 2.41739 | Native CoolProp, GP pickles/environment, exact seed and parameter inputs; PUE reproduction fails (+7.9%). WUE includes makeup/humidification, not evaporation alone |
| SOLhycool (Serrano et al.) | Recomputed saved physical/ANN metrics; measured 24-state conditional water and topology checks | Native MATLAB/Poppe/ANN not executed; related pilot calibration, measured inputs; not full data-center validation |
| FlexCoolDC | Component QZ and water-accounting bridge | Complete shared condenser loop, coefficients, 2022 weather/price/rainfall/carbon/load and optimization |
| Karimi | CRAH fan component bridge | Supplementary compressor curves, native Excel, TMY3 and air/humidity controls |
| Fan/Grahovac | Literature/model identification | Pinned Modelica runtime, initialization, weather and controls |

## New findings (LB01; measured or computational evidence labeled)
| ID | Result | Interpretation |
|---|---|---|
| LB-F01 | Same 1 MW rejected heat, hot-humid mean L/kWh rejected heat: WaterSplit m1 7.03; m2 2.21; Braun 1.40; W3 1.36 | Model-form discrepancy, not measured truth. WaterSplit WUE definition and empirical calibration need verification before interpreting as evaporation |
| LB-F02 | Native Sánchez hot-dry WUE 1.3653 → 1.5603 L/kWh IT when compressor heat included (+14.3%) | Heat-routing sensitivity; preserve conditional thermal boundaries |
| LB-F03 | Fixed WB=24 C, DB 25→45 C: WaterSplit dry PUE 1.916 constant; C3 1.506→1.722 | Different temperature drivers; naive substitution into WaterSplit polynomial reverses slope, not a validated repair |
| LB-F04 | SOLhycool 24 measured states: naive flow residual WAPE 23.49% → 0.52% after series-flow correction; mixing MAE 0.625→0.170 C | Measured topology diagnosis, not forward prediction; conserve mass and enthalpy |
| LB-F05 | SOLhycool conditional measured loss WAPE W1 19.61%, W2 8.14%, W3 7.29%, W4 loss basis 3.14%, QZ10 6.50%, latent 9.82%; saved physical 11.20%, ANN 14.00% | Different information sets and related pilot calibration; no claim W4 beats native forward models |
| LB-F06 | Six positive-cap days: C1-W1 5/6, C2-W2 6/6, C3-W3 4/6, C3-W4 6/6 cap violations under unchanged commands scored by C3-W0; reference 0/6 by construction. All project plans numerically feasible per-hour on reference. Max priced regret W3 0.0314%, W4 0.3153% | Numerical cross-scoring, not field rates. Hard-cap feasibility differs from cost regret. MILP gaps <=1e-6 |
| LB-F07 | Hot-dry, $10/m3 scarcity: independent dual full-size plants 13.20 m3/d vs combined 1.2x peak split 50/50 23.41; adjustable approach 12.87 and 19.69 respectively | Infrastructure and control confounded if not held separately. No CAPEX/reliability cost |
| LB-F08 | Hot-dry common mechanical allocation: dry/wet PUE WaterSplit 2.045/1.347, C3 1.579/1.388; full wet water 6.544/2.633/2.410 L/kWh IT (WS m1/m2/C3-W0) | Different heat routing/equipment/auxiliaries even with aligned electrical overhead; no efficiency ranking |
| LB-F09 | Fixed original workload P1/P2/P3 IT 40.00/38.85/38.95 MWh; seven engines choose same 4 training pauses in hot-dry scarcity-10 proxy | Fixed-resource workload proxy, not useful-work or job throughput validation; same schedule can have different resource footprint |
| LB-F10 | 164/192 selected C3 hours at $10/m3 have native chiller domain flags (all C3 water variants including clamped diagnostic); 192/192 satisfy adapter numerical constraints | Critical limitation. Numerical feasibility is not catalog-valid operation. Revalidate native temperature/flow/capacity maps before physical or policy claims |

## Experimental contract
8 days (5 synthetic, Phoenix/Houston/NYC historical excerpts), 192 hourly states, 19 integrated configurations × 4 scarcity settings = 608 model-day-price records, 9 matched-heat water mappings. Main comparison: 1 MW fixed IT, 21 wet shares, common time-varying electricity tariff and $2/m3 makeup, $2.5/m3 blowdown, COC 4, scarcity 0/10/50/100, 4 K target. NYC historical prices; others assumed baseline TOU. Grid-water factors 0.24–12 L/kWh separately. Preserve source architecture and compare identical commands only where meaningful. Treat WaterSplit source loss as evaporation ONLY in the common scenario, pending calibration boundary. Grid water is average attribution. No facility power ceiling in fixed-IT tests. No validated freezing behavior, no CAPEX, no marginal dispatch, no stochastic inference. Fixed-IT adapter is not byte-identical to original cooling_sim.py: direct Braun solve, modified sizing and boundaries, residual check and domain flags. Its compressor residual is not a full hydraulic convergence proof.

## What to do next (ordered)
1. Recover original WaterSplit artifact (Zenodo 21711036), full job traces, profiles, weather DB/RH/pressure, EMaps, source WUE/COP calibration. Preserve native run before repairs.
2. Replace or independently calibrate warm-CHWS chiller maps and flow-sensitive COP; run RP1043 grouped holdouts. Treat domain flags as unavailable/uncertain rather than valid controls.
3. Execute SOLhycool native code, independently hold out campaigns, verify cooler electricity column, achieved flow/airflow, mass/enthalpy residuals. Implement series/parallel graph and bypass/mixing.
4. Recover Sánchez exact long-term weather; rerun Table 4. Restore Lei native CoolProp/GP environment and debug PUE discrepancy, then all architectures.
5. Reproduce FlexCoolDC, Karimi and Modelica plant cases. Reconcile water boundaries and common equipment/controls. Add airside humidity and precooling only in corresponding topology.
6. Compare same useful work with independent fixed/elastic job profiles, restart costs and throughput/SLOs. Then dispatch/source-specific water and groundwater coupling.
7. Run independent measured full-site synchronized IT, electricity, thermal states and water validation; quantify uncertainty, margins, feasible sets and recourse. Repeat matched-architecture scenarios and hard cap tests after domain correction.

## Artifact registry
Local archive: literature_model_comparison.zip, 2,551,455 bytes, SHA-256 1139b9b9486bd65d97bf9218a24e7ca06fb1634cc96cb9d918e8a7e676db1aac. 57 entries, ZIP CRC check passed; all 47 files listed in local SOURCE_MANIFEST.json passed SHA-256 check. Includes REPORT.md/HTML, MISSING_INPUTS.csv, code, inputs, output CSVs, figures, logs and source manifest. **The archive and exact local file bytes are not yet uploaded to GitHub.** This report is a verified numerical summary, not the executable package. Do not cite as independently reproduced by this registry update. Original archive and historical reports remain immutable.

Source pins: WaterSplit 504dd4b179de5f9f58345486487518ad56bc9480; Lei 2cc53bee89b0a61bdad10c02b4d170d7f673e2dc; Sánchez archived baa5b75; SOLhycool archived baaff50; Grahovac archived 6458d9a. Full local source manifest records versions and source archive hashes. Source archive Archive.zip SHA-256 47dedc36c5b4546f98d8a2adb3e6e6dee8f93e8ff885812023aaf4b735ef7fe1; DC Modeling.zip bdc41ae15d9c00c87bdf1eb7a34828d7791745fd7cfc3fb139810aa57aa3b4fc.
