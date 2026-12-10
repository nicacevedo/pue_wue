# Model register

Preserve exact legacy equations and calibration in [merged power/water models](../../Power%20%26%20Water%20Models%20%28merged%29.md), [cooling equations](../../Chiller%20to%20Flow%20to%20Heat%20to%20Power.md), [tower review](../../CoolinTowerReview.md), [off-site accounting](../../Electricity-Related%20Off-site%20Water%20Use%20and%20Emissions.md), and baseline simulator. Proposed refinements do not overwrite existing IDs. All require relevant equipment parameters/units/domain; input lists below are operating variables.

| ID | Inputs / relation | Status |
|---|---|---|
| P1 | u; normalized active power alpha+beta u | legacy |
| P2 | u; add quadratic | legacy |
| P3 | u; continuous piecewise linear/quadratic kink at 0.1 | legacy |
| P4 | u, measured/predicted activity (memory, compute, etc.); P3 plus features | conditional comparison; not original 36 |
| P-EnskatWiesner | workload MFU and activity/hardware descriptors | independent comparator |
| P-Vercellino | workload/hardware power profiles | independent evidence |
| S1/S2/S3 | fixed job / multiple independent jobs / supported elastic allocation; throughput separate | proposed scheduling axis, not P complexity |
| C1 | load; rated COP, proportional auxiliaries | legacy |
| C2 | load, weather, CHWS; scaled Carnot, wet HX approximation | legacy |
| C3 | load, CHWS, sink temp, PLR, staging, tower state; EIR curves | legacy |
| C4 | equipment maps + physical network + achieved local control / states | proposed reference |
| C-Gordon / C-GordonFlow | heat, evaporator/condenser temperatures, flow where applicable; thermodynamic losses | independent formulations |
| C-EnergyPlus | native equipment curves, temperatures, PLR, capacity, cycling | independent engineering implementation |
| C-Modelica | equipment/fluid connections, controls and dynamic states | independent dynamic reference |
| W1 | Q and installed tower capacity; A Qbar+B Q | legacy |
| W2 | Q, Qbar, centered DB/WB; additive weather intercept | legacy |
| W3 | same inputs as W2; heat × weather interactions | legacy |
| W4 | Q, DB/WB, airflow f; fan/dryness interaction; conversion from Almeria loss basis | legacy comparison; requires C3 state |
| W5 | W4 plus water flow (candidate heat×log flow term) | proposed, not finalized |
| W6 | W5 plus inlet-water temperature | proposed, not finalized |
| W-Latent | Q, representative water temperature; Q/h_fg | independent baseline |
| W-An | Q, water temperature; calibrated latent fraction | independent correlation |
| W-QZ | Q, DB, WB, inlet-water temperature (or water flow and range instead of Q) | published empirical comparator |
| W-Braun (legacy W0) | Q, DB/WB, tower load, target/achieved mode; air/water flows and calibration | physical reference |
| W-Merkel | inlet air state, water inlet T, flows | thermal model; evaporation needs closure |
| W-Poppe | air state, pressure, water inlet T, air/water flows | detailed heat/mass transfer; Q output in forward form |
| W-Navarro | Poppe-like inputs, flow-dependent transfer correlations | independent comparator |
| W-Serrano | DB/RH, inlet water T, flow, fan | experimental ANN |
| W-Gheni | inlet air state, water inlet T, flows | thermal effectiveness; needs evaporation closure |
| W-EnergyPlus | weather, water temperatures, flows, equipment state | engineering models |
| W-LeiMasanet, W-FlexCoolDC, W-Karimi, W-Sanchez, W-SOLhycool | site heat/IT load, weather, architecture, equipment and controls | integrated system comparisons, not isolated evaporation models |
| IW1 | electricity × constant factor | proposed |
| IW2 | electricity, generation and cooling technology | proposed |
| IW3 | electricity, time-varying regional generation shares | proposed |
| IW4 | plant-specific generation, weather, cooling/plant characteristics | proposed |
| IW5 | counterfactual dispatch, demand, network and plant water models | proposed |
| IW-Macknick, IW-Meldrum | technology/cooling and generation; operational vs lifecycle | reference factors |
| IW-USGS | generation/rejected heat, weather, plant cooling characteristics | modeled water reference |
| IW-Siddik | electricity sourcing, regional water factors | attribution reference |

Notes: W1–W3 intercepts scale with rated capacity; legacy clips nonnegative/zero at zero heat. Candidate through-origin heat×weather avoids additive nonphysical behavior near zero. QZ Eq.10 (published units): W[L/h]=36 Q[kW]/(cp[kJ/kg/K]*(7-(DB-WB)^1.1/(Twin-WB))). Domain and measured inputs required; do not treat as universally valid. Poppe and Braun solve heat/mass transfer with explicit thermodynamic boundaries. W model output rate must be distinguished from site makeup and withdrawal. Author-named models should be reproduced without tuning before locally calibrated variants, with modified equations labeled. Never compare conditional models supplied measured heat and flow as if they had the same predictive information as a forward coupled plant model.

## LB01 additions

| ID | Inputs / relation | Status |
|---|---|---|
| C-WaterSplit | wet bulb, IT power, wet/dry heat share; wet/dry COP polynomials, auxiliary equations | equation replay; dry COP temperature driver/domain unresolved |
| W-WaterSplit-m1/m2 | distinct WB-dependent correlations multiplied by rejected heat in code | equation replay; source water units/boundary under investigation |
| C-Sanchez | weather, warm liquid, approach/range, native exclusive dry-free/wet-free/wet-chiller modes | native execution verified on common inputs; annual inputs missing |
| C-LeiMasanet | detailed facility/air humidity, WSE, Gaussian-process COP, pressure and flow | approximate demo; PUE mismatch |
| C-SOLhycool | series/parallel wet/dry condenser network | measured topology and stored output diagnostics; native model not rerun |
| C-FlexCoolDC | shared condenser, flow-dependent chiller, pumps/fans | component replay only |
| C-Karimi | airside/waterside cooling modes, humidity and refrigeration | component replay only |

See [LB01](LITERATURE_BENCHMARK_LB01.md). These are independent literature comparators, not replacements for numbered P/C/W models. The benchmark adapter is a distinct implementation configuration; its C3 domain flags remain a critical limitation.

## LB02 independent closures

| ID | Formulation / status |
|---|---|
| W-QZ8 | Published Qureshi–Zubair Eq.8 percent loss regression, conditional SOLhycool test |
| W-QZ9 | Published Eq.9 range-only percentage loss regression, conditional SOLhycool test |
| W-QZ10 | Published Eq.10 denominator, computed C3 flow and tower temperatures in projection; undefined/negative positive-load states excluded |
| W-An85 | An et al. Eqs.6–8 with site-calibrated latent fraction 0.85, temperature-dependent hfg; C3 bridge and conditional test, not native annual reproduction |

See [LB02](LB02_recoverability/LB02/REPORT.md). Preserve W-An and W-QZ names as family aliases. QZ8/9/10 and An85 not universal fitted models. No native full-facility reproduction implied.

## LB03 equipment candidates

Zhang York 2024 warm wet COP/PLR map; native Carrier 30RB90 dry CAPFT/EIRFT; RP1043 conditional load/temperature/flow regressions and reduced effective-lift proxy (not published Gordon model). No replacement of C3; missing same-equipment warm capacity/flow and low-temperature dry coverage. Native WaterSplit cooling source verified; SOLhycool archived component replay only. [Details](LB03_equipment_joint_repair/REPORT.md).
