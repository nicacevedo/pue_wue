---
title: "Network-Based Planning for Data Centers"
subtitle: "Scientific review and public-data validation status"
date: "13 December 2026 | Local review release"
geometry: margin=0.8in
fontsize: 11pt
colorlinks: true
---

# Executive assessment

The scientific objective remains the joint planning of data center capacity, technologies, electricity and source-water allocations subject to physical resource dynamics and competing municipal and agricultural demands. The proposed contribution is **not** a universal facility simulator. It is the quantification of when credible physical representations and decision-relevant information change infrastructure decisions and environmental consequences.

The current repository has a coherent architecture and several useful bounded models. The empirical evidence supports individual mechanisms, not a fully calibrated commercial-campus model. The decisive negative results are the ESIF out-of-time auxiliary-power failure, Prineville's failure to outperform seasonal persistence on the City-service boundary, and failure to identify intervention responses and connectivity under realistic synthetic groundwater observation conditions. Preserve these results as scientific evidence, not obstacles to be removed by refitting.

This release re-reads the canonical repository at `5a66d74646da10fc418ff063627ad9b24e0f514a`, the supplied J-WAFS proposal and PSCC manuscripts, and CB02 report. It re-reads the two pinned ESIF thermal summaries, the secondary Google water panel, and the relevant public data records. CB03–10 and the separate synthetic-groundwater branch results are reported from the preceding audit and conversation, not rerun here; their complete archives were not mounted in this session. No archived result is promoted to a fresh validation claim. The earlier frozen ESIF temporal eligibility remains in force. The original repository write attempt returned 403. This review is now proposed as an additive change in the separate pue_wue repository. Original figures remain in the local presentation package.

# 1. Research objective and baseline

*Figure in local presentation package: Original J-WAFS conceptual framework (Fig. 1, p. 7; supplied proposal). The diagram is a research plan, not evidence that these pathways have been validated.*

Amin and Deka's proposal (29 January 2026) has three linked thrusts: A, groundwater–agricultural modeling; B, robust infrastructure planning; C, policy and decentralized deployment choices. The coastal, urban-reuse, clustered and dispersed pathways are hypotheses. Desalination adds energy and disposal impacts; reuse can displace return flows and other users; dispersal does not automatically protect a connected aquifer.

The original PSCC static model is the comparison baseline M0. Let $x_\ell$ be new capacity (MW), $a_{\ell t}$ demand allocation (MWh per hour), $g_{\ell t}$ grid electricity, and $s_\ell,w_\ell$ annual solar and wind output. Preserve its original scope before changing physical assumptions:

$$\sum_\ell a_{\ell t}\ge D_t,\quad g_{\ell t}+s_\ell C^s_{\ell t}+w_\ell C^w_{\ell t}\ge a_{\ell t},$$
$$a_{\ell t}\le (x_\ell+Y_\ell)\Delta t,\quad \sum_t C^s_{\ell t}=\sum_t C^w_{\ell t}=1.$$

The normalized objective combines amortized investment, energy-source costs, emissions, direct and indirect scarcity-weighted water, and regional burden dispersion. The source manuscript reports 29.1% additional cost from cost-only to sustainability weighting and 2.2% more for minimax equity; siting expands from one to eight subbasins. This is reported numerical evidence, not a fresh replication. It assumes PUE = 1, static per-MWh factors, unlimited spatial shift and no time shifting. Recover the exact M0 input/code version before claiming incremental improvement.

*Figure in local presentation package: PSCC manuscript Fig. 4 (p. 7), original reported aggregate results.*

The two-region note uses $z_{\max}\ge sl_\ell(x_\ell+y_\ell)$. Units are m$^3$-eq/h, not m$^3$-eq/MWh. If the two endpoint strategies differ by efficiency cost $\Delta C$ and $\Delta z=z_A-z_B$, A is preferred iff $\Delta C+\delta\Delta z<0$. The sign of $\Delta z$ determines the direction of the threshold; if zero, there is no equity-weight threshold. Equal annual renewable energy does not establish hourly firm adequacy. The mean absolute difference vanishes for uniformly high burdens; it is not sufficient by itself to penalize aggregate harm. These cautions preserve the original useful tractable model without overinterpreting it.

# 2. Canonical facility architecture

The unit of service is delivered computation, not automatically MWh. A candidate job representation is $\tau_j(n)=r_j/s_j(n)$ and $E_j=P_j(n)\tau_j(n)$. Throughput $s_j$ depends on hardware and workload; the same number of GPU-hours need not deliver identical work. A fixed-energy service proxy is permissible only as an explicit baseline. At the campus boundary, keep device, full-node, storage/network and facility IT electricity distinct.

$$P^{IT}_{jbt}=F_h(x_{jbt},u_{jbt}),\quad S_{jbt}=F_{control}(A_{jbt},\omega_{jt},\mathrm{state}),$$
$$ (P^{aux}_{jbt},W^{cond}_{jbt})=F_{A}(P^{IT}_{jbt},S_{jbt},\omega_{jt}),$$
$$P^{fac}_{jt}=\sum_b(P^{IT}_{jbt}+P^{aux}_{jbt}),\quad W^{with}_{jt}=G_{site}(W^{cond}_{jt},\mathrm{water\ system}).$$

Here $j,b,t$ denote site, building/phase and time. $A$ is architecture, $S$ operating state, and $\omega$ weather. Load shares $\lambda_b=P^{IT}_b/P^{IT}_{campus}$ are unknown unless measured. No default equal building weights. PUE is an interval energy ratio, $\sum P^{fac}\Delta t/\sum P^{IT}\Delta t$, not an unweighted mean of hourly ratios.

The physical hierarchy distinguishes direct outside-air evaporative cooling, indirect evaporation, dry liquid rejection, wet tower rejection, mechanical chillers and hybrid systems. A chiller's condenser type is necessary to infer water. For steady chiller cooling, $Q_{rej}=Q_{evap-side}+P_{compressor}$ under the relevant control volume. Additional pump and fan heat must be placed consistently. The wet-tower balance is $M=E+B+D$; when drift and blowdown carry the same concentration and other losses and storage are negligible, $M=NE/(N-1)$ for cycles of concentration $N>1$. The facility source map is separate: treatment reject, storage, other uses, source mix and return-flow destinations matter.

# 3. What existing empirical evidence establishes

| Evidence | Supported result | Unresolved |
|:--|:--|:--|
| Kestrel CPU / H100 | Workload-specific component power within tested domain | Full-node AC and production mix |
| M100 / Frontier | IT-load-dependent auxiliary structure | Transferable cooling or water coefficients |
| ESIF | Electrical accounting, hybrid rejection architecture | Stable cross-epoch overhead; fine-resolution water |
| Prineville early PRN1 | Direct mist and product recapture topology | Campus load, later phase condenser and all-source water |
| Forest City v3 | Qualitative controller/weather replay | Effective airflow, temperature rise and quantitative transfer |
| Lei/Masanet | Climate-technology scenarios | Independent empirical facility validation |

**ESIF negative result.** On the frozen 8,470-hour TEST support, cooling WAPE 66.35%, HVAC 85.47%, pump 17.62%, sum-of-components auxiliary 60.13%, direct auxiliary 47.36%. The pump hourly $R^2$ is negative. Historical HVAC was roughly 9 kW versus test mean 134 kW after the 2024 regime shift; exact cause unresolved. A relatively modest aggregate energy or PUE error masks component failure. No stationary model promotion.

*Figure in local presentation package: ESIF frozen held-out errors (from FINAL_TEST_METRICS.csv).*

**Prineville negative result.** Common support is 120 months across ten complete years in 2014–2024, excluding incomplete 2015. City WATER-COMM and ADD'L WATER only. Seasonal persistence MAE 7,473.1 m$^3$ versus gray-box evaporation 11,728.1 and combined 8,518.4. Some regressors are contemporaneous explanatory information, not available prospectively. The water and sewer reading period differs from bulk hydrant billing dates; one unit = 100 ft$^3$ = 2.8316846592 m$^3$ (city rounded 748 gallons). Account for meter swaps and days, not simply every nonzero record. Do not publish customer-level meter records without review.

*Figure in local presentation package: Prineville City-service held-out comparison; different information sets.*

Early PRN1: $E=.85S$, recaptured $R=.15S$ returns to RO product storage. At steady state, $P+R=S$ gives new product $P=E$; raw RO feed $F=E/r_{RO}$. Recovery values 0.67 and 0.75 are discrepant, not a fitted point. $E/.85$ is spray, not makeup. Later PRN1 chilled-water architecture does not identify condenser type, commissioning date or whole-campus configuration. Forest City 35°F design server rise does not identify effective building temperature difference. These must not be transferred across phases.

# 4. Model-complexity experiments and conditional conclusions

| Experiment | Result | Scientific boundary |
|:--|:--|:--|
| CB02 | 162 wet EIR records; 36 cover 12°C CHWS; 0 span entire 18–32°C condenser range | Temperature coverage is not equipment feasibility |
| CB02 ablation | Mean regret 0.916%, 0.187%, 0.723% for constant, temperature-only, PLR-only | Same synthetic architecture; full model is not measured truth |
| CB03 | H/HW/HWF held-out RMSE 31.71/17.25/16.02 L/h | 3 campaigns; measured outlet conditioning; water-loss target |
| CB04 | Forward H/HW/HWF 32.82/20.25/17.67; Poppe proxy 18.76 L/h | Approximate solver, overlapping correlation lineage |
| CB05 | Standard 27 violations; conservative 0/58 false infeasible; calibrated 7/14 | Correlated synthetic options; not field violation probability |

The prior audit reported fresh replays of CB03–05; this release does not have those native archives. CB01/02 implementation incomplete for independent rerun. Controlled ablation is the correct methodology: hold capacity, topology, decisions, weather and service constant while changing one constitutive relation. The appropriate next step is measured compressor and water-target validation, not selecting alternative curves merely to accommodate the assumed scenario.

\clearpage

# 5. New public evidence: ESIF and commercial accounting

The two Murphy thermal-summary CSVs were re-read at commit `f2f733afb2e788a7a8ba1145f2f4d0762ecff133`. Unweighted monthly means: air 169.46 kW, liquid 722.68 kW, total 892.13 kW. Ratio of means 81.0% liquid capture, range 79.6–83.0% monthly. The air CSV's thermal-power header incorrectly appears to label liquid; full raw records and schema must be checked. Do not equate internal liquid capture with dry external heat rejection.

*Figure in local presentation package: Monthly thermal loop means, September 2016–August 2017.*

Sickinger et al. (2018), NREL/TP-2C00-72196, Fig. 4, reports cooling-tower use separately from estimated counterfactual savings. Blue bars were read to nearest 5 kgal; a ±5 kgal visual-reading band is an analyst assumption, not meter precision. No rescaling. Sum 1.44 Mgal = 5,450.993 m$^3$, compared with source annual WUE × IT energy = 0.70 × 7,776 MWh = 5,443.2 m$^3$ (0.143% difference). This is same-report arithmetic, not independent validation. JJA 47.57% and DJF 6.94% of the digitized annual volume. The report excludes unmetered MAU humidification and includes estimated sand-filter blowdown. These twelve approximate targets enable seasonal checks, not hourly water validation.

*Figure in local presentation package: Figure-digitized water targets with assumed visual-reading band.*

The repository power/weather common valid span is June 2016–August 2025, covering the water-study epoch in principle. The alignment itself has not been executed in this release. Its existing water eligibility manifest explicitly recognizes the monthly graphic but declines to treat it as a numeric table. Therefore retain `STRUCTURAL_ACCOUNTING_ONLY`, `MONTHLY_SUPPORTED=false` and append a separate `FIGURE_DIGITIZED_DIAGNOSTIC_AVAILABLE` evidence flag. No hourly/daily claim.

The Google secondary transcription at pinned commit `cf21b32febfa56ef57f3e63a095909f59fe02d57`, blob `be2e368989be93a7f6cda9972289343c8c49bee7`, has 128 location-years; 29 2025 locations with withdrawal at least 10 Mgal have consumption/withdrawal range 10.04–91.22%, median 77.07%. This is a selected descriptive cohort, not an unbiased sample of the industry. Primary report spot-checks remain necessary. The quantities are campus accounting, not evaporation fractions; no location-matched IT energy. Quincy municipal/EPA records provide treatment topology and throughput, not automatically withdrawal or consumption. Separate commissioning epochs. Virginia direct permits and EPA discharge records are leads until matched facility/outfall records are verified.

# 6. Groundwater and information: what remains valid

Frozen synthetic groundwater V2 (7,740 records) did not identify local intervention response or network support; V3 (4,200 records) investigated the mechanisms. Reported median normalized intervention errors increase from 0.1461 to 0.8458 as simulated forcing noise increases from zero to 0.20. The noise parameter is not an empirical meter-error percentage. A good one-step head fit is not a sufficient intervention test; the failure is central to the proposal.

CB06's ordered nonnegative interval model gives an exact relative minimax regret $(V(\bar w)-V(\underline w))/V(\underline w)$ only for common robust-feasible decisions, attainable endpoints, fixed costs and positive optimistic optimum. CB07's finite hindsight measurement minima and monotonicity are useful lower benchmarks, not online acquisition guarantees. CB08's alternative forcing histories establish an algebraic nonidentification possibility, not physically credible posterior aquifers. No coefficient transfer to Andhra Pradesh.

CB09 uses published 2002 USGS annual-cycle coefficients and hypothetical fixed 100 MW IT water demand. It compares scalar annual, annual spatial, monthly instantaneous and periodic dynamic procurement; reference violation counts 22,15,13,0 are conditional on the prescribed model and scenario. Dynamic feasibility is by construction. No site selection, actual power dispatch, crop production or observed losses. The 2023 USGS successor must be used for a contemporary benchmark before claiming basin relevance.

CB10 fixed-plan reporting: $Aq=Aq^*$, $0\le q\le K$ and $|q_j-q_j^*|\le2\eta_j$ at selected records under independent bounded error. All compatible schedules are certified if $\max R_i q\le b_i$ for each row (upper endpoint if monotone). The archived central 10/60 and 10% reserve 8/60 results are specific finite certificates. Central reconstructs the full schedule; reserve leaves 28 cells and all 36 receptor impacts nonunique. Aggregate records and capacity uncertainty and possible omitted responses break certificates. Prior stress: a 0.005 additive upper bound at zeros (native units) gives eight potential violations, not an estimated aquifer error. Reporting count is not meter count; retrospective certification is not prospective control or enforcement.

# 7. Novelty, priorities and release decision

Groundwater response-matrix optimization, robust optimization, objective-oriented experimental design, decision-dependent information discovery and compliance monitoring have extensive precedents. In particular: USGS 2002/2023 same-basin studies, Vayanos et al. (arXiv:2004.08490), Javdani et al. (PMLR 33, 2014), and 2026 WRR joint information/policy review (doi:10.1029/2025WR042745). The project must demonstrate an advance at the intersection of intervention identification, physically credible facility/source models, coupled investment and competing-user outcomes. Individual algebraic facts are not standalone novelty. No first-in-literature claim is made.

Approve the additive evidence registry and EV01–EV03 acquisition/validation protocols before reopening frozen models. Then EV04 (cooling mechanisms), EV05 (water boundaries) and EV06 (external distributions). The matching technical report gives the full protocol and equations. For the wider proposal, the subsequent gate is one independently defensible integrated case, with actual background agricultural/municipal requirements, power system and source allocation. The available work is not yet that case.

# References and review provenance

- Amin and Deka, *Protecting Community Groundwater Security: Network-Based Planning for Data Centers in Water-Stressed India*, supplied proposal, 29 Jan 2026, pp. 3–4 and Fig. 1.
- Chen et al., *A Multi-Objective Linear Programming Framework for Sustainable and Equitable Data Center Siting*, supplied PSCC 2026 manuscript, §§III–V; supplied two-region working note, pp. 2–6.
- [Repository architecture](https://github.com/nicacevedo/data-center-externalities-modeling/blob/5a66d74646da10fc418ff063627ad9b24e0f514a/docs/DATA_CENTER_CONDITIONING_ARCHITECTURE.md); [external synthesis](https://github.com/nicacevedo/data-center-externalities-modeling/blob/5a66d74646da10fc418ff063627ad9b24e0f514a/outputs/glossary_refresh_20260903/tables/external_validation_synthesis.md); [City metrics](https://github.com/nicacevedo/data-center-externalities-modeling/blob/5a66d74646da10fc418ff063627ad9b24e0f514a/outputs/glossary_refresh_20260903/tables/city_service_validation_metrics.md).
- [ESIF report](https://docs.nlr.gov/docs/fy18osti/72196.pdf), [OEDI 8616](https://data.openei.org/submissions/8616), [thermal data](https://github.com/M-D-Murphy/Data-Centre-Waste-Heat/tree/f2f733afb2e788a7a8ba1145f2f4d0762ecff133), [Google secondary panel](https://github.com/DumitruAndriuta/data-centre-water-energy/tree/cf21b32febfa56ef57f3e63a095909f59fe02d57).
- [Groundwater synthetic branch audit](https://github.com/nicacevedo/data-center-externalities-modeling/blob/77ae721585e3debdc322339b06614c5a37938ce8/other_sources/groundwater_identifiability_synthetic/audits/independent_scientific_audit_v1/INDEPENDENT_SCIENTIFIC_AUDIT.md); [USGS 2002](https://pubs.usgs.gov/publication/wri024234), [USGS 2023](https://pubs.usgs.gov/publication/sir20235083).
- CB02 supplied report; prior CB03–10 and scientific audit results reproduced here as historical summary only. Full artifacts should be recovered locally before a final repository-wide replay.
