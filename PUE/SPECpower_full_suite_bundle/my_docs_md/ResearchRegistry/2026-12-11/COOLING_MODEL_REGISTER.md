# Reduced cooling model register — 2026-12-11

**Executed benchmark:** [C/E predictive and sensitivity fidelity, curve comparisons and capacity-boundary tests](CoolingFidelity/SNAPSHOT.md). See [numerical report](CoolingFidelity/REPORT.md) and [reproduction protocol](CoolingFidelity/README.md). Results do not establish full empirical EIR validation or common-reference operational regret.

**Current refinement:** [Explicit C/E formulas, capacity-factor options, analytical sensitivities, literature equations and numerical assessment](COOLING_FORMULAS_AND_SENSITIVITIES.md). This linked appendix governs the capacity/EIR coupling and fixed-flow comparison. Capacity options remain inside C and E, not separate model families.

## Scope and status

Decision from the advisor follow-up: compare **mechanical chiller COP (C)** and **economizer electrical input ratio (E)** in independent campaigns. Freeze equipment configuration and, for economizers, fan speed, airflow and water flow during active operation. This is a research specification, not a claim that new models have been fitted or validated, and not a simulator change.

Parent register: [2026-12-10 MODEL_REGISTER](../2026-12-10/MODEL_REGISTER.md). Preserve the legacy C1–C3 whole-cooling-system IDs, equations, calibrations and benchmarks. The C labels below refer specifically to the mechanical-chiller component of those configurations; the E labels are a separate economizer research axis (not the legacy EIR curve coefficients). The existing proposed whole-system C4 remains distinct from its catalog-based chiller candidate. No P/W/IW or scheduling model changes.

## C: mechanical chiller COP only

Target: COP_c = Q_c / P_c (kW thermal / kW electric), for Q_c > 0; P_c = Q_c / COP_c. Define Ts = leaving chilled water temperature, Ta = entering condenser-side temperature (outdoor dry bulb for an air-cooled chiller, entering condenser water for a water-cooled chiller), x = Ts - Ts_ref, y = Ta - Ta_ref, and r = Q_c / Q_available(Ts,Ta). The load basis of each external model must be preserved; nominal-capacity load fraction is not automatically equivalent to available-capacity PLR. The chiller power boundary must specify inclusion of condenser fans and exclusion/inclusion of auxiliaries; do not compare compressor-only COP as if equivalent to package COP.

| ID | COP formulation | Status |
|---|---|---|
| C1 | COP_ref, constant | Legacy component |
| C2 | eta_c * Te/(Tc-Te), with refrigerant temperatures in kelvin | Legacy scaled Carnot component; preserve its actual offsets and clamps |
| C3 | COP_ref * r/[f_T(x,y) g_PLR(r)] with normalized curves | Legacy EnergyPlus-style EIR-derived COP; retain actual curve domains, capacity, cycling, staging and normalization |
| C4 | catalog full-load COP map times part-load multiplier | Provisional component candidate; borrowed PLR not independently validated; not a replacement for canonical C3 |
| C-Lin | b0 + b1*x + b2*y + b3*r | Proposed direct COP fit |
| C-Quad | total-degree-2 polynomial in x,y,r | Proposed direct COP fit |
| C-Cubic | total-degree-3 polynomial in x,y,r | Proposed direct COP fit |
| C-Thermo | Q_c/[Q_c*(Tc-Te)/(eta_c*Te) + P0 + P2*r^2] during active operation | Proposed semi-empirical loss model, not a published Gordon–Ng equation |

Polynomial hierarchy uses all monomials of total degree <= d, including interactions (4, 10, 20 coefficients for 3 inputs). With full-load-only data, fix r=1 and fit temperature-only models (3, 6, 10 coefficients respectively); do not estimate unidentifiable PLR terms. Prior linear/quadratic experiments fitted inverse COP, not these direct COP models. Retain those results as separately labeled inverse-COP comparators; do not relabel as completed direct fits. Enforce positive COP, admissible temperature lift, independent capacity constraints and equipment-specific valid domains. Off/cycling power requires explicit rules; COP is undefined at zero duty.

### C-literature and engineering comparators

| ID | Source / scope | Status from discussion |
|---|---|---|
| C-COMNET-Scroll / Reciprocating / Screw | Published engineering EIR temperature/load curves | Compared previously |
| C-EnergyPlus-McQuay / York / Trane | Equipment-specific coefficient sets | Compared previously |
| C-WaterSplit | Published/source-code temperature-load polynomial; native dry driver is WB-based | Conditional comparison; disclose any DB/WB bridge |
| C-Wang | Interacting quadratic COP, absolute cooling duty | Conditional comparison; preserve nominal load basis |
| C-Gordon-Ng | Thermodynamic irreversibility model | Pending implementation/calibration |
| C-Chan-Yu | Physics-informed chiller model | Pending implementation/calibration |

Multiple equipment coefficient sets are not necessarily different mathematical model structures. Retain broader whole-plant literature comparisons in the parent register, separate from isolated chiller COP benchmarks. Previous comparison status refers to the conversation's reported experiments, not newly reproduced or committed code/results.

Data: TICA, Trane and Daikin full-load air-cooled ratings; Gree and Multistack full-load water-cooled ratings; EnergyPlus/COMNET curve-derived references; published engineering PLR examples; potential RP-1043 laboratory wet-chiller data and Wang/Chan-Yu dry-chiller evidence. Full-load data cannot identify independent PLR effects. Do not treat catalog interpolation against its own points, or simulated curve samples, as independent measurement validation. Native and one-point rating-normalized comparisons must be reported separately.

## E: economizer electrical input ratio only

Target: EIR_e = P_e / Q_e (kW electric / kW thermal), Q_e > 0. Lower is better. P_e must include consistently defined incremental economizer fans/pumps; shared loop pumping and shared condenser fan electricity must not be double counted. Fan-only and full economizer EIR are distinct. Dry and wet economizers are separate technology-specific calibrations. No chiller COP fit in this campaign.

Initial dry comparison: D = Tr - Tdb (K), Tr = entering return-water temperature, Cw = m_w cp_w, Ca = m_a cp_a, Cmin = min(Cw,Ca). At fixed water flow, Tr = Ts + Q_load/Cw for a common loop with the stated heat load; use actual branch heat/flow for a split loop. Fixed flow and fixed water temperature rise are not interchangeable as load varies.

### Empirical EIR fits (proposed, not yet calibrated)

| ID | EIR_e |
|---|---|
| E1 | b0 |
| E2 | b0 + b1*D |
| E3 | b0 + b1*D + b2*D^2 |
| E4 | b0 + b1*D + b2*D^2 + b3*D^3 |

Fit only positive-duty, consistent-boundary observations in the appropriate fixed-flow/fan regime. Require positive EIR within the calibration domain; avoid uncontrolled extrapolation. These ratios do not establish heat-transfer capacity. Under fixed active power and full available duty or ideal cycling, capacity and EIR are reciprocal; fit one and derive the other. A common capacity model can be used for isolated EIR fits only if a separately justified variable power relationship is permitted. See linked appendix. At fixed active fan/pump power, EIR and heat duty are not independent: a direct ratio fit must be checked for consistency with P_e=Q_e*EIR_e and the assumed control mode; it cannot imply arbitrary variable active power.

### Physics-informed EIR (proposed comparators)

| ID | Active-duty EIR_e | Capacity relation |
|---|---|---|
| E5 | P0/[Cw*(D-A_d)] | Q_available = Cw*[D-A_d]_+, screened by equipment bounds |
| E6 | P0/(K0*D) | Q_available = K0*[D]_+ |
| E7 | P0/(epsilon*Cmin*D) | Q_available = epsilon*Cmin*[D]_+ |
| E8 | P_map/Q_map | Equipment-specific thermal and power map |

P0 = active incremental auxiliary electricity at the specified fixed fan speed and flows, A_d = effective approach, K0 = effective conductance, epsilon = effectiveness determined by NTU=UA/Cmin, capacity ratio and exchanger configuration. Apply ratios only for positive available cooling, otherwise off/unavailable; zero-duty EIR is undefined. In dry operation impose 0 <= Q_e <= Q_available <= Cmin*[D]_+ and any equipment/temperature limits; for E5 cap the capacity accordingly and use the actual screened capacity in its denominator. Prevent overcooling via a load/target constraint and a feasible bypass or cycling strategy. E6 and E7 are mathematically equivalent if UA, flows and properties are fixed and K0=epsilon*Cmin. Do not count this as a distinct physical complexity without changing assumptions. E8 must use a consistent equipment and electrical boundary.

Full available duty: P_e=P0. Ideal duty cycling at the fixed active operating point: P_avg=P0*Q_e/Q_available, giving EIR=P0/Q_available. Continuous operation with bypass: P_e=P0, giving EIR=P0/Q_e. These are different control cases. Use ideal cycling as a transparent initial approximation, continuous/bypass as sensitivity, with actual cycling/staging/minimum runtime constraints required for operational use. Common pump operation and standby should be accounted for separately if not cycled. Fixed active fan speed makes linear/quadratic/cubic fan power laws indistinguishable at the selected point; defer variable-speed fan-law and flow comparisons. The cubic E4 is a polynomial in thermal driving temperature, not a cubic fan affinity law.

### E-literature / engineering comparators

| ID | Technology / formulation |
|---|---|
| E-EnergyPlus-FluidCooler | Dry, effectiveness-NTU |
| E-Modelica-DryCooler | Dry, heat-exchanger conductance / performance |
| E-Manufacturer-DryCooler | Dry, rating/performance map |
| E-Braun | Wet, psychrometric tower plus HX |
| E-Merkel | Wet, enthalpy-transfer tower plus HX |
| E-YorkCalc | Wet, empirical tower correlation plus HX |
| E-CoolTools | Wet, empirical tower correlation plus HX |

These are proposed benchmarks, not all implemented or validated isolated EIR curves. Tower models alone do not determine wet economizer EIR: close the tower, intermediate water loop, HX, fan/pump power and water balances. WB drives wet tower performance; do not blindly substitute WB for DB in dry NTU. SOLhycool and Almeria are datasets, not named EIR equations. Prior SOLhycool conditional results concern heat rejection and combined fan power, not independent complete fixed-flow EIR validation. Fit coefficients only if observations support the selected fixed operating point and electrical boundary.

## Experimental settings

- CHWS: 12 C project baseline; vary as an independent test input within equipment domain; shared 7 C / 35 C DB / full-load anchor may be used for the previously reported dry chiller catalog comparison only.
- Exogenous weather; sweep DB, CHWS and PLR one at a time for C. For wet chillers sweep condenser-water inlet temperature; do not conflate it with outdoor DB/WB.
- E: select equipment-specific design airflow and water flow, nominal fan speed when active, fixed equipment size and reference UA. No universal numerical airflow or power is assumed. For an illustrative 1 MW water loop at design 6 K rise and cp=4.18 kJ/(kg K), design mass flow is 39.87 kg/s; not a universal equipment setting. Return temperature varies with load at fixed flow.
- E capacity and EIR comparisons: dry/wet separately; at fixed active flows sweep relevant weather/CHWS/load, report actual thermal duty and electrical boundary. Compare full available duty or an explicitly identical control mode. Do not silently change fan speed, hydraulic conditions, or capacity model between EIR-only fits.
- Fit on training conditions and test on held-out temperature levels / operating blocks / equipment as appropriate; report errors in COP or EIR and electrical power, capacity feasibility, sample size, domain flags and uncertainty. Use matched conditions and disclose any calibration anchor; catalog points are not field data. Cubic and interacting fits require rank/coverage checks and held-out comparison, not just in-sample improvement.
- Keep C and E campaigns separate before selecting combinations for coupled workload/cooling optimization. CHWS optimization additionally requires CRAH heat-transfer and server-inlet constraints; no assumption that higher CHWS is always preferable.

## References and implementation status

- [Canonical simulator](../../../cooling_sim.py) (legacy C1–C3).
- [Catalog candidate benchmark](../../../../../independent_reference_audit/chiller_gate4/README.md) (full-load data and borrowed PLR limitations).
- [EnergyPlus engineering reference: chillers](https://bigladdersoftware.com/epx/docs/25-1/engineering-reference/chillers.html)
- [EnergyPlus engineering reference: fluid coolers and towers](https://bigladdersoftware.com/epx/docs/25-1/engineering-reference/cooling-towers-and-evaporative-fluid-coolers.html)
- [LBNL Modelica Buildings data-center cooling examples](https://simulationresearch.lbl.gov/modelica/releases/v9.1.0/help/Buildings_Applications_DataCenters_ChillerCooled_Examples.html)

This dated register records the agreed separation and proposed settings only. No new fitting, simulations, empirical validation, canonical code changes, or numerical equipment parameters are claimed in this commit.
