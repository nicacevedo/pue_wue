Note: First part is without lags, second is with lag.

---

### 1. Water Models: Energy $\rightarrow$ Water (no lag)

How I think about these: In water models some cooling device/technique/setup has a "workload" that is the heat to be removed by it ($Q$ here). It depends on how we to define it too.

- E.g., it can be $Q^{in} \rightarrow W^{needed}$ / $Q^{in} \rightarrow W^{evap}$ / $Q^{in} \rightarrow W^{waste}$ / $Q^{in} \rightarrow W^{recycled}$

To keep it simple, we can define the same "family" of models (same form) that depend on the typical inputs available in datasets (weather), and then just interpret them depending on the "meaning" of $W$. 

| Model                   | Form                                                             | Sensitivity ($dW/dQ$)                                           |
| ----------------------- | ---------------------------------------------------------------- | --------------------------------------------------------------- |
| 1: Heat only            | $W=\alpha+\beta Q$                                               | Constant: $dW/dQ=\beta$                                         |
| 2: Additive weather     | $W=\alpha+\beta Q+\gamma T_{wb}+\delta T_{db}$                   | Constant: $dW/dQ=\beta$                                         |
| 3: Weather interactions | ... + $\beta_{wb} (Q\times T_{wb})+\beta_{db}(Q\times T_{d b })$ | Weather-dep.: $dW/dQ=\beta + \beta_{wb}T_{wb}+\beta_{db}T_{db}$ |
| 0: Thermo. baseline     | e.g., $W=3600Q/h_{evap}(T)$                                      | This one depends on the thermo. eq. we use                      |
**Note:** 
- Here, $T_{wb}, T_{db}$ are wet/dry bulb temperature. If we have $T_{out}, RH$, I use the same models, replacing them in the same form (e.g., $W=\alpha + \beta Q + \gamma T_{out}+ \delta RH$).
- In practice I try to use interactions of the form $Q\times(T - \bar{T})$ (e.g., minus average), so $\beta$ alone means the coefficient on that central level $\bar T$ instead of $T=0$.
Extra:
- This is not relate to WUE directly. The final WUE of the data-center is just a summary of all the water models used, with the configuration used, the cooling setup used, etc. It is just a performance summary/measure/KPI/whatever.
- I don't have lags included immediately, because not all datasets have a time stamp (e.g., "[A Dataset for Research on Water Sustainability](https://arxiv.org/abs/2405.17469)")

#### Performance on [USGS data](https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4)  
Data on multiple thermoelectric power plants (it has water withdrawal and consumption, electricity generation and energy-related variables, cooling system info., dry-bulb and wet-bulb temperatures, etc.). 

Note: 
- We predict water consumption (USGS estimate, from very detailed thermodynamics)
- Un-seen plants (loc.) and future years (time) represent any change in time / location.

**1. Fit vs real one & Heat vs Water**
Note: USGS must have used a very similar model, with some adjustment or cap.
![[Pasted image 20261109083646.png]]

**2. Residual bias vs wb-temperature & $dW/dQ$ vs wb-temperature**
Note: Same note as before. But also, the interactions capture the $dW/dQ$ we were aiming for.
![[Pasted image 20261109083835.png]]

#### 3. Time series of each model
Note: 2 plants selected for the time series to make sense.
![[Pasted image 20261109091855.png]]
Even without past water information, M3 fits almost perfectly. Again, is probably because they used a similar model.

#### 4. Numerical results

| Test                   | Model               | N     | R2    | MAE (L/h)  | WAPE%  | Bias (L/h) |
| ---------------------- | ------------------- | ----- | ----- | ---------- | ------ | ---------- |
| Unseen <br>plants      | Thermo: constant    | 23232 | 0.878 | 103650.643 | 30.377 | 103154.395 |
| Unseen <br>plants      | Thermo: hfg(WB)     | 23232 | 0.889 | 99236.010  | 29.083 | 98681.266  |
| Unseen <br>plants      | M1: Q               | 23232 | 0.977 | 42490.516  | 12.453 | -6770.376  |
| Unseen <br>plants      | M2: Q + DB + WB     | 23232 | 0.980 | 59325.187  | 17.387 | -6197.171  |
| Unseen <br>plants      | M3: Q × DB + Q × WB | 23232 | 0.999 | 6257.972   | 1.834  | -302.004   |
| Future years (2018–20) | Thermo: constant    | 20297 | 0.849 | 144858.555 | 32.417 | 143548.034 |
| Future years (2018–20) | Thermo: hfg(WB)     | 20297 | 0.863 | 138872.187 | 31.077 | 137493.600 |
| Future years (2018–20) | M1: Q               | 20297 | 0.967 | 57434.972  | 12.853 | 1337.329   |
| Future years (2018–20) | M2: Q + DB + WB     | 20297 | 0.974 | 58856.188  | 13.171 | 131.668    |
| Future years (2018–20) | M3: Q × DB + Q × WB | 20297 | 0.999 | 8346.880   | 1.868  | 425.718    |
Note: the M3 model seems to capture much better all the patterns, not just fitness good. Specially, $dW/dQ$. 
### Lag-Water Models: Energy,Water -> Water
Same dataset and results, but now we need to look only at one location and it's time series.
#### 1. Fitting (with lags)
Note: M2 and M3 have both a very good fit, as before.
![[Pasted image 20261109091814.png]]

#### Bias and sensitivity (with lags)
Note: M2 and M3 have both a very good fit, as before. But $dW/dQ$ of the interaction seems to really be informative in this case too.
![[Pasted image 20261109091827.png]]

#### 3. Time series (with lags)
![[Pasted image 20261109092204.png]]

#### 4. Numerical comparison

| Plant | Model    | N_test | R²    | MAE (L/h) | WAPE (%) | Bias (L/h) | Lag coef. |
| ----- | -------- | ------ | ----- | --------- | -------- | ---------- | --------- |
| 55226 | M1 + lag | 36     | 0.808 | 54632.258 | 9.332    | 38152.183  | 0.149     |
| 55226 | M2 + lag | 36     | 0.982 | 16364.323 | 2.795    | 2843.659   | 0.008     |
| 55226 | M3 + lag | 36     | 0.998 | 5081.763  | 0.868    | -1077.239  | -0.005    |
| 56400 | M1 + lag | 36     | 0.983 | 2846.633  | 1.725    | 940.818    | 0.090     |
| 56400 | M2 + lag | 36     | 1.000 | 619.611   | 0.375    | -212.497   | 0.002     |
| 56400 | M3 + lag | 36     | 1.000 | 291.653   | 0.177    | -3.183     | 0.002     |
Note: again, the M3 model seems to capture much better all the patterns.

---

## 3. Power models (without lags): u -> Power

The idea would be: I have some workload to be processed: some energy or time computing, number of operations, etc. The idea is that I already know how much computation I need for my job to finish in some hardware, so I only need to be able to map probably some idea of utilization to power needed, given some: operational state, hardware, weather, etc.
Thus first

$P^{IT} = P_{cpu} + P_{GPU} + P_{memory} + P_{disk} + P_{network} + P_{others},$

and for each of those hardwares $h$:

$P_{cpu}=\alpha + \beta_0 (P^{cpu}_{max} - P^{cpu}_{idle}) x_{t} + \gamma T + \beta_{r}(P^{cpu}_{max} - P^{cpu}_{idle})x_t^r + \beta_{temp} (x_t \times T) + \gamma_2 {T^2}$ 

For other, maybe a similar one
- the idle and max can be summarized in 1, but could want to keep track of those explicitly too
- or $\Delta T$ instead of $T$
- $r\in[0,3]$ in the literature
- we can also have different treatments of utilization/workload in terms of different statistics (average, max, min, etc.)

| Model                   | Form                                                             | Sensitivity ($dP/dQ$)                                             |
| ----------------------- | ---------------------------------------------------------------- | ----------------------------------------------------------------- |
| 1: Utilization only     | $P=\alpha+\beta u$                                               | Constant: $dP/du=\beta$                                           |
| 2: Additive weather     | $P=\alpha+\beta u+\gamma T$                                      | Constant: $dP/du=\beta$                                           |
| 3: Weather interactions | ... + $\beta_{temp} (u\times T)+\beta_{delta}(u\times \Delta T)$ | Weather-dep.: $dP/du=\beta + \beta_{temp}T+\beta_{delta}\Delta T$ |
|                         |                                                                  |                                                                   |



![[Pasted image 20261109111309.png]]
![[Pasted image 20261109111411.png]]
![[Pasted image 20261109111631.png]]


==This one might require piece-wise linear models in terms of the utilization==

The 

![[Pasted image 20261109113611.png]]

The util to temperature

![[Pasted image 20261109113922.png]]

![[Pasted image 20261110144704.png]]

![[Pasted image 20261110144945.png]]

![[Pasted image 20261110145342.png]]

![[Pasted image 20261110145524.png]]


![[Pasted image 20261110145547.png]]
![[Pasted image 20261110145711.png]]


![[Pasted image 20261110150644.png]]


![[Pasted image 20261110150816.png]]

![[Pasted image 20261110150843.png]]

![[Pasted image 20261110225918.png]]

---

1. Check the power models assuming that the temperature outside or inside the DC (not the hardware itself is constant).
2. 





![[Pasted image 20261110091803.png]]






















{[][]f()}/$

ee

how much energy I need right now, but  



---

CLEAN THE IMAGES
THE RANGE MAKE IT CLEAR
POST-HOC IN TABLE 9 (MULTI JURISDICTION)
ONCE THIS ON ARXIVE, CC HAIHAO. NOT THE FULL CCAO ()

---
ASK MICHAEL THAT WE NEED RESULTS (CCAO ONES). HIS EXPERIMENTS
LET THEM KNOW WE HAVE THIS POST-HOC CORRECTION.

---
BEFORE WE SUBMIT TO THE JOURNAL WE TAKE A LOOK


