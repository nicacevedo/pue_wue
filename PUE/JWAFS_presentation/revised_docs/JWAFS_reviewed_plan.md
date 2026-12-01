# J-WAFS presentation — reviewed working draft

**Workshop:** December 2, 2026 · 8 min presentation + 5 min Q&A.

**Core message:** Appropriate model fidelity depends on the research question, operational decisions, and physical constraints. Facility models are the foundation for future groundwater-aware planning.

**Format:** 11 main slides, 7:20 allocated (40 s buffer). Plain white; one takeaway per slide; technical details and figures in backup. The notes include a spoken script and a separate reference/Q&A section.

## Main slides

| Slide | Message | Time | Visual / content |
|---|---|---:|---|
| 1 | Protecting community groundwater security | 10s | Official title; current facility-level scope. |
| 2 | Data center infrastructure is expanding rapidly | 40s | US annual electricity and India IT capacity as separate measures; Vizag example. |
| 3 | Water demand is both on-site and upstream | 45s | On-site vs upstream water consumption; separate Virginia water-delivery comparison. |
| 4 | Computation couples electricity, heat and water | 35s | Workload → IT power → heat → cooling; wet/dry heat rejection and upstream water. |
| 5 | Outside researchers see only parts of the system | 40s | Insider telemetry vs external evidence; power, cooling and water data sources. |
| 6 | Sufficient model detail depends on the question | 45s | Three physical mappings; model hierarchy; 36 combinations. |
| 7 | We test models through the plans they produce | 40s | Candidate optimizer → plan → reference evaluation; feasibility and regret. |
| 8 | Small power errors can break capacity limits | 45s | Three power models, held-out CPU benchmark error, reference violations; fixed W0/C3. |
| 9 | Water-model detail matters when water is capped | 50s | Priced versus capped water; reported violation shares, denominators and budget range. |
| 10 | Saving on-site water can require more electricity | 45s | Two endpoint metrics for responding cases; average grid-water accounting. |
| 11 | From facility models to groundwater-aware planning | 45s | Achievements → validation and water constraints → network integration and India goal. |

## Speaking script

### 1. Protecting community groundwater security (10s)
Our project focuses on protecting community groundwater security in India. Today, we present the facility-level modeling foundation for that broader goal.

### 2. Data center infrastructure is expanding rapidly (40s)
Data center infrastructure is expanding with AI, cloud computing and digitalization. In the United States, electricity demand was estimated at 176 terawatt-hours in 2023 and is projected to reach 325 to 580 in 2028. India’s installed IT capacity is also projected to grow substantially. Google has already broken ground on a gigawatt-scale AI hub in Visakhapatnam. These developments raise questions about resource access, infrastructure capacity and the location of new facilities.

### 3. Water demand is both on-site and upstream (45s)
A continuously operating 100-megawatt facility would use about as much electricity annually as 85,000 average US residential customers. Water demand is also substantial: the US estimates shown here distinguish on-site consumption from water consumed in electricity generation. Yet local demands differ greatly. In the Virginia utility sample, most buildings used no more than a large office, but one received 243 million gallons in 2023. That variation motivates facility-specific modeling, rather than assuming a single water footprint.

### 4. Computation couples electricity, heat and water (35s)
Computational workloads drive IT electricity use, and almost all of that energy becomes heat. Removing the heat requires cooling equipment, which also consumes electricity. Wet cooling rejects heat partly by evaporating water, while dry cooling rejects heat to ambient air and can use more electricity. Electricity generation may consume water elsewhere. So electricity and water are coupled, and the coupling depends on the facility design and operating conditions.

### 5. Outside researchers see only parts of the system (40s)
Operators have detailed telemetry from their own facilities. Our external perspective is different: IT power can be studied using device benchmarks, while water information is often monthly, annual or from another industry. Cooling equipment data supply additional physical information. These sources have different resolutions and boundaries. Building on the work of Lei, Masanet, Ren and others on physical modeling and water footprints, we ask how these incomplete sources can support reliable operational decisions.

### 6. Sufficient model detail depends on the question (45s)
We combine empirical relationships with physical balances and equipment models. The first layer maps workload to IT power; the second maps heat to cooling electricity and rejected heat; the third maps rejected heat to water demand. Each layer has simpler and more detailed alternatives. We examine 36 combinations against a more detailed simulated reference. The question is not simply which model fits best: we also care whether it captures marginal responses and supports the decisions relevant to the problem.

### 7. We test models through the plans they produce (40s)
We use a hypothetical two-megawatt-scale facility with synthetic and trace-shaped workloads and real weather and electricity prices for selected New York days. Each model chooses when flexible jobs run and how the facility is cooled, minimizing electricity and water cost under resource constraints. We then re-evaluate its plan using the detailed reference. We check whether the plan remains feasible and, if so, its additional cost relative to the reference optimum.

### 8. Small power errors can break capacity limits (45s)
Here the water and cooling models are held fixed. The quadratic power model predicts CPU benchmark power better than the linear model, yet 51 of its 75 plans violate limits when evaluated with the detailed reference. In one example, the dry-cooling load was underestimated by around seven kilowatts, while the remaining capacity was less than two. This illustrates why average prediction error is insufficient: the size and direction of the error near a constraint can determine whether the plan works.

### 9. Water-model detail matters when water is capped (50s)
The water experiments show a related but different effect. When water is priced but not capped, the simplified models give low cost regret among feasible plans. When we introduce daily water budgets, these same model families can produce plans that exceed the reference budget. The reported shares are around half or more of returned plans. A model that appears adequate for cost optimization may not be adequate for a binding water constraint. This is one reason why reliable facility-level water models matter for eventual groundwater planning.

### 10. Saving on-site water can require more electricity (45s)
The cooling choices themselves also involve trade-offs. In these fixed-workload, simulated operating scenarios, increasing the value of water shifts heat away from wet cooling. The responding cases save tower water but require additional electricity. With the assumed average New York grid water factors, total attributed water consumption falls while withdrawal rises. This highlights why we need to distinguish on-site water, electricity-related water, withdrawal and consumption, rather than treating water savings as a single quantity.

### 11. From facility models to groundwater-aware planning (45s)
So far, we have built modular models, benchmarked selected relationships and tested operating decisions in simulation. These are not measured results for India. Next, we will strengthen facility validation, examine water limits and uncertainty, and improve indirect water accounting. Then we aim to couple demand from multiple facilities with regional electricity and groundwater networks, accounting for competing users and local resource availability. The broader goal is to inform siting, permits and water allocation while protecting community and agricultural water security in India.

## Technical backup

Model equations; benchmark errors; 36-combination heatmap; research-question consistency table; weather time series; water-price response curves; experimental setup and limitations; two reference slides. The supplied response plot is not a Pareto frontier. Its 60 and 85 kWh/m³ dashed slopes are visual guides, not the updated endpoint range.

## Required checks before final release

- Confirm the November 27 raw sweep table, including kept/re-pick regret convention, candidate failures versus no-plan cases, and W0/C3-fixed counts. The uploaded heatmap supports 51/75 for P2-W0-C3; the latest raw CSV is not attached.
- Check R3 budget outputs: cap variable (consumption vs withdrawal), 40 attempted cases vs 36–37 returned plans, reason for omitted cases, exact denominator per model, overshoot and no-plan counts, and feasibility/regret convention. W4 is outside the 36-combination set.
- Confirm the updated 45–61% and 59–76 kWh/m³ endpoints against cooling_sim_frontier.csv, and clarify the four responding weather profiles plus the unchanged cold day. Older Summary reports 38–61% and 60–85 kWh/m³. Confirm the cost/water boundary and the total withdrawal/consumption signs.
- Correct any use of 0.53% as maximum re-pick regret: the earlier Summary reports 0.44% re-pick and 0.53% kept for C2 tower-only. Do not publish an updated value without its source and definition.
- Confirm the presenter/author line with advisors, and which datasets were fitted versus explored or used as scenario inputs. Confirm exact Almería record identifiers.
- No claim of full-facility validation, causal regional impacts, marginal electricity-related water consumption, or completed India-specific simulations. A daily facility water cap is not an aquifer extraction constraint.
- Rehearse the spoken script without reading audit notes; keep remaining time for pauses and transitions.

## Sources

Primary external sources checked: [LBNL 2024](https://escholarship.org/uc/item/32d6m0d1); [CEEW 2026](https://www.ceew.in/publications/how-is-data-centre-infrastructure-in-india-shaping-power-and-water-use); [Google announcement](https://blog.google/intl/en-in/company-news/our-first-ai-hub-in-india-powered-by-a-15-billion-investment/), [April 2026 groundbreaking](https://blog.google/intl/en-in/google-ai-hub-scaling-indias-ai-infrastructure-and-community-impact/); [Virginia JLARC](https://jlarc.virginia.gov/landing-2024-data-centers-in-virginia.asp); [EIA Table 5A](https://www.eia.gov/electricity/sales_revenue_price/pdf/table_5A.pdf); [Lei & Masanet (2022)](https://www.sciencedirect.com/science/article/pii/S0921344922001719). Remaining source list retained from supplied plan and slide references.

Internal evidence: uploaded Summary, Mini report, Power & Water Models, Chiller to Flow to Heat to Power, and the supplied revised plan/deck. The newer Robustness report and simulation CSVs are not available for independent reproduction. Latest values are marked as reported pending verification.
