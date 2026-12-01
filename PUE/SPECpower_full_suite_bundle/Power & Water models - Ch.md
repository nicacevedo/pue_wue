# Workload, IT energy, heat, water, and cooling electricity

**Objective:** Map **workload $q$ $\rightarrow$ IT electrical power/energy (per device or server) $\rightarrow$ IT heat $\rightarrow$ circulating-water flow and/or water losses $\rightarrow$ cooling-system electrical power (per cooling technology)**. Scope 2 electricity-related emissions are a later extension; the present scope is on-site IT and cooling demand.

**Boundaries:** $P$ and $Q$ are electrical and thermal *rates* (kW), respectively; integrating power over time gives energy (kWh). Almost all IT electrical power becomes heat within the facility, so $Q^{IT}\simeq P^{IT}$ at a consistent boundary, but **not all heat necessarily enters water**. Water circulation, evaporation, makeup, and discharge are different physical quantities.

## 1. Power models: Workload $\rightarrow$ IT power (no lag)

The device has a "workload" $q$ and we map it to electrical power $P$. Workload can mean different things (e.g., normalized throughput, achieved FLOPs, or memory activity), so the aim is to fit one model per device (or an aggregated server).
- Workload and utilization are not necessarily equivalent. Here $q$ denotes the chosen load metric; separate utilization/activity inputs can also be used.

We also check the load sensitivity $dP/dq$; its shape can vary by device.

$P^{IT}(t)=\sum_{s}P_s(t)$, with $E^{IT}=\int P^{IT}(t)\,dt$. A server may be modeled as $P_s=P_{CPU}+P_{GPU}+P_{memory}+P_{disk}+P_{network}+P_{other}$ **only when these are disjoint component powers**. SPECpower is a *whole-server* measurement; do not add it again to component-level estimates.

| Data                            | $q$ (workload meaning)                                       | Utilization / additional inputs                                                                                                                     |
| ------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| CPU server (SPECpower)          | throughput (ssj_ops) / max throughput, in steps of 10% (0-1) | none available                                                                                                                              |
| GPU (LLM training)              | MFU / max MFU on that device (achieved FLOPs normalized)     | GPU busy-time fraction; memory busy-time fraction; FP32/FP16 precision mix. |
| Memory, disk, network (not yet) | e.g., bandwidth used / max bandwidth                         | busy time                                                                                                                                   |

- A GPU can report 100% utilization at low MFU: load and activity can be distinct inputs to the same device model.

| Models                                    | Form                                                                               | Sensitivity ($dP/dq$)                                  |
| ----------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------ |
| 1: Linear                                 | $P=\alpha+\beta q$                                                                 | Constant: $dP/dq=\beta$                                |
| 2: Curvature                              | $P=\alpha+\beta q+\kappa q^2$                                                      | Linear in load: $dP/dq=\beta+2\kappa q$                |
| 3: Low-load (piece-wise) kink + curvature | $P=\alpha+\beta_0\min(q,0.1)+\beta_1(q-0.1)_++\kappa (q-0.1)_+^2$                  | $q\le0.1$: $\beta_0$<br>$\;q>0.1$: $\beta_1+2\kappa(q-0.1)$ |
| 4 (extra test): 3 + activity inputs       | Model 3 $+\gamma_m\,mem+\gamma_f\,fp32$ (optionally $+\gamma_u\,util$) | Same as 3                                              |

**Note:**
- M3 gives a piecewise-linear slope: the steep low-load segment captures the transition from idle to active, followed by curvature.
- Model 1 is the classic basic one $P=P_{idle}+(P_{max}-P_{idle})\,q$.
- Model 3 is the preferred load-only model in these experiments.
	- The $0$–$10\%$ segment captures the rapid rise from idle, and $\kappa$ captures the shape above it.
		- A near-full-load term $+\delta(q-0.9)_+^2$ did not consistently generalize ($+0.15$ pp CPU, $-0.05$ pp GPU).
	- Temperature can be added as $+\gamma(T-\bar T)$, where $\bar T$ is a reference temperature.

**Detail of data:**
- **CPU:** [SPECpower_ssj2008](https://www.spec.org/power_ssj2008/results/): 923 runs (754 hardware configurations) of single-node servers, each measured at 11 load levels. 
	- Fit per server on the 0, 10, 30, 50, 70, 90 and 100% loads
	- Predict 20/40/60/80% (interpolation) 
	- DEV/FINAL are different hardware groups (extrapolation).
- **GPU:** [gpu_power_benchmark](https://github.com/dos-group/gpu_power_benchmark): LLM training on 6 GPUs (RTX 4070, A100, GPU06, L4, L40, MI210), 3/7 LLMs jobs per GPU, batch sizes 1–128 and 392 sweeps. 
	- 2 tests:
		  - *Unseen batch size*: per sweep, leaving one batch size out
		  - *Unseen job*: one model per GPU (one LLM job/type out). a test of generalization across workloads
	- Slope error: $|\Delta P/\Delta q_{\text{meas}}-\Delta P/\Delta q_{\text{model}}|/(P_{max}-P_{idle})$.

**1. CPU: power, $dP/dq$, and held-out error**
Note: in panel B, only model 3 follows the measured slope: very steep $0\rightarrow10\%$, then rising with load. Model 1 misses the shape completely.

![](Workload_IT_Heat_Cooling_figs/cpu_specpower.png)

**2. GPU: power, $dP/dq$, unseen job**
Note: GPUs jump straight from idle to $27$–$91\%$ of $(P_{max}-P_{idle})$ at batch 1 (panel A). The models are fit on the active points only, and that step is a separate constant. Above that point, $dP/dq$ *decreases* with load (panel B). For a new job, the load shape alone is not enough: $mem$ and $fp32$ cut the error by about a third (panel C).
![](Workload_IT_Heat_Cooling_figs/gpu_benchmark.png)

#### Numerical results

(Values separated by a slash are DEV / FINAL)

| Data | Test                      | 1: Linear     | 2: Curvature  | 3: Kink + curv.   | 4: + mem + fp32 (+ util) |
| ---- | ------------------------- | ------------- | ------------- | ----------------- | ------------------------ |
| CPU  | Unseen loads, WAPE %      | 4.22 / 3.93   | 3.01 / 2.85   | **1.62 / 1.39**   | n/a                      |
| CPU  | Slope error               | 0.234 / 0.218 | 0.168 / 0.166 | **0.147 / 0.144** | n/a                      |
| GPU  | Unseen batch size, WAPE % | 2.65          | 1.61          | **1.53**          | n/a                      |
| GPU  | Unseen job (LLM), WAPE %  | 13.57         | 11.96         | 11.54             | 7.43 (**6.21**)          |

CPU numbers are medians over hardware groups. GPU numbers are medians (batch size) or means (job) over the 6 GPUs.

**Key points:**
- Models 1 $\rightarrow$ 2 $\rightarrow$ 3 each add one coefficient. Model 3 gives the best load-only errors for both device types; monotonicity can be enforced through coefficient constraints. Most of the gain comes from the kink at 10%.
- **Generalization:** fit per device. One pooled model for an unseen device does much worse:
  - CPU: about 7–9% WAPE, even when $P_{idle}$ and $P_{max}$ are known.
  - GPU: 10–16% median, up to about 60% on the MI210.
- **Temperature:** it didn't help on either dataset.
  - CPU: SPECpower's inlet temperature is a published minimum that varies only about $0.5^\circ$C per run. Adding it changed WAPE by $-0.03$ pp, and the fitted $\partial P/\partial T$ even flips sign.
  - GPU: die temperature *is* predictive (5.4% unseen-job WAPE), but power causes it, so it can't be used as an input.
  - A controlled ambient-temperature experiment is still needed to identify $\partial P/\partial T$.

## 2. IT heat $\rightarrow$ water flow (connector)

For a chosen cooling path, $Q_w=f_w Q^{IT}$ is the heat transferred to the water loop ($0\le f_w\le1$; other heat goes to air or other paths). The circulating flow follows the heat balance:

$$Q_w=\rho_w c_{p,w}\dot V_{circ}(T_{return}-T_{supply}),\qquad \dot V_{circ}=\frac{Q_w}{\rho_w c_{p,w}\Delta T}.$$

Use $\rho_w\approx1000$ kg/m³ and $c_{p,w}\approx4180$ J/(kg·K). Here $\dot V_{circ}$ is **recirculating** water (m³/s), not consumed water. For water-cooled chillers, the tower ultimately rejects $Q_{reject}\approx Q_{cool}+P_{chiller}$, so identify whether the water model uses IT heat, cooling load, or rejected heat.

## 3. Water models: Heat $\rightarrow$ water use (no lag)

Here the cooling device/technique has a heat-removal "workload" $Q$. What $Q$ represents (IT heat, cooling load, or tower heat rejection) depends on the system boundary. The response $W$ is a **water rate** (L/h in the tests below), not electrical watts.

- For example: $Q^{in}\rightarrow W^{makeup}$ / $W^{evap}$ / $W^{blowdown}$ / $W^{recycled}$, with separate calibrations for each meaning.

The same model family can be fitted to different water measures using heat and available weather inputs, but each output needs its own interpretation and calibration. 

| Model                   | Form                                                             | Sensitivity ($dW/dQ$)                                           |
| ----------------------- | ---------------------------------------------------------------- | --------------------------------------------------------------- |
| 1: Heat only            | $W=\alpha+\beta Q$                                               | Constant: $dW/dQ=\beta$                                         |
| 2: Additive weather     | $W=\alpha+\beta Q+\gamma T_{wb}+\delta T_{db}$                   | Constant: $dW/dQ=\beta$                                         |
| 3: Weather interactions | ... + $\beta_{wb} (Q\times T_{wb})+\beta_{db}(Q\times T_{d b })$ | Weather-dep.: $dW/dQ=\beta + \beta_{wb}T_{wb}+\beta_{db}T_{db}$ |
| 0: Thermo. baseline     | e.g., $W\simeq3600Q/h_{fg}(T)$                                      | This one depends on the thermo. eq. we use                      |
**Note:**
- Here, $T_{wb}, T_{db}$ are wet/dry bulb temperature. If we have $T_{out}, RH$, I use the same models, replacing them in the same form (e.g., $W=\alpha + \beta Q + \gamma T_{out}+ \delta RH$).
- In practice I try to use interactions of the form $Q\times(T - \bar{T})$ (e.g., minus average), so $\beta$ alone means the coefficient on that central level $\bar T$ instead of $T=0$.
- $W\simeq3600Q/h_{fg}$ gives approximately L/h of evaporation when $Q$ is in kW, $h_{fg}$ in kJ/kg, and the relevant heat is treated as latent. Actual tower makeup also includes blowdown/drift.
- WUE is an *aggregate KPI* (site water consumption divided by IT energy), not the underlying component model.
- Start without lags: some datasets lack time stamps (e.g., [A Dataset for Research on Water Sustainability](https://arxiv.org/abs/2405.17469)).

#### Performance on [USGS data](https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4)  
Thermoelectric power-plant observations include estimated water use, heat/electricity variables, cooling technology, and weather. **These test the water-model form, not validation on data-center water meters.** 

Note: 
- Target: USGS-estimated water consumption (derived from detailed thermodynamic calculations).
- Test splits: unseen plants (location generalization) and future years (temporal generalization).

**1. Prediction vs USGS estimates & heat vs water**
Note: Close fits may partly reflect the thermodynamic structure of USGS-derived estimates.
![](Workload_IT_Heat_Cooling_figs/water_fit.png)

**2. Residual bias vs wb-temperature & $dW/dQ$ vs wb-temperature**
Weather interactions better capture $dW/dQ$.
![](Workload_IT_Heat_Cooling_figs/water_sensitivity.png)

#### 3. Time series of each model
Two plants shown for the time-series illustration.
![](Workload_IT_Heat_Cooling_figs/water_series.png)
M3 fits very closely without past water measurements; this could reflect similarity to the USGS estimation procedure.

#### 4. Numerical results

| Test                   | Model               | N     | R²    | MAE (L/h)  | WAPE%  | Bias (L/h) |
| ---------------------- | ------------------- | ----- | ----- | ---------- | ------ | ---------- |
| Unseen plants      | Thermo: constant    | 23232 | 0.878 | 103650.643 | 30.377 | 103154.395 |
| Unseen plants      | Thermo: hfg(WB)     | 23232 | 0.889 | 99236.010  | 29.083 | 98681.266  |
| Unseen plants      | M1: Q               | 23232 | 0.977 | 42490.516  | 12.453 | -6770.376  |
| Unseen plants      | M2: Q + DB + WB     | 23232 | 0.980 | 59325.187  | 17.387 | -6197.171  |
| Unseen plants      | M3: Q × DB + Q × WB | 23232 | 0.999 | 6257.972   | 1.834  | -302.004   |
| Future years (2018–20) | Thermo: constant    | 20297 | 0.849 | 144858.555 | 32.417 | 143548.034 |
| Future years (2018–20) | Thermo: hfg(WB)     | 20297 | 0.863 | 138872.187 | 31.077 | 137493.600 |
| Future years (2018–20) | M1: Q               | 20297 | 0.967 | 57434.972  | 12.853 | 1337.329   |
| Future years (2018–20) | M2: Q + DB + WB     | 20297 | 0.974 | 58856.188  | 13.171 | 131.668    |
| Future years (2018–20) | M3: Q × DB + Q × WB | 20297 | 0.999 | 8346.880   | 1.868  | 425.718    |
M3 has the lowest errors in both splits and captures the weather-dependent $dW/dQ$. 
### 3.1 Lag-water models: Heat and previous water use $\rightarrow$ water use
The lagged comparison uses per-plant time series from the same dataset.
#### 1. Fitting (with lags)
M2 and M3 both fit well.
![](Workload_IT_Heat_Cooling_figs/water_lag_fit.png)

#### 2. Bias and sensitivity (with lags)
The interaction model better captures the variation in $dW/dQ$.
![](Workload_IT_Heat_Cooling_figs/water_lag_sensitivity.png)

#### 3. Time series (with lags)
![](Workload_IT_Heat_Cooling_figs/water_lag_series.png)

#### 4. Numerical comparison

| Plant | Model    | N_test | R²    | MAE (L/h) | WAPE (%) | Bias (L/h) | Lag coef. |
| ----- | -------- | ------ | ----- | --------- | -------- | ---------- | --------- |
| 55226 | M1 + lag | 36     | 0.808 | 54632.258 | 9.332    | 38152.183  | 0.149     |
| 55226 | M2 + lag | 36     | 0.982 | 16364.323 | 2.795    | 2843.659   | 0.008     |
| 55226 | M3 + lag | 36     | 0.998 | 5081.763  | 0.868    | -1077.239  | -0.005    |
| 56400 | M1 + lag | 36     | 0.983 | 2846.633  | 1.725    | 940.818    | 0.090     |
| 56400 | M2 + lag | 36     | 1.000 | 619.611   | 0.375    | -212.497   | 0.002     |
| 56400 | M3 + lag | 36     | 1.000 | 291.653   | 0.177    | -3.183     | 0.002     |
M3 remains the lowest-error model in these two plant-level tests.

## 4. Water/heat $\rightarrow$ cooling electricity (per technology)

For a data center cooling system:

$$P_{cooling}=P_{chiller}+P_{pumps}+P_{fans}+P_{aux}.$$

| Component | Electrical power model | Required inputs |
| --- | --- | --- |
| Chiller | $P_{chiller}=Q_{cool}/COP$ | Cooling load, operating COP |
| Water pumps | $P_{pump}=\dot V_w\Delta p/\eta_p$ | Circulating flow, pressure rise, total efficiency |
| Fans | $P_{fan}=\dot V_a\Delta p_a/\eta_f$ | Airflow, pressure rise, total efficiency |
| Auxiliary | $P_{aux}=f(\text{operating state})$ | Equipment specifications, controls |

Powers are in watts, flows in m³/s and pressure rises in Pa. These are component-level relations, not a single universal conversion from water consumed to electricity.

**Case A — circulating water flow known:** for chilled water, $Q_{cool}=\rho_w c_{p,w}\dot V_w(T_{return}-T_{supply})$, then $P_{chiller}=Q_{cool}/COP$. Pumping additionally needs $\Delta p$ and $\eta_p$.

**Case B — makeup/consumed water known:** for a cooling tower with negligible drift, $\dot V_{evap}\approx\dot V_{makeup}(1-1/CoC)$, where $CoC$ is cycles of concentration. Approximate rejected heat is $Q_{rejected}\approx\rho_w h_{fg}\dot V_{evap}/f_{latent}$ (e.g., $h_{fg}\approx2.43$ MJ/kg). For a tower rejecting heat from a water-cooled chiller, $P_{chiller}\approx Q_{rejected}/(COP+1)$; add tower fans and pumps. This inversion needs $CoC$, latent fraction, and equipment/operating conditions; it does **not** apply unchanged to direct evaporative cooling.

| Cooling technology | Appropriate electrical-power model |
| --- | --- |
| Water-cooled chillers | Chiller COP + water pumps + cooling-tower fans |
| Air-cooled chillers | Chiller COP + condenser fans + any pumps |
| Direct/indirect evaporative cooling | Air/heat/moisture balance + fans + water pumps |
| Water-side free cooling | Pumps + heat-rejection fans; no compressor when fully economizing |
| Direct liquid cooling | Liquid-loop pumps + downstream heat rejection; chiller if needed |

Use an *operating* $COP=f(T_{chilled},T_{condenser},PLR)$, where $PLR$ is part-load ratio; calibrate COP, pump/fan curves, and operating modes per technology/equipment. Water volume alone does not determine actual cooling electricity.

**Illustrative calculation (assumptions, not fitted results):** If $Q_{cool}=100$ kW, $\Delta T=5$ K, $COP=5$, $\Delta p=100$ kPa, and $\eta_p=0.70$, then $\dot V_{circ}\approx17.2$ m³/h, $P_{chiller}=20.0$ kW, and $P_{pump}\approx0.68$ kW. Hence **$P_{cooling}\approx20.68$ kW + fans/auxiliaries** (before any additional loop or rejection equipment).

## 5. Literature, interpretation, and next steps

- **Component models:** [EnergyPlus—chillers](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/14.3-chillers.html), [cooling towers](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/16.1-cooling-towers-and-evaporative-fluid-coolers.html), and [evaporative coolers](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/16.3-evaporative-coolers.html) model temperature/part-load dependence, fan power, and evaporation/blowdown separately; see also [US DOE cooling-tower water balances](https://www.energy.gov/sites/default/files/2013/10/f3/waterfs_coolingtowers.pdf).
- **Cooling-technology trade-offs:** [Karimi et al. (2022)](https://doi.org/10.1016/j.resconrec.2022.106194) compare water/energy use of two Phoenix-area data centers. [Karimi et al. (2025)](https://doi.org/10.1016/j.applthermaleng.2025.126802) model hourly cooling-system performance; their Phoenix scenarios report about **22%** energy/source-water savings for air-side economizing with air-cooled chillers and **29%** on-site-water savings with water-cooled chillers. These are *literature results*, not validation of the models above.
- **Outstanding:** measure or assume the air-vs-water heat fraction $f_w$ and loop $\Delta T$; identify activity vs normalized workload (particularly GPUs); fit technology-specific COP/fan/pump curves and validate against metered data-center cooling power. Add **Scope 2** accounting later.
