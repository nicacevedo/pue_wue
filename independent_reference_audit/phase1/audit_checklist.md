# Repository verification gates (not yet executed on target repository)

For each item record claim/equation, file/line or slide, commit, parameter and units, evidence source ID, expected behavior, test ID, actual result, discrepancy, and disposition. Preserve old results, seeds and environment lockfiles. Resolve conflicting documents against the current code, not merely publication dates.

| Gate | Required check | Acceptance / output |
|---|---|---|
| V01 | Inventory git tree, slides, statements, models, data, experiment register | Every file classified; latest model version and commit pinned |
| V02 | IT AC boundary, idle, CPU/GPU counts, network/storage | No double counting of board and whole-node power; fixed fleet |
| V03 | CPU/GPU power | Hold out entire hardware/workload types; report signed bias, RMSE and decision regret |
| V04 | Workload job arrivals, durations, resource demands, deadlines | Work conserved, no phantom jobs, no future data leakage; preserve correlations |
| V05 | Job start/deadline, contiguity, nonpreemption, multi-resource capacity | Exhaustive small-instance oracle; no resource or SLA violations |
| V06 | Room and liquid heat balances | Energy residual within numerical tolerance; inlet and supply constraints respected |
| V07 | CRAH coils and fans | Air/water flow and delta-T feasible; compare equipment tables |
| V08 | Pumps | Head-flow-efficiency curve and minimum speeds; compare design and part-load points |
| V09 | Chiller | Temperature lift, EIR vs part load, capacity derating, cycling; held-out manufacturer map |
| V10 | Tower | Wet-bulb approach, range, capacity, fan flow, drift, cycles; independently validate water and heat |
| V11 | Direct/indirect air economizer and DX | Dry bulb, enthalpy, humidity, filtration, fan duty, backup mechanical cooling |
| V12 | Waterside full/partial economizer and dry coolers | Heat exchanger pinch and capacity, dry/wet heat sink distinction; no compressor power when off |
| V13 | Liquid cooling | Heat capture fraction, CDU parasitics, residual air load, temperature classes |
| V14 | Electrical balance | Grid power equals IT + parasitics + losses in all-grid case; locate heat from losses |
| V15 | Water balance | Makeup = evaporation + blowdown + drift; net consumption vs withdrawal explicitly separate |
| V16 | Grid water | Fuel shares, units, imports, timezone, zero generation, missing values, operational versus lifecycle |
| V17 | Price/weather alignment | UTC timestamps, local tariff calendar, demand charges, forecast vs observed data |
| V18 | Aggregate metrics | Ratio of sums, zero IT denominator handled, same useful work |
| V19 | End-to-end replay | Held-out facility and season; PUE/WUE plus absolute power, water, and equipment channels |
| V20 | Decision relevance | Compare FIFO, price-only, water-only, energy-only, oracle and rolling horizon; quantify regret, uncertainty, and deadline misses |

Recommended validation hierarchy: dimensional/conservation tests -> synthetic edge cases -> manufacturer ratings -> measured component curves -> independent system simulation -> field time series -> decision backtest. Cross-model agreement is not empirical validation. Hold out entire sites, seasons and hardware configurations. Set decision-relevant error tolerances before seeing test results. Do not assume nominal rates or constant efficiencies are universal.
