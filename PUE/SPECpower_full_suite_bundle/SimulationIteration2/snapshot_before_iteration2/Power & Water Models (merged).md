# Workload → IT power → heat → cooling power → water

(Note: the power and water models were discussed with Deep; the cooling model and the simulation are first experiments from Thursday evening.)

Three steps of mappings so far (hourly):
$$
\underbrace{x \xrightarrow{\text{P1–P3}} P^{IT}}_{\text{IT power (§1)}}
\;\Rightarrow\;
\underbrace{Q^{plant},\,s,\,T \xrightarrow{\text{C1–C3}} P^{cool},\ Q^{rej}}_{\text{cooling (§3)}}
\;\Rightarrow\;
\underbrace{Q^{rej},\,T \xrightarrow{\text{W1–W3}} W^{cons} \rightarrow W^{wd},\,W^{dis}}_{\text{water (§2)}}
$$
- $x=(x^{CPU},\,x^{inf},\,g^{train})$: CPU load and GPU-inference load (0–1); GPU training on/off (0/1).
- $P^{IT}$: IT power (kW): servers, GPU nodes, network and storage.
- $Q^{plant}=P^{IT}(1+\ell^{PDU})(1+\ell^{UPS})$: heat to the cooling plant (kW).
- $s$: share of $Q^{plant}$ sent to the wet plant (chiller + cooling tower): $Q^{wet}=sQ^{plant}$, $Q^{dry}=(1-s)Q^{plant}$ (air-cooled, no water).
- $T=(T^{db},T^{wb})$: outdoor dry-bulb and wet-bulb temperature (hourly inputs). Cooling: wet plant uses $T^{wb}$, dry plant uses $T^{db}$ (C2–C3; C1 uses neither). Water: W2–W3 use both; W1 uses neither.
- Plant temperatures are fixed parameters: chilled-water supply 12 °C, $\Delta T^{chw}=6$ °C, $\Delta T^{cw}=5$ °C, tower approach 4 °C.
- $P^{cool}=P^{ch}+P^{pump}+P^{fan}$: cooling power (kW): chillers, pumps, fans.
- $Q^{rej}=Q^{wet}+P^{ch,wet}$: heat the tower rejects (its load + its chiller's power).
- $W^{cons}$: water consumed (evaporation; drift neglected). $W^{wd}=W^{cons}\frac{C}{C-1}$: withdrawal. $W^{dis}=\frac{W^{cons}}{C-1}$: discharge. $C=4$ cycles of concentration. All in L/h.
- $\dot V^{chw}=Q^{plant}/\rho c_p\Delta T^{chw}$, $\dot V^{cw}=Q^{rej}/\rho c_p\Delta T^{cw}$: circulating water (chilled-water and condenser-water loops). Reused, not lost; only sets $P^{pump}$.

Total data-center power = $P^{IT}+P^{cool}$ + electrical losses + fixed loads (lights, offices, etc.).

Error = WAPE = total absolute error / total real value (%). 

**In short:**
- Power: P3 is the best (~1.5% error). For a new GPU job, also use activity data (P4).
- Water: W3 (heat × weather) is the best (~2% error).
- Cooling power: we need the cooling type and its efficiency curves, which change with temperature and load.
- Simulation: the cooling model matters most. Saving 1 m³ of tower water costs ~70–100 kWh of electricity.

---

## 1. Workload → IT power

### 1.1 Models

One model per device (CPU server or GPU). The input is the workload $x$ (0–1):
- CPU: work done / max work done (SPECpower).
- GPU: MFU / max MFU. MFU = share of the GPU's max compute that is really used (LLM training data).
	- A GPU can be "busy" 100% of the time with a low MFU.

| Model                   | Form                                                                          | Slope $dP/dx$                                                 |
| ----------------------- | ----------------------------------------------------------------------------- | ------------------------------------------------------------- |
| P1: Line                | $P=\alpha+\beta x$                                                            | $\beta$                                                       |
| P2: Curve               | $P=\alpha+\beta x+\kappa x^2$                                                 | $\beta+2\kappa x$                                             |
| P3: Jump at 10% + curve | $P=\alpha+\beta_0\min(x,0.1)+\beta_1(x-0.1)_++\kappa(x-0.1)_+^2$              | $\beta_0$ if $x\le0.1$; $\ \beta_1+2\kappa(x-0.1)$ if $x>0.1$ |
| P4: P3 + activity       | P3 $+\,\gamma_m\,memory+\gamma_f\,fp32$ <br>(optionally $+\,\gamma_u\,util$) | same as P3                                                    |

### 1.2 Data

- [SPECpower](https://www.spec.org/power_ssj2008/results/): 923 CPU server results (754 hardware types). We predict held-out load levels.
- [gpu_power_benchmark](https://github.com/dos-group/gpu_power_benchmark): 6 GPUs, 7 LLMs. We predict a new batch size and a new job (LLM).

### 1.3 Results

Power vs load, slope $dP/dx$, and error on held-out data (CPU first, then GPU):

![](Power_Models_figs/cpu_specpower.png)
![](Power_Models_figs/gpu_benchmark.png)

Time series (A100, one job not used in the fit, power every ~2 s). All models follow the batch-size steps. On this job P3 is best (5.6%) and P4 is worse (7.3%), but P4 is better on average over all GPUs and jobs (table below). There is no CPU time series: SPECpower only gives the average power per load level.

![](Power_Models_figs/power_timeseries.png)

| Error (%)            | P1   | P2   | P3      | P4      |
| -------------------- | ---- | ---- | ------- | ------- |
| CPU, new load levels | 4.2  | 3.0  | **1.6** | –       |
| GPU, new batch size  | 2.7  | 1.6  | **1.5** | –       |
| GPU, new job         | 13.6 | 12.0 | 11.5    | **6.2** |

- P3 is the best. Most of the gain comes from the jump between 0% and 10% load (when the device leaves idle).
- CPU: power grows faster at high load. GPU: big jump at the first batch, then power grows more slowly.
- Fit one model per device. One shared model for new hardware is much worse (CPU 7–9%, GPU 10–16%).
- Temperature did not help (it barely changes in these data).

---

## 2. IT heat → water

All IT power becomes heat: $Q^{IT}\approx P^{IT}$. A part $f_w$ of this heat goes to water. Two kinds of water:
- Water that moves in a closed loop (not lost): $\dot V=Q_w/(\rho c_p\Delta T)$.
- Water that is used up (evaporated in the cooling tower): ~1.5 L per kWh of heat if all the heat leaves by evaporation. The tower also needs extra water to replace what it drains.

### 2.1 Models

For a cooling device, the "workload" is the heat it removes ($Q$). $W$ can be the water needed, evaporated, discharged, or recycled; the same model family is used for each.

| Model                    | Form                                                                                                 | Sensitivity $dW/dQ$                                           |
| ------------------------ | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| W0: Thermo. baseline     | e.g., $W=3600\,Q/h_{evap}(T)$                                                                        | Set by the physics equation used                              |
| W1: Heat only            | $W=\alpha+\beta Q$                                                                                   | Constant: $\beta$                                             |
| W2: Additive weather     | $W=\alpha+\beta Q+\gamma T_{wb}+\delta T_{db}$                                                       | Constant: $\beta$                                             |
| W3: Weather interactions | $W=\alpha+\beta Q+\gamma T_{wb}+\delta T_{db}+\beta_{wb}(Q\times T_{wb})+\beta_{db}(Q\times T_{db})$ | Changes with weather: $\beta+\beta_{wb}T_{wb}+\beta_{db}T_{db}$ |

- $T_{wb}, T_{db}$ = wet-bulb and dry-bulb temperature. If a dataset has outdoor temperature and humidity instead, the same forms are used with those (e.g., $W=\alpha+\beta Q+\gamma T_{out}+\delta RH$).
- Temperatures in the interactions are centered, $Q\times(T-\bar T)$, so $\beta$ is the slope at the average weather $\bar T$ (not at $T=0$).
- These are not WUE models. WUE is a summary (KPI) of the whole site, i.e., of all its water models, cooling setup, and operation.
- §2.2 uses no lags, because many datasets have no time stamp (e.g., [A Dataset for Research on Water Sustainability](https://arxiv.org/abs/2405.17469)). §2.3 adds last month's water.

### 2.2 Results without lags (USGS)

[USGS data](https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4): monthly data for thermoelectric power plants with cooling towers (water withdrawal and consumption, generation, heat, cooling type, dry- and wet-bulb temperatures).

- Target: water consumption. It is a USGS estimate from a detailed heat-budget model, not a meter reading.
- Two tests: unseen plants (new locations) and future years 2018–20 (new time).

**Fit, and water vs heat.** W3 is almost on the diagonal. USGS likely used a model of a similar form, which explains the very close fit.

![](Water_Models_figs/water_fit.png)

**Bias and $dW/dQ$ vs wet-bulb temperature.** W3 has a small bias at all temperatures (within ~±5%), and its $dW/dQ$ follows the trend of the USGS water per unit of heat ($W/Q$) as the weather changes. W1 and W2 cannot do this: their $dW/dQ$ is constant.

![](Water_Models_figs/water_bias_dWdQ.png)

**Time series** (one plant per test). W3 fits almost perfectly without any past water data.

![](Water_Models_figs/water_timeseries.png)

| Model               | WAPE % unseen plants | WAPE % future years (2018–20) | R²        |
| ------------------- | -------------------- | ----------------------------- | --------- |
| W0: Thermo. eq.     | 29–30                | 31–32                         | 0.85–0.89 |
| W1: Q               | 12.5                 | 12.9                          | 0.97–0.98 |
| W2: Q + DB + WB     | 17.4                 | 13.2                          | 0.97–0.98 |
| W3: Q × DB + Q × WB | **1.8**              | **1.9**                       | **0.999** |

### 2.3 Results with lags (one plant at a time)

Same data, but each plant is fit on its own time series, with last month's water as an extra input. Train 2008–17, test 2018–20 (36 months).

**Fit, and water vs heat.** W2 and W3 both fit very well.

![](Water_Models_figs/water_lag_fit.png)

**Bias and $dW/dQ$ vs wet-bulb temperature.** Again, only W3's $dW/dQ$ follows the change with weather.

![](Water_Models_figs/water_lag_bias_dWdQ.png)

**Time series** (gray = test period):

![](Water_Models_figs/water_lag_timeseries.png)

| Plant | Model    | R²    | MAE (L/h) | WAPE (%) | Bias (L/h) | Lag coef. |
| ----- | -------- | ----- | --------- | -------- | ---------- | --------- |
| 55226 | W1 + lag | 0.808 | 54,632    | 9.33     | 38,152     | 0.149     |
| 55226 | W2 + lag | 0.982 | 16,364    | 2.80     | 2,844      | 0.008     |
| 55226 | W3 + lag | 0.998 | 5,082     | **0.87** | -1,077     | -0.005    |
| 56400 | W1 + lag | 0.983 | 2,847     | 1.73     | 941        | 0.090     |
| 56400 | W2 + lag | 1.000 | 620       | 0.38     | -212       | 0.002     |
| 56400 | W3 + lag | 1.000 | 292       | **0.18** | -3         | 0.002     |

W3 is again the best. With weather in the model (W2, W3), the lag coefficient is ~0: last month's water adds almost nothing.

---

## 3. Heat → cooling power

$$P^{cool}=\underbrace{Q_{cool}/COP}_{chiller}+\underbrace{\dot V_w\Delta p/\eta}_{pumps}+\underbrace{\dot V_a\Delta p_a/\eta}_{fans}$$

- COP = heat removed / electricity used by the chiller. It is not constant: it changes with temperature and with how loaded the chiller is.
- From the water used we can go back to the chiller power, but we need more data (how much the tower drains, and how much heat leaves by evaporation).
- Example: 100 kW of heat, COP 5, loop ΔT 5 °C, pump pressure 100 kPa → chiller 20 kW + pump 0.7 kW + fans. The tower removes 120 kW → ~180 L/h of water.

Key point: the water volume alone does not give the cooling power. We need the cooling type and its curves.

---

## 4. First simulations

### 4.1 Setup

A made-up data center (~2 MW peak IT), one day, operated at the lowest cost. It is not a prediction for a real site: the inputs are simple made-up curves.

- IT: CPUs and GPUs (models from §1). Jobs: web and inference run right away; batch jobs can wait up to 12 h; training can pause up to 4 h.
- Cooling: wet (water-cooled chiller + cooling tower, uses water) and dry (air-cooled chiller, no water), each with half of the cooling capacity (total = 1.2 × peak heat). Both can cool without the chiller when the air is cool enough ("free cooling").
- Each hour we choose when to run the jobs that can wait and how much heat goes to the tower. Cost = electricity + water, with water also valued at $10/m³ for scarcity. Max facility power: 2.55 MW.
- Models: power P1–P3, water W1–W3, cooling C1 (constant COP), C2 (+ weather), C3 (+ load level and free cooling). 27 combinations. Reference = P3-W3-C3.

![](Sim_figs/inputs.png)

### 4.2 Reference results (P3-W3-C3)

**Hot and dry day:** jobs move to the hours with cheap electricity. Training pauses in the evening (the most expensive hours), batch jobs move to the cheap midday hours, and the site runs at max power at midday. The tower takes more heat when electricity is expensive; air cooling takes more at night.

![](Sim_figs/hot-dry_operation.png)

**PUE and WUE by hour:** PUE (total power / IT power) is highest at midday, the hottest hours. WUE (water used / IT energy) peaks at 17–20 h, when electricity is most expensive and more heat goes to the tower.

![](Sim_figs/pue_wue_timeseries.png)

| Day           | Energy (MWh) | PUE  | Water (m³) | WUE (L/kWh) |
| ------------- | ------------ | ---- | ---------- | ----------- |
| Hot and dry   | 52.8         | 1.36 | 31.7       | 0.81        |
| Hot and humid | 53.3         | 1.37 | 25.0       | 0.64        |
| Mild          | 47.7         | 1.22 | 17.5       | 0.45        |

### 4.3 Power vs water

Jobs fixed, only the cooling split changes. Less tower water means more electricity. Raising the water value from $0 to $50/m³ cuts tower water by ~60% on all three days. Each m³ saved costs ~98 / 83 / 72 kWh (hot and dry / hot and humid / mild).

![](Sim_figs/frontier.png)

### 4.4 Simple vs detailed models

One model at a time is changed to its simple version, keeping the other two detailed (e.g., P1-W3-C3 vs P3-W3-C3). Each combination plans its own schedule. "Too much" / "too little" = its predicted total vs the reference P3-W3-C3.

- C1 (constant COP) predicts 5–15% too much energy and 11–89% too much water. The error is largest on the mild day, because C1 does not see free cooling.
- W1 (water from heat only, no weather) predicts 7–18% too little water on hot days. The tower looks cheaper, so W1 sends more heat to it.
- P1 (linear) predicts 2–3% too much energy.
- When each schedule is re-checked with the reference models, the total cost is at most 3% higher:
	- P2 predicts too little power, so its schedule breaks the limits: it goes over the max power (4–5 h on hot days) or the cooling capacity (5 h on the mild day).
	- All other schedules stay within the limits.

![](Sim_figs/hot-dry_models.png)

---

## 5. Literature and next steps


- Scope 2 water (water used to generate the electricity): the water dataset from Ren is my first choice ([arXiv:2405.17469](https://arxiv.org/abs/2405.17469)).
- [Karimi et al. 2022](https://doi.org/10.1016/j.resconrec.2022.106194), [2025](https://doi.org/10.1016/j.applthermaleng.2025.126802): energy vs water for air-cooled and water-cooled data centers in a hot-arid climate (Phoenix). Same trade-off as my frontier (§4.3): less water on site means more electricity, and so more water at the power plant.
	- Phoenix example: saves ~22% vs baseline; water-cooled saves ~29% water on site. (to check)

- Use more realistic inputs for job arrivals and electricity prices.
- Get data to check the COP curves. So far they come only from the [EnergyPlus chiller](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/14.3-chillers.html) and [tower](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/16.1-cooling-towers-and-evaporative-fluid-coolers.html) equations.
- The simple models change the daily totals little, but they still change the schedule and the hour-by-hour decisions (e.g., P2 breaking the limits).
