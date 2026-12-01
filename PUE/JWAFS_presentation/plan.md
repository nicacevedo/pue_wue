I agree with your direction, with one adjustment: **the presentation should be broad in its motivation, focused in its methodology, and selective in its results.**

The official J-WAFS allocation is eight minutes plus five minutes of Q&A, so I would prepare approximately 7–8 minutes of material rather than ten.

Your central narrative should be:

**Growing data center demand → Energy and water consequences → Limited information → Alternative physical models → Decision quality → Regional water security.**

The dashboard is a good idea, particularly as a research and discussion tool. However, I would not make the presentation dependent on a live demonstration.

# **1. What to prioritize**

| Topic                                     | Priority          | Treatment                                          |
| ----------------------------------------- | ----------------- | -------------------------------------------------- |
| Data center growth in the US and India    | High              | Quantitative motivation                            |
| Social, political and economic concerns   | Medium            | Brief overview with concrete examples              |
| Magnitude of electricity and water demand | High              | Comparisons with residential and industrial demand |
| Data center architecture                  | High              | One clear physical diagram                         |
| Cooling technologies                      | High              | Explain energy–water trade-offs                    |
| Data scarcity and heterogeneity           | Essential         | Establish the methodological challenge             |
| Existing scientific literature            | High              | Position our research relative to prior work       |
| Alternative model complexities            | Essential         | Explain our current contribution                   |
| Optimization and sensitivity results      | Essential         | Show two or three meaningful findings              |
| Indirect water consumption                | High              | Connect electricity and water systems              |
| Groundwater and multiple data centers     | Essential         | Introduce briefly, return to it at the end         |
| Interactive calculator                    | Optional for talk | Valuable for Q&A and further research              |

I would avoid spending an entire slide on politics or public opposition. Instead, establish that the problem has environmental, economic and societal dimensions, then explain that our research focuses on quantifying the physical resource demands underlying those concerns.

# **2. Exact presentation outline**

I suggest eight main slides, with a target duration of **7 minutes and 40 seconds**, leaving a small buffer.

## **Slide 1 — Protecting community groundwater security**

J-WAFS · December 2, 2026

# **Protecting community groundwater security**

**Network-based planning for data centers in water-stressed India**

Current progress: Modeling the energy–water nexus of data centersSaurabh Amin · Deepjyoti Deka · Nicolas Acevedo Villena

**Content:** Official project title and current research focus.

**Purpose:** Establish the long-term objective while introducing the current facility-level work.

**Time:** 15 seconds.

## **Slide 2 — Data centers: growing demand, growing resource pressures**

![[Pasted image 20261129160804.png]]

**United States**

0 TWh200 TWh400 TWh600 TWh800 TWh201420232028 low2028 high

2028 scenario range

**India**

0 GW2 GW4 GW6 GW8 GW20252030

2030 projection

[Vizag Emerges as India's AI Data Centre Coastal Hub](https://images.openai.com/static-rsc-4/6ffglGP8bYqYhHCVQzbMft28CFKKulz8_nyG_TJywZZg2NKaaZu6BOgZLu7fIkjY9NMIiJi0hQ7UXZTWg9F0k4FT16T7jKSJJZ9y_-DDvo8OXGCy7g9ZsKeuYpGXMXl0cPnsL98IYbYYQl9WfWYU3qNv7RC4LG7oaEUb8kmhgqQ?purpose=inline)

**Visakhapatnam, Andhra Pradesh**

## **\~1 GW · $15 billion**

Google AI hub, construction launched in April 2026.

Environment

Communities

Policy

Infrastructure

**Content:** Growth driven by AI, cloud computing and digitalization; implications for resource availability, communities, utility infrastructure and regulation.

**Sources:** LBNL (2024), CEEW (2026), Google and Government of India.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.energy.gov\&sz=32)

Department of Energy+3



**Purpose:** Establish why the problem is urgent and why India matters.

**Time:** 65 seconds.

## **Slide 3 — Why electricity and water?**
![[Pasted image 20261129160820.png]]

Estimated US data center resource consumption, 2023

# **176 TWh**

Annual electricity consumption

### **Direct versus indirect water consumption**

Direct — on-site

**66 billion L**

Indirect — electricity generation

**800 billion L**

Local scale — Virginia, 2023

# **6.7M gal/year**

Average large office building

# **243M gal/year**

One particularly water-intensive data center building

**Content:** Absolute consumption, local concentration, direct versus indirect water use, and differences between facilities.

Most Virginia data center buildings actually used no more water than an average large office building, while a few consumed substantially more. That variability is itself motivation for your modeling approach.

**Sources:** LBNL (2024), Virginia JLARC (2024).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://eta-publications.lbl.gov\&sz=32)

ETA Publications+2



**Purpose:** Demonstrate the magnitude, heterogeneity and coupling of electricity and water demand.

**Time:** 45 seconds.

## **Slide 4 — Inside a data center: the energy–water nexus**

![[Pasted image 20261129160851.png]]

Representative architecture, abstracting alternative cooling configurations.

**Content:** Electrical infrastructure, computational workloads, IT equipment, heat generation, cooling and heat rejection.

**Purpose:** Establish the physical dependencies behind the mathematical models.

**Time:** 55 seconds.

Avoid detailed explanations of the refrigeration cycle, pump mechanics or cooling tower construction in the main presentation.

## **Slide 5 — Research challenge: scarce and heterogeneous data**

![[Pasted image 20261129160911.png]]

### **Different information sources, different resolutions**

| **Data source**                  | **Resolution / coverage**  |
| -------------------------------- | -------------------------- |
| GPU power benchmarks             | Seconds                    |
| SPECpower CPU benchmarks         | Discrete load levels       |
| Cooling tower experiments        | Equipment operating points |
| USGS thermoelectric estimates    | Monthly                    |
| Utility records                  | Often monthly              |
| Corporate sustainability reports | Often annual               |

**Available data + Physics + Prior knowledge**

**Integrated models**

**Content:** Outsider perspective, uneven availability of operational data, different measurement boundaries and temporal resolutions.

**Prior work:** Lei and Masanet; Li, Ren and collaborators.

**Purpose:** Explain why constructing several physically informed representations is necessary, rather than relying on a single empirical model.

**Time:** 65 seconds.

## **Slide 6 — Our approach: how much model complexity is necessary?**

![[Pasted image 20261129160922.png]]

**Workload → IT power → Heat**

P1 · P2 · P3 · P4

**Heat → Cooling electricity and rejected heat**

C1 · C2 · C3

**Rejected heat → Water consumption**

W1 · W2 · W3 · W0

**Optimize operational decisions**

Workload scheduling · Wet/dry allocation · Free cooling

Prediction accuracy

Feasibility

Decision regret

36 optimization model combinations; P4 is used for prediction experiments.

**Content:** Alternative model families, physical relationships, empirical calibration and comparative optimization.

**Central question:** Which physical details are necessary to obtain reliable resource estimates and operational decisions?

**Purpose:** Establish what distinguishes your work from conventional water footprint estimation.

**Time:** 75 seconds.

## **Slide 7 — Initial findings: model fidelity matters for decisions**

![[Pasted image 20261129160938.png]]

### **Better predictions do not guarantee feasible operation**

CPU power prediction error

0%2%4%6%P1P2P3

Reference-infeasible plans with P2

# **35–59**

Out of 75 tested scenario-days, depending on the model combination.

### **Water savings involve energy trade-offs**

# **38–61%**

Reduction in on-site water under higher water valuation

# **60–85**

Additional kWh per m³ saved, synthetic two-plant scenarios

Preliminary simulation results; evaluated against P3-W0-C3, not measured facility operation.

**Content:** Two findings: model simplification can cause capacity violations, and water-saving decisions can increase electricity demand.

**Visualizations:** Feasibility comparison and electricity–water Pareto curve, using the actual simulation outputs.

**Purpose:** Demonstrate progress and extract insights relevant to infrastructure planning.

**Time:** 75 seconds.

## **Slide 8 — From facility-level operations to community water security**

![[Pasted image 20261129160952.png]]

**Current work**

Individual data center resource modeling and optimization

**Electricity networks**

Indirect water use, generation mix, peak demand

**Water networks**

Groundwater, extraction, availability, competing demand

**Multiple data centers and geographical planning**

Location, cooling technology, resource allocation

**Community groundwater security in India**

Siting · Water allocation · Pricing · Permitting · Equity

**Content:** Model validation, electricity-related water footprint, network integration, multiple facilities and India-specific applications.

**Purpose:** Explicitly reconnect the current technical work to the original grant proposal.

**Time:** 65 seconds.

The original J-WAFS project description provides the basis for this research direction.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://jwafs.mit.edu\&sz=32)

J-WAFS



# **3. Sources I would use**

## **Motivation and geographical context**

| Source                                                                                                                                                                             | What to extract                                                             |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| [LBNL — US Data Center Energy Usage Report (2024)](https://escholarship.org/uc/item/32d6m0d1?utm_source=chatgpt.com)                                                               | Electricity growth, direct and indirect water consumption                   |
| [CEEW — India's Data Centre Infrastructure (2026)](https://www.ceew.in/publications/how-is-data-centre-infrastructure-in-india-shaping-power-and-water-use?utm_source=chatgpt.com) | Indian capacity growth, geographical concentration, sustainability policies |
| [Virginia JLARC — Data Centers in Virginia (2024)](https://jlarc.virginia.gov/landing-2024-data-centers-in-virginia.asp?utm_source=chatgpt.com)                                    | Community impacts, utility costs, electricity and water demand comparisons  |
| [Google — Visakhapatnam AI hub](https://blog.google/intl/en-in/google-ai-hub-scaling-indias-ai-infrastructure-and-community-impact/?utm_source=chatgpt.com)                        | Concrete example of Indian infrastructure expansion                         |
| [Government of India — Groundwater Resources 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2223850\&lang=1\&reg=6\&utm_source=chatgpt.com)                               | Groundwater extraction and resource availability by state                   |
| [Official J-WAFS project](https://jwafs.mit.edu/projects/2026/protecting-community-groundwater-security-network-based-planning-data-centers-water?utm_source=chatgpt.com)          | Original objectives and research scope                                      |

## **Scientific literature**

| Paper                                                                                                                                                                         | Relevance                                                        |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| [Lei & Masanet (2022) — Climate- and technology-specific PUE and WUE estimations](https://www.sciencedirect.com/science/article/pii/S0921344922001719?utm_source=chatgpt.com) | Physics-based cooling configurations and geographical variations |
| [Lei et al. (2025) — The water use of data center workloads](https://eta.lbl.gov/publications/water-use-data-center-workloads?utm_source=chatgpt.com)                         | Determinants of workload-level water consumption                 |
| [Li, Yang, Islam & Ren (2025) — Making AI Less Thirsty](https://doi.org/10.1145/3724499?utm_source=chatgpt.com)                                                               | Direct and indirect AI water footprints, scheduling and policy   |
| [Siddik, Shehabi & Marston (2021) — Environmental footprint of US data centers](https://escholarship.org/uc/item/3xw3z2qp?utm_source=chatgpt.com)                             | Spatial environmental impacts and water scarcity                 |

Your distinction from this literature should not be that other researchers have never modeled or optimized data center water consumption. They have.

Rather, your current distinguishing research question concerns the consequences of **alternative model structures and levels of fidelity for downstream operational decisions under limited data availability.**

## **Modeling datasets**

| Dataset                                                                                                                                                 | Application                              |
| ------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| [SPECpower](https://www.spec.org/power_ssj2008/results/?utm_source=chatgpt.com)                                                                         | CPU power relationships                  |
| GPU power benchmark used in your research                                                                                                               | GPU load and job-specific power          |
| [USGS thermoelectric water use](https://water.usgs.gov/nwaa-data/data/water-use/wu-thermoelectric/wu-thermoelectric_README.html?utm_source=chatgpt.com) | Water–heat–weather relationships         |
| [A Dataset for Research on Water Sustainability (2024)](https://github.com/Ren-Research/Water-Sustainability-Dataset?utm_source=chatgpt.com)            | Spatial water intensity information      |
| [Plataforma Solar de Almería cooling tower dataset](https://zenodo.org/records/10806201?utm_source=chatgpt.com)                                         | Experimental wet cooling tower operation |

I believe the last dataset is the Spanish cooling tower experiment you were referring to. It contains experimental data from a wet cooling tower pilot plant, although I cannot confirm that it is the exact dataset referenced in your email.

# **4. Geographical and magnitude comparisons**

I would select three locations rather than covering numerous regions superficially.

| Location                      | Why include it                                                         |
| ----------------------------- | ---------------------------------------------------------------------- |
| Visakhapatnam, Andhra Pradesh | Future application; gigawatt-scale planned development                 |
| Northern Virginia             | Established data center cluster with substantial infrastructure demand |
| The Dalles, Oregon            | Potential example of concentrated local water demand                   |

For Andhra Pradesh, I would eventually compare projected data center demand against local municipal supply, electricity demand, groundwater extraction and agricultural requirements.

State-level groundwater extraction was estimated at 7.88 billion m³ in 2025. However, state-wide averages may conceal substantial local vulnerabilities.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.pib.gov.in\&sz=32)

Press Information Bureau



A useful comparison for communicating electricity magnitude is that a hypothetical **100 MW facility operating continuously consumes roughly as much annual electricity as 83,000 average US households**, using EIA's residential consumption benchmark.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.eia.gov\&sz=32)

U.S. Energy Information Administration (EIA)



For water, I would use local utility deliveries compared with local municipal deliveries, or consumptive use compared with consumptive use. Avoid mixing withdrawals and consumption.

# **5. Interactive dashboard / calculator**

![[Pasted image 20261129161014.png]]
![[Pasted image 20261129161034.png]]

I support this idea, particularly as a tool for the advisors to explore the research.

It should serve as an interface to your existing Python optimization models rather than a separate simplified calculator.

## **Data Center Energy–Water Explorer**

Proposed layout

Illustrative interface — not connected to the optimizer

Location

**New York, USA**

Period

**May 13–17, 2024**

Cooling configuration

**Wet + dry**

Reference model

**P3-W0-C3**

### **Configurable inputs**

Workload profiles

Weather conditions

Electricity tariff

Water scarcity value

Cooling capacity

Tower approach / COC

Power model

Cooling / water model

### **Results**

Total electricity

# **—**

MWh

Direct water

# **—**

m³

Peak electricity

# **—**

MW

Peak water demand

# **—**

m³/h

Objective cost

# **—**

USD

Reference feasibility

# **—**

Status

**Time-series comparison**

━━ Baseline┄┄ Alternative

Illustrative curves only.

**Additional result panels**

Energy–water Pareto frontier

Model feasibility matrix

Resource consumption breakdown

Sensitivity analysis

I would implement this using Streamlit, with two levels of interaction:

| Basic mode                  | Advanced mode                        |
| --------------------------- | ------------------------------------ |
| Location and date           | P-W-C model selection                |
| Cooling configuration       | Approach temperature                 |
| Workload composition        | Cycles of concentration              |
| Energy and water prices     | Equipment capacities                 |
| Baseline versus alternative | Workload flexibility and constraints |

Start with your existing NYC scenarios. Subsequently add Virginia, Oregon and Visakhapatnam using real weather and representative facility configurations.

Location-specific weather can be sourced from [ERA5](https://cds.climate.copernicus.eu/?utm_source=chatgpt.com) or [NOAA](https://www.ncei.noaa.gov/?utm_source=chatgpt.com). However, real weather does not make the assumed data center configuration or workload real. The dashboard should clearly label those as representative simulations.

# **6. Visualizations to develop, in priority order**

![[Pasted image 20261129161046.png]]

These are the visualizations I would actually invest time in generating from your existing simulation data.

**1. Electricity and water demand time series**

Compare model combinations, scheduling strategies and cooling configurations. Include daily totals, hourly peaks and their timing.

Slides / Dashboard · Essential

**2. Energy–water Pareto frontier**

Show trade-offs between wet/dry cooling, scarcity values and operational decisions. Include indirect water as an alternative objective.

Slides / Dashboard · Essential

**3. Model feasibility heatmap**

Rows: model combinations. Columns: scenarios. Distinguish feasible, false feasible and false infeasible. Report violation magnitude.

Slides / Dashboard · Essential

**4. Resource consumption breakdown**

CPU, GPU, compressor, pumps, fans, electrical losses; evaporation, withdrawal, discharge and indirect water.

Dashboard / Backup slides

**5. Sensitivity and driver analysis**

Quantify effects of weather, workload, tariffs, water price, cooling technology and infrastructure capacities.

Dashboard / Backup slides

**6. Workload scheduling comparison**

Show when training and batch workloads are processed, their interaction with weather and electricity prices, and the resulting peaks.

Dashboard / Backup slides

# **7. Additional experiments worth prioritizing**

| Experiment                                      | Question answered                                         |
| ----------------------------------------------- | --------------------------------------------------------- |
| Same workload, different cooling technology     | What is the physical energy–water trade-off?              |
| Same facility, different climate                | How does geographical location influence consumption?     |
| Same daily work, different timing               | Can scheduling reduce consumption and peak demand?        |
| Same scenario, different model complexity       | Which approximations change decisions?                    |
| Different water prices and water budgets        | When does accurate water modeling become essential?       |
| Direct versus total water minimization          | Are we reducing water use or shifting it upstream?        |
| Training-heavy versus inference-heavy workloads | How does workload flexibility affect resource management? |

I would leave minute-level simulation, multiday scheduling and detailed groundwater-network integration for subsequent research. They require additional assumptions and potentially different temporal models.

# **8. Recommended final deliverables**

| Deliverable           | Scope                                                                       |
| --------------------- | --------------------------------------------------------------------------- |
| Main presentation     | 8 slides, approximately 7:40                                                |
| Technical appendix    | Model equations, benchmark results, feasibility, sensitivities, assumptions |
| Interactive dashboard | Scenario comparison using the existing optimizer                            |
| Reference collection  | Scientific literature, datasets, industry reports and Indian case studies   |

**My recommendation is to prioritize the presentation and three strong result visualizations first, then build the dashboard as a reusable research tool.**

The dashboard should complement the scientific narrative, not replace it. For the workshop, I would use static, reproducible results and reserve live experimentation for the Q&A.

The outline above uses your existing results wherever possible. The dashboard, India-specific simulations and local infrastructure comparisons are proposed work, not completed research. In particular, the precise water requirements of proposed facilities in Andhra Pradesh remain uncertain and need further verification before being included as quantitative claims.