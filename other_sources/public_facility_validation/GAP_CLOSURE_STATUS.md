# Gap closure ledger — empirical follow-up, 2026-12-13

Status definitions: CLOSED = a specific access, arithmetic, or implementation question resolved; PARTIAL = evidence narrows uncertainty but fails to establish the proposed physical generalization; OPEN = requires additional implementation, data, or independent tests. A descriptive check is never a predictive validation pass. Scope includes facility, thermal, water and wider planning dependencies, not a claim that every open issue in the two repositories has been exhaustively enumerated.

| Gate | Status | Evidence / next acceptance requirement |
|---|---|---|
| Johra raw acquisition and temporal schema | CLOSED (connector) | 55,029 rows, 48 days, 381 complete hours; 276 train, 105 test. Local file already tracked; byte-exact replay command supplied. |
| Johra meter topology | CLOSED (schematic) | Vw1 upstream, Vw2 supply humidifier, Vw3 exhaust humidifier. Do not sum all three as water use. PDF dictionary units remain unverified. |
| Johra treatment and moisture balance | PARTIAL | 13.17% supply hourly WAPE (9.27% on complete 3-hour windows); exhaust scaled 63.92% hourly. Conditional on provisional units and observed states. Product/feed changes 34.73% to 69.99%; not RO recovery. Need dictionary, drain/storage, calibration, external validation and ex-ante predictors. |
| ESIF thermal raw evidence | CLOSED (connector) | 459,161 rows, 451,448 unique valid minutes, 6,073 complete hours. Observed liquid heat share 80.91%; not dry rejection fraction. |
| ESIF native thermal/electrical alignment | OPEN | Monthly means and partial totals are not simultaneous closure. Process existing parquet and thermal CSVs with documented clock, interval and sensor provenance; independently evaluate common support. |
| ESIF water validation | PARTIAL | 12 digitized bar targets; seasonal WAPE 69.06% constant, 41.98% dry-bulb, 45.51% wet-bulb. Retain STRUCTURAL_ACCOUNTING_ONLY; no hourly/daily/monthly predictive pass. Obtain original same-boundary water and wet/dry/reuse states. |
| IT/GPU energy vs useful computation | PARTIAL | Prior hardware tests and trace pilots exist; cross-architecture equivalent-work and AC-metered holdout still required. |
| Chiller operating domain | PARTIAL | Prior independent_reference_audit/chiller_gate4 repairs catalog temperature domain for tested native scenarios; borrowed PLR not field validated. Acquire metered exact-equipment data; verify staging, flows and domains. |
| Cooling tower loss and heat rejection | PARTIAL | Almeria/SOLhycool prior campaign tests; distinct evaporation, drift and blowdown remain unverified for field deployment. Native part-load equipment validation still required. |
| Dry cooler, pumps, CRAH and controls | PARTIAL | Prior dry cooler and CRAH evidence is bounded. Need synchronized measured flow/pressure/speed/power maps, temperature and control interventions. |
| AAU controlled facility / RISE / Vanderbilt | OPEN | Separate from Johra office data. Acquire raw archives; test whole configurations/campaigns, not random rows. |
| Commercial water source/return allocation | PARTIAL | Google secondary accounting selected rows rechecked; no actual groundwater source shares or independently measured return destination. Need primary reports and matched utility/outfall evidence. |
| Production workload scheduling | PARTIAL | Prior phase5 Alibaba trace pilot uses selected jobs, synthetic deadlines and proxy power; obtain true SLO and energy-to-service evidence. |
| Grid electricity / indirect water and carbon | OPEN | Actual marginal dispatch, source-specific water and historical alignment; avoid attribution/marginal mixing. |
| Groundwater intervention responses | OPEN | Frozen negative identification result retained; need known pumping/recharge, screened wells, actual interventions and physical uncertainty. |
| Multi-sector planning / equity / policies | OPEN | Recover PSCC baseline; local agriculture, municipal, water source/return, grid and common-service constraints; validate full coupled counterfactual. |
| Publication novelty | OPEN | Closest prior-art comparisons and independent empirical evidence required; no new first-in-literature claim. |

## Integrity
Previous model files and frozen statuses remain unchanged; this module alone is updated. Derived-table checks recompute reported WAPE, counts, balance ratios and annual totals. They verify reporting arithmetic, not data instrumentation or independent generalization. Raw functions were executed through the connector; offline CLI wrappers are provided but have not been independently run locally. No binary presentation or private records published. Earlier snapshots are retained.
