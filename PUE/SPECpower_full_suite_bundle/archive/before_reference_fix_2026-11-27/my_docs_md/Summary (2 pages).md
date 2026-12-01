# Model complexity and decision quality in electricity- and water-aware data centers

## 1. Setup

A scheduler decides each hour when to run flexible jobs, whether to use free cooling, and how to split heat between a wet cooling tower and a dry (air-cooled) plant, to minimize electricity plus water cost. Each physical layer is modeled at several levels of detail. We ask how simpler models change the decisions, not only the predictions.

The simulated site is a made-up ~2 MW data center, run on 5 synthetic days and 5 NYC weekdays (May 13–17, 2024: real weather and prices, trace-shaped workloads). There are two setups:
- Tower-only: all heat goes to the tower, and we count IT, the chiller, the tower pump and the tower fan.
- Two-plant: heat is split between the wet and dry plants, and we also count UPS/PDU losses, hall fans, chilled-water pumps and a 30 kW fixed load. Its NYC sweep crosses 5 price adders with 3 tower-capacity shares, giving 75 scenario-days.

Colors: $\textcolor{blue}{\text{blue}}$ hourly inputs, $\textcolor{green}{\text{green}}$ decisions, $\textcolor{purple}{\text{purple}}$ fitted to data, $\textcolor{red}{\text{red}}$ fixed within a run (constants and assumptions). Everything else is computed. Power and heat in kW, water in L/h.

| Symbol                                                                                                                                           | Meaning                                                                                                              | Unit              |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------- | ----------------- |
| $\textcolor{blue}{T_{wb,t}}$, $\textcolor{blue}{T_{db,t}}$                                                                                       | outdoor wet-bulb and dry-bulb temperature; $\textcolor{blue}{T}=(\textcolor{blue}{T_{wb}},\textcolor{blue}{T_{db}})$ | °C                |
| $\textcolor{blue}{c_{e,t}}$                                                                                                                      | electricity price                                                                                                    | \$/kWh            |
| $\textcolor{blue}{u^{web}_t}$, $\textcolor{blue}{u^{inf}_t}$                                                                                     | fixed web (CPU) and inference (GPU) load                                                                             | fraction of fleet |
| $\textcolor{blue}{A^B_t}$                                                                                                                        | cumulative CPU batch arrivals                                                                                        | fleet-load-hours  |
| $\textcolor{green}{b_t}$                                                                                                                         | CPU batch work done                                                                                                  | fleet-load-hours  |
| $\textcolor{green}{g_t}$                                                                                                                         | GPU training on (1) or off (0)                                                                                       | –                 |
| $\textcolor{green}{s_t}$                                                                                                                         | share of heat sent to the wet plant                                                                                  | –                 |
| $\textcolor{green}{z_t}$                                                                                                                         | free cooling on (1) or off (0)                                                                                       | –                 |
| $\textcolor{green}{a_t}$                                                                                                                         | tower approach (target leaving water $-\,\textcolor{blue}{T_{wb}}$)                                                  | K                 |
| $\textcolor{purple}{\alpha,\beta,\beta_0,\beta_1,\kappa}$                                                                                        | power-curve coefficients (SPECpower, GPU benchmark)                                                                  | –                 |
| $\textcolor{purple}{A,B}$, $\textcolor{purple}{c}$                                                                                               | water-fit coefficients (USGS); Braun tower constant                                                                  | L/h, L/kWh; –     |
| $\textcolor{red}{N_h}$, $\textcolor{red}{P^{max}_h}$, $\textcolor{red}{P^{idle}_h}$                                                              | number of devices of type $h$; max and idle power                                                                    | –, kW, kW         |
| $\textcolor{red}{f_{net}}$, $\textcolor{red}{f_{host}}$                                                                                          | network/storage share (0.07); GPU host overhead (1.5)                                                                | –                 |
| $\textcolor{red}{k}$, $\textcolor{red}{\beta}$, $\textcolor{red}{\eta_m}$, $\textcolor{red}{k_{fan}}$                                            | COP slope (0.00498); pump heat (1.0104); motor efficiency (0.93); fan coefficient (0.01)                             | K⁻¹; –            |
| $\textcolor{red}{c_w}$                                                                                                                           | water price per m³ consumed (13.5)                                                                                   | \$/m³             |
| $\textcolor{red}{\overline P}$, $\textcolor{red}{\overline Q^{wet}}$, $\textcolor{red}{\overline Q^{dry}}$, $\textcolor{red}{\overline Q^{rej}}$ | facility power limit (2,550); plant and tower capacities                                                             | kW                |
| $P^{IT},P^{comp},P^{cool},P^{fac}$                                                                                                               | IT, compressor, cooling and facility electricity                                                                     | kW                |
| $Q^{plant},Q^{rej}$                                                                                                                              | heat to the cooling plants; heat the tower rejects                                                                   | kW                |
| $\phi$, $COP$                                                                                                                                    | free-cooled share of load; chiller efficiency                                                                        | –                 |
| $W^{cons},W^{wd},W^{dis}$                                                                                                                        | water consumed (evaporated), withdrawn, discharged                                                                   | L/h               |
| $u$, $p_h(u)$                                                                                                                                    | device load; power as a fraction of $\textcolor{red}{P^{max}_h}$                                                     | –                 |

## 2. Models

Three mappings, each at several levels; the reference is P3-W0-C3, giving 36 combinations:
$$\text{workload}\xrightarrow{\text{P}}P^{IT}\rightarrow Q^{plant},\qquad (Q^{plant},\textcolor{green}{s},\textcolor{blue}{T},\textcolor{green}{z},\textcolor{green}{a})\xrightarrow{\text{C}}(P^{cool},Q^{rej}),\qquad (Q^{rej},\textcolor{blue}{T},\text{tower state})\xrightarrow{\text{W}}W^{cons}$$

| Model | Defining relationship                                                                                                                            | What it captures                    |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------- |
| P1    | $p=\textcolor{purple}{\alpha}+\textcolor{purple}{\beta}u$                                                                                        | constant marginal power             |
| P2    | $p=\textcolor{purple}{\alpha}+\textcolor{purple}{\beta}u+\textcolor{purple}{\kappa}u^2$                                                          | smooth load-dependent power         |
| P3    | $p=\textcolor{purple}{\alpha}+\textcolor{purple}{\beta_0}\min(u,0.1)+\textcolor{purple}{\beta_1}(u-0.1)_++\textcolor{purple}{\kappa}(u-0.1)_+^2$ | different behavior near idle        |
| P4    | P3 + memory and FP32 activity (prediction only)                                                                                                  | job-specific GPU power              |
| C1    | constant COP                                                                                                                                     | fixed cooling efficiency            |
| C2    | COP from wet-bulb + free cooling                                                                                                                 | weather-dependent cooling           |
| C3    | Braun tower, 4 staged chillers, part load, cubic fan                                                                                             | load- and control-dependent cooling |
| W1    | $\textcolor{purple}{A}+\textcolor{purple}{B}Q^{rej}$                                                                                             | heat                                |
| W2    | $A(\textcolor{blue}{T})+\textcolor{purple}{B}Q^{rej}$                                                                                            | heat + additive weather             |
| W3    | $A(\textcolor{blue}{T})+B(\textcolor{blue}{T})Q^{rej}$                                                                                           | heat × weather                      |
| W0    | Braun tower evaporation                                                                                                                          | tower operating state               |

Here $u$ is a device's load and $p_h(u)$ is its power as a fraction of $\textcolor{red}{P^{max}_h}$ (P1–P3 above), $T=(\textcolor{blue}{T_{wb}},\textcolor{blue}{T_{db}})$, and $A,B$ are computed from fitted coefficients.

The simple chain (tower-only, C2, W3, above minimum flow, design temperature differences):
$$
\begin{aligned}
P^{IT}_t&=(1+\textcolor{red}{f_{net}})\big(P^{CPU}_t+P^{inf}_t+P^{train}_t\big)\\
P^{CPU}_t&=\sum_{h\in\mathrm{CPU}}\textcolor{red}{N_h}\,\textcolor{red}{P^{max}_h}\,p_h\big(\textcolor{blue}{u^{web}_t}+\textcolor{green}{b_t}\big)\\
P^{inf}_t&=\textcolor{red}{f_{host}}\sum_{h\in\mathrm{inf}}\textcolor{red}{N_h}\,\textcolor{red}{P^{max}_h}\,p_h\big(\textcolor{blue}{u^{inf}_t}\big)\\
P^{train}_t&=\textcolor{red}{f_{host}}\sum_{h\in\mathrm{train}}\textcolor{red}{N_h}\big[\textcolor{green}{g_t}\,\textcolor{red}{P^{max}_h}\,p_h(1)+(1-\textcolor{green}{g_t})\,\textcolor{red}{P^{idle}_h}\big]
\end{aligned}\tag{1}
$$
$$\frac1{COP}=\textcolor{red}{k}\big[\max(\textcolor{blue}{T_{wb}},14)+1\big],\qquad \phi=\textcolor{green}{z_t}\,\mathrm{clip}\Big(\frac{12.5-\textcolor{blue}{T_{wb}}}{6},0,1\Big) \tag{2}$$
$$P^{comp}=\frac{(1-\phi)P^{IT}}{COP},\qquad Q^{rej}=\textcolor{red}{\beta}\big(P^{IT}+P^{comp}\big),\qquad \frac{P^{fac}}{P^{IT}}=(1+e)\Big[1+\frac{\textcolor{red}{\beta}-1}{\textcolor{red}{\eta_m}}+\textcolor{red}{k_{fan}}\textcolor{red}{\beta}\Big],\ e=\frac{1-\phi}{COP} \tag{3}$$
$$W^{cons}=\max\big(0,A(\textcolor{blue}{T})+B(\textcolor{blue}{T})Q^{rej}\big),\qquad W^{wd}=\tfrac43W^{cons},\qquad W^{dis}=\tfrac13W^{cons} \tag{4}$$
$\textcolor{red}{k}=0.00498$ K⁻¹, $\textcolor{red}{\beta}=1.0104$ (pump heat), $\textcolor{red}{\eta_m}=0.93$, $\textcolor{red}{k_{fan}}=0.01$, $\textcolor{red}{f_{net}}=0.07$, $\textcolor{red}{f_{host}}=1.5$. Exact equations for every model, with sensitivities: appendix A.

## 3. Optimization

For each model combination $m=(P_i,W_j,C_k)$:
$$
\begin{aligned}
\min_{\textcolor{green}{b},\textcolor{green}{g},\textcolor{green}{s},\textcolor{green}{z},\textcolor{green}{a}}\quad & \sum_{t=1}^{24}\Big[\textcolor{blue}{c_{e,t}}\,P^{fac}_{m,t}+\frac{\textcolor{red}{c_w}}{1000}\,W^{cons}_{m,t}\Big]\Delta t\\
\text{s.t.}\quad & \textcolor{blue}{A^B_{t-12}}\le\textstyle\sum_{\tau\le t}\textcolor{green}{b_\tau}\le\textcolor{blue}{A^B_t}, && t=1,\dots,24\\
& \textstyle\sum_t\textcolor{green}{b_t}=3.6,\qquad \sum_t\textcolor{green}{g_t}=20\\
& \textcolor{blue}{u^{web}_t}+\textcolor{green}{b_t}\le0.8 && t=1,\dots,24\\
& P^{fac}_{m,t}\le\textcolor{red}{\overline P},\quad \textcolor{green}{s_t}\,Q^{plant}_{m,t}\le\textcolor{red}{\overline Q^{wet}},\quad (1-\textcolor{green}{s_t})\,Q^{plant}_{m,t}\le\textcolor{red}{\overline Q^{dry}},\quad Q^{rej}_{m,t}\le\textcolor{red}{\overline Q^{rej}} && t=1,\dots,24\\
& \big(P^{fac}_{m,t},Q^{plant}_{m,t},Q^{rej}_{m,t},W^{cons}_{m,t}\big)=\mathcal M_m\big(\textcolor{green}{b_t},\textcolor{green}{g_t},\textcolor{green}{s_t},\textcolor{green}{z_t},\textcolor{green}{a_t};\ \textcolor{blue}{T_{wb,t}},\textcolor{blue}{T_{db,t}},\textcolor{blue}{u^{web}_t},\textcolor{blue}{u^{inf}_t}\big) && t=1,\dots,24\\
& \textcolor{green}{b_t}\in\{0,0.005,\dots\},\quad \textcolor{green}{g_t}\in\{0,1\},\quad \textcolor{green}{s_t}\in\{0,0.1,\dots,1\},\quad \textcolor{green}{z_t}\in\mathcal Z_m,\quad \textcolor{green}{a_t}\in\mathcal A_m(\textcolor{green}{z_t}) && t=1,\dots,24
\end{aligned}
$$
$$\mathcal Z_m=\begin{cases}\{0\}&\text{C1}\\\{0,1\}&\text{C2, C3}\end{cases},\qquad \mathcal A_m(z)=\begin{cases}\{2,3,4,5,6,7,8,10\}\ \text{K}&\text{C3 with joint control, }z\in\{0,1\}\\\{4\}\ \text{K}&\text{otherwise}\end{cases}$$
($\textcolor{green}{a_t}$ is the tower approach target, i.e. the fan decision: fan speed follows from it. A choice may not raise condenser water above 32 °C.)
**Notes meeting**
- Loss of water:
	- Max withdrawal 
	- Recycling
	- Usage
- Scheduling
	- objective weights
	- the uniform utilization may not be the most efficient (add it?)
		- in reality, there a lot of spatial heterogeneity 
		- cooling also changes depending on the location
		- 


Evaluation against the reference $R=$ P3-W0-C3:
$$\text{feasible}_m\iff \textcolor{green}{d^*_m}\text{ meets the constraints under }\mathcal M_R,\qquad \text{Regret}_m=100\,\frac{J_R(\textcolor{green}{d^*_m})-J_R(\textcolor{green}{d^*_R})}{J_R(\textcolor{green}{d^*_R})}$$

Notes:
- $\mathcal M_m$ is model $m$'s physical chain (section 2, exact form in appendix A). Each combination optimizes with its own $\mathcal M_m$, so changing $m$ changes both the objective and the feasible set.
- $\textcolor{red}{c_w}=\$13.5$ per m³ consumed: \$2/m³ withdrawn × 4/3 plus \$2.5/m³ discharged × 1/3 (COC 4), plus an assumed \$10/m³ scarcity value.
- $\textcolor{green}{b_t}$ is CPU batch work in fleet-load-hours. $\textcolor{blue}{A^B_t}$ is cumulative arrivals in the same units, rounded to 0.005 steps; the lower bound $\textcolor{blue}{A^B_{t-12}}$ is the 12 h deadline. Training runs 20 of 24 hours.
- Tower-only fixes $\textcolor{green}{s_t}=1$. The power limit is $\textcolor{red}{\overline P}=2550$ kW, and total cooling capacity is 1.2 × the design peak heat (half wet, half dry in two-plant).
- The approach sets a tower target $T^{set}_t=\max(\textcolor{blue}{T_{wb,t}}+\textcolor{green}{a_t},\textcolor{red}{T^{floor}})$, with $\textcolor{red}{T^{floor}}=18$ °C, or 10.5 °C with free cooling. The actual water temperature comes from $\mathcal M_m$ and can be warmer (fan at 100%) or colder (fan at its 15% minimum). Tower-water flow is a fixed rule inside $\mathcal M_m$, not a decision.
- Solution: for each hour and each $(\textcolor{green}{b_t},\textcolor{green}{g_t},\textcolor{green}{s_t})$ we take the cheapest feasible $(\textcolor{green}{z_t},\textcolor{green}{a_t})$, then solve the schedule by dynamic programming over $(\sum \textcolor{green}{b_\tau}/0.005,\sum \textcolor{green}{g_\tau})$ from $(0,0)$ to $(720,20)$. The result is optimal over these discrete choices.
- Failures are false feasibility (the plan breaks $R$'s limits) or false infeasibility (no plan, while $R$ finds one in every scenario). Regret covers feasible plans, computed two ways: *re-pick* ($R$ keeps $b,g,s$ and re-chooses $z,a$) and *kept* (all of $\textcolor{green}{d^*_m}$ kept).

## 4. Results and insights

### 4.1 IT power: better prediction doesn't guarantee feasible plans

<img src="../Summary_figs/power_models.png" width="100%">

*Fig. 1. GPU power vs load (left) and held-out prediction error (right).*

<img src="../Summary_figs/p2_dry_capacity.png" width="100%">

*Fig. 2. One schedule, model's own prediction (blue) vs reference (orange): dry-plant load, % of capacity, 24 h (NYC May 15, 75% wet capacity, \$0.06/kWh adder).*

P3 predicts best (1.5–1.6% WAPE), and P2 beats P1. Yet every combination with P2 returns plans that break the reference's limits in 35–59 of 75 two-plant scenarios, while P1 and P3 never do.

Fig. 2 shows why. P2's schedule leaves only $H_t=$ 0–1.5 kW of headroom on the 716 kW dry plant, while it underpredicts that load by $\epsilon_t=$ 6.6–7.4 kW (about 1%). The limit breaks exactly when $\epsilon_t>H_t$, which happens in 12 hours. P1 overpredicts in this case, so it keeps a margin.

P2's error starts in IT power: against P3 it overstates CPU power at 50–80% load and understates training power by 28 kW. It shows up as a cooling violation, through $Q^{dry}_R-\widehat Q^{dry}=(1-\textcolor{green}{s})(Q^{plant}_R-\widehat Q^{plant})$. Separately, every curve struggles with GPU jobs it hasn't seen (11.5–13.6% error), and adding activity data (P4) brings that down to 6.2%.

So what matters is how big an error is, and which way it points, compared with the headroom left. And an error in one layer can break a limit in another.

### 4.2 Cooling: free cooling depends on load as well as weather

<img src="../Summary_figs/cooling_intensity.png" width="100%">

*Fig. 3. Compressor and total cooling electricity per kW of load (tower-only, $\textcolor{blue}{T_{db}}=\textcolor{blue}{T_{wb}}+5$, whichever mode uses less electricity). C1 and C2 don't depend on load per kW; C3 is shown at three loads.*

C1 sits at 164 W/kW of compressor power (188 W/kW total) in any weather. C2's compressor power falls to zero below 6.5 °C, though pumps and fans still run, and rises with slope $\textcolor{red}{k}$ above 14 °C. C3's compressor power reaches zero only below 6.1, 4.1 and 0.2 °C at 30, 60 and 90% load, because its tower can't hold a 4 K approach in cold air. On the 10 test days, C2 asked for free cooling in 11 hours where C3 had none.

How much free cooling is available depends on the load and on how the tower runs, so weather alone can't tell you.

### 4.3 Cooling: some errors are inherent to the model

<img src="../Tower_Results_figs/E1_economizer_net.png" width="100%">

*Fig. 4. Free cooling forced on vs off (C3/W0, 60% load, 4 K target): electricity (left), water (right).*

In C3/W0, forcing free cooling on uses more water at about 3–12 °C wet-bulb, even though the tower dumps less heat, and more total cooling electricity at 10.4–12.1 °C, because the fan's extra power outweighs the compressor savings. C2 can't show either effect: it scales pump and fan with heat, so free cooling never raises its electricity, and W1–W3 rise with heat without seeing the mode, so free cooling never raises their water. With $\textcolor{blue}{c_{e,t}}>0$ and both modes feasible, C2 with W1–W3 always prefers free cooling when $\phi>0$. The reference turns it off when $\textcolor{red}{c_w}>\textcolor{blue}{c_{e,t}}S_E/D_V$ ($S_E$ kWh saved, $D_V$ m³ extra), about 9.5–10.4 °C here.

These wrong choices come from how the simple models are built, and re-fitting their parameters can't remove them.


**Notes**
1. Write down and better show this tradeoff between my gains on free cooling and the power consumed by the pump on the free cooling, specially for different temperatures/weathers.
	1. Get a specific case where free cooling is not sufficient (just simulation / when it can happen / scenario)
	2. 

2. Insights to focus on: 
	1. 


### 4.4 Cooling: scheduling quality and control quality differ

| Max regret (P3, W0 held fixed) | Re-pick | Kept |
|---|---:|---:|
| C1, tower-only (10 days) | 0.44% | 7.1% |
| C2, tower-only (10 days) | 0.44% | 0.53% |
| C1, two-plant (75 scenario-days) | 13.67% | 13.70% |
| C2, two-plant (75 scenario-days) | 2.05% | 2.08% |

In the tower-only setup, C1's schedules look fine when the reference picks free cooling for it. With its own controls, which never use free cooling, it costs up to 7.1% more. When we separate the C2-vs-C3 gap into a model part and a decision part (appendix C), C2's decisions cost at most 0.28% more under C3, but they change water use by up to 2.23%.

A model can schedule well and still control the plant poorly, and two plans with similar cost can use quite different amounts of water.

### 4.5 Water: better water predictions don't necessarily improve decisions

<img src="../Summary_figs/water_marginal.png" width="49%"> <img src="../Summary_figs/dryness.png" width="49%">

*Fig. 5. Left: USGS average water per kWh rejected (black) vs each model's marginal water for one more kWh, by wet-bulb. W1 and W2 are flat. Right: C3/W0 water per kWh vs air dryness at fixed wet-bulb (tower-only, 60% load). The drop on the 8 °C curve is where the cost rule switches free cooling off.*

Against USGS estimates, W2 (weather added) does worse than W1 (13–17% vs 12.5%), while W3, where weather changes water per unit of heat, gets to 1.8–1.9%. Yet W1 and W3 both give regret ≤ 0.16% when only the water model changes. Decisions depend on the water used by one more kWh and on how candidate schedules differ, not on the average. One possible reason, which we haven't tested: if the tower runs under every candidate, the intercept $A(\textcolor{blue}{T})$ adds the same cost to all of them.

Weather also pulls the two resources apart. At fixed wet-bulb, drier air raises water per kWh (1.09 → 2.22 L/kWh as $\textcolor{blue}{T_{db}}-\textcolor{blue}{T_{wb}}$ goes from 2 to 20 K at $\textcolor{blue}{T_{wb}}=15$ °C), while C2 electricity doesn't change. So the hot-dry day withdraws 27% more water than the hot-humid day at a lower PUE.

Tower fan speed matters for water. On measured pilot-tower data, adding it (W4) cuts W3's error by about a third (9.5 → 6.0 L/h on an independent campaign). Letting C3 choose the tower approach every hour, which in effect chooses fan speed, cuts tower-only water by 5.3% (synthetic) and 1.2% (NYC), for +0.3% / −0.1% energy. With W4 in the optimizer, the same decision is predicted to save only 2.7% / 0.1%. Its choices are just as cheap under W0, so the size of the saving, not the decision, depends on the water model.

Better average water predictions don't automatically give better decisions, and a lower PUE doesn't mean a lower WUE.

### 4.6 Combinations: simplifications interact

<img src="../Summary_figs/combos_matrix.png" width="100%">

*Fig. 6. All 36 combinations, two-plant NYC sweep. Top: failed plans out of 75 (reference-infeasible + no plan found). Bottom: max regret, controls kept, feasible plans only (P2's lower regret covers only its few feasible plans).*

In these experiments, the power model mainly affects feasibility, the cooling model strongly affects cost and missed plans, and the water model barely matters: within a row, regret moves by ≤ 0.16 points and failures by ≤ 3. P1 with C1 misses a plan in 20 of 75 cases, against 5 for C1 with P3. P2 with C1 breaks limits in 50–53% of its returned plans, against 60–64% for P2 with C3, but misses 5 plans. Whether that's errors cancelling or C1 narrowing the feasible set isn't tested yet. Tower-only, every one of the 36 combinations stays feasible (max re-pick regret 0.44%). That setup has no wet/dry decision, but it also differs in accounting boundary and capacities.

Models have to be tested together, because one simplification can help one measure while hurting another.

### 4.7 Objectives: saving one resource can cost another

<img src="../Summary_figs/frontier.png" width="60%">

*Fig. 7. Two-plant, synthetic days, jobs fixed: raising the water scarcity value from \$0 to \$50/m³ cuts tower water 38–61% at 60–85 kWh per m³ saved.*

Saving 1 m³ of on-site water costs 60–85 kWh by shifting operation on synthetic days, 58–64 kWh in NYC, and 26–32 kWh by shrinking the tower. At \$0.10/kWh, that's worth it above \$6–8.50, \$5.80–6.40 and \$2.60–3.20 per m³ (capacity excludes capital cost). Counting power-plant water (NY grid, average attribution: 36.6 L/kWh withdrawn, 0.24 L/kWh consumed), drier cooling lowers total consumption in every case but raises total withdrawal for operating shifts. That happens whenever $\frac{1000\cdot4/3}{\omega^{wd}}<\frac{\Delta E}{\Delta V}<\frac{1000}{\omega^{cons}}$.

Cost, water consumed and water withdrawn can each point to a different cooling choice.

## Limitations and next steps

All results are relative to the P3-W0-C3 reference, not measured plant data. Equipment curves are assumed (COP ≈ 13 at the condenser floor is high). It's one made-up site with synthetic and trace-shaped loads, the 2,550 kW limit sits near the edge of feasibility, and there's no real winter data. Off-site water uses average grid factors, not the effect at the margin. Parameter and control assumptions matter as much as model structure: GPU-node power moves energy by ±8%, and running the tower fan at full speed adds 13–16% water on the two-plant synthetic days (3% on average, at most 9.1%, tower-only).

Some of the next steps are already partly covered. The NYC sweep varies the tower's share of capacity (25–75%) and the electricity price. The water scarcity value was swept from \$0 to \$100/m³ for all 36 combinations, with jobs fixed. The tower approach was optimized in free-cooling hours, where it gained under 0.1% per day.

Still to do:
- compare P2/C1 vs P2/C3 on identical candidate schedules;
- vary total capacity and the power limit;
- re-optimize schedules under different water weights (including off-site water or CO₂) and score each combination's regret and feasibility;
- add water budgets;
- vary workload flexibility;
- optimize the tower approach in every hour, and the tower flow.


----

----


## Appendix


### A. Exact model equations and sensitivities

Sensitivities hold at fixed $\textcolor{green}{z_t}$, $\textcolor{green}{a_t}$, $\textcolor{green}{s_t}$ and weather, with a fixed number of chillers on (C3), flow above its minimum (else $\partial Q^{rej}/\partial Q_0=1$), and W1–W3 on their unclipped branch (else $\partial W=0$). Equations as implemented (`cooling_sim.py`, `refine_water_validation.py`). Powers and heat in kW, water in L/h, temperatures in °C. $u$ = device load, $\ell\in\{wet,dry\}$, $\textcolor{red}{T_e}=10$ °C, $\Delta \textcolor{blue}{T_{wb}}=\textcolor{blue}{T_{wb}}-10.43$, $\Delta \textcolor{blue}{T_{db}}=\textcolor{blue}{T_{db}}-14.81$. $W=0$ when $Q^{rej}=0$.

| Layer    | Model | Equation                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Sensitivity                                                                                                                                                                                                                                                                              |
| -------- | ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| IT power | P1    | $p=\,\textcolor{purple}{\alpha}+\textcolor{purple}{\beta}u$                                                                                                                                                                                                                                                                                                                                                                                                                                                        | $p'=\textcolor{purple}{\beta}$                                                                                                                                                                                                                                                           |
|          | P2    | $p=\textcolor{purple}{\alpha}+\textcolor{purple}{\beta}u+\textcolor{purple}{\kappa}u^2$                                                                                                                                                                                                                                                                                                                                                                                                                            | $p'=\textcolor{purple}{\beta}+2\textcolor{purple}{\kappa}u$                                                                                                                                                                                                                              |
|          | P3    | $p=\textcolor{purple}{\alpha}+\textcolor{purple}{\beta_0}\min(u,0.1)+\textcolor{purple}{\beta_1}v+\textcolor{purple}{\kappa}v^2,\ v=(u-0.1)_+$                                                                                                                                                                                                                                                                                                                                                                     | $p'=\textcolor{purple}{\beta_0}\ (u<0.1);\ \textcolor{purple}{\beta_1}+2\textcolor{purple}{\kappa}v\ (u>0.1)$                                                                                                                                                                            |
|          | P4    | $p=p_3+\textcolor{purple}{\gamma_m}\mathrm{mem}+\textcolor{purple}{\gamma_f}\mathrm{fp32}\,(+\textcolor{purple}{\gamma_u}\mathrm{util})$ (benchmark only)                                                                                                                                                                                                                                                                                                                                                          | $\partial p/\partial u=p_3'$ at fixed activity                                                                                                                                                                                                                                           |
| Cooling  | C1    | $\phi=0,\ P^{ch}_\ell=Q^\ell/\textcolor{red}{COP_{ref,\ell}},\ P^{fan}=\textcolor{red}{k_{fan}}Q^{rej}$                                                                                                                                                                                                                                                                                                                                                                                                            | $\partial P^{ch}/\partial Q=1/\textcolor{red}{COP_{ref}};\ \partial P^{ch}/\partial \textcolor{blue}{T}=0$                                                                                                                                                                                                 |
|          | C2    | $1/COP=\textcolor{red}{k}(T_c-\textcolor{red}{T_e}),\ T_c=\max(\textcolor{blue}{T_{wb}}+\textcolor{green}{a_t}+5+2,25),\ \phi^{wet}=\textcolor{green}{z_t}\,\mathrm{clip}\big(\tfrac{\textcolor{red}{T^{chws}}+\Delta T^{chw}-\textcolor{blue}{T_{wb}}-\textcolor{green}{a_t}-\textcolor{red}{\Delta T_{HX}}}{\Delta T^{chw}},0,1\big),$ $P^{ch}_{wet}=(1-\phi^{wet})Q^{wet}/COP,\ P^{fan}=\textcolor{red}{k_{fan}}Q^{rej}$ ($\textcolor{green}{a_t}=4$ K)                                                                                             | $\partial P^{ch}/\partial Q^{wet}=(1-\phi)/COP;$ $\partial P^{ch}/\partial \textcolor{blue}{T_{wb}}=Q^{wet}\big[(1-\phi)\textcolor{red}{k}\mathbb 1\{\textcolor{blue}{T_{wb}}+\textcolor{green}{a_t}+7>25\}+\tfrac{\textcolor{green}{z_t}\mathbb 1\{0<\phi<1\}}{\Delta T^{chw}COP}\big]$ |
|          | C3    | $T^{tw}$ from Braun (step 6) with target setpoint $\max(\textcolor{blue}{T_{wb}}+\textcolor{green}{a_t},\textcolor{red}{T^{floor}}(\textcolor{green}{z_t}))$; $T_c=\max(\max(T^{tw},18)+\Delta T^{cw}+2,25)$; $\phi$ from step 3 with $T^{tw}$; $n=\lceil Q^c/(\textcolor{red}{\overline Q_\ell}/4)-10^{-9}\rceil,\ r=\max(\tfrac{Q^c}{\max(n,1)\textcolor{red}{\overline Q_\ell}/4},0.25),$ $P^{ch}=\tfrac{n\textcolor{red}{\overline Q_\ell}}{4COP}(0.0637+0.5849r+0.3528r^2),\ P^{fan}=\textcolor{red}{k_{fan}}\textcolor{red}{\overline Q^{rej}}v^3$ | $\partial P^{ch}/\partial Q^c=(0.5849+0.7056r)/COP\ (r>0.25),\ 0\ (r<0.25)$, jumps when $n$ changes; $\partial P^{fan}/\partial v=3\textcolor{red}{k_{fan}}\textcolor{red}{\overline Q^{rej}}v^2$; $T^{tw},v$ via step 6                                                                 |
| Water    | W1    | $W=\max\big(0,\textcolor{purple}{-0.00095}\textcolor{red}{\overline Q^{rej}}+\textcolor{purple}{1.12522}Q^{rej}\big)$                                                                                                                                                                                                                                                                                                                                                                                           | $\partial W/\partial Q=1.12522;\ \partial W/\partial \textcolor{blue}{T}=0$                                                                                                                                                                                                                                |
|          | W2    | $W=\max\big(0,\textcolor{red}{\overline Q^{rej}}(\textcolor{purple}{0.00779}-\textcolor{purple}{0.01321}\Delta \textcolor{blue}{T_{wb}}+\textcolor{purple}{0.02073}\Delta \textcolor{blue}{T_{db}})+\textcolor{purple}{1.10926}Q^{rej}\big)$                                                                                                                                                                                                                                                                                                        | $\partial W/\partial Q=1.10926;\ \partial W/\partial \textcolor{blue}{T_{wb}}=-0.01321\,\textcolor{red}{\overline Q^{rej}};\ \partial W/\partial \textcolor{blue}{T_{db}}=0.02073\,\textcolor{red}{\overline Q^{rej}}$                                                                                                                                         |
|          | W3    | $W=\max\big(0,A(\textcolor{blue}{T})+B(\textcolor{blue}{T})Q^{rej}\big),\ A=\textcolor{red}{\overline Q^{rej}}(\textcolor{purple}{-0.00055}+\textcolor{purple}{0.00019}\Delta \textcolor{blue}{T_{wb}}+\textcolor{purple}{0.00003}\Delta \textcolor{blue}{T_{db}}),$ $B=\textcolor{purple}{1.12032}-\textcolor{purple}{0.02378}\Delta \textcolor{blue}{T_{wb}}+\textcolor{purple}{0.03601}\Delta \textcolor{blue}{T_{db}}$                                                                                                                                                                                                  | $\partial W/\partial Q=B(\textcolor{blue}{T});\ \partial W/\partial \textcolor{blue}{T_{wb}}=0.00019\,\textcolor{red}{\overline Q^{rej}}-0.02378\,Q^{rej};\ \partial W/\partial \textcolor{blue}{T_{db}}=0.00003\,\textcolor{red}{\overline Q^{rej}}+0.03601\,Q^{rej}$                                                                                                           |
|          | W0    | $W=3600\,\dot m_a\max(w_{out}-w_{in},0)$, Braun tower (step 6)                                                                                                                                                                                                                                                                                                                                                                                                                                                          | numerical, depends on $v,T^{tw},\textcolor{green}{z_t},\textcolor{green}{a_t}$                                                                                                                                                                                                                                                 |

The full calculation for one hour, step by step.

**Helper: pump loop (L).** A loop that carries heat $Q_{in}$ at design rise $\textcolor{red}{\Delta T^d}$, pressure rise $\textcolor{red}{\Delta p}$ and design flow $\textcolor{red}{\dot V^d}$ needs flow and pump heat
$$\dot V=\max\Big(\textcolor{red}{F_{min}}\textcolor{red}{\dot V^d},\ \frac{Q_{in}}{\textcolor{red}{\rho c_p}\textcolor{red}{\Delta T^d}-\textcolor{red}{\Delta p}/\textcolor{red}{\eta_h}}\Big),\qquad W=\frac{\dot V\,\textcolor{red}{\Delta p}}{\textcolor{red}{\eta_h}},\qquad \Delta T=\frac{Q_{in}+W}{\textcolor{red}{\rho c_p}\dot V}$$
(the code reaches this with 4 fixed-point passes). Above minimum flow, $Q_{in}+W=\textcolor{red}{\beta}Q_{in}$; at minimum flow, $W$ is constant.

**Step 1: IT power.**
$$P^{IT}=(1+\textcolor{red}{f_{net}})\Big[\sum_{CPU}\textcolor{red}{N_h}\textcolor{red}{P^{max}_h}p(\textcolor{blue}{u^{web}}+\textcolor{green}{b_t})+\textcolor{red}{f_{host}}\sum_{inf}\textcolor{red}{N_h}\textcolor{red}{P^{max}_h}p(\textcolor{blue}{u^{inf}})+\textcolor{red}{f_{host}}\sum_{train}\textcolor{red}{N_h}\big(\textcolor{green}{g_t}\textcolor{red}{P^{max}_h}p(1)+(1-\textcolor{green}{g_t})\textcolor{red}{P^{idle}_h}\big)\Big]$$

**Step 2: heat sent to the cooling plants.** Tower-only: $Q^{plant}=P^{IT}$. Two-plant adds electrical losses, hall fans and the chilled-water pump (L with 6 K, 200 kPa):
$$Q^{elec}=(1+\textcolor{red}{\ell_{PDU}})(1+\textcolor{red}{\ell_{UPS}})P^{IT},\qquad P^{hall}=\textcolor{red}{k_{hall}}Q^{elec},\qquad Q^{plant}=Q^{elec}+P^{hall}+W^{chw},\qquad \Delta T^{chw}=\frac{Q^{plant}}{\textcolor{red}{\rho c_p}\dot V^{chw}}$$
The split decision divides it: $Q^{wet}=\textcolor{green}{s_t}Q^{plant}$, $Q^{dry}=(1-\textcolor{green}{s_t})Q^{plant}$.

**Step 3: free-cooled share.** Return water at $\textcolor{red}{T^{chws}}+\Delta T^{chw}$ is pre-cooled toward the tower water (wet) or the outdoor air (dry, C3 only):
$$\phi^{wet}=\textcolor{green}{z_t}\,\mathrm{clip}\Big(\frac{\textcolor{red}{T^{chws}}+\Delta T^{chw}-T^{tw}-\textcolor{red}{\Delta T_{HX}}}{\Delta T^{chw}},0,1\Big),\qquad \phi^{dry}=\mathrm{clip}\Big(\frac{\textcolor{red}{T^{chws}}+\Delta T^{chw}-\textcolor{blue}{T_{db}}-\textcolor{red}{\Delta T_{dry}}}{\Delta T^{chw}},0,1\Big)$$
$T^{tw}=\textcolor{blue}{T_{wb}}+\textcolor{green}{a_t}$ in C2, and the Braun tower water (step 6) in C3.

**Step 4: chiller power.** The chillers cool what's left, $Q^c_\ell=(1-\phi^\ell)Q^\ell$, with the COP and staging of the model table above. The COP slope and the dry condensing temperature are
$$\textcolor{red}{k}=\frac{\textcolor{red}{T_e^{ref}}+273.15}{\textcolor{red}{COP_{ref}}\,(\textcolor{red}{T_e}+273.15)\,(\textcolor{red}{T_c^{ref}}-\textcolor{red}{T_e^{ref}})},\qquad T_c^{dry}=\max(\textcolor{blue}{T_{db}}+12,\,25)$$

**Step 5: heat the tower must reject.** The wet plant's heat plus its compressor work, plus the condenser pump (L with 5 K, 150 kPa):
$$Q_0=Q^{wet}+P^{ch}_{wet},\qquad Q^{rej}=Q_0+W^{cw}\ \big(=\textcolor{red}{\beta}Q_0\text{ above minimum flow}\big),\qquad P^{cw}=W^{cw}/\textcolor{red}{\eta_m}$$

**Step 6: tower water temperature, fan and evaporation (Braun, C3 and W0).**

(a) Air state from the weather:
$$p_s(\textcolor{blue}{T})=0.61078\,e^{17.27T/(T+237.3)},\quad w_s=\frac{0.62198\,p_s}{\max(101.325-p_s,10^{-4})},\quad h_s=1.006T+w_s(2501+1.86T)$$
$$w_{in}=\mathrm{clip}\Big(\frac{(2501-2.326\textcolor{blue}{T_{wb}})w_s(\textcolor{blue}{T_{wb}})-1.006(\textcolor{blue}{T_{db}}-\textcolor{blue}{T_{wb}})}{2501+1.86\textcolor{blue}{T_{db}}-4.186\textcolor{blue}{T_{wb}}},10^{-5},0.05\Big),\qquad h_{in}=1.006\textcolor{blue}{T_{db}}+w_{in}(2501+1.86\textcolor{blue}{T_{db}})$$
(b) Leaving water $T^{tw}$ from the heat balance, with water flow $\dot m_w=\textcolor{red}{\dot m_w^{des}}\max(\textcolor{red}{F_{min}},Q^{rej}/\textcolor{red}{\overline Q^{rej}})$, range $R=Q^{rej}/(\dot m_wc_{p,w})$ and air flow $\dot m_a$:
$$Q^{rej}=\varepsilon\,\dot m_a\big[h_s(T^{tw}+R)-h_{in}\big],\quad \varepsilon=\frac{1-e^{-NTU(1-m^*)}}{1-m^*e^{-NTU(1-m^*)}},\quad m^*=\frac{\dot m_a c_s}{\dot m_wc_{p,w}},\quad c_s=\frac{h_s(T^{tw}+R)-h_s(T^{tw})}{R},\quad NTU=\textcolor{purple}{c}\Big(\frac{\dot m_w}{\dot m_a}\Big)^{0.4}$$
($\varepsilon=NTU/(1+NTU)$ if $|1-m^*|\le10^{-6}$; $\textcolor{purple}{c}$ is calibrated to $T^{tw}=28$ °C at 35/24 °C, $R=5$ K, $\dot m_w/\textcolor{red}{G^{des}}=1.25$.)

(c) Fan: the smallest air flow that reaches the target, within 15–100% of design:
$$\dot m_a=\min\big\{m\in[0.15,1]\textcolor{red}{G^{des}}:\ T^{tw}(m)\le\max(\textcolor{blue}{T_{wb}}+\textcolor{green}{a_t},\,\textcolor{red}{T^{floor}})\big\},\qquad v=\dot m_a/\textcolor{red}{G^{des}}$$
with $\textcolor{red}{T^{floor}}=18$ °C, or 10.5 °C with free cooling.

(d) Evaporation from the change in air humidity:
$$h_{out}=h_{in}+\frac{Q^{rej}}{\dot m_a},\quad h_{se}=h_{in}+\frac{h_{out}-h_{in}}{1-e^{-NTU}},\quad w_{out}=\min\big(w_s(h_s^{-1}(h_{se}))(1-e^{-NTU})+w_{in}e^{-NTU},\ w_s(h_s^{-1}(h_{out}))\big),\quad W_0=3600\,\dot m_a\max(w_{out}-w_{in},0)$$
In the simulation, evaporation per kWh, $v$ and $T^{tw}$ are precomputed on a grid ($Q^{rej}/\textcolor{red}{\overline Q^{rej}}\in[0.05,1]$, $\textcolor{blue}{T_{db}}\in[-4,46]$ °C, $\textcolor{blue}{T_{wb}}\in[-6,32]$ °C, $\textcolor{blue}{T_{wb}}\le \textcolor{blue}{T_{db}}-0.1$) and interpolated trilinearly.

**Step 7: electricity.**
$$\text{tower-only: }P^{fac}=P^{IT}+P^{ch}_{wet}+P^{cw}+P^{fan}$$
$$\text{two-plant: }P^{fac}=(1+\textcolor{red}{\ell_{TX}})\big(Q^{elec}+P^{ch}_{wet}+P^{ch}_{dry}+P^{cw}+P^{fan}+\textcolor{red}{k_{dry}}Q^{dry}\phi^{dry}+P^{hall}+W^{chw}/\textcolor{red}{\eta_m}+\textcolor{red}{P^{fix}}\big)$$
with $P^{fan}$ from the model table.

**Step 8: water.** $W^{cons}$ comes from the water model (W0 from step 6, or W1–W3 from the table). Then
$$W^{wd}=\frac{\textcolor{red}{COC}}{\textcolor{red}{COC}-1}W^{cons}=\tfrac43W^{cons},\qquad W^{dis}=\tfrac13W^{cons}$$

**Cost of one more unit of work** (tower-only, fixed $z,a$):
$$\frac{\partial J_t}{\partial \textcolor{green}{b_t}}=\Big[\textcolor{blue}{c_{e,t}}\frac{\partial P^{fac}}{\partial P^{IT}}+\frac{\textcolor{red}{c_w}}{1000}\frac{\partial W}{\partial Q^{rej}}\frac{\partial Q^{rej}}{\partial P^{IT}}\Big]\frac{\partial P^{IT}}{\partial \textcolor{green}{b_t}}\Delta t,\qquad \frac{\partial P^{IT}}{\partial \textcolor{green}{b_t}}=(1+\textcolor{red}{f_{net}})\sum_{CPU}\textcolor{red}{N_h}\textcolor{red}{P^{max}_h}p'$$
For C2/W3 above minimum flow, with $e=(1-\phi)/COP$: $\frac{\partial P^{fac}}{\partial P^{IT}}=(1+e)\big[1+\frac{\textcolor{red}{\beta}-1}{\textcolor{red}{\eta_m}}+\textcolor{red}{k_{fan}}\textcolor{red}{\beta}\big]$, $\frac{\partial Q^{rej}}{\partial P^{IT}}=\textcolor{red}{\beta}(1+e)$, and $\frac{\partial W}{\partial Q^{rej}}=B(\textcolor{blue}{T})$ (0 where W3 is clipped).

Constants: $\textcolor{red}{T^{chws}}=12$ °C, $\textcolor{red}{\Delta T_{HX}}=1.5$ K, $\textcolor{red}{\Delta T_{dry}}=5$ K, $\textcolor{red}{F_{min}}=0.3$, $\textcolor{red}{\eta_h}=0.70$, $\textcolor{red}{\eta_m}=0.93$, $\textcolor{red}{\rho c_p}=4180$ kJ/(m³K), $\textcolor{red}{k_{fan}}=0.01$, $\textcolor{red}{k_{dry}}=0.02$, $\textcolor{red}{k_{hall}}=0.0425$, $\textcolor{red}{COP_{ref}}=6.1$ / 2.9, $\textcolor{red}{T_c^{ref}}=37$ / 47 °C, $\textcolor{red}{T_e^{ref}}=4.7$ °C, $\textcolor{red}{k}=0.00498$ K⁻¹ (wet), $\textcolor{red}{\beta}=1.0104$, COC $=4$. Assumed: $\textcolor{red}{\ell_{PDU}}=0.02$, $\textcolor{red}{\ell_{UPS}}=0.03$, $\textcolor{red}{\ell_{TX}}=0.015$, $\textcolor{red}{P^{fix}}=30$ kW, $\sum_\ell\textcolor{red}{\overline Q_\ell}=1.2\times$ design peak heat (50% wet in two-plant), $\textcolor{red}{\overline Q^{rej}}=\textcolor{red}{\overline Q^{wet}}(1+1/6.1)\textcolor{red}{\beta}$. Fitted hardware coefficients below.
x

Fitted IT power curves, $p_m(u)$ as a fraction of $\textcolor{red}{P^{max}_h}$ (`cooling_sim.py`, SPECpower medians for CPUs, LLM-benchmark medians for GPUs):

| Type | $\textcolor{red}{N_h}$ | $\textcolor{red}{P^{max}_h}$ (kW) | $\textcolor{red}{P^{idle}_h}$ (kW) | P1 $(\textcolor{purple}{\alpha},\textcolor{purple}{\beta})$ | P2 $(\textcolor{purple}{\alpha},\textcolor{purple}{\beta},\textcolor{purple}{\kappa})$ | P3 $(\textcolor{purple}{\alpha},\textcolor{purple}{\beta_0},\textcolor{purple}{\beta_1},\textcolor{purple}{\kappa})$ |
|---|---:|---:|---:|---|---|---|
| CPU Intel | 900 | 0.655 | – | .2299, .7104 | .2762, .3963, .2765 | .2497, 1.0553, .2623, .4607 |
| CPU AMD | 900 | 0.420 | – | .2687, .7095 | .2525, .8053, −.1177 | .1934, 1.8615, .5036, .1114 |
| CPU Ampere | 150 | 0.209 | – | .4554, .5209 | .4631, .5042, .0829 | .4460, .7982, .3884, .2451 |
| GPU L4 (inf.) | 1024 | 0.0703 | 0.0166 | .9331, .0674 | .9278, .1285, −.0487 | .9212, .1631, .1065, −.0488 |
| GPU L40 (inf.) | 512 | 0.3157 | 0.0369 | .6493, .3840 | .6153, .5885, −.1769 | .6272, .4366, .5118, −.2120 |
| GPU 4070 (inf.) | 256 | 0.1933 | 0.0157 | .5377, .4768 | .5243, .4972, −.0113 | .5437, .2818, .5348, −.0477 |
| GPU06 (inf.) | 256 | 0.2034 | 0.0201 | .6040, .4147 | .5812, .7223, −.2556 | .5953, .2517, .6786, −.3096 |
| GPU A100 (train) | 1024 | 0.3138 | 0.0484 | .6139, .4216 | .5891, .5632, −.1904 | .6023, .3062, .6286, −.2247 |
| GPU MI210 (train) | 512 | 0.1510 | 0.0420 | .4422, .5255 | .4662, .2254, .2411 | .4552, .5690, .2192, .2964 |

Several P3 fits have $\textcolor{purple}{\kappa}<0$ or $\textcolor{purple}{\beta_1}<\textcolor{purple}{\beta_0}$, so power isn't convex in load and the scheduling problem isn't convex either.

### B. Model accuracy (benchmarks; not decision quality)

| WAPE (%) | P1 | P2 | P3 | P4 |
|---|---:|---:|---:|---:|
| CPU, unseen load levels | 4.2 | 3.0 | 1.6 | – |
| GPU, unseen batch size | 2.7 | 1.6 | 1.5 | – |
| GPU, unseen job | 13.6 | 12.0 | 11.5 | 7.4 (6.2 with utilization) |

| WAPE vs USGS estimates (%) | Unseen plants | Future years |
|---|---:|---:|
| Evaporation only ($3600Q/h_{fg}$) | 29–30 | 31–32 |
| W1 | 12.5 | 12.9 |
| W2 | 17.4 | 13.2 |
| W3 | 1.8 | 1.9 |

USGS targets are model estimates, not data-center meters. W3 vs W0 in simulation: −9/+4% (two-plant), −10.5% (tower-only hot-dry day). Unseen GPU jobs stay hard (11.5% even for P3), so job mix matters more than curve shape.

### C. C2 vs C3, all four comparisons

| Comparison | Electricity | Water | Cost |
|---|---:|---:|---:|
| Each model on its own decisions | 2.36% | 1.45% | – |
| Both models on C2's decisions (model effect) | 2.26% | 1.29% | 2.00% |
| C2's vs C3's decisions, scored with C3 (decision effect) | 0.21% | 2.23% | 0.28% |
| Both models on C3's decisions | 1.44% | 0.86% | – |

Maxima occur on different days and shouldn't be added. Sources: `analysis_plots/c2_c3_decomposition.csv`, `c2_c3_fixed_decisions.csv`.

### D. More scheduling results

Tower-only (36 combinations, 10 days): every plan is feasible; max regret 0.44% re-pick; kept: C1 7.1%, C2 0.53%, C3 0.43%. C1 vs C3 daily totals: +4 to +17% electricity, +3.5 to +18% water. The two setups differ in cooling architecture, accounting boundary, capacities and scenarios, so not every difference can be pinned on the wet/dry decision. Full tables: `Sim_figs/test/sweep_by_combo.csv`, `Sim_figs/tower_only/by_combo_10days.csv`.

### E. Weather, marginal use and derived properties

- PUE and WUE respond to different weather variables. In C2/W3, $P^{fac}=a(\textcolor{blue}{T_{wb}})P^{IT}$ while $W^{cons}=A(\textcolor{blue}{T})+B(\textcolor{blue}{T})\,q(\textcolor{blue}{T_{wb}})P^{IT}$. At fixed wet-bulb, dry air raises water per kWh (1.09 → 2.22 L/kWh as $\textcolor{blue}{T_{db}}-\textcolor{blue}{T_{wb}}$ goes 2 → 20 K, at $\textcolor{blue}{T_{wb}}=15$ °C) with PUE flat. So the hot-dry day withdraws 27% more water than hot-humid at a lower PUE.
- Average vs. marginal: water per kWh IT is $A/P^{IT}+Bq$ on average but $Bq$ at the margin. The marginal cost of one more kWh of IT is $[\textcolor{blue}{c_{e,t}}\,a(\textcolor{blue}{T_{wb,t}})+\tfrac{\textcolor{red}{c_w}}{1000}B(\textcolor{blue}{T}_t)q_t]\Delta t$, times $\partial P^{IT}/\partial u_{h,t}$ for a unit of work.
- The free-cooling water reversal happens whenever $\lambda_{on}/\lambda_{off}>Q^{rej}_{off}/Q^{rej}_{on}$, $\lambda=W^{cons}/Q^{rej}$ (needs a water model nondecreasing in heat to be impossible). If water really rises by $\Delta W$, a mode-blind model is off by ≥ $\Delta W/2$ in one of the two modes. C2/W0 can show the water reversal, since W0 knows the mode.
- Regret bound: with identical feasible sets and exact optima, $C(\widehat d^*)-C(d^*)\le\max_d\delta(d)-\min_d\delta(d)$, $\delta$ = cost error. It doesn't cover P2's infeasible plans. Limits: if $|P^{fac}_t-\widehat P^{fac}_t|\le\epsilon_t$, then $\widehat P^{fac}_t\le2550-\epsilon_t$ guarantees the limit.

<img src="../Summary_figs/sensitivity.png" width="49%"> <img src="../Summary_figs/offsite.png" width="49%">

Left: two-plant, synthetic days: GPU nodes at 1.3–1.7 × GPU shift energy ±8% and water −12/+14% after re-optimizing; tower fan always at 100% adds 13% water (16% re-optimized). Right: on-site vs. off-site water, NYC week.

### F. Physical and off-site results

| Per kWh of IT | Tower-only (synthetic) | Two-plant (synthetic) |
|---|---|---|
| PUE (own boundary) | 1.017–1.140 | 1.17–1.38 |
| On-site water consumed / withdrawn (L) | 0.90–1.95 / 1.2–2.6 | 0.24–0.90 / – |

Off-site (NYC tower-only days, average grid factors with imports, industrial CHP excluded): consumption 0.25–0.28 L/kWh IT (0.23–0.33 across CHP treatments; 4.1–4.3 if hydro is charged for reservoir evaporation), withdrawal 38–42 L/kWh IT, CO₂ 0.21–0.25 kg/kWh IT. Saving 1 m³ of tower water costs 6–18 kg CO₂. These are accounting choices, not a unique footprint. Details: *Electricity-Related Off-site Water Use and Emissions.md*.

Implementation notes: the hourly free-cooling choice checks the 2,550 kW limit before picking the cheapest mode, and HX-on must be strictly cheaper. Re-running every experiment with these fixes changed no schedule, feasibility count or re-pick regret. Requested and realized free-cooling hours are stored and match.

### G. Data sources

| Source | Used for |
|---|---|
| [SPECpower](https://www.spec.org/power_ssj2008/results/), [GPU power benchmark](https://github.com/dos-group/gpu_power_benchmark) | P1–P4 fits |
| [USGS thermoelectric water](https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4) | W1–W3 fits |
| Braun, Klein & Mitchell 1989; ASHRAE Handbook; AHRI 550/590; EnergyPlus | W0, C2, C3 physics |
| Open-Meteo, NYISO, Azure LLM and Bitbrains traces | NYC weather, prices, workload shapes |
| [EIA cooling water](https://www.eia.gov/electricity/data/water/), [EIA-930](https://www.eia.gov/electricity/gridmonitor/), IESO, [Macknick 2012](https://iopscience.iop.org/article/10.1088/1748-9326/7/4/045802) | off-site water and CO₂ |

### H. Notes

1. DEcide on a set of workload characteristics 
2. Price of energy / electricity
3. Temperature 
4. Just focus on the main plots that make a difference and can 
