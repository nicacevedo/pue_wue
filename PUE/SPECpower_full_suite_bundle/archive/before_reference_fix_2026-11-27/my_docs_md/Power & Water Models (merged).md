# Workload → IT power → heat → cooling power → water

**Scope.** This document covers the power and water models (§1–2) and the full two-plant simulation: a wet plant (water-cooled chiller, plate-HX free cooling, cooling tower) and a dry plant (air-cooled chiller with a dry free-cooling coil), including electrical losses and auxiliary loads. The simplified tower-only model is in *Chiller to Flow to Heat to Power.md*, and its results in *Tower-Only Cooling - Results.md*.

**The chain, each hour:**
1. Workload $x$ → IT power $P^{IT}$ (models P1–P4, §1).
2. $P^{IT}$ → plant heat $Q^{plant}$ = IT power + PDU/UPS losses + hall-fan power + chilled-water pump heat ($\approx 1.10\,P^{IT}$).
3. The scheduler sends a share $s$ of $Q^{plant}$ to the wet plant and the rest to the dry plant.
4. Cooling models C1–C3 give cooling power $P^{cool}$ and the heat the tower rejects, $Q^{rej}$ (chiller heat included, so water comes after cooling power).
5. Water models W0–W3 give consumption $W^{cons}$ from $Q^{rej}$ and weather; withdrawal $W^{wd}=\frac{C}{C-1}W^{cons}$ and discharge $W^{dis}=\frac{W^{cons}}{C-1}$ ($C=4$ cycles of concentration).

Facility power = $P^{IT}+P^{cool}$ + electrical losses + fixed loads. The scheduler chooses job timing and $s$ to minimize electricity + water cost, within deadlines, plant capacities and a facility-power limit. Equations for the wet path: see the tower-only document; details for both plants: Appendix.

**In short:**
- **Power:** P3 is the best (~1.5% error). For a new GPU job (generalization), we can also use activity data (P4).
- **Water:** W3 (heat × weather) is the best regression: ~2% error vs USGS power-plant estimates and within −9% to +4% of the physical tower model (Braun, the simulation's reference). Not yet checked against metered data-center water. On measured pilot-tower data, adding fan speed (W4) improves on W3 (6.0 vs 9.5 L/h).
- **Cooling power:** it needs the cooling type and its efficiency curves, which change with temperature and load.
- **Simulation** (model-based, not validated on a real site): simplified models can get feasibility wrong. P2 makes plans that break limits; C1 finds no plan when one exists. Cooling-model choice and tower fan control matter most. Saving 1 m³ of tower water costs ~60–85 kWh of electricity.

Error = WAPE = total absolute error / total real value (%).

---

## 1. Workload → IT power

### 1.1 Models

One model per device (CPU server or GPU). The input is the workload $x$ (0–1):
- CPU: work done / max work done (SPECpower).
- GPU: MFU / max MFU. MFU = share of the GPU's max compute that is really used (LLM training data). A GPU can be "busy" 100% of the time with a low MFU.

| Model                   | Form                                                                         | Slope $dP/dx$                                                 |
| ----------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------- |
| P1: Line                | $P=\alpha+\beta x$                                                           | $\beta$                                                       |
| P2: Curve               | $P=\alpha+\beta x+\kappa x^2$                                                | $\beta+2\kappa x$                                             |
| P3: Jump at 10% + curve | $P=\alpha+\beta_0\min(x,0.1)+\beta_1(x-0.1)_++\kappa(x-0.1)_+^2$             | $\beta_0$ if $x\le0.1$; $\ \beta_1+2\kappa(x-0.1)$ if $x>0.1$ |
| P4: P3 + activity       | P3 $+\,\gamma_m\,memory+\gamma_f\,fp32$ <br>(optionally $+\,\gamma_u\,util$) | same as P3                                                    |

### 1.2 Data

- [SPECpower](https://www.spec.org/power_ssj2008/results/): 923 CPU server results (754 hardware types). We predict held-out load levels.
- [gpu_power_benchmark](https://github.com/dos-group/gpu_power_benchmark): 6 GPUs, 7 LLMs. We predict a new batch size and a new job (LLM).

### 1.3 Results

Power vs load, slope $dP/dx$, and error on held-out data (CPU first, then GPU):

![](../Power_Models_figs/cpu_specpower.png)
![](../Power_Models_figs/gpu_benchmark.png)

Time series (A100, one job not used in the fit, power every ~2 s). All models follow the batch-size steps. On this job P3 is best (5.6%) and P4 is worse (7.3%), but P4 is better on average over all GPUs and jobs. SPECpower has no CPU time series (only average power per load level).

![](../Power_Models_figs/power_timeseries.png)

| Error (%)            | P1   | P2   | P3      | P4      |
| -------------------- | ---- | ---- | ------- | ------- |
| CPU, new load levels | 4.2  | 3.0  | **1.6** | –       |
| GPU, new batch size  | 2.7  | 1.6  | **1.5** | –       |
| GPU, new job         | 13.6 | 12.0 | 11.5    | **6.2** |

- P3 is the best. Most of the gain comes from the jump between 0% and 10% load (when the device leaves idle).
- CPU: power grows faster at high load. GPU: big jump at the first batch, then slower growth.
- Fit one model per device: one shared model for new hardware is much worse (CPU 7–9%, GPU 10–16%).
- Temperature did not help (it barely changes in these data).

---

## 2. IT heat → water

All IT power becomes heat. Two kinds of water:
- Water in a closed loop (reused, not lost): flow $\dot V=Q/(\rho c_p\Delta T)$.
- Water used up in the cooling tower (evaporated): ~1.5 L per kWh of heat if all heat leaves by evaporation, plus extra water to replace what the tower drains.

### 2.1 Models

For a cooling device, the "workload" is the heat it removes ($Q$).

| Model                    | Form                                                                                                 | Sensitivity $dW/dQ$                                           |
| ------------------------ | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| W0: Physics              | USGS test: $W=3600\,Q/h_{evap}(T)$. Simulation: Braun tower model (evaporation + sensible heat, fan control) | Set by the physics                                     |
| W1: Heat only            | $W=\alpha+\beta Q$                                                                                   | $\beta$                                                       |
| W2: Additive weather     | $W=\alpha+\beta Q+\gamma T_{wb}+\delta T_{db}$                                                       | $\beta$                                                       |
| W3: Weather interactions | $W=\alpha+\beta Q+\gamma T_{wb}+\delta T_{db}+\beta_{wb}(Q\times T_{wb})+\beta_{db}(Q\times T_{db})$ | $\beta+\beta_{wb}T_{wb}+\beta_{db}T_{db}$                     |
| W4: Fan speed (measured tower) | $W=Q\,(b_0+b_1T_{wb}+b_2D+b_3f+b_5fD)$, $D=T_{db}-T_{wb}$, $f$ = fan fraction; fitted on the Almería pilot tower | $b_0+b_1T_{wb}+b_2D+b_3f+b_5fD$ |

- $T_{wb}, T_{db}$: wet- and dry-bulb temperature. Interactions are centered, $Q\times(T-\bar T)$, so $\beta$ is the slope at the average weather.
- These are not WUE models: WUE summarizes a whole site (all its water models, cooling setup and operation).
- W4 needs fan speed, which USGS doesn't record. It is fitted on measured pilot-tower data, not USGS. On an independent campaign it cuts the W3 refit's error from 9.5 to 6.0 L/h, but it fails outside its data range. In the simulation it runs with C3 only, which supplies the fan state. There it predicts about 7% less water than W0, and about half (synthetic) or almost none (NYC) of W0's water saving from the hourly fan decision. Its decisions cost the same as W0's (regret ≤ 0.01%). Coefficients and limits: `Chiller to Flow to Heat to Power.md`, section 6.
- §2.2 uses no lags, because many datasets have no time stamp (e.g., [A Dataset for Research on Water Sustainability](https://arxiv.org/abs/2405.17469)). §2.3 adds last month's water.

### 2.2 Results without lags (USGS)

[USGS data](https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4): monthly data for thermoelectric plants with cooling towers (withdrawal, consumption, generation, heat, cooling type, dry- and wet-bulb). The target, water consumption, is a USGS model estimate, not a meter reading. Two tests: unseen plants and future years (2018–20).

**Fit, and water vs heat.** W3 is almost on the diagonal (USGS likely used a model of similar form).

![](../Water_Models_figs/water_fit.png)

**Bias and $dW/dQ$ vs wet-bulb.** W3's bias stays within ~±5%, and its $dW/dQ$ follows the USGS water per unit of heat as weather changes. W1 and W2 cannot (constant $dW/dQ$).

![](../Water_Models_figs/water_bias_dWdQ.png)

**Time series** (one plant per test). W3 fits almost perfectly without past water data.

![](../Water_Models_figs/water_timeseries.png)

| Model               | WAPE % unseen plants | WAPE % future years | R²        |
| ------------------- | -------------------- | ------------------- | --------- |
| W0: $3600Q/h_{evap}$ | 29–30                | 31–32               | 0.85–0.89 |
| W1: Q               | 12.5                 | 12.9                | 0.97–0.98 |
| W2: Q + DB + WB     | 17.4                 | 13.2                | 0.97–0.98 |
| W3: Q × DB + Q × WB | **1.8**              | **1.9**             | **0.999** |

### 2.3 Results with lags (one plant at a time)

Each plant fit on its own series, with last month's water as an extra input. Train 2008–17, test 2018–20.

![](../Water_Models_figs/water_lag_fit.png)
![](../Water_Models_figs/water_lag_bias_dWdQ.png)
![](../Water_Models_figs/water_lag_timeseries.png)

| Plant | Model    | R²    | MAE (L/h) | WAPE (%) | Bias (L/h) | Lag coef. |
| ----- | -------- | ----- | --------- | -------- | ---------- | --------- |
| 55226 | W1 + lag | 0.808 | 54,632    | 9.33     | 38,152     | 0.149     |
| 55226 | W2 + lag | 0.982 | 16,364    | 2.80     | 2,844      | 0.008     |
| 55226 | W3 + lag | 0.998 | 5,082     | **0.87** | -1,077     | -0.005    |
| 56400 | W1 + lag | 0.983 | 2,847     | 1.73     | 941        | 0.090     |
| 56400 | W2 + lag | 1.000 | 620       | 0.38     | -212       | 0.002     |
| 56400 | W3 + lag | 1.000 | 292       | **0.18** | -3         | 0.002     |

W3 is again the best. With weather in the model (W2, W3) the lag coefficient is ~0: last month's water adds almost nothing.

---

## 3. Heat → cooling power

Cooling power = chiller + pumps + fans: $P^{cool}=Q^{chiller}/COP+\dot V_w\Delta p/(\eta_h\eta_m)+P^{fan}$.
- **Chiller COP** (heat removed / chiller electricity) changes with temperature and load. **System COP** ($Q^{plant}/P^{cool}$) also counts pumps and fans.
- **Order:** heat → cooling power → water, because the tower's heat includes the chiller's power.
- The water volume alone does not give the cooling power: we need the cooling type and its curves. Wet-path equations: *Chiller to Flow to Heat to Power.md*; dry path: Appendix.

---

## 4. Two-plant simulation

### 4.1 Setup

A made-up data center (~2 MW peak IT), hourly, operated at the lowest cost. Inputs are simple synthetic curves (5 weather days: hot-dry, hot-humid, shoulder, mild, cold) or real NYC traces (§4.6). Results are model-based, not predictions for a real site.

- **IT:** CPUs and GPUs (§1). Web and inference run right away; batch can wait up to 12 h; training can pause up to 4 h.
- **Cooling:** wet and dry plants, each with half the capacity (total 1.2 × peak heat). Wet free cooling (C2, C3) is used only in hours where it lowers electricity + water cost; dry free cooling in C3.
- **Decisions:** when to run deferrable jobs and how much heat goes to the tower. Cost = electricity + water ($2/m³ intake, $2.5/m³ discharge, $10/m³ scarcity on consumption). Facility limit 2.55 MW.
- **Models:** P1–P3 × W0–W3 × C1–C3 = 36 combinations. Reference = P3-W0-C3.
- **Checks every run:** 14 balance, flow, convergence and range checks (`cooling_sim_balance_checks.csv`); all pass for the reference schedule on every day.

![](../Sim_figs/inputs.png)

### 4.2 Reference results (P3-W0-C3)

**Hot-dry day:** deferrable jobs move to cheap-electricity hours, the site reaches its power limit at midday and late evening, and the tower takes more heat when electricity is expensive (tower share vs price: correlation 0.85).

![](../Sim_figs/hot-dry_operation.png)

**PUE, WUE and circulation by hour:** PUE peaks at midday (the hottest hours); WUE peaks at 17–20 h, when electricity is most expensive and more heat goes to the tower. Circulating tower water is ~100× the water lost, but it is reused.

![](../Sim_figs/pue_wue_timeseries.png)

| Day       | Energy (MWh) | PUE  | Consumed (m³) | Withdrawn (m³) | Discharged (m³) | WUE consumed / withdrawn (L/kWh) | System COP (hourly range) |
| --------- | ------------ | ---- | ------------- | -------------- | --------------- | -------------------------------- | ------------------------- |
| hot-dry   | 53.5         | 1.38 | 35.1          | 46.8           | 11.7            | 0.90 / 1.20                      | 3.9 (3.1–5.5)             |
| hot-humid | 53.8         | 1.38 | 26.7          | 35.6           | 8.9             | 0.69 / 0.91                      | 3.8 (3.3–4.8)             |
| shoulder  | 50.6         | 1.30 | 18.2          | 24.3           | 6.1             | 0.47 / 0.62                      | 5.4 (4.7–6.0)             |
| mild      | 48.6         | 1.24 | 15.9          | 21.2           | 5.3             | 0.41 / 0.54                      | 7.1 (5.3–11.8)            |
| cold      | 45.5         | 1.17 | 9.5           | 12.6           | 3.2             | 0.24 / 0.32                      | 14.0 (13.8–14.2)          |

Cooler days have a higher system COP because of free cooling.

### 4.3 Sensitivity (synthetic days)

One assumption changed at a time; % change vs base, mean over the 5 days [range]. *Fixed* = base schedule under the new assumption (physics only); *re-opt.* = schedule re-optimized.

![](../Sim_figs/sensitivity.png)

| Assumption | Energy: fixed → re-opt. | Water consumed: fixed → re-opt. |
| --- | --- | --- |
| Tower fan always 100% | +0.3 → 0.0 | +13 [+9, +17] → +16 [+6, +29] |
| Chiller COP −10% / +10% | +1.1 / −0.9 → +0.9 / −0.8 | +1 / −1 → +3 [0, +8] / −5 [−11, 0] |
| GPU node / GPU 1.3 / 1.7 (base 1.5) | −8 / +8 → −8 / +8 | −8 / +9 → −12 / +14 |
| Same, plant as designed | −8 / +8 → −8 / +8 | −8 / +9 → −26 / +21 |
| Cycles of concentration 3 / 6 (withdrawal) | 0 → 0 | +13 / −10 → +10 / −10 |

- **Fan control is the largest unknown for water:** +13% from physics alone (colder water, more evaporation), +16% after the operator responds. Energy changes ≤ 1% (fan assumed at 1% of capacity at full speed).
- **COP:** physics changes water ~1%; most of the change (up to 11%) is the operator moving heat between the wet and dry plants.
- **GPU-node overhead** (host CPUs, memory, fans per GPU) is the largest IT-side unknown: ±8% energy, −26% to +21% water.
- **Fixed schedules can be infeasible:** with COP −10%, a full-speed fan, GPU node 1.7, network 10% or hall fans +30%, the base schedule breaks the power limit for 1–19 h. Only re-optimized schedules are feasible plans.
- IT-overhead cases resize the plant to the assumed load, except the "plant as designed" rows. Smaller effects: pump pressure ∝ flow² (−1% energy), minimum flow 40% (+1% water), network/storage 5–10% (−2/+3%), hall fans ±30% (±1%). W3 vs W0 on the same schedule: −9% to +4%.

### 4.4 Power vs water

Jobs fixed, only the cooling split changes. Less tower water means more electricity. Raising the water value from $0 to $50/m³ cuts tower water by 61% on hot days, 52% on the shoulder day and 38% on the mild day (the cold day already uses the minimum). Each m³ saved costs ~85 kWh (hot days) and ~60 kWh (shoulder, mild).

![](../Sim_figs/frontier.png)

### 4.5 Simple vs detailed models

One model at a time is simplified, keeping the other two detailed (e.g., P1-W0-C3 vs P3-W0-C3).

- **C1** (constant COP) predicts 5–21% too much energy and 13–218% too much water, worst on cold and mild days, because it sees no free cooling.
- **W1** (heat only) is −23% to +20% on water; **W3** is within −9% to +4% of W0. **P1** (linear) predicts 2–3% too much energy.
- **Re-scored with the reference models**, feasible schedules cost at most 5.6% more (C1; P1 0.7%, W1–W3 ≤ 0.3%). **P2** predicts too little power, so its schedules are infeasible: they break the power limit (3–4 h on hot days) or the cooling capacity (3–5 h on cooler days).

![](../Sim_figs/hot-dry_models.png)

### 4.6 Real inputs (NYC, May 13–17 2024) and sweep

Real weather (Open-Meteo), NYISO prices and workload shapes from Azure LLM (inference) and Bitbrains (CPU web) traces (`--real`), then a sweep over price adder (0–0.24 \$/kWh) × installed tower share (25 / 50 / 75%), all 36 combinations (`Sim_figs/test/`). All checks pass.

- **Same directions as the synthetic days, smaller in mild May weather:** full-speed fan +2–12% water; COP ±10% changes water by ≤ 2.5%; saving 1 m³ costs ~60 kWh.
- **More installed tower capacity:** less energy (256 → 250 MWh over 5 days) and more water (0–27 → 170–176 m³). Higher electricity prices push more heat to the tower.

![](../Sim_figs/test/sweep.png)

**Feasibility and decision quality**, one layer simplified at a time (75 scenario-days). Regret = extra cost of the schedule scored with P3-W0-C3, feasible schedules only. *Re-pick*: the reference keeps the schedule and wet/dry split but re-chooses the free-cooling mode; *kept*: the model's own free-cooling mode is kept too (complete decisions). Feasibility is the same under both.

| Model    | No plan found | Infeasible under reference | Regret median / max (%), re-pick | Regret median / max (%), kept |
| -------- | ------------- | -------------------------- | -------------------------------- | ----------------------------- |
| P1-W0-C3 | 0/75          | 0/75                       | 0.3 / 1.2                        | 0.3 / 1.2                     |
| P2-W0-C3 | 0/75          | **45/75**                  | 0.1 / 0.2                        | 0.1 / 0.2                     |
| P3-W1-C3 | 0/75          | 0/75                       | 0.0 / 0.1                        | 0.0 / 0.2                     |
| P3-W3-C3 | 0/75          | 0/75                       | 0.0 / 0.1                        | 0.0 / 0.1                     |
| P3-W0-C1 | **5/75**      | 0/70                       | 1.6 / **13.7**                   | 1.7 / **13.7**                |
| P3-W0-C2 | 0/75          | 0/75                       | 0.0 / 2.1                        | 0.1 / 2.1                     |

All 36 combinations: `Sim_figs/test/sweep_by_combo.csv`. Every P2 combination breaks limits (35–59/75); P1 with C1 finds no plan in 20/75 (5/75 with P2 or P3). The hourly free-cooling choice now also respects the facility power limit (it used to be checked only after the choice); re-running all experiments with this fix changed no schedule, feasibility count or regret.

![](../Sim_figs/feasibility_regret.png)

- **Two failure modes:** P2 underpredicts power, so its plans break the limits (false feasibility; its low regret covers only its few feasible plans). C1 overpredicts cooling power at 25% tower capacity and finds no plan (false infeasibility): 5/75 in this table, and 120 combo-days on 20 scenario-days across all C1 combinations. The reference finds a plan on all of them.

NYC inputs, one day of operation (May 14), hourly PUE/WUE and the power–water trade-off:

![](../Sim_figs/test/inputs.png)
![](../Sim_figs/test/2024-05-14_operation.png)
![](../Sim_figs/test/pue_wue_timeseries.png)
![](../Sim_figs/test/frontier.png)

---

### 4.7 What the optimization reveals

For hourly electricity price $c_{e,t}$ ($/kWh), effective water price $c_w$ ($/m³ consumed), facility power in kW and on-site consumption rate in L/h, the modeled objective is

$$\min_{x,s,h}\sum_t\left[c_{e,t}P_t^{fac}+\frac{c_w}{1000}W_t^{cons}\right]\Delta t.$$

The choices must meet job completion and deadlines, computing and cooling capacity, and the facility-power limit. $x$ schedules workload, $s$ is the wet heat share, and $h$ is the wet economizer mode. Tower-only has $s=1$. The optimizer uses on-site water costs; off-site water is accounted for separately.

**Economic break-even.** If a feasible wet-to-dry shift saves $\Delta V>0$ m³ on site and adds $\Delta E>0$ kWh at electricity price $c_e$, the shift lowers cost when $c_w>c_e\Delta E/\Delta V$. With varying prices, use the change in electricity cost divided by water saved. At $0.10/kWh, 60–85 kWh/m³ corresponds to $6–8.50/m³. The effective water price includes the assumed scarcity value, not only utility charges.

**Total-water break-even.** With average-attributed off-site intensity $\omega$ L/kWh, the shift reduces attributed total consumption if $\omega<1000\Delta V/\Delta E$. The same relationship applies to withdrawal using withdrawal quantities and intensity. An average attribution is not the marginal response of generators.

**Marginal workload cost.** With fixed weather and mode, above minimum-flow thresholds, C2 facility power and active, unclipped W3 consumption are affine in IT power. The marginal hourly cost per extra kWh of IT electricity is

$$MC_t=c_{e,t}\frac{\partial P_t^{fac}}{\partial P_t^{IT}}+\frac{c_w}{1000}\frac{\partial W_t^{cons}}{\partial P_t^{IT}}.$$

Flexible work tends to favor lower marginal-cost hours, subject to deadlines and limits. Workload-to-power slopes, mode changes, clipping, minimum flows and C3 staging can change the ranking. Similar rankings across models could help explain low tower-only scheduling regret; this is a hypothesis, not a tested conclusion.

**Hourly separation.** If cooling has no inter-hour constraints, for each hour and IT load define

$$F_t(P^{IT})=\min_{s,h\;\mathrm{feasible}}\left[c_{e,t}P^{fac}+\frac{c_w}{1000}W^{cons}\right].$$

The scheduler then minimizes $\sum_t F_t(P_t^{IT}(x))\Delta t$, subject to workload constraints. Hourly feasibility includes cooling and facility-power limits. This separation becomes more complicated with thermal storage, switching costs or other inter-hour cooling dependencies.

---

## 5. Limitations

- All results are model-based. The checks show internal consistency, not accuracy: no metered data-center cooling power or water has been used.
- The NYC runs use real weather, prices and workload shapes, but this is a robustness test, not validation of the cooling or water models.
- Equipment parameters (COP curves, tower design, fan power, pump pressures, minimum flow) are EnergyPlus-style curves and typical values, not a specific plant.

## 6. Literature and next steps

- **Electricity-related off-site water and emissions:** first estimate (NYISO fuel mix, unverified factors) in *Electricity-Related Off-site Water Use and Emissions.md*. The water dataset from Ren ([arXiv:2405.17469](https://arxiv.org/abs/2405.17469)) is still the first choice for better factors.
- [Karimi et al. 2022](https://doi.org/10.1016/j.resconrec.2022.106194), [2025](https://doi.org/10.1016/j.applthermaleng.2025.126802): energy vs water for air- and water-cooled data centers in Phoenix. Same trade-off as §4.4: less water on site means more electricity, and so more water at the power plant (Phoenix example, to check: ~22% saved vs baseline; water-cooled saves ~29% on-site water).
- Use more realistic job arrivals and electricity prices.
- Check the COP and tower curves against data; so far they come from the [EnergyPlus chiller](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/14.3-chillers.html) and [tower](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/16.1-cooling-towers-and-evaporative-fluid-coolers.html) equations.
- Simple models change daily totals little, but they can change feasibility and hourly decisions (P2, C1).

---

## Appendix: implementation details (`cooling_sim.py`)

**Heat and power accounting** (kW; assumptions, not measurements):
1. IT power plus losses: $Q^{elec}=P^{IT}(1+\ell^{PDU})(1+\ell^{UPS})$, with $\ell^{PDU}=0.02$, $\ell^{UPS}=0.03$. Transformer losses (1.5%) are outdoors and not cooled.
2. Hall fans: $P^{hall\ fan}=Q^{elec}\,\Delta p_a/(\rho_a c_{p,a}\Delta T_a\eta_a)$ = 4.25% of $Q^{elec}$ (400 Pa, air $\Delta T$ 12 K, efficiency 0.65); all of it heats the hall.
3. Pumps: shaft power $\dot V\Delta p/\eta_h$ heats the water ($\eta_h=0.70$); electricity = shaft / $\eta_m$ ($\eta_m=0.93$). Pressure rise: 200 kPa (chilled water), 150 kPa (tower water).
4. Plant heat: $Q^{plant}=Q^{elec}+P^{hall\ fan}+$ chilled-water pump heat. Tower heat: $Q^{rej}=Q^{wet}+P^{ch,wet}+$ tower-water pump heat.
5. Water loops: chilled-water supply 12 °C, rise ≤ 6 K; tower range ≤ 5 K; flow follows heat but never below 30% of design.

**Free cooling and chillers** (path $i$ = wet or dry):
- Free-cooled share: wet $\phi=\mathrm{clip}\big((12+\Delta T^{chw}-(T^{cw}+1.5))/\Delta T^{chw},0,1\big)$, with tower water $T^{cw}=T^{wb}+4$ (C2) or from the Braun tower (C3). Dry (C3): $\mathrm{clip}\big((12+\Delta T^{chw}-(T^{db}+5))/\Delta T^{chw},0,1\big)$, coil fans 2% of the free-cooled heat.
- Tower target: max($T^{wb}$+4, 18) °C with the chiller only; max($T^{wb}$+4, 10.5) °C in free-cooling hours (no colder than full free cooling needs). The wet HX runs only if it lowers the hour's electricity + water cost.
- Chiller power: $P_i^{ch}=Q_i^{chiller}/COP_i$ (C1–C2); C3 stages 4 equal chillers ($n_i=\lceil Q_i^{chiller}/K_i\rceil$, part load $PLR_i\ge0.25$) and applies $P_i^{ch}=n_iK_i(a+b\,PLR_i+c\,PLR_i^2)/COP_i$, $(a,b,c)=(0.0637,0.5849,0.3528)$.
- COP: C1 constant (6.1 wet, 2.9 dry). C2–C3: $COP_{ref}\cdot\frac{T_e/(T_c-T_e)}{T_{e,ref}/(T_{c,ref}-T_{e,ref})}$ (K), $T_e=10$ °C ($T_{e,ref}=4.7$). Wet: $T_c=\max(T^{cw}+\Delta T^{cw}+2,\,25)$, $T_{c,ref}=37$ °C. Dry: $T_c=\max(T^{db}+12,\,25)$, $T_{c,ref}=47$ °C. Same part-load curve as EnergyPlus; the Carnot ratio replaces its temperature curve; capacity is fixed.

**Same-hour feedback.** Pump flow carries the pump's own heat: 4 fixed-point passes per loop. Chiller power sets tower heat; tower water, free-cooled share and condenser $\Delta T$ set COP: 4 passes (C3). Convergence checks: flow change < 1e-6, temperature and share < 0.05 K.

**Braun table.** Evaporation per kWh, fan airflow and leaving water on load fraction (0.05–1) × $T^{db}$ (−4 to 46 °C, 2 K steps) × $T^{wb}$ (−6 to 32 °C, 1 K steps), trilinear interpolation; one table per tower target (18 °C and 10.5 °C floors).

**Assumption sources.**

| Parameter | Value | Source |
| --- | --- | --- |
| Server and GPU power curves | P1–P3 fits | SPECpower; GPU LLM benchmark (§1) |
| Rated COP (wet / dry) | 6.1 / 2.9 | Typical AHRI ratings |
| Part-load curve EIR(PLR) | EnergyPlus form | EnergyPlus-style coefficients |
| Tower model | Braun e-NTU, L/G 1.25, approach 4 K, range 5 K | Braun et al. (1989); design values estimated |
| W1–W3 | USGS fits | USGS thermoelectric towers (§2) |
| GPU-node / GPU power | 1.5 | Estimate |
| Network + storage | 7% of IT | Estimate |
| PDU / UPS / transformer losses | 2 / 3 / 1.5% | Estimate (typical) |
| Pump pressure (CHW / CW); efficiency | 200 / 150 kPa; hydraulic 0.70, motor 0.93 | Estimate (typical) |
| Hall fans | 400 Pa, efficiency 0.65 (4.25% of IT heat) | Estimate |
| Tower fan at full airflow | 1% of tower capacity | Estimate |
| Minimum flow; cycles of concentration | 30%; 4 | Estimate |
| CHW supply; min condenser water; HX approach | 12 °C; 18 °C; 1.5 K | Estimate (typical) |
| Plant size; facility limit | 1.2 × peak heat, 50% wet; 2.55 MW | Scenario choice |
| Water prices, scarcity value | 2 / 2.5 / 10 \$/m³ | Scenario choice |

**Checks.** Heat, circulation, water and power accounting close; $\Delta T$ and flows stay in range; water use stays within 0.5–2.5 L/kWh rejected; same-hour passes converge. They do not validate predictions against measurements. Pump-motor losses go to plant-room air, outside the cooled boundary.
