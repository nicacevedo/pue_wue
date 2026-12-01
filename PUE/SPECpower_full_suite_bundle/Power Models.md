## 3. Power Models: Load $\rightarrow$ Power (no lag)

Same idea as the water models: the device has a "workload" $q$ and we map it to power $P$. Here workload can mean different things (e.g., ratio of time being used for memory and normalized(FLOPS) ). Thus, I was aiming to fit one model per device (or even a server aggregated).
- We could separate the meaning of "workload" and "utilization". Imma use just $q$ for everything here, but do be discussed.

Another thing to check: how does $dP/dq$ behave and if we need to impose $dP/dq$ all the time, which does not seem to be the same either

| Data                            | $q$ (workload meaning)                                       | utilization sepparately                                                                                                                     |
| ------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| CPU server (SPECpower)          | throughput (ssj_ops) / max throughput, in steps of 10% (0-1) | none available                                                                                                                              |
| GPU (LLM training)              | MFU / max MFU on that device (achieved FLOPs normalized)     | Yes. a fraction of time the GPU is busy and for mem. (of the GPU) is fraction of time is read/written <br>- also a fp32 precision and fp16. |
| Memory, disk, network (not yet) | e.g., bandwidth used / max bandwidth                         | busy time                                                                                                                                   |

- Note: New thing I realized: GPU can be 100% "utilized" but still have low MFU. So we can model with the 2 ( 2 inputs?). 
	- So, we may even have diff. inputs for the same device (not just in different ones)

| Models                                    | Form                                                                               | Sensitivity ($dP/dq$)                                  |
| ----------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------ |
| 1: Linear                                 | $P=\alpha+\beta q$                                                                 | Constant: $dP/dq=\beta$                                |
| 2: Curvature                              | $P=\alpha+\beta q+\kappa q^2$                                                      | Linear in load: $dP/dq=\beta+2\kappa q$                |
| 3: Low-load (piece-wise) kink + curvature | $P=\alpha+\beta_0\min(q,0.1)+\beta_1(q-0.1)_++\kappa (q-0.1)_+^2$                  | $q\le0.1$: $\beta_0$<br>$\;q>0.1$: $\beta_1+2\kappa u$ |
| 4 (extra test): 3 + activity inputs       | Model 3 $+\;\gamma_m\,mem+\gamma_f\,fp32\;($or even $+\gamma_u\times$,utilization) | Same as 3                                              |

**Note:**
- M3 is just trying to make a piece-wise linear linear derivative. At the beginning you have a huge jump (also in some of the literature), which I assuming is IDLE -> start using.
- Model 1 is the classic basic one $P=P_{idle}+(P_{max}-P_{idle})\,q$.
- Model 3 is the one I am currently using.
	- The $0$–$10\%$ segment captures the jump when the device leaves idle, and $\kappa$ captures the shape above that 
		- I also tried a flat on 0.9-1, but does not generalize so well to all cases), i.e., $+\,\delta\,(q-0.9)_+^2$  near full load. -> It gave $+0.15$ pp on CPUs and $-0.05$ pp on GPUs.
	- Also $+\,\gamma(T-\bar T)$ for temperature with T bar = average or desired

**Detail of data:**
- **CPU:** [SPECpower_ssj2008](https://www.spec.org/power_ssj2008/results/): 923 runs (754 hardware configurations) of single-node servers, each measured at 11 load levels. 
	- Fit per server on the 0, 10, 30, 50, 70, 90 and 100% loads
	- Predict 20/40/60/80% (interpolation) 
	- DEV/FINAL are different hardware groups (extrapolation).
- **GPU:** [gpu_power_benchmark](https://github.com/dos-group/gpu_power_benchmark): LLM training on 6 GPUs (RTX 4070, A100, GPU06, L4, L40, MI210), 3/7 LLMs jobs per GPU, batch sizes 1–128 and 392 sweeps. 
	- 2 tests:
		  - *Unseen batch size*: per sweep, leaving one batch size out
		  - *Unseen job*: one model per GPU (one LLM job/type out). This is the "realistic" I think(?)
	- I added some slope error ( $|\Delta P/\Delta q_{\text{meas}}-\Delta P/\Delta q_{\text{model}}|/(P_{max}-P_{idle})$ ), but maybe we only care about sign

**1. CPU: power, $dP/dq$, and held-out error**
Note: in panel B, only model 3 follows the measured slope: very steep $0\rightarrow10\%$, then rising with load. Model 1 misses the shape completely.

![](Power_Models_figs/cpu_specpower.png)

**2. GPU: power, $dP/dq$, unseen job**
Note: GPUs jump straight from idle to $27$–$91\%$ of $(P_{max}-P_{idle})$ at batch 1 (panel A). The models are fit on the active points only, and that step is a separate constant. Above that point, $dP/dq$ *decreases* with load (panel B). For a new job, the load shape alone is not enough: $mem$ and $fp32$ cut the error by about a third (panel C).
![](Power_Models_figs/gpu_benchmark.png)

#### Numerical results

(In "DEV / FINAL" format when there is a slash)

| Data | Test                      | 1: Linear     | 2: Curvature  | 3: Kink + curv.   | 4: + mem + fp32 (+ util) |
| ---- | ------------------------- | ------------- | ------------- | ----------------- | ------------------------ |
| CPU  | Unseen loads, WAPE %      | 4.22 / 3.93   | 3.01 / 2.85   | **1.62 / 1.39**   | n/a                      |
| CPU  | Slope error               | 0.234 / 0.218 | 0.168 / 0.166 | **0.147 / 0.144** | n/a                      |
| GPU  | Unseen batch size, WAPE % | 2.65          | 1.61          | **1.53**          | n/a                      |
| GPU  | Unseen job (LLM), WAPE %  | 13.57         | 11.96         | 11.54             | 7.43 (**6.21**)          |

CPU numbers are medians over hardware groups. GPU numbers are medians (batch size) or means (job) over the 6 GPUs.

**Key points:**
- Models 1 $\rightarrow$ 2 $\rightarrow$ 3 each add one coefficient. Model 3 is the best on both device types and is always monotone. Most of the gain comes from the kink at 10%.
- **Generalization:** fit per device. One pooled model for an unseen device does much worse:
  - CPU: about 7–9% WAPE, even when $P_{idle}$ and $P_{max}$ are known.
  - GPU: 10–16% median, up to about 60% on the MI210.
- **Temperature:** it didn't help on either dataset.
  - CPU: SPECpower's inlet temperature is a published minimum that varies only about $0.5^\circ$C per run. Adding it changed WAPE by $-0.03$ pp, and the fitted $\partial P/\partial T$ even flips sign.
  - GPU: die temperature *is* predictive (5.4% unseen-job WAPE), but power causes it, so it can't be used as an input.
  - A controlled ambient-temperature experiment is still needed to identify $\partial P/\partial T$.

---

### Final conclusions

- Study the relevance of utilization vs workload (% of time being used versus % of workload capacity being used )
	- They probably depend on if we use a finer scale or aggregated one / granularity
- Is it justification for the delta T fixedf for flow (outside temperature still to be defined as a input)
- assume a model or mapping of the Ppother/Pheat


----

NOW:

1. Leave the experiments running and check final rules (up to 5:30pm)
2. The document for Saurabh (and Deep too) (up to 6pm)
3. The experiments on decisions with the power/water models and COP (maybe also 6pm)
4. The recitation preparation (maybe add DP visualization??). Can we add visuals for all of them? 
5. Model the COP and confirm this
6. Upload to Arxiv (ideally, today)
7. 

----

# Future details


## 1. General model: Water → Cooling load → Electrical power

For a data center cooling system ${P_{\text{cooling}}=P_{\text{chiller}}+P_{\text{pumps}}+P_{\text{fans}}+P_{\text{aux}}}$


Each component can be calculated explicitly.

| Component           | Electrical power model                             | Required inputs                             |
| ------------------- | -------------------------------------------------- | ------------------------------------------- |
| Chiller             | $P_{\text{chiller}}=\frac{Q_{\text{cool}}}{COP}$   | Cooling load, COP                           |
| Water pumps         | $P_{\text{pump}}=\frac{\dot V_w\Delta p}{\eta_p}$  | Water flow, pressure rise, total efficiency |
| Fans                | $P_{\text{fan}}=\frac{\dot V_a\Delta p_a}{\eta_f}$ | Airflow, pressure rise, total efficiency    |
| Auxiliary equipment | $P_{\text{aux}}=f(\text{operating state})$         | Equipment specifications                    |

All powers are in watts; volumetric flows are in m³/s and pressure rises in Pa. These relationships underpin the component models used in EnergyPlus. 
### Case A — You know circulating water flow

For chilled-water cooling: ${Q_{\text{cool}}=\rho_w c_{p,w}\dot V_w(T_{\text{return}}-T_{\text{supply}})}$. Then ${P_{\text{chiller}}=\frac{\rho_w c_{p,w}\dot V_w\Delta T}{COP}}$
- Where $\rho_w\approx1000$ kg/m³ and $c_{p,w}\approx4180$ \[J/(kg·K)\]. Temperature difference and chiller COP are inputs, and pumping power additionally requires pressure rise and efficiency.

### Case B — You know water consumed/lost
For an evaporative cooling tower $\dot V_{\text{evap}}\approx \dot V_{\text{makeup}}\left(1-\frac{1}{CoC}\right)$, where \(CoC\) is the cycles of concentration, assuming negligible drift and other losses.

Approximate heat rejection is: ${Q_{\text{rejected}}\approx \frac{\rho_w h_{fg}\dot V_{\text{evap}}}{f_{\text{latent}}}}$, where $h_{fg}\approx2.43$ MJ/kg and $f_{\text{latent}}$ is the fraction of tower heat rejection attributable to evaporation.

If the tower rejects heat from a water-cooled chiller ${P_{\text{chiller}}\approx\frac{Q_{\text{rejected}}}{COP+1}}$

This follows from $Q_{\text{rejected}}=Q_{\text{cool}}+P_{\text{chiller}}$. Tower fans and pumps must be added separately.

- The evaporation and makeup relationships are documented by the US DOE and EnergyPlus.
- Important: This case is not applicable unchanged to direct evaporative cooling, where evaporation conditions the incoming air rather than necessarily rejecting the data center's full heat load.

## 3. Making the model general across cooling technologies

| Cooling technology                  | Appropriate model                                                                  |
| ----------------------------------- | ---------------------------------------------------------------------------------- |
| Water-cooled chillers               | Chiller COP + pumps + cooling tower fans                                           |
| Air-cooled chillers                 | Chiller COP + fans + any pumps                                                     |
| Direct/indirect evaporative cooling | Air-side heat and moisture balances + fans + water pumps                           |
| Water-side free cooling             | Water pumps + heat-rejection fans; no chiller when free cooling fully meets demand |
| Direct liquid cooling               | Liquid-loop pumps + downstream heat rejection, with chillers if required           |

For accuracy, COP should not be constant. A general equipment-performance model is: $COP=f(T_{\text{chilled}},T_{\text{condenser}},PLR)$.

where \(PLR\) is the part-load ratio. Manufacturer performance curves or fitted operating data can provide this function.

## 4. Best established models and literature

These are especially relevant to your objective:

1. [EnergyPlus — Chiller engineering models](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/14.3-chillers.html?utm_source=chatgpt.com). Explicit equations for compressor power as a function of temperatures, cooling capacity, and part-load ratio.
2. [EnergyPlus — Cooling tower models](https://energyplus.readthedocs.io/en/stable/guides/engineering-reference/16.1-cooling-towers-and-evaporative-fluid-coolers.html?utm_source=chatgpt.com). Physical and empirical models of heat rejection, evaporation, fan power, and makeup water.
3. [Karimi et al. (2025) — Energy and water dynamics in data center cooling](https://doi.org/10.1016/j.applthermaleng.2025.126802?utm_source=chatgpt.com). Develops hourly electricity and water-use models for several data center cooling architectures.
4. [Karimi et al. (2022) — Water-energy tradeoffs in data centers](https://doi.org/10.1016/j.resconrec.2022.106194?utm_source=chatgpt.com). Examines the relationship between water and electricity use across different cooling configurations.
## My recommendation

Use a hybrid physics + empirical performance model, with the following structure:

- Inputs: Water circulation or consumption, temperatures, cooling technology, equipment parameters, ambient conditions

Heat and mass balances

Determine cooling demand or heat rejection (kW)

Equipment performance models

COP curves, pump efficiencies, fan curves and operating modes

Outputs: Chiller kW + Pump kW + Fan kW = Total cooling kW

Integrate over time to obtain kWh

- The key distinction: Water circulation is primarily related to thermal load and pumping, while water loss is primarily related to evaporative heat rejection. Neither alone identifies actual electricity consumption.
- If you want a model that generalizes across data centers, I would start with EnergyPlus component equations, then calibrate equipment-specific parameters using manufacturer specifications or measured data. This gives an explicit, interpretable input-output model without assuming an unreliable universal water-to-electricity conversion factor.

