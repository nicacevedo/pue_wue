---
title: "Facility-model validation with public evidence"
subtitle: "Technical specification, acquisition and acceptance gates"
date: "13 December 2026 | Local review release"
geometry: margin=0.8in
fontsize: 11pt
colorlinks: true
---

# 1. Scope and decision

The goal is validation without proprietary internal telemetry. Use measured research facilities to test physical mechanisms, equipment data to test bounded constitutive laws, and independently reported utility/regulatory records to constrain commercial water-accounting boundaries. Do not claim a complete commercial-site digital twin. The following models are candidate families, not all fitted or validated. Inputs/observations, fixed documented constants, learned parameters and unknown states must remain explicitly separate.

The release includes a 25-entry `source_registry.csv`, the ESIF monthly evidence and selected Google water records. The first three experiments are prioritized for execution locally. Raw Aalborg, RISE and Vanderbilt archives were not acquired in this release; original discovery was blocked by computational networking. The actual ESIF thermal monthly summaries and Google secondary CSV were reread via GitHub. No raw new equipment-model test has been run. The prior public-data analysis is updated additively, not used to change frozen model status.

# 2. Notation and physical mappings

| Symbol | Quantity / unit | Status |
|:--|:--|:--|
| $r_j,s_j(n),\tau_j$ | required work, throughput, elapsed time | workload inputs / measured functions |
| $P^{IT},P^{aux},P^{fac}$ | IT, auxiliary, facility power (kW) | measured targets or modeled outputs |
| $Q_{evap},Q_{rej}$ | cooling-side and rejection thermal power (kW thermal) | thermal targets |
| $\omega,h,\dot m_{da}$ | humidity ratio kg/kg dry air, enthalpy kJ/kg, dry-air kg/s | observed/derived |
| $\rho,c_p,h_{fg}$ | density, heat capacity, latent heat | fixed physical values at conditions |
| $N$ | cycles of concentration | measured or documented site-specific value |
| $M,E,B,D$ | makeup, evaporation, blowdown, drift (m$^3$ per interval) | distinct water boundaries |
| $W_k,r^{gw}$ | source withdrawal and aquifer return (volume or explicitly rate) | unknown until identified |

Use $E_{power}=P\Delta t$ for energy. Distinguish energy $E_{power}$ from water evaporation $E$. For water rates, integrate using actual interval duration; for groundwater monthly response, use rate/volume units matched to source coefficients. Do not mix equal-month rates with calendar-day totals without an explicit conversion.

## 2.1 Computational service and electricity

Candidate model for job $j$ on $n$ accelerators:

$$\tau_j(n)=r_j/s_j(n),\quad E_j(n)=P_j(n)\tau_j(n).$$

For a supported hardware domain, compare idle-plus-linear, bounded nonlinear and workload-specific alternatives for full-node power, with actual completed work, batch and quality/latency constraints held fixed. No DVFS assumption necessary. Sum nonoverlapping component meters only; GPU and CPU package telemetry are not full-node AC. Facility IT includes network, storage and other appropriate service loads. A candidate stationary auxiliary model $a_0+a_1P^{IT}+f(\omega;\theta)$ must be compared to $f_A(P^{IT},\omega,S)$ with explicitly observed or hypothesized architecture and state. Preserve ESIF's failed stationary test.

$$P^{fac}_t=P^{IT}_t+P^{aux}_t,\quad PUE_{\mathcal T}=\frac{\sum_{t\in\mathcal T}P^{fac}_t\Delta t}{\sum_{t\in\mathcal T}P^{IT}_t\Delta t}.$$

MLPerf power-measured submissions provide full-system AC and delivered inference throughput under a specified quality and latency scenario. Use matched benchmark version, scenario, model, system and accuracy. Do not treat different workloads as exchangeable or infer a facility meter from benchmark AC. H100/B200 data are a transfer test at their stated device boundary; verify overlap with existing repository evidence.

## 2.2 Thermal transport, chiller and heat routing

For a water loop with mass flow derived from measured volumetric flow,

$$Q_{loop}=\rho c_p\dot V(T_r-T_s).$$

Within an identified control volume, $Q_{capt}=Q_{air}+Q_{liquid}$ and $Q_{capt}+Q_{loss}+dU/dt=Q_{gen}$. Heat export, heat storage, auxiliary heat and electrical measurement scope must be handled; never assume $P^{IT}=Q_{capt}$ without verifying the control volume. For a chiller condenser in steady operation, $Q_{rej}=Q_{evap}+P_{compressor}$ ignoring other boundary losses. For a chiller with known reference capacity and curve domain,

$$Q_{avail}=Q_{rated}F_{cap}(T),\qquad r=Q_{evap}/Q_{avail},$$
$$P_{ch}=\frac{Q_{avail}}{COP_{ref}}F_T(T)F_r(r).$$

| Candidate | Temperature factor | Part-load factor |
|:--|:--|:--|
| C0 | 1 | $r$ |
| CT | $F_T$ | $r$ |
| Cr | 1 | $F_r$ |
| CTr | $F_T$ | $F_r$ |

Keep $F_{cap}$, equipment and decisions identical in an ablation. Screen native curve domain, minimum/maximum PLR, cycling, flow, temperature and capacity. Native EnergyPlus equipment coefficients are paired with specific rating information; cannot select arbitrary independent curves. A measured `PerChiLoad` field is not automatically $r$; confirm definition.

For a reuse/dry/wet hybrid, use an explicit energy balance. In a loss-free steady remaining-load approximation, $Q_{ext}=Q_{capt}-Q_{reuse}$, $Q_{wet}=Q_{ext}-Q_{dry}$, $0\le Q_{reuse}\le Q_{capt}$ and $0\le Q_{dry}\le Q_{ext}$. Controls and capacities depend on local conditions. If pumps/fans/chillers add heat, account in the proper loop. In ESIF reuse precedes TSC, and towers handle residual; 10.5/42.5/47% annual shares and 9.4°C example threshold are reported site-specific evidence, not transferable constants. Counterfactual WUE 1.27/1.42 is modeled, not measured treatment response.

## 2.3 Evaporative mechanisms and water accounting

Tower: steady makeup $M=E+B+D$ with no uncounted leak or storage. Dissolved solids $c_mM=c_c(B+D)$ when drift and blowdown carry circulating concentration. Thus $M=NE/(N-1)$ for $N=c_c/c_m>1$. Evaporation need not equal $Q_{rej}/h_{fg}$; sensible and latent heat share, weather and operating conditions matter. If using that expression as an all-latent proxy, label it as such. Actual observed target may be water loss including non-evaporative components. Reconcile the original Almería dataset and alternate release before estimating coefficients.

Direct outside-air evaporative cooling: use

$$\dot m_{evap}=\dot m_{da}(\omega_{out}-\omega_{in}),\quad \dot Q_{air}=\dot m_{da}(h_{out}-h_{in}).$$

These are air-stream changes across a specified control volume; do not confuse total enthalpy change with the cooling effect of an approximately adiabatic humidifier. Effective saturation approach, mixing, flow and operation state require validation. Early PRN1 recapture yields $E=.85S$, $R=.15S$, $P+R=S$, $P=E$, $F=E/r_{RO}$ in steady state. Recovery discrepancy remains; later phases differ. Pad-type direct evaporative tests cannot be transferred to high-pressure mist without bridging evidence.

For a complete facility water control volume, define $W_k$ as source inputs excluding any separately accounted reclaimed import $R_{import}$. Then

$$\sum_k W_k+R_{import}=E+D+L_{export}+W_{other,net}+\Delta S,$$

where $L_{export}$ includes liquid discharge and treatment reject, and $W_{other,net}$ is other net consumptive/export use not already counted. Internal recycling cancels at the outer boundary. Every term is a volume over the same period. Discharge is not necessarily return to the supplying aquifer. Source depletion follows a location/time response, e.g.

$$d_t=d_t^{base}+\sum_{\tau\le t}R_{t\tau}q^{gw}_\tau-\sum_{\tau\le t}R^{ret}_{t\tau}r^{gw}_\tau.$$

Physical water quantities, scarcity-weighted m$^3$-eq and generator-related water are not interchangeable.

# 3. EV01 — ESIF connected validation

**Acquisition.** Existing OEDI power/weather source (submission 8616) includes IT, HVAC, outdoor cooling electrical load, pump, plug/light and weather. Tower-filter pump is included in cooling, not pump field; avoid double counting. Existing common valid power/weather span 2016-06-12 to 2025-08-29; original thermosyphon year 2016-09-01 to 2017-08-31. Download pinned one-minute `NREL_HPCDC_YYYYMM.csv` files from the Murphy source; check actual headers, units, sampling, missing values and timestamps. Source monthly means alone do not establish energy totals. Verify air summary header discrepancy from raw schema. Confirm timezone (including DST) and common interval weighting before merging. Do not interpolate unsupported gaps into measured totals.

**New evidence.** Fig. 4 blue-bar values manually read, kgal: 150,135,75,20,25,55,95,90,110,225,250,210. The assumed visual-reading band is ±5 kgal = ±18.927 m$^3$, not measured meter noise. The sum is 5,450.993 m$^3$, no annual rescaling; same-report WUE implies 5,443.2 m$^3$. Raw month-level meter observations remain unavailable. The report excludes unmetered MAU humidification and includes estimated filter blowdown. Frozen water status stays `STRUCTURAL_ACCOUNTING_ONLY`; new label `FIGURE_DIGITIZED_DIAGNOSTIC_AVAILABLE` only. Keep all finer-resolution gates false.

**Protocol.** First quantify heat-loop closure and common support with IT. Show signed heat/energy residuals with coverage, not just annual ratio. Then test B0 constant intensity (independently fixed; using same-year WUE is only accounting), B1 weather-gated wet share, B2 architecture-dependent reuse/dry/wet routing. Pre-register candidate controls and independent parameter priors. At most simple exploratory seasonal-block fitting with explicit insufficient independent sample. If contemporaneous reuse or thermal measurements are inputs, label conditional reconstruction rather than forward forecast. A measured temperature or heat output cannot quietly become a predictive input when unavailable at deployment.

Score approximate monthly target interval $[L_m,U_m]$ with $e_m=\max(L_m-\hat W_m,0,\hat W_m-U_m)$, plus point MAE and annual signed bias, summer/winter share and sensitivity to reading bands. No calibration or test on the same twelve targets while calling it independent. If no independent calibration parameter evidence exists, report descriptive consistency only. The source monthly water target cannot determine hourly water dynamics.

# 4. EV02 — Aalborg controlled airflow/configuration

Zenodo [24831920](https://zenodo.org/records/24831920), version 2 (4 Dec 2026), 16 AAU files: Baseline, Plate, Wall and PlateWall at 25/50/75/100% load. Fields include PIT, PDC, inlet/outlet air, cooling supply/return, derived thermal indices and PUE/COP. PSNC lacks power. Acquire both archives; verify corrected version, timestamps, unit definitions and test durations. Restrict to measured variables where possible.

Compute $P_{aux}=PDC-PIT$; an accounting difference is a target at the measured boundary. Compare load-only model versus load/configuration model. Hold out whole load levels and whole configurations; report interpolation versus extrapolation explicitly. Treat each test as a cluster, not each time point as independent. Where a wholly new architecture has no known category coefficients, report unsupported prediction or use a prespecified physical encoding, not a fitted categorical value from test. Validate component/total electricity and temperature response, not only derived KPIs. Gate: held-out performance against simple baselines and reproducible configuration differences; no general coefficient transfer.

# 5. EV03 — Vanderbilt measured equipment

[Vanderbilt ESB v1](https://iahmed.me/EngineeringScienceBuilding/datasets/v1/dataset.html): January–December 2018, five-minute records, Chiller 1. `PowChi`, `TempCondIn/Out`, `TempEvapIn/Out`, `FlowEvap`, `PowChiP`, `PowConP`, `PowFanA/B`, `FreqFanA/B`, ambient and humidity, `PerChiLoad`. Source preprocessing converts temperature F to K, power to W, flow to m$^3$/s, and removes timezone; some fields with explicit units are exceptions. Verify schema, missingness, imputed weather, chiller capacity and exact boundary. Do not multiply already converted fields by another conversion factor.

Compute evaporator thermal load from independently observed water flow and temperature difference, with sign and unit checks. Exclude shutdown, physically invalid temperature/flow, and unresolved measurement conditions by preregistered filters; count exclusions. Compare C0/CT/Cr/CTr with measured compressor electricity. Use chronological split and support maps, with entire operating regimes checked; a test that uses measured condenser temperature is conditional, not full plant forecast. Separately evaluate pumps/fans using measured load and operating frequency. A chiller model does not predict tower makeup without an independent water target. Gate: component error, energy bias, temperature/PLR domain and comparison to baseline; no direct commercial DC coefficient transfer. RP-1043 is secondary equipment/fault evidence after provenance checks.

# 6. EV04 — RISE and direct evaporative experiments

[RISE HEATWISE](https://zenodo.org/records/23237930) reports nine OCP servers, five air-only cases (25–45°C inlet, varying pressure), three hybrid cases (25/35/45°C, 45°C vapor setpoint), stepped load, five-minute data. Air versus hybrid tests occurred on different dates. Acquire archive `HEATWISE_OCP_zenodo_package.zip`, source MD5 `a4f36e66f19244f00a449428104c8e97`. Match load, temperature, pressure and hardware; compare only supported conditions. Quantify server/CPU electricity, air heat capture and hybrid loop heat/HRU where channels allow; do not infer water demand. Older Xeon hardware limits transfer.

Use [Aalborg airflow](https://zenodo.org/records/21262042), [Johra](https://doi.org/10.5281/zenodo.10780453), and [OSD-ECMTest](https://github.com/alaniszeo/OSD-ECMTest) to constrain psychrometric effectiveness and thermal transport after separating simulations from measurements, validating unit definitions and checking independent campaigns. Original [Almería record](https://zenodo.org/records/10806201) versus alternate release requires 132/148 source-row reconciliation; retain exclusions and target water definition. Compare out-of-campaign errors and forward versus conditional prediction. Gate: no use of a measured output as a hidden forward input; no universal evaporation coefficient or field-risk probability from synthetic evaluation cases.

# 7. EV05 — commercial source-water accounting

Google secondary panel: full CSV at pinned commit, blob SHA above; `reproduce.py --fetch-google` or `--google-csv PATH` checks bytes and recomputes. 29 locations at >=10 Mgal in 2025; reported ratio range and median as in scientific review. Verify primary annual reports for sampled locations, scope, rounding and missing values before fitting. The 2025 location-level panel has no independently paired IT energy; do not estimate WUE or cycles of concentration. Quincy: EPA reuse case study and City annual operating reports; identify exact treatment feed, product, reject, recovered blowdown, source mix, storage and epoch. Earlier report's 2020 treated 254.48 Mgal and derived 2019 148.92 Mgal are not freshwater withdrawals. Commissioned system period differs. AquaSPICE is a treatment proxy. Match Virginia direct abstraction permits and EPA DMR facility/outfall/parameter; missing record is unknown, not zero. Protect confidential municipal meter details.

Gate: explicit source/return/storage balance with nonoverlapping meter boundaries. Quantify unclosed residual and source fraction uncertainty; no imputation of groundwater pumping from customer-service meter alone.

# 8. EV06 — external cross-facility support

German efficiency register and NYC Local Law 84 are identified leads; actual usable counts and field completeness still unverified. Extract facility/property identifiers, meter scope, year, reported versus measured/estimated fields, IT energy and absolute water only when public. Deduplicate campus/parent-child records. Separate whole-building and data-center boundaries; no monthly water inference from monthly energy. Stratify by known technology, size, climate and period; do not fit held-out distribution after observing its errors. Distinguish descriptive reported efficiency from independently measured performance. Gate: defensible external comparison with documented completeness and domain support, not a universal facility calibration.

# 9. Metrics, data schema and reproducibility

For a common test set, report $MAE=n^{-1}\sum|\hat y-y|$, $RMSE=\sqrt{n^{-1}\sum(\hat y-y)^2}$, $WAPE=\sum|\hat y-y|/\sum|y|$ (undefined when denominator zero), and signed energy/volume bias $\sum(\hat y-y)\Delta t/\sum y\Delta t$ for rates. Report support, missing data, out-of-domain counts, uncertainty and block/campaign-specific errors. Physical residuals verify implementation but not independent accuracy. Calibration and holdout should be immutable; document deviations. Do not pool dependent timestamps as independent samples or claim field uncertainty coverage from maximum synthetic residuals.

Minimum table schema: `source_id, version, original_sha, facility, building, architecture, epoch, timestamp, timezone, interval, quantity, unit, boundary, evidence_class, value, uncertainty, missingness, license, derivation, split`. Evidence classes: `MEASURED`, `DERIVED`, `REPORTED`, `FIGURE_DIGITIZED`, `FITTED`, `SIMULATED`, `ASSUMED`, `UNKNOWN`. Keep observed and reconstructed quantities separate. Store source-specific metadata before aggregating. Use blue for inputs/observations, red for fixed constants, purple for learned constants in new diagrams where needed; outputs neutral, preserve original figures' colors.

# 10. Source list and review gates

Priority access paths: [ESIF thermal](https://github.com/M-D-Murphy/Data-Centre-Waste-Heat/tree/f2f733afb2e788a7a8ba1145f2f4d0762ecff133), [ESIF source report](https://docs.nlr.gov/docs/fy18osti/72196.pdf), [OEDI 8616](https://data.openei.org/submissions/8616), [AAU](https://zenodo.org/records/24831920), [Vanderbilt](https://iahmed.me/EngineeringScienceBuilding/datasets/v1/dataset.html), [RISE](https://zenodo.org/records/23237930), [Quincy EPA](https://www.epa.gov/waterreuse/water-reuse-case-study-quincy-washington), [Google secondary panel](https://github.com/DumitruAndriuta/data-centre-water-energy/tree/cf21b32febfa56ef57f3e63a095909f59fe02d57), [MLPerf](https://mlcommons.org/benchmarks/inference-datacenter/), [German register](https://rechenzentrumsregister.bund.de/), [NYC annual](https://data.cityofnewyork.us/d/5zyy-y8am), [NYC monthly](https://data.cityofnewyork.us/d/fvp3-gcb2), [Virginia DEQ](https://datascience.deq.virginia.gov/Water-Withdrawals-View/), [EPA DMR](https://echo.epa.gov/tools/data-downloads/icis-npdes-dmr-summary). The CSV registry gives status and limitations for all 25 entries.

The local review should approve definitions, acquisition priority, raw-data access and acceptance protocol before numerical fitting. Existing canonical files remain unchanged. Reproduce ESIF arithmetic with `python reproduce.py` from the new module; check its SHA manifest. Acquisition of full raw records and independent model tests are next work, not completed claims. The original repository write attempt failed with HTTP 403; this protocol is now proposed on a separate review branch in pue_wue. The supplied proposal figures are kept in local slides/reports rather than the repository overlay.
