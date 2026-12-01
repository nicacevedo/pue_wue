# Deep Questions on "Summary (2 pages)" doc

1. "What?"
	![[Pasted image 20261127135026.png|482]]
	**A:** This is just many equations combined. For C2, above minimum tower-water flow, $Q^{IT}=P^{IT}$; $\dot V$ is water volume flow, $\rho$ its density, $c_p$ its specific heat, $\Delta T$ the tower-water temperature change, $\Delta p$ the pump pressure rise, and $\eta_h$ the pump hydraulic efficiency.
	- $\phi$ goes to the free-cooling and $(1-\phi)$ to the chiller (with compressor), so the electricity used by the **compressor**, given COP, is $P^{comp}=(1-\phi)Q^{IT}/COP$.
	- The **pump** adds heat $Q^{pump}=\dot V\Delta p/\eta_h$, and its electricity is $P^{pump}=Q^{pump}/\eta_m$.
	- The tower rejects then $Q^{rej}=Q^{IT}+P^{comp}+Q^{pump}=\rho c_p\dot V\Delta T$, and $P^{tower-fan}=k_{fan}Q^{rej}$.
	  Thus $Q^{pump}=\frac{\Delta p}{\eta_h\rho c_p\Delta T}Q^{rej}$ and $$Q^{rej}=\frac{Q^{IT}+P^{comp}}{1-\frac{\Delta p}{\eta_h\rho c_p\Delta T}}=\frac{\left(1+\frac{1-\phi}{COP}\right)P^{IT}}{1-\frac{\Delta p}{\eta_h\rho c_p\Delta T}}.$$
	- Finally, just putting everything together	$$
	\begin{aligned}
	P^{facility} = & P^{IT} + P^{compressor} + P^{pump} + P^{tower-fan}\\
	=& P^{IT}+\frac{1-\phi}{COP}P^{IT}+\frac{Q^{pump}}{\eta_m}+k_{fan}Q^{rej}\\
	=& \left(1+\frac{1-\phi}{COP}\right)P^{IT}+\left(\frac{\Delta p}{\eta_m\eta_h\rho c_p\Delta T}+k_{fan}\right)Q^{rej}\\
	=& \left(1+\frac{1-\phi}{COP}\right)
	\frac{1-\frac{\Delta p}{\eta_h\rho c_p\Delta T}+\frac{\Delta p}{\eta_m\eta_h\rho c_p\Delta T}+k_{fan}}{1-\frac{\Delta p}{\eta_h\rho c_p\Delta T}}P^{IT}.
	\end{aligned}
	$$
	- This simplifies with $\beta=\left(1-\frac{\Delta p}{\eta_h\rho c_p\Delta T}\right)^{-1}$, so that $$P^{facility}=\left(1+\frac{1-\phi}{COP}\right)\left[1+\frac{\beta-1}{\eta_m}+k_{fan}\beta\right]P^{IT}.$$
2. "why do we have a limit on g_t...?"
	![[Pasted image 20261127141412.png|407]]
	 - g_t is an indicator (0/1) of whether the GPU training pool runs during hour t or not. 
	 - The 20 is just an "arrival"-like requirement. It means: by the end of the day, complete the 20 GPU training hours planned for that day. It is not a limit; it is a requirement (I can write it as an inequality if that reads better).
3. "is this smaller than Qewt in terms of size?"
	![[Pasted image 20261127141917.png|470]]
	- In most scenarios I tried, yes, but I also tried the opposite (e.g., set scenarios where 75% dry, 50% dry, 25% dry, 0% dry)
4. "would a continuous optimization problem not work here?"
	![[Pasted image 20261127142435.png|549]]
	- Yes. We only have two binary decisions (GPU training on/off and economizer on/off); they could be fixed before solving or relaxed to [0, 1]. 
	- Also, I discretize the variables to use dynamic programming and guarantee global optimality over those. I can switch to exact continuous optimization too; I used DP because it was the first thing I tried. I will add the continuous version.
5. "what does unseen load and batch size and job mean?"
	![[Pasted image 20261127144348.png|405]]
	- This is ML language: some CPU loads, GPU batch sizes and job types were held out when fitting the P-models. "Unseen" = not used for fitting.
6. "again when you say unseen what does it mean... a similar job doesnt exist?"
	![[Pasted image 20261127144834.png|483]]
	- Yes. Same explanation.

---

# Corrected optimization problem (follow-up to Summary §3)

Notation from *General Modeling*, one site. We plan hours $t=1,\dots,\textcolor{red}{H}$ and keep (commit) the first $\textcolor{red}{T}$; work left over moves to the next day's plan.

| Symbol                                                                                                           | Meaning                                                                                                                                                                                     | Unit                       |
| ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| $\textcolor{green}{\textbf{Decisions}}$                                                                          | *what the optimizer picks each hour*                                                                                                                                                        |                            |
| $\textcolor{green}{x_{Bt}}$                                                                                      | CPU batch work done (0.1 = 10% of the CPU fleet busy for 1 h)                                                                                                                               | fleet-load-h               |
| $\textcolor{green}{x_{Gt}}$                                                                                      | useful GPU training work done                                                                                                                                                               | pool-h                     |
| $\textcolor{green}{g_t}$                                                                                         | training pool on (1) or idle (0)                                                                                                                                                            | –                          |
| $\textcolor{green}{r_t}$                                                                                         | training restarts this hour (1) or not (0)                                                                                                                                                  | –                          |
| $\textcolor{green}{s_t}$                                                                                         | share of heat sent to the wet plant (tower); the rest goes to the dry plant                                                                                                                 | –                          |
| $\textcolor{green}{z_t}$                                                                                         | free cooling on (1) or off (0)                                                                                                                                                              | –                          |
| $\textcolor{green}{a_t}$                                                                                         | tower approach target: leaving tower water minus wet-bulb (lower = colder water, more fan)                                                                                                  | K                          |
| $\textcolor{blue}{\textbf{Hourly inputs}}$                                                                       | *given, change by hour, not chosen*                                                                                                                                                         |                            |
| $\textcolor{blue}{\lambda_{jt}}$                                                                                 | work of job $j$ arriving ($B$ = CPU batch: 3.6/day, around 18 h and 1 h; $G$ = GPU training: 20/day, all at hour 1)                                                                         | fleet-load-h, pool-h       |
| $\textcolor{blue}{c^E_t}$                                                                                        | electricity price                                                                                                                                                                           | \$/kWh                     |
| $\textcolor{blue}{\omega_t}$                                                                                     | weather: dry-bulb $T^{db}_t$ and wet-bulb $T^{wb}_t$                                                                                                                                        | °C                         |
| $\textcolor{blue}{u^{web}_t}$                                                                                    | CPU web load (served on arrival)                                                                                                                                                            | fraction of CPU fleet      |
| $\textcolor{blue}{u^{inf}_t}$                                                                                    | GPU inference load (served on arrival)                                                                                                                                                      | fraction of inference pool |
| $\textcolor{blue}{b^0_{js}}$                                                                                     | work of job $j$ left from the previous day, due by hour $s$ (0 on the first day)                                                                                                            | fleet-load-h, pool-h       |
| $\textcolor{blue}{g_0}$                                                                                          | training on (1) or idle (0) in the last hour of the previous day                                                                                                                            | –                          |
| $\textcolor{red}{\textbf{Constants in the opt. model}}$                                                          | *constants, and limits we choose per scenario (values used in the experiments)*                                                                                                             |                            |
| $\textcolor{red}{T}$, $\textcolor{red}{H}$, $\textcolor{red}{\Delta t}$                                          | hours kept per day (24); hours planned, $T+\max_j D_j$ ($24+23=47$); hour length (1)                                                                                                        | –, –, h                    |
| $\textcolor{red}{D_j}$                                                                                           | max delay of job $j$ ($D_B=12$, $D_G=23$)                                                                                                                                                   | h                          |
| $\textcolor{red}{\delta}$                                                                                        | time lost per training restart (checkpoint reload, warm-up); 0 in the experiments                                                                                                           | h                          |
| $\textcolor{red}{R}$                                                                                             | max training restarts per day; no limit in the experiments                                                                                                                                  | –                          |
| $\textcolor{red}{\bar u}$                                                                                        | max CPU fleet load (0.8: headroom for latency and failover)                                                                                                                                 | fraction of CPU fleet      |
| $\textcolor{red}{c_w}$                                                                                           | cost of water consumed (13.5: intake + discharge + scarcity)                                                                                                                                | \$/m³                      |
| $\textcolor{red}{\overline P}$                                                                                   | facility power limit (2,550)                                                                                                                                                                | kW                         |
| $\textcolor{red}{\overline Q^{wet}}$, $\textcolor{red}{\overline Q^{dry}}$, $\textcolor{red}{\overline Q^{rej}}$ | heat capacity of the wet plant, dry plant, and tower. Tower-only (sensitivity runs): 2,584, 0, 3,039. Two-plant: 1,431, 1,431, 1,683. Wet + dry = 1.2 × design peak heat (IT peak 2,013 kW) | kW                         |
| $\textcolor{red}{\overline V^{con}}$                                                                             | daily cap on water consumed; no cap in the experiments                                                                                                                                      | L                          |
| $\textcolor{red}{\overline T^{cond}}$                                                                            | max condenser water temperature while a chiller runs (32; chiller limit)                                                                                                                    | °C                         |
| $\textcolor{red}{COC}$                                                                                           | cycles of concentration of tower water (4)                                                                                                                                                  | –                          |
| **Accounting variables**                                                                                         | *follow from decisions and inputs, by the definitions below or through the model chain $\mathcal M_m$*                                                                                      |                            |
| $u^{CPU}_t$, $u^{tr}_t$                                                                                          | utilization (share of the pool busy) of the CPU fleet and the training pool                                                                                                                 | –                          |
| $X_{jt}$, $A_{jt}$, $A^{due}_{jt}$, $b_{jt}$                                                                     | work of job $j$ done by hour $t$; arrived by $t$; due by $t$. Queue $b_{jt}$ = arrived − done                                                                                               | fleet-load-h, pool-h       |
| $P^{fac}_t$, $P^{IT}_t$, $P^{cool}_t$, $P^{other}_t$                                             | facility electricity at the utility meter; its parts: IT, cooling, electrical losses + fixed site load                                                                                      | kW                         |
| $Q^{cool}_t$                                                                                                 | heat the cooling plants must remove                                                                                                                                                         | kW                         |
| $Q^{wet}_t$, $Q^{dry}_t$                                                                                 | heat sent to the wet plant (tower) and to the dry plant                                                                                                                                     | kW                         |
| $Q^{ch,k}_t$, $\overline Q^{ch,k}$                                                                         | heat removed by the chillers of plant $k$ (wet, dry); their capacity at that weather                                                                                                        | kW                         |
| $Q^{rej}_t$                                                                                                  | heat the tower rejects (wet-plant heat + its chiller and pump heat)                                                                                                                         | kW                         |
| $V^{con}_t$, $V^{wd}_t$, $V^{dis}_t$                                                                 | water consumed (evaporated), withdrawn, discharged in the hour                                                                                                                              | L                          |
| $T^{cond}_t$                                                                                                 | condenser water temperature                                                                                                                                                                 | °C                         |
| $J_t$                                                                                                        | hourly cost (electricity + water)                                                                                                                                                           | \$                         |
| $E^{fac}_{day}$, $E^{IT}_{day}$, $V^{con}_{day}$, $PUE$, $WUE$                                                   | daily facility and IT electricity, daily water consumed (kept hours); their ratios                                                                                                          | kWh, kWh, L, –, L/kWh      |
| $\mathcal M_m$, $\mathcal Z_m$, $\mathcal A_m$                                                                   | model chain of combination $m$; its allowed free-cooling and approach choices                                                                                                               | –                          |

For each model combination $m$ (every accounting variable below depends on $m$ through $\mathcal M_m$):
$$
\begin{aligned}
\min_{\textcolor{green}{x},\textcolor{green}{g},\textcolor{green}{r},\textcolor{green}{s},\textcolor{green}{z},\textcolor{green}{a}}\quad & \sum_{t=1}^{\textcolor{red}{H}}J_t\\
\text{s.t.}\quad & A^{due}_{jt}\le X_{jt}\le A_{jt} && j\in\{B,G\},\ t=1,\dots,\textcolor{red}{H}\\
& \textcolor{green}{x_{Gt}}\le\textcolor{green}{g_t}-\textcolor{red}{\delta}\,\textcolor{green}{r_t},\qquad \textcolor{green}{r_t}\ge\textcolor{green}{g_t}-\textcolor{green}{g_{t-1}},\qquad \textstyle\sum_{t\in\text{each day}}\textcolor{green}{r_t}\le\textcolor{red}{R} && t=1,\dots,\textcolor{red}{H}\\
& u^{CPU}_t\le\textcolor{red}{\bar u} && t=1,\dots,\textcolor{red}{H}\\
& P^{fac}_t\le\textcolor{red}{\overline P},\quad Q^{wet}_t\le\textcolor{red}{\overline Q^{wet}},\quad Q^{dry}_t\le\textcolor{red}{\overline Q^{dry}},\quad Q^{rej}_t\le\textcolor{red}{\overline Q^{rej}} && t=1,\dots,\textcolor{red}{H}\\
& T^{cond}_t\le\textcolor{red}{\overline T^{cond}}\ \text{if a chiller runs},\qquad Q^{ch,k}_t\le\overline Q^{ch,k}(\textcolor{blue}{\omega_t}),\ k\in\{wet,dry\} && m\in\text{C3},\ t=1,\dots,\textcolor{red}{H}\\
& \textstyle\sum_{t\in\text{each day}} V^{con}_t\le\textcolor{red}{\overline V^{con}}\\
& \big(P^{IT}_t,P^{cool}_t,P^{other}_t,Q^{cool}_t,Q^{rej}_t,V^{con}_t,T^{cond}_t,Q^{ch,k}_t\big)=\mathcal M_m\big(u^{CPU}_t,\textcolor{green}{g_t},\textcolor{green}{s_t},\textcolor{green}{z_t},\textcolor{green}{a_t};\ \textcolor{blue}{\omega_t},\textcolor{blue}{u^{inf}_t}\big) && t=1,\dots,\textcolor{red}{H}\\
& \textcolor{green}{x_{Bt}}\in\{0,0.005,\dots\},\ \ \textcolor{green}{g_t},\textcolor{green}{r_t}\in\{0,1\},\ \ \textcolor{green}{s_t}\in\{0,0.1,\dots,1\},\ \ \textcolor{green}{z_t}\in\mathcal Z_m,\ \ \textcolor{green}{a_t}\in\mathcal A_m(\textcolor{green}{z_t}),\ \ \textcolor{green}{x_{Gt}}\ge0 && t=1,\dots,\textcolor{red}{H}
\end{aligned}
$$
Definitions, in order from work to cost (no extra limits):
$$
\begin{aligned}
x_{web,t}&=\textcolor{blue}{u^{web}_t},\qquad x_{inf,t}=\textcolor{blue}{u^{inf}_t} && \text{inflexible jobs } (D=0)\text{: work done = arrivals, every hour}\\
X_{jt}&=\textstyle\sum_{\tau\le t}\textcolor{green}{x_{j\tau}},\quad A_{jt}=\sum_s\textcolor{blue}{b^0_{js}}+\sum_{\tau\le t}\textcolor{blue}{\lambda_{j\tau}},\quad A^{due}_{jt}=\sum_{s\le t}\textcolor{blue}{b^0_{js}}+\sum_{\tau\le t-\textcolor{red}{D_j}}\textcolor{blue}{\lambda_{j\tau}} && \text{flexible jobs: done, arrived, due by } t\\
b_{jt}&=A_{jt}-X_{jt} && \text{queue after hour } t\\
u^{CPU}_t&=\textcolor{blue}{u^{web}_t}+\textcolor{green}{x_{Bt}},\qquad u^{tr}_t=\textcolor{green}{g_t} && \text{utilization of each pool; inference is }\textcolor{blue}{u^{inf}_t}\text{ (work in pool-hours, so work = busy share)}\\
Q^{wet}_t&=\textcolor{green}{s_t}\,Q^{cool}_t,\qquad Q^{dry}_t=(1-\textcolor{green}{s_t})\,Q^{cool}_t && \text{heat sent to each plant}\\
P^{fac}_t&=P^{IT}_t+P^{cool}_t+P^{other}_t && \text{facility power = IT + cooling + losses and fixed load}\\
V^{wd}_t&=\tfrac{\textcolor{red}{COC}}{\textcolor{red}{COC}-1}V^{con}_t,\qquad V^{dis}_t=\tfrac{1}{\textcolor{red}{COC}-1}V^{con}_t && \text{water withdrawn and discharged}\\
J_t&=\textcolor{blue}{c^E_t}\,P^{fac}_t\,\textcolor{red}{\Delta t}+\tfrac{\textcolor{red}{c_w}}{1000}\,V^{con}_t && \text{hourly cost: electricity + water}\\
E^{fac}_{day}&=\textstyle\sum_{t\le T}P^{fac}_t\textcolor{red}{\Delta t},\quad E^{IT}_{day}=\sum_{t\le T}P^{IT}_t\textcolor{red}{\Delta t},\quad V^{con}_{day}=\sum_{t\le T}V^{con}_t,\quad PUE=\tfrac{E^{fac}_{day}}{E^{IT}_{day}},\quad WUE=\tfrac{V^{con}_{day}}{E^{IT}_{day}} && \text{daily totals (kept hours)}\\
\textcolor{blue}{b^0_{js}}&\leftarrow\text{part of } b_{jT} \text{ due at hour } T+s,\qquad \textcolor{blue}{g_0}\leftarrow\textcolor{green}{g_T} && \text{carried to the next day}
\end{aligned}
$$

- **Jobs.** Both flexible jobs use the same rule $A^{due}_{jt}\le X_{jt}\le A_{jt}$. For GPU training (20 pool-h at hour 1, $D_G=23$) it reduces to $\sum_{t\le24}\textcolor{green}{x_{Gt}}=20$, so it only looked like a separate limit. The queue needs no equation of its own: $b_{jt}\ge0$ is the same as $X_{jt}\le A_{jt}$.
- **Restarts.** $\textcolor{green}{r_t}=1$ when training restarts; that hour does $1-\textcolor{red}{\delta}$ useful work at full power, and at most $\textcolor{red}{R}$ restarts per day. Large training is semi-flexible, so the base case is $\textcolor{red}{R}=1$, $\textcolor{red}{\delta}=0.25$ h (assumed, to sweep). With hourly steps one pause then needs 21 hours on.
- **Water cap.** $\textcolor{red}{\overline V^{con}}$ is a daily cap on water consumed that we choose ($\infty$ = no cap). It links all hours, so the DP needs water used so far as an extra state (or a price on water instead).
- **Links to the Summary.** $\textcolor{green}{x_{Bt}}$ is the Summary's $b_t$; $V^{con}_t=W^{cons}_t\Delta t$; $\mathcal Z_m$, $\mathcal A_m$ as in Summary §3.
- **Next day.** With $\textcolor{red}{H}=\textcolor{red}{T}+\max_j\textcolor{red}{D_j}$, every job arriving today has its deadline inside the window (batch from 18 h is due at 6 h next day). Hours $T+1,\dots,H$ use the next day's inputs and their cost counts, so leaving work for tomorrow is not free; only hours $1,\dots,T$ are kept. Leftover work is the latest to arrive (earliest-deadline-first). For one-day results, repeat the day until $\textcolor{blue}{b^0_{js}}$ stops changing; starting from $\textcolor{blue}{b^0_{js}}=0$ makes day 1 artificially light.
- The results below use the old setup: everything done by midnight, no restart cost, no pause limit, no water cap.

---

# Sensitivity experiments (P3-W0-C3)

**What we did:** we took one day, changed the inputs, re-optimized, and looked at what changed.

**Setup:**
- P3-W0-C3, tower-only plant, fixed 4 K approach.
- Mild synthetic day (wet-bulb 6–10 °C).
- The optimizer minimizes electricity + $13.50/m³ of water. It picks batch timing (≤ 12 h delay), the 20 GPU training hours, and hourly free cooling (HX).
- **Baseline:** 41.97 MWh, 47.75 m³, $5,587. Free cooling runs 18 h (off 11–16), and training pauses at 17–20 (the price peak).
- **Rescheduling value** = cost if we keep the old workload schedule − cost if we re-optimize everything. "—" means the old schedule doesn't fit anymore.

## TL;DR

![What moves what](../Reference_sensitivity/what_moves_what.png)

1. **Temperature drives water** (−15% to +14%). Everything else is small next to it.
2. **Load moves electricity and water about 1:1** with IT energy.
3. **The workload follows price; cooling follows weather.** Moving the price peak makes rescheduling worth $554–560/day. Weather changes make it worth < $1.
4. **Timing (of load, weather or price) barely changes totals, but it moves the peaks:** up to −6% peak power and +8% peak withdrawal.
5. **Effects just add up:** load × temperature ≈ the sum of the two.
6. **Pricing water saves at most ~5%,** even at $100/m³. That's the best case (mild day, fixed 4 K approach): other days give 0.4–1.6%, and letting the tower approach vary gives up to 19% on a hot-dry day (§10).
7. **Cutting the peak is cheap:** −8% peak power costs < 1%/day.
8. **Batch flexibility is only worth what the price spread pays:** $4/day at a flat price, $112/day at 1.5× spread.
9. **Where it breaks (§8):** load at +40% (CPU limit) and a power limit at 1.80 MW. Heat is fine up to +15 °C. The load break is caused by the midnight cutoff: with the day starting at 6 am or noon, +50% works (§10).
10. **Trade-off curves (§9):** load shifts the curve but keeps its shape. Weather changes the shape, and mild days have the most cheap water to save.
11. **Checks (§10):** the numbers aren't DP noise. The big caveats are the fixed tower approach, the midnight cutoff, perfect foresight on price timing, and the grid's water use. The simple models schedule fine but get the sensitivities wrong.

## 1. Load level

CPU web + GPU inference × 0.8–1.2.

| Load | Energy MWh | Water m³ | Cost $ | Batch moved | Rescheduling value $ |
|---|---:|---:|---:|---:|---:|
| −20% | 40.27 (−4.0%) | 45.89 (−3.9%) | 5,340 (−4.4%) | 4.4% | 6.90 |
| −10% | 41.11 (−2.0%) | 46.81 (−2.0%) | 5,462 (−2.2%) | 2.1% | 3.78 |
| Baseline | 41.97 | 47.75 | 5,587 | 0 | 0 |
| +10% | 42.84 (+2.1%) | 48.71 (+2.0%) | 5,716 (+2.3%) | 2.9% | — |
| +20% | 43.71 (+4.1%) | 49.65 (+4.0%) | 5,850 (+4.7%) | 8.1% | — |

- ±20% load is only ±3.9% of IT energy, so electricity and water move ±4%.
- Cooling and training don't change.
- At +10% or more, batch has to move, or it breaks the 0.80 CPU limit.

![Load level](../Reference_sensitivity/load_level.png)

## 2. Load timing

Both load profiles shifted 3 or 6 h. Same daily work.

| Shift | Energy MWh | Water m³ | Cost $ | Batch moved | Rescheduling value $ |
|---|---:|---:|---:|---:|---:|
| 6 h earlier | 41.87 (−0.2%) | 47.61 (−0.3%) | 5,507 (−1.4%) | 5.3% | 4.50 |
| 3 h earlier | 41.88 (−0.2%) | 47.66 (−0.2%) | 5,576 (−0.2%) | 6.0% | 6.57 |
| Baseline | 41.97 | 47.75 | 5,587 | 0 | 0 |
| 3 h later | 41.97 (0.0%) | 47.70 (−0.1%) | 5,563 (−0.4%) | 8.3% | — |
| 6 h later | 41.87 (−0.2%) | 47.53 (−0.5%) | 5,567 (−0.4%) | 6.7% | — |

- Totals barely move.
- Cost drops up to 1.4%, because the load lands on cheaper hours.
- Later shifts force batch to move (CPU limit).

![Load timing](../Reference_sensitivity/load_timing.png)

## 3. Temperature level

Both temperature curves ±3 or ±7 °C.

| Offset | Energy MWh | Water m³ | Cost $ | HX h | Batch moved | Rescheduling value $ |
|---|---:|---:|---:|---:|---:|---:|
| −7 °C | 39.78 (−5.2%) | 40.59 (−15.0%) | 5,244 (−6.1%) | 24 | 1.4% | 0.16 |
| −3 °C | 40.65 (−3.1%) | 45.40 (−4.9%) | 5,405 (−3.3%) | 24 | 2.4% | 0.32 |
| Baseline | 41.97 | 47.75 | 5,587 | 18 | 0 | 0 |
| +3 °C | 42.98 (+2.4%) | 50.70 (+6.2%) | 5,758 (+3.1%) | 9 | 1.8% | 0.11 |
| +7 °C | 43.63 (+4.0%) | 54.52 (+14.2%) | 5,884 (+5.3%) | 0 | 1.1% | 0.19 |

- **Water:** about +2% per °C. There's more heat to reject, and more water per unit of heat.
- **Electricity:** moves with the free-cooling hours (24 → 0). It moves fastest between −3 and +3 °C.
- **The workload doesn't care.**
- No freeze protection is modeled, so the −7 °C case is illustrative.

![Temperature level](../Reference_sensitivity/temperature_level.png)

## 4. Temperature timing

Same temperatures, shifted 3 or 6 h.

| Shift | Energy MWh | Water m³ | Cost $ | HX h | Batch moved | Rescheduling value $ |
|---|---:|---:|---:|---:|---:|---:|
| 6 h earlier | 41.98 (0.0%) | 48.17 (+0.9%) | 5,575 (−0.2%) | 19 | 3.5% | 0.63 |
| 3 h earlier | 41.97 (0.0%) | 47.93 (+0.4%) | 5,575 (−0.2%) | 18 | 1.2% | 0.05 |
| Baseline | 41.97 | 47.75 | 5,587 | 18 | 0 | 0 |
| 3 h later | 41.91 (−0.1%) | 48.28 (+1.1%) | 5,605 (+0.3%) | 22 | 1.7% | 0.15 |
| 6 h later | 41.87 (−0.2%) | 48.19 (+0.9%) | 5,607 (+0.4%) | 21 | 2.1% | 0.16 |

- Every shift uses more water (+0.4% to +1.1%), and peak withdrawal goes up to +8%.
- **Why:** in the baseline, the warm hours fall on the cheapest power, so free cooling turns off there to save water. Shift them onto pricier hours and free cooling stays on, trading water for electricity.

![Temperature timing](../Reference_sensitivity/temperature_timing.png)

## 5. Electricity price

**Level** × 0.5 or × 2. **Shape:** flat at the same mean, or shifted 6 h.

| Price case | Energy MWh | Water m³ | Cost $ | HX h | Training paused | Batch moved | Rescheduling value $ |
|---|---:|---:|---:|---:|---|---:|---:|
| Baseline | 41.97 | 47.75 | 5,587 | 18 | 17–20 | 0 | 0 |
| × 0.5 | 41.97 (0.0%) | 47.60 (−0.3%) | 3,116 | 17 | 17–20 | 3.2% | 0.10 |
| × 2 | 41.90 (−0.1%) | 48.19 (+0.9%) | 10,527 | 21 | 17–20 | 1.0% | 0.05 |
| Flat | 41.64 (−0.8%) | 47.34 (−0.9%) | 5,826 | 20 | 13, 16–18 | 51% | 44.34 |
| Peak 6 h earlier | 41.75 (−0.5%) | 47.87 (+0.2%) | 5,486 | 22 | 11–14 | 53% | 554.16 |
| Peak 6 h later | 41.91 (−0.1%) | 48.27 (+1.1%) | 5,432 | 19 | 23, 0–2 | 63% | 560.08 |

- **Level** only changes the bill. Pricier power means a bit more free cooling and +1.2% water.
- **Shape** moves the workload: training pauses chase the price peak. Sticking with the old schedule costs $554–560/day (10%).
- **Flat price:** pauses go to the warm afternoon (worst cooling), and peak power drops 6%.
- Costs here use different tariffs, so don't compare them across rows.

![Price shape](../Reference_sensitivity/price_shape.png)

## 6. Controls

| Change | Energy MWh | Water m³ | Cost $ (base price + water) | HX h | Batch moved |
|---|---:|---:|---:|---:|---:|
| Baseline | 41.97 | 47.75 | 5,587 | 18 | 0 |
| Ignore water | 41.87 (−0.2%) | 48.70 (+2.0%) | 5,593 (+0.1%) | 24 | 0.6% |
| No free cooling | 43.04 (+2.5%) | 47.24 (−1.1%) | 5,718 (+2.4%) | 0 | 1.1% |
| Batch delay ≤ 6 h | 41.76 (−0.5%) | 47.26 (−1.0%) | 5,619 (+0.6%) | 18 | 40% |
| Batch delay ≤ 24 h | 41.97 (0.0%) | 47.75 (0.0%) | 5,587 (0.0%) | 18 | 0 |

- **Ignore water:** saves $7 of electricity, costs 2% more water.
- **No free cooling:** +$131/day to save 0.5 m³. Bad deal.
- **6 h delay:** night batch can't wait for the cheap midday hours, +$32/day. 24 h adds nothing over 12 h.

## 7. Two inputs at once

5 × 5 grids (one is 5 × 4), every cell re-optimized. The baseline cell matches the runs above exactly.

### 7.1 Load × temperature

Withdrawal = 4/3 × consumption, because the cycles of concentration are fixed at 4.

![Load × temperature](../Reference_sensitivity/grid_load_temp.png)

![Load × temperature slices](../Reference_sensitivity/grid_load_temp_slices.png)

- **It just adds up.** +20% load and +7 °C gives +18.6% water (the sum predicts +18.2%) and +8.2% electricity (+8.1%).
- **Peak power** is at 21–22 h, from the evening load. Load barely moves it (batch dodges the peak); heat does (+4.6% at +7 °C).
- **Peak withdrawal** is at 14 h, from heat: +16% at +7 °C.
- **All feasible.** The worst peak is 2.23 MW, 87% of the 2.55 MW limit.

### 7.2 Water value × temperature

![Water value × temperature](../Reference_sensitivity/grid_water_temp.png)

- Going from $0 to $100/m³ saves at most 4.7% of water. Climate moves it ±15%.
- Saving gets pricey fast: the first ~1 m³ costs $7/m³, the next ~1.3 m³ costs $44/m³.
- It mostly bites around −3 to 0 °C (4–5% saved), where free cooling is a judgment call. When it's hot (+7 °C), there's almost nothing to trade (0.7%).
- Peak withdrawal drops more than the total: up to −12%.

### 7.3 Power limit × load

![Power limit × load](../Reference_sensitivity/grid_cap_load.png)

- A 1.95 MW limit (−8% vs the 2.11 MW peak) costs +$37/day (+0.7%).
- The trick is that batch just runs earlier; training doesn't change.
- With +20% load, 1.95 MW is infeasible.

### 7.4 Price spread × batch flexibility

![Price spread × flexibility](../Reference_sensitivity/grid_spread_delay.png)

- Flexibility value (12 h vs 2 h delay): $4/day flat, $21 at 0.5×, $62 at 1×, $112 at 1.5×.
- A 6 h delay gets 43–67% of that; 24 h adds nothing.
- Bigger spreads also bunch load into cheap hours, so peak power rises (1.99 → 2.13 MW).

## 8. Push each input until it breaks

Same one-at-a-time runs, but with wider ranges and finer steps: load −50…+50%, temperature −7…+15 °C (wet-bulb up to 25 °C), power limit 2.15…1.80 MW, water value $0…200/m³.

![Response curves](../Reference_sensitivity/response_curves.png)

- **Load:** fine up to +30%, infeasible at +40%. (§10 Q5: this break comes from the midnight cutoff, not the plant.)
  - It isn't power (the peak is only 2.16 MW at +30%). It's the 0.80 CPU limit: evening batch (1.8 load-h) has to finish by midnight, and there's no CPU room left.
  - A 0.85 limit makes +40% feasible again.
- **Temperature:** no break up to +15 °C. The steep part is −3 to +5 °C, where free cooling disappears.
  - Above that, water grows about 0.9%/°C (vs 2.2%/°C below), and electricity barely moves (+1.8% from +5 to +15 °C).
  - The peak stays ≤ 2.23 MW.
- **Power limit:** cheap down to 1.90 MW (+1.1%/day).
  - At 1.85 MW it costs +2.6%, because training pauses have to move (18–20, 23).
  - 1.80 MW is infeasible.
- **Water value:** flattens out near $100/m³. Going to $200 saves just 0.15 m³ more, about −5% water at most.

## 9. Electricity–water trade-off curves

Each curve is one scenario. We sweep the water value from $0 to $200/m³ and re-optimize everything. ★ marks the $13.50 baseline.
- Top row: where the curve sits (MWh vs m³).
- Bottom row: its shape (extra electricity $ vs m³ saved, both measured from the curve's own $0 point).

![Trade-off curves](../Reference_sensitivity/tradeoff_curves.png)

- **The scenario matters more than the water price.**
  - Going from $0 to $200 saves 2.4 m³ (5%).
  - Temperature −7 → +7 °C moves the curve from 40.6 to 54.5 m³.
  - Load ±20% moves it from 46.9 to 50.5 m³.
- **Load: same curve, just shifted.** All 5 bottom curves overlap: the first ~1 m³ costs ≤ $8/day, and 2.4 m³ costs $85–88/day.
- **Temperature: the shape changes.**
  - Mild (baseline): most room, 2.4 m³ for $87/day.
  - Cold (−7 °C): free cooling already runs 24 h, so saving water means switching it off. That gives 0.9 m³ for $80/day (+430 kWh).
  - Hot (+3/+7 °C): free cooling is already mostly or fully off. The only lever left is moving batch to cooler hours, which gives 0.5–0.8 m³ for $34–41/day. It also *cuts* kWh, so there's no kWh conflict, just pricier hours.
- **Price shape: small changes.**
  - The first ~1 m³ costs ≤ $18/day in all four cases.
  - Peak 6 h earlier: the training pauses already sit in the hot midday hours (11–14), so the cheap savings are taken at $0 (48.2 vs 48.7 m³). The rest costs more.
  - Flat price: training pauses chase water and land somewhere in the hot 13–18 window (the exact hours are arbitrary: 14 pause sets are within $1, §10 Q2). With the baseline price they stay at 17–20.
- **Price level** gives the same curve with relabelled points (×0.8 electricity price = ×1.25 water value), so it isn't plotted.
- MWh isn't monotone along a curve (top row) because the optimizer trades dollars and can buy more cheap-hour kWh to save water. Electricity $ always rises.

## 10. Checking ourselves: 11 questions

One test per question, all on the same baseline. Deep dives below the table.

| # | Question | Test | Answer |
|---|---|---|---|
| 1 | Bigger than DP grid error? | Re-solve 13 cases at batch step 0.01 → 0.00125 | **Yes.** Default grid is within $0.52, 0.015% water and 0.18% peak of the finest grid. The interaction (0.3–0.5%) and the weather rescheduling value ($0.10) don't move. |
| 2 | Unique optimum? | Forbid each chosen pause hour; count plans within $1 | **Baseline: yes.** Moving any pause costs $34–36/day. **Flat price: no.** 14 pause sets are within $1 (any 4 hours in 13–18). |
| 3 | Valid at the extremes? | Clamp chiller curves at their fitted range; count out-of-range hours | **Mostly.** Clamping adds 0–0.7% electricity, with about the same slope. −7 °C has 7 h with wet-bulb < 0 °C (freezing not modeled), and +15 °C has 7 h above the tower's 24 °C calibration. |
| 4 | Is one mild day representative? | Same tests on 5 synthetic + 5 NYC days | **Load yes, weather and water price no.** See below. |
| 5 | Midnight cutoff artifacts? | Start the planning day at 0, 6, 12, 18 h | **Yes.** At 6 or 12 h, +50% load works, and the baseline is $41–80/day cheaper with 1.2% less water. At 18 h even +20% fails. The +40% "break" is a horizon artifact. |
| 6 | Does fixed 4 K hide a lever? | Let C3 pick the approach (2–10 K) every hour | **Yes, a big one on warm days.** See below. |
| 7 | Realistic input ranges? | Compare with the 5 NYC trace days | **Price spread is ~10× smaller in reality** ($0.016–0.020 vs $0.19/kWh), so the price-driven values (rescheduling $555, flexibility $62) are upper bounds. Wet-bulb day-to-day range 10.4–14.9 °C, inside ±7 °C. 5 days is too few: we need a year. |
| 8 | Net water with the power plant? | Break-even grid intensity ω* = m³ saved ÷ kWh added | **Consumption: real saving. Withdrawal: often a net increase.** See below. |
| 9 | How much does perfect foresight inflate? | Plan on a noisy forecast, run on the real day | **Weather: nothing. Price timing: a lot. Load: breaks the CPU limit.** See below. |
| 10 | Do simple models show the same sensitivities? | Re-run the tests with C1, C2, W1, W3, W4, P1 | **No: right decisions, wrong predictions.** See below. |
| 11 | Is hourly peak withdrawal the right metric? | Cap hourly withdrawal at 95…70% of today's peak | **Peak barely moves.** −5% costs $2/day, −10% $25/day, −15% is infeasible. The peak (14 h) is set by inflexible load × afternoon weather. Which limit applies matters, so it should be a scenario input. |

### Q4. Other days

![Other days](../Reference_sensitivity/q4_days.png)

- **Load ±20% → ±4% water and electricity on all 10 days.** Robust.
- **Temperature ±3 °C → water −7 to +8% on 8 of 10 days, but not on hot days.**
  - Hot-dry: +3 °C gives *−1.9%* water. Water per kWh of heat falls from 1.80 to 1.71 L/kWh as the air warms. It's smooth (not noise), but the physics needs a check.
  - Hot-humid: +3 °C is infeasible (tower water > 32 °C).
- **Flat price → peak power −6 to −7%** on synthetic days, −2 to −3% on NYC days.
- **Pricing water: mild is the outlier.** $0 → $200 saves 5.0% on mild but 0.4–1.6% on the other 9 days. At $13.50 it saves ≈ 0 on most days.

### Q6. Tower approach as a decision

![Joint tower](../Reference_sensitivity/q6_joint.png)

- **At $13.50, a hot-dry day uses 17% less water (76.4 → 63.6 m³) and costs $143/day less.** Shoulder: −5%, −$38. Mild: −0.8%. Cold: no change.
- **The most pricing water can save goes from 1.1% to 19% (hot-dry) and from 1.6% to 7.8% (shoulder).**
- **Mild day, temperature sweep:** above +1 °C the joint tower uses 1.4–5.9% less water, for the same electricity (±0.1 MWh).
- So the fixed 4 K approach hides the main water lever on warm days. The water conclusions (TL;DR 1, 6) should be re-run with the joint tower.

### Q8. Net water, including the power plant

![Net water](../Reference_sensitivity/q8_netwater.png)

$\omega^*$ = m³ saved on site ÷ kWh added ($0 → $200). The saving is real only if the grid uses less than $\omega^*$. NY grid values come from *Electricity-Related Off-site Water Use and Emissions.md*.

- **Consumption: real.** The NY grid uses 0.24 L/kWh, below every $\omega^*$ (≥ 2.0).
  - If hydro evaporation counts (3.84 L/kWh), −7 °C becomes a net *loss* (−0.8 m³) and −3 °C ≈ 0.
- **Withdrawal: usually a net increase.** The grid withdraws 37 L/kWh.
  - Mild baseline at $13.50: −1.27 m³ withdrawn on site, but +3.66 m³ at the plant, so net +2.4 m³.
  - Only when kWh also falls (hot days, warm offsets) do both go down.

### Q9. Forecast errors

![Foresight](../Reference_sensitivity/q9_foresight.png)

Errors are hourly AR(1) (ρ 0.8). The plan's batch and training are kept; free cooling is re-chosen on the real day.
- **Temperature (σ 1.5 °C):** ≤ $0.53/day. Doesn't matter.
- **Price (σ 15%):** median $3/day, but 4 of 40 draws cost $24–108, when the error swaps which hour looks most expensive.
- **Price peak 1–2 h off: $51–242/day.** That's as large as the whole flexibility value ($62). Price timing is the forecast that matters.
- **Load (σ 5%): 19 of 40 plans break the 0.80 CPU limit,** because the optimizer packs batch right up to it.
  - A 5% / 7.5% CPU planning margin fixes 38/40 / 40/40 plans, for a median $6 / $9 per day.

### Q10. Simple models

![Simple models](../Reference_sensitivity/q10_models.png)

Each model plans with its own equations. Dots show what it predicts; the dashed line is the reference.
- **Load:** all predict +3.5–4.4% water. Fine.
- **Temperature:**
  - W1 sees −4% / +5% water (true −15% / +14%). W3 and W4 see 64–90% of the effect.
  - C1 predicts 0% electricity change with temperature (true −5% / +4%).
  - C2 gets −1.9% / +6.0% electricity (true −5.2% / +4.0%).
- **Pricing water:**
  - W1, W3, W4 and C1 predict that $200/m³ saves only 0.3–0.9 m³. Their plans actually save 2.3–2.5 m³ on the reference.
  - C2 sees no saving until $20/m³.
- **Decisions are nearly the same:** the true curves overlap, and regret is ≤ 0.2%.
- So the simple models schedule well but mispredict the outcomes, mainly weather → water and what pricing water buys.

---

**Caveats:** one plant and one synthetic day, simulated, not validated. No freeze limits, fixed approach, one climate.

**Files:**
- `Reference_sensitivity/` holds all CSVs and figures.
- Scripts: [reference_sensitivity.py](../reference_sensitivity.py) (§1–6), [reference_sensitivity_2d.py](../reference_sensitivity_2d.py) (§7.1), [reference_grids.py](../reference_grids.py) (§7.2–8 + TL;DR figure), [reference_tradeoff.py](../reference_tradeoff.py) (§9), [reference_questions.py](../reference_questions.py) (§10).
- `--plot` redraws without re-solving.
