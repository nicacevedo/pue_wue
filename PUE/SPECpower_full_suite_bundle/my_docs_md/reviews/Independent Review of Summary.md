# **1. What the current study is actually optimizing**

After comparing the older optimization formulations with `cooling_sim.py`, there is an important distinction:

**The current implementation is a single-site, finite-horizon workload scheduling and cooling optimization problem.** It is not yet the full multi-site electricity–water–groundwater network optimization problem described in your older documents.

This is a sensible intermediate step. It allows us to understand how physical model complexity changes optimal decisions before introducing geographical allocation, water-resource dynamics and fairness objectives.

| Feature                                     | Older network formulation                            | Current implementation                        |
| ------------------------------------------- | ---------------------------------------------------- | --------------------------------------------- |
| Workload allocation across sites            | Yes                                                  | No                                            |
| Workload allocation across time             | Yes                                                  | Yes                                           |
| Workload classes and deadlines              | Yes                                                  | Yes                                           |
| Hardware-dependent electricity              | Abstract or detailed, depending on model             | P1–P3                                         |
| Cooling control                             | Depending on modeling tier                           | Wet/dry split and economizer control          |
| Water consumption, withdrawal and discharge | Yes                                                  | Yes                                           |
| Electricity and water costs                 | Yes                                                  | Yes                                           |
| Off-site water and carbon                   | Potential objectives                                 | Reported separately                           |
| Groundwater dynamics                        | Proposed                                             | No                                            |
| Water-stress or fairness constraints        | Proposed                                             | No                                            |
| Solution method                             | LP through nonconvex MINLP, depending on formulation | Dynamic programming on a finite decision grid |

The older M0–M2 documents already identified the central research question: whether more physical detail changes optimal decisions or reveals feasibility limits. The current simulations are a concrete realization of that idea, within a narrower physical and operational setting.&#x20;

Network_Based_Data_Center_Modeling(1).pdf



I would retain that connection explicitly in the summary.

# **2. Full mathematical optimization formulation**

I would write the current problem using the following notation. Importantly, this formulation is more specific than the general \\(x\_{j,t}\\) workload allocation used in your earlier documents.

## **2.1 Sets, indices and inputs**

| Symbol                                    | Definition                                             |
| ----------------------------------------- | ------------------------------------------------------ |
| \\(t\in\mathcal T=\\{1,\ldots,24\\}\\)    | Hours of the day                                       |
| \\(h\in\mathcal H\\)                      | Hardware types                                         |
| \\(\Delta t=1\\) h                        | Time interval                                          |
| \\(\lambda\_{j,t}\\)                      | Arriving workload of class \\(j\\)                     |
| \\(D_j\\)                                 | Maximum permitted delay                                |
| \\(T_t^{wb},T_t^{db}\\)                   | Outdoor weather                                        |
| \\(c\_{e,t}\\)                            | Electricity price ($/kWh)                              |
| \\(c\_{wd},c\_{dis},c\_{sc}\\)            | Water withdrawal, discharge and scarcity prices ($/m³) |
| \\(\overline P^{fac}\\)                   | Facility power limit                                   |
| \\(\overline Q^{wet},\overline Q^{dry}\\) | Installed cooling capacities                           |
| \\(\overline Q^{rej}\\)                   | Tower heat-rejection capacity                          |

Each optimization uses a fixed model combination:

\\[ \boxed{ m=(m_P,m_W,m_C) } \\]

where

\\[ m_P\in\\{1,2,3\\},\quad m_W\in\\{0,1,2,3\\},\quad m_C\in\\{1,2,3\\} \\]

This gives 36 model combinations. P4 is tested on GPU power data but is not included in the scheduling simulations.

## **2.2 Workloads**

The implementation has four workload classes, but only two have scheduling flexibility.

| Workload      | Scheduling flexibility  | Current implementation                                      |
| ------------- | ----------------------- | ----------------------------------------------------------- |
| CPU web       | None                    | Served immediately                                          |
| GPU inference | None                    | Served immediately                                          |
| CPU batch     | Up to 12 hours          | Divisible, scheduled in discrete increments                 |
| GPU training  | Flexible within the day | Entire training pool on or off; 20 required operating hours |

These distinctions are important. We are not scheduling arbitrary individual CPU and GPU jobs or choosing their hardware placement.

We are scheduling aggregate CPU batch work and a checkpointable GPU training workload.&#x20;

cooling_sim.py



## **2.3 Decision variables**

| Variable  | Domain                         | Meaning                                           |
| --------- | ------------------------------ | ------------------------------------------------- |
| \\(b_t\\) | Nonnegative multiples of 0.005 | CPU batch workload processed                      |
| \\(g_t\\) | \\(\\{0,1\\}\\)                | GPU training on/off                               |
| \\(s_t\\) | \\(\\{0,0.1,\ldots,1\\}\\)     | Fraction of cooling load handled by the wet plant |
| \\(z_t\\) | \\(\\{0,1\\}\\)                | Wet economizer disabled/enabled                   |
| \\(a_t\\) | Discrete tower approaches      | Optional tower-temperature control                |

For tower-only cooling:

\\[ s_t=1,\qquad \forall t \\]

By default, the tower approach target in economizer mode is 4 K. With `--joint-tower`, C3 also evaluates:

\\[ a_t\in\\{4,5,6,7,8,10\\}\text{ K} \\]

The economizer mode and approach are chosen internally by the hourly cooling controller, rather than directly by the dynamic programming state.

## **2.4 Workload constraints**

### **CPU batch workload**

Let \\(A_t^B\\) denote cumulative CPU batch arrivals, expressed in the simulation's discrete workload units.

The total CPU batch workload is 3.6 fleet-load-hours, or 720 increments of 0.005.

The cumulative amount completed must satisfy:

\\[ \boxed{ A\_{t-D_B}^{B} \leq \sum\_{\tau=1}^{t}b\_\tau \leq A_t^{B} } \\]

where \\(D_B=12\\) hours, with zero cumulative arrivals before the start of the day.

The upper bound prevents processing work before it arrives. The lower bound enforces its deadline.

All work must be completed by the end of the day:

\\[ \boxed{\sum_t b_t=3.6} \\]

Strictly, the code rounds cumulative arrivals to the nearest workload increment before constructing these bounds.

### **CPU capacity**

Let \\(u_t^{web}\\) denote the fixed CPU web workload.

Then total CPU fleet utilization is:

\\[ u_t^{CPU}=u_t^{web}+b_t \\]

subject to:

\\[ \boxed{0\leq u_t^{CPU}\leq0.8} \\]

The remaining 20% represents assumed operational headroom.

### **GPU training**

The entire training pool is either active or idle:

\\[ g_t\in\\{0,1\\} \\]

\\[ \boxed{\sum_t g_t=20} \\]

Thus, the training workload may be paused for four hours during the 24-hour period.

There is no explicit checkpointing cost, minimum up/down time, or penalty for switching training on and off.

### **GPU inference**

\\[ u_t^{inf}=\lambda_t^{inf} \\]

GPU inference is an input, not a scheduling decision.

**These are the actual workload constraints.** The current problem does not need a general job-assignment formulation unless we extend the implementation.

## **2.5 Workload → IT power**

Define \\(p_h^{m_P}(u)\\) as the power of one device of hardware type \\(h\\), using model \\(m_P\\).

The three power models are:

\\[ \begin{aligned} P1:\quad p_h(u)&=\alpha_h+\beta_hu\\\ P2:\quad p_h(u)&=\alpha_h+\beta_hu+\kappa_hu^2\\\ P3:\quad p_h(u)&=\alpha_h+\beta\_{0h}\min(u,0.1)\\\ &\quad+\beta\_{1h}(u-0.1)\_+ +\kappa_h(u-0.1)\_+^2 \end{aligned} \\]

In the code, these are normalized curves multiplied by the hardware's maximum-power parameter.

Define the hardware pools:

- \\(\mathcal H\_{CPU}\\): CPU servers.
- \\(\mathcal H\_{inf}\\): inference GPUs.
- \\(\mathcal H\_{train}\\): training GPUs.

Then:

\\[ P_t^{CPU} = \sum\_{h\in\mathcal H\_{CPU}} N_hp_h^{m_P}(u_t^{CPU}) \\]

\\[ P_t^{inf} = f\_{host} \sum\_{h\in\mathcal H\_{inf}} N_hp_h^{m_P}(u_t^{inf}) \\]

\\[ P_t^{train} = f\_{host} \sum\_{h\in\mathcal H\_{train}}N_h \left[ g_tp_h^{m_P}(1) +(1-g_t)p_h^{idle} \right] \\]

Finally:

\\[ \boxed{ P_t^{IT} =(1+f\_{net}) (P_t^{CPU}+P_t^{inf}+P_t^{train}) } \\]

with:

\\[ f\_{host}=1.5,\qquad f\_{net}=0.07 \\]

This is more accurate than applying a single utilization-dependent equation to every GPU. The training GPUs use a separate measured idle-power value when training is disabled.&#x20;

cooling_sim.py



## **2.6 IT power → cooling load**

The two cooling setups have different accounting boundaries.

**Tower-only:**

\\[ \boxed{Q_t^{plant}=P_t^{IT}} \\]

**Two-plant:**

\\[ Q_t^{elec} =(1+l\_{PDU})(1+l\_{UPS})P_t^{IT} \\]

\\[ P_t^{hall}=k\_{hall}Q_t^{elec} \\]

\\[ \boxed{ Q_t^{plant} =Q_t^{elec}+P_t^{hall}+Q_t^{CHW,pump} } \\]

The approximate relationship \\(Q^{plant}\approx1.10P^{IT}\\) is useful in the summary, but the simulation uses the component equations above, including minimum-flow pump behavior.

The cooling load is divided between the plants:

\\[ \boxed{ Q_t^{wet}=s_tQ_t^{plant} } \\]

\\[ \boxed{ Q_t^{dry}=(1-s_t)Q_t^{plant} } \\]

## **2.7 Cooling models**

The three cooling models determine compressor electricity, pump electricity, fan electricity and rejected heat.

| Model | Compressor efficiency                | Free cooling            | Tower and equipment behavior            |
| ----- | ------------------------------------ | ----------------------- | --------------------------------------- |
| C1    | Constant COP                         | None                    | Proportional tower fan                  |
| C2    | Temperature-dependent COP            | Wet economizer          | Fixed tower approach; proportional fan  |
| C3    | Temperature- and part-load-dependent | Wet and dry economizers | Braun tower, staged chillers, cubic fan |

### **C2: analytical tower-only formulation**

At design temperature differences and above minimum flow:

\\[ \phi_t=z_t\operatorname{clip} \left(\frac{12.5-T_t^{wb}}6,0,1\right) \\]

\\[ COP_t^{-1}=0.00498[\max(T_t^{wb},14)+1] \\]

\\[ P_t^{comp} =\frac{(1-\phi_t)P_t^{IT}}{COP_t} \\]

\\[ Q_t^{rej} =\beta(P_t^{IT}+P_t^{comp}) \\]

\\[ P_t^{CW,pump} =\frac{\beta-1}{\beta\eta_m}Q_t^{rej} \\]

\\[ P_t^{tower,fan}=k\_{fan}Q_t^{rej} \\]

These are exactly the simplified equations we have been developing.

### **C3: detailed equipment formulation**

The wet and dry cooling loads remaining after economization are:

\\[ Q_t^{ch,\ell} =(1-\phi_t^\ell)Q_t^\ell, \qquad \ell\in\\{wet,dry\\} \\]

The number of active chillers is determined by the remaining load:

\\[ n_t^\ell = \left\lceil \frac{Q_t^{ch,\ell}}{\overline Q^\ell/N\_{ch}} \right\rceil \\]

where \\(N\_{ch}=4\\).

For an active chiller group:

\\[ PLR_t^\ell = \max\left( \frac{Q_t^{ch,\ell}} {n_t^\ell\overline Q^\ell/N\_{ch}}, 0.25 \right) \\]

Its modeled compressor power is:

\\[ P_t^{ch,\ell} = \frac{n_t^\ell\overline Q^\ell} {N\_{ch}COP_t^\ell} \left[ 0.0637+0.5849PLR_t^\ell +0.3528(PLR_t^\ell)^2 \right] \\]

The Braun tower determines leaving-water temperature, evaporation and airflow. These quantities are coupled to the chiller COP and condenser-water flow through a four-pass fixed-point calculation.

Tower-fan electricity is:

\\[ P_t^{tower,fan} = 0.01\\,\overline Q^{rej}v_t^3 \\]

where \\(v_t\\) is the tower airflow fraction.

The uploaded code evaluates the Braun model using interpolated tables. Therefore, the most accurate optimization representation is to treat C3 as an hourly equipment-response function, rather than claim that the optimizer directly solves all Braun heat-transfer equations.&#x20;

cooling_sim.py



## **2.8 Facility electricity**

For tower-only operation:

\\[ \boxed{ P_t^{fac} =P_t^{IT}+P_t^{comp} +P_t^{CW,pump}+P_t^{tower,fan} } \\]

For two-plant operation, total cooling electricity includes both plants, hall fans and chilled-water pumping:

\\[ \begin{aligned} P_t^{cool}={}&P_t^{ch,wet}+P_t^{ch,dry}\\\ &+P_t^{CW,pump}+P_t^{CHW,pump}\\\ &+P_t^{tower,fan}+P_t^{dry,fan}+P_t^{hall} \end{aligned} \\]

Facility electricity is then:

\\[ \boxed{ P_t^{fac} =(1+l\_{TX}) (Q_t^{elec}+P_t^{cool}+P^{fix}) } \\]

The code uses:

\\[ l\_{PDU}=0.02,\quad l\_{UPS}=0.03,\quad l\_{TX}=0.015,\quad P^{fix}=30\text{ kW} \\]

These additional loads are disabled in tower-only operation.

## **2.9 Water models**

Let \\(\mathcal W_m\\) denote the selected tower water model.

\\[ W_t^{cons} = \mathcal W\_{m_W} (Q_t^{rej},T_t^{wb},T_t^{db},\ldots) \\]

The model families are:

| Model | Mathematical structure                               |
| ----- | ---------------------------------------------------- |
| W0    | Physical Braun tower, including operating conditions |
| W1    | \\(A+BQ^{rej}\\)                                     |
| W2    | \\(A(T)+BQ^{rej}\\)                                  |
| W3    | \\(A(T)+B(T)Q^{rej}\\)                               |

For W3, the actual code uses:

\\[ \begin{aligned} A(T)=\overline Q^{rej}\big[ &-0.00055+0.00019(T^{wb}-10.43)\\\ &+0.00003(T^{db}-14.81) \big] \end{aligned} \\]

\\[ \begin{aligned} B(T)={}&1.12032-0.02378(T^{wb}-10.43)\\\ &+0.03601(T^{db}-14.81) \end{aligned} \\]

and:

\\[ W_t^{cons} =\max(0,A(T_t)+B(T_t)Q_t^{rej}) \\]

when the tower operates; otherwise consumption is zero.

With cycles of concentration \\(C=4\\), and neglecting drift:

\\[ \boxed{ W_t^{wd}=\frac43W_t^{cons}, \qquad W_t^{dis}=\frac13W_t^{cons} } \\]

The water regression produces L/h; the optimization code converts this to m³/h.&#x20;

cooling_sim.py



## **2.10 Equipment constraints**

The currently enforced facility and cooling constraints are:

\\[ \boxed{P_t^{fac}\leq2550\text{ kW}} \\]

\\[ Q_t^{wet}\leq\overline Q^{wet} \\]

\\[ Q_t^{dry}\leq\overline Q^{dry} \\]

\\[ Q_t^{rej}\leq\overline Q^{rej} \\]

These are enforced in addition to the workload and deadline constraints.

The code also models minimum water flow, condenser-temperature limits and chiller staging. However, balance, convergence and several physical-range checks are diagnostics rather than independent constraints enforced by the optimizer.

That distinction should be preserved.

## **2.11 Objective function**

The actual optimization minimizes electricity cost, water intake cost, discharge cost and an assumed water scarcity penalty:

\\[ \boxed{ \begin{aligned} \min\_{b,g,s,z,a}\quad \sum\_{t\in\mathcal T}\bigg[ &c\_{e,t}P_t^{fac}\\\ &+\frac{c\_{wd}}{1000}W_t^{wd}\\\ &+\frac{c\_{dis}}{1000}W_t^{dis}\\\ &+\frac{c\_{sc}}{1000}W_t^{cons} \bigg]\Delta t \end{aligned} } \\]

Subject to all workload, cooling and equipment constraints above.

The default values are:

| Cost component   | Value               |
| ---------------- | ------------------- |
| Water withdrawal | $2/m³ withdrawn     |
| Water discharge  | $2.50/m³ discharged |
| Water scarcity   | $10/m³ consumed     |
| Electricity      | Varies hourly       |

Because COC is fixed, the three water terms can be combined exactly:

\\[ c_w= \frac43c\_{wd}+\frac13c\_{dis}+c\_{sc} \\]

\\[ c_w=13.5\text{ dollars/m}^3 \\]

Therefore, the equivalent compact objective is:

\\[ \boxed{ \min\_{b,g,s,z,a} \sum_t \left[ c\_{e,t}P_t^{fac} +\frac{13.5}{1000}W_t^{cons} \right]\Delta t } \\]

This is the objective I would put in the summary, alongside the expanded form showing where the water penalty comes from.

It is a **monetary operating-cost objective with an assumed water scarcity value**, not pure electricity minimization or pure water minimization.

# **3. What other objectives could we optimize?**

Your earlier network formulation was more general: it included monetary costs, water-resource impacts, carbon and service delays. I think we should preserve that flexibility while keeping the current implementation simple.

Define the following outcomes over the optimization horizon:

\\[ E^{fac}=\sum_t P_t^{fac}\Delta t \\]

\\[ V^{cons}=\sum_t W_t^{cons}\Delta t \\]

\\[ V^{off,cons}=\sum_t\omega_t^{cons}P_t^{fac}\Delta t \\]

\\[ V^{total,cons}=V^{cons}+V^{off,cons} \\]

\\[ G^{CO_2}=\sum_t EF_tP_t^{fac}\Delta t \\]

The same water equations apply to withdrawal using the corresponding grid factors.

We can then distinguish the objectives:

| Objective                                     | Current status                                                                            |
| --------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Minimize electricity and water operating cost | Implemented                                                                               |
| Change the value assigned to on-site water    | Implemented                                                                               |
| Minimize electricity consumption              | Possible with current physical models; not separately established by the main experiments |
| Minimize total attributed water consumption   | Accounting implemented; optimization not implemented                                      |
| Minimize total attributed water withdrawal    | Accounting implemented; optimization not implemented                                      |
| Minimize electricity-related CO₂              | Accounting implemented; optimization not implemented                                      |
| Minimize delay                                | Not implemented as an objective; deadlines are hard constraints                           |
| Minimize basin stress or unfair externalities | Part of older research formulation; not implemented                                       |

A possible extension is:

\\[ \boxed{ \begin{aligned} \min\quad C^{oper} &+\lambda\_{cons}\frac{V^{total,cons}}{1000}\\\ &+\lambda\_{wd}\frac{V^{total,wd}}{1000}\\\ &+\lambda\_{CO_2}G^{CO_2} \end{aligned} } \\]

Here, the additional weights have compatible monetary units. They represent environmental penalties beyond the existing operating-cost terms.

One useful theoretical consequence is that **linear off-site water and carbon penalties can be absorbed into an effective hourly electricity price**:

\\[ \boxed{ c\_{e,t}^{eff} = c\_{e,t} +\frac{\lambda\_{cons}\omega_t^{cons}}{1000} +\frac{\lambda\_{wd}\omega_t^{wd}}{1000} +\lambda\_{CO_2}EF_t } \\]

This would allow us to investigate off-site objectives using the existing DP structure, provided the grid factors are exogenous and the remaining constraints are unchanged.

Average grid factors would optimize attributed impacts; marginal factors would be needed for credible consequential interpretations.

**An important simplification:** At fixed COC, on-site consumption and withdrawal are proportional. Optimizing one alone gives the same set of minimizers as optimizing the other alone. This equivalence disappears once we include off-site water or allow COC to vary.

# **4. How the optimization is actually solved**

## **4.1 Hourly cooling optimization**

For each hour and each possible workload decision \\((b_t,g_t)\\), the code evaluates the available cooling splits and economizer modes.

Conceptually, the reduced hourly cost function is:

\\[ F_t^m(b_t,g_t) = \min\_{s_t,z_t,a_t} C_t^m(b_t,g_t,s_t,z_t,a_t) \\]

subject to hourly equipment constraints.

The workload scheduling problem then becomes:

\\[ \boxed{ \min\_{b,g} \sum_t F_t^m(b_t,g_t)\Delta t } \\]

subject to cumulative workload arrivals, deadlines and completion constraints.

This separation is possible because cooling is modeled as hourly and quasi-steady. There are no inter-hour thermal-storage states, cooling ramp constraints or equipment switching costs.

## **4.2 Dynamic programming**

The DP has only two state variables:

\\[ B_t=\sum\_{\tau=1}^{t}\frac{b\_\tau}{0.005} \\]

\\[ G_t=\sum\_{\tau=1}^{t}g\_\tau \\]

They represent cumulative CPU batch increments and completed training hours.

The initial state is:

\\[ (B_0,G_0)=(0,0) \\]

The required terminal state is:

\\[ \boxed{(B\_{24},G\_{24})=(720,20)} \\]

The Bellman recursion is:

\\[ \boxed{ J_t(B,G)= \min\_{k,g} \left[ J\_{t-1}(B-k,G-g) +F_t^m(0.005k,g)\Delta t \right] } \\]

subject to cumulative workload bounds and admissible hourly decisions.

The solver returns the minimum-cost path to the required terminal state.

The hourly cooling decisions reduce the size of the workload scheduling problem.

**The DP is exact for its finite decision grid and supplied hourly costs.** It is not a proof of global optimality over continuous workloads, continuous cooling controls or the complete physical equipment system.

## **4.3 Could we formulate this as a MILP instead?**

Yes. In fact, there is an especially clean formulation.

Precompute each feasible hourly action \\(i\in\mathcal A_t\\), including its workload, cooling decisions, electricity, water and cost.

Define:

\\[ y\_{t,i}\in\\{0,1\\} \\]

indicating whether action \\(i\\) is selected in hour \\(t\\).

Then:

\\[ \min_y\sum_t\sum\_{i\in\mathcal A_t}C\_{t,i}y\_{t,i} \\]

subject to:

\\[ \sum\_{i\in\mathcal A_t}y\_{t,i}=1 \qquad\forall t \\]

\\[ L_t^B \leq \sum\_{\tau\leq t}\sum\_{i\in\mathcal A\_\tau} k\_{\tau,i}y\_{\tau,i} \leq H_t^B \\]

\\[ \sum_t\sum\_{i\in\mathcal A_t} g\_{t,i}y\_{t,i}=20 \\]

where \\(k\_{\tau,i}\\) is the number of batch increments completed by the action. All batch work is enforced by setting the final lower and upper bounds to 720.

All equipment feasibility constraints are incorporated when constructing \\(\mathcal A_t\\).

This formulation is linear in the binary action-selection variables, even when the underlying physical maps are nonlinear.

**I would retain DP for the current implementation.** But the action-based MILP formulation is useful if we eventually introduce multiple sites, coupled water constraints, additional workloads or inter-hour resource dynamics.

# **5. Verification: is the formulation correct?**

I inspected the source code and independently executed the portions that do not require the missing Braun tower implementation or external datasets.

**Checks I independently completed**

| Check                                               | Result                |
| --------------------------------------------------- | --------------------- |
| DP versus exhaustive enumeration on a small problem | Exact agreement       |
| CPU batch completion                                | 720 increments        |
| GPU training completion                             | 20 hours              |
| Cumulative workload bounds                          | Passed                |
| C2/W3 cooling feasibility on two synthetic days     | Passed                |
| Facility power limit                                | Passed                |
| Facility electricity balance                        | Passed                |
| Analytical pump coefficient                         | \\(\beta=1.0103591\\) |

The two independently rerun tower-only P3–W3–C2 cases were:

| Metric                     | Mild day   | Hot-dry day |
| -------------------------- | ---------- | ----------- |
| Peak facility power        | 2,045.5 kW | 2,208.0 kW  |
| Batch increments completed | 720        | 720         |
| Training hours             | 20         | 20          |
| Modeled daily cost         | $5,405.13  | $6,101.06   |

These are new verification runs of the supplied code, not results taken from the documentation.

The complete C3, real-weather and off-site experiments require external input datasets, cached Braun tables or `refine_water_validation.py`. These were not among the supplied scripts. I therefore cannot certify every previously reported numerical result independently.

## **5.1 An important implementation issue**

I found one issue that should be corrected before we describe the optimizer as solving the full joint problem exactly.

In `flows()`, the code first compares economizer modes using cooling feasibility and cost. It selects the cheapest mode. Only afterward does `solve()` check the facility power limit.&#x20;

cooling_sim.py

cooling_sim.py



Consider a possible situation:

| Economizer mode | Cost   | Facility power | Feasible? |
| --------------- | ------ | -------------- | --------- |
| Mode A          | Lower  | Above limit    | No        |
| Mode B          | Higher | Below limit    | Yes       |

The current implementation could select Mode A internally, then reject the entire workload/cooling-split action because of the power limit—even though Mode B would have been feasible.

This is not evidence that the reported experiments were affected. It is a potential limitation that follows directly from the order of operations.

**Correction:** Apply the facility power constraint to each economizer and tower-approach candidate before selecting the cheapest mode.

The DP would then be exact for the full finite-grid formulation, subject to the other modeling assumptions.

## **5.2 How reference evaluation actually works**

There is a second important distinction.

When evaluating a schedule obtained from a simplified model, the code preserves:

\\[ (b_t,g_t,s_t) \\]

but recalculates the preferred economizer mode using P3–W0–C3.

Therefore, the reported regret measures the performance of the workload schedule and wet/dry split **with a reference economizer controller allowed to respond**.

It does not measure the cost of executing every original cooling-control decision unchanged.

This is a valid experimental design, but it should be named correctly.

I recommend two evaluations going forward:

| Evaluation                           | What is held fixed                                                              |
| ------------------------------------ | ------------------------------------------------------------------------------- |
| Scheduling and cooling-split quality | Workload timing and wet/dry split; reference controller chooses economizer mode |
| Complete operating-policy quality    | Workload, wet/dry split, economizer mode and approach                           |

The second is particularly important for studying the structural limitations of C2.

## **5.3 Other qualifications**

The following are smaller but important.

- The simplified closed-form C2 equations apply above minimum flow; the actual code includes minimum-flow effects.
- W0 is the Braun tower in the simulations, but the evaporation-only approximation is also called W0 in the earlier fitting study. These should be given different names.
- C1/W0 and C2/W0 combine simplified cooling electricity with a physical evaporation calculation. They do not represent the same fully coupled tower operating point as C3/W0.
- The 14 balance checks establish internal consistency on the checked reference schedules. They do not establish measured equipment accuracy or convergence and feasibility at every candidate action.
- The NYC days are optimized separately. There is no backlog carried from one day to the next.

My conclusion is that **the main formulation is coherent, but we should correct the hourly mode-feasibility issue and distinguish the two types of reference evaluation.**

# **6. Detailed analysis: IT power models**

Now we can dissect the findings model by model. I would distinguish three types of performance:

- **Prediction:** How well does the model estimate the physical quantity?
- **Optimization:** How good are the decisions made using the model?
- **Feasibility:** Do those decisions respect the limits when evaluated using the reference model?

These are different questions, and your results demonstrate why that distinction matters.

## **6.1 Prediction accuracy**

CPU and GPU power prediction errors

P1

P2

P3

0%4%8%12%16%CPU loadGPU batchNew GPU job

Held-out prediction tests, WAPE. Lower is better.

| Model | CPU  | GPU batch | New GPU job |
| ----- | ---- | --------- | ----------- |
| P1    | 4.2% | 2.7%      | 13.6%       |
| P2    | 3.0% | 1.6%      | 12.0%       |
| P3    | 1.6% | 1.5%      | 11.5%       |
| P4    | —    | —         | 6.2%        |

Results from the power-model fitting study.&#x20;

Pasted text(20261124-015833).txt

### **P1 — Linear power**

\\[ P=\alpha+\beta u \\]

P1 assumes that an additional unit of workload always requires the same additional power.

**Advantages:** Simple, transparent and potentially easier to use in optimization.

**Limitation:** It cannot distinguish the steep power increase when a device leaves idle from the subsequent power response at higher utilization.

Despite this limitation, P1 performs surprisingly well in the scheduling experiments.

### **P2 — Quadratic power**

\\[ P=\alpha+\beta u+\kappa u^2 \\]

P2 adds curvature, improving prediction accuracy relative to P1.

However, it still uses one smooth curve across the entire utilization range. That makes it difficult to reproduce the change in slope around low utilization.

**Critical result:** P2 predicts power more accurately on the benchmark data, but performs worse than P1 in operational feasibility.

### **P3 — Piecewise quadratic power**

\\[ P=\alpha+\beta_0\min(u,0.1) +\beta_1(u-0.1)\_+ +\kappa(u-0.1)\_+^2 \\]

P3 separates low-load behavior from the rest of the power curve.

This is the best utilization-only model in the reported benchmark tests.

One terminology correction: P3 is continuous at 10% utilization. It has a possible **change in slope**, not a discontinuous jump in power.

### **P4 — Workload activity**

P4 adds memory activity, FP32 activity and optionally utilization.

Its improvement from 11.5% to 6.2% for unseen GPU jobs suggests that normalized utilization alone does not fully describe GPU power.

However, P4 is not used in the optimizer. We cannot conclude whether it improves scheduling, resource accounting or feasibility.

## **6.2 Why does P2 produce infeasible schedules?**

I evaluated the actual fitted coefficients used by the simulation.

| Hardware quantity     | P1       | P2       | P3       |
| --------------------- | -------- | -------- | -------- |
| CPU fleet at 30% load | 462.4 kW | 449.8 kW | 453.7 kW |
| CPU fleet at 50% load | 603.0 kW | 580.0 kW | 563.7 kW |
| CPU fleet at 80% load | 814.0 kW | 793.4 kW | 776.9 kW |
| Training pool active  | 611.3 kW | 571.8 kW | 600.1 kW |
| Training pool idle    | 106.6 kW | 106.6 kW | 106.6 kW |

These calculations reveal something important: **P2 is not uniformly underpredicting every hardware component.**

For example, at 80% utilization, it predicts more CPU power than P3. But it underpredicts active GPU training power by approximately 28.3 kW.

The combined error depends on which workloads are active.

This suggests a more precise explanation for the infeasibility results: hardware-level prediction errors combine differently as the workload composition changes, and become consequential near facility and cooling limits.

That explanation is more defensible than simply saying P2 always underestimates power.

## **6.3 Optimization results**

From the latest documented two-plant NYC sweep:

| Power model | Infeasible plans | Maximum regret among feasible plans |
| ----------- | ---------------- | ----------------------------------- |
| P1–W0–C3    | 0/75             | 1.2%                                |
| P2–W0–C3    | 45/75            | 0.2%                                |
| P3–W0–C3    | Reference        | Reference                           |

Only the power model changes.&#x20;

Pasted text(20261124-015833).txt

This is one of the strongest results in the study.

P2 has lower prediction errors and lower conditional regret than P1, but produces substantially more infeasible plans. Its 0.2% maximum regret applies only to the 30 feasible cases.

**Main insight:** A power model should be assessed not only by its average prediction error, but also by the direction and magnitude of its errors at the workload combinations that determine equipment feasibility.

## **6.4 Theoretical implications**

For a fixed cooling mode under C2/W3, define the hourly marginal cost of IT electricity as \\(m_t\\).

Then:

\\[ \frac{\partial C_t}{\partial u\_{h,t}} = m_t\frac{\partial P_t^{IT}}{\partial u\_{h,t}}\Delta t \\]

The hardware power curve directly determines the cost of allocating additional work.

P1 gives constant marginal hardware power. P2 and P3 allow it to vary with utilization.

Furthermore, P3 is convex if:

\\[ \kappa\geq0,\qquad \beta_1\geq\beta_0 \\]

Several actual fitted coefficients do not satisfy these conditions.

Therefore, distributing flexible workload uniformly is not necessarily optimal, and we should not assume that the full scheduling problem is convex.

### **What should we investigate next for power?**

Compare P1–P3 using errors at the actual candidate workload combinations, especially the interaction between CPU batch work and GPU training. Then relate those errors to the amount of remaining power and cooling capacity.

This could explain the P2 result rather than merely report it.

# **7. Detailed analysis: water models**

## **7.1 Prediction accuracy**

Water-model error on USGS power-plant estimates

Unseen plants

Future years

0%5%10%15%20%W1W2W3

These targets are USGS model estimates, not measured data-center water consumption.

### **W1 — Heat only**

\\[ W=A+BQ^{rej} \\]

W1 assumes constant marginal water consumption per additional kWh of rejected heat.

It cannot directly distinguish hot-dry and hot-humid conditions at the same rejected heat.

The reported tower-only comparison shows:

- Hot-dry day: approximately 36% below W0.
- Cold day: approximately 26% above W0.

Despite these substantial differences, W1 produces low scheduling regret in the tested optimization scenarios.

### **W2 — Additive weather**

\\[ W=A(T)+BQ^{rej} \\]

W2 allows total water use to vary with weather, but still assumes:

\\[ \frac{\partial W}{\partial Q^{rej}}=B \\]

This is an important structural limitation.

Weather changes the intercept but not the additional water required for additional rejected heat.

Furthermore, W2 performs worse than W1 on both reported USGS held-out tests. Adding explanatory variables does not automatically improve out-of-sample prediction.

### **W3 — Weather-dependent marginal water**

\\[ W=A(T)+B(T)Q^{rej} \\]

Now:

\\[ \boxed{ \frac{\partial W}{\partial Q^{rej}}=B(T) } \\]

This is the most important difference between W3 and the other regressions.

W3 can represent the fact that an additional kWh of rejected heat consumes different amounts of water under different weather conditions.

Its approximately 1.8–1.9% prediction error on USGS estimates is a strong improvement over W1 and W2.

However, against the Braun tower, W3 still underpredicts water by approximately 10.5% on the hot-dry day.

**Interpretation:** W3 reproduces the USGS model targets very well, but that does not establish equally strong performance for hourly data-center cooling.

### **W0 — Physical tower**

W0 includes the evaporation and sensible-heat mechanisms, tower-water temperature, airflow and load-dependent operation.

Its principal advantage is not necessarily lower aggregate prediction error. It is that it can represent physical responses that W1–W3 structurally omit.

The Braun tower remains an assumed physics-based reference, not measured ground truth.

## **7.2 Average versus marginal water consumption**

For C2 and W3, above minimum flow and within the positive water-regression region:

\\[ Q^{rej}=qP^{IT}, \qquad q=\beta\left(1+\frac{1-\phi}{COP}\right) \\]

Therefore:

\\[ W^{cons}=A(T)+B(T)qP^{IT} \\]

Average water consumption is:

\\[ \frac{W^{cons}}{P^{IT}} = \frac{A(T)}{P^{IT}}+B(T)q \\]

Marginal water consumption is:

\\[ \boxed{ \frac{\partial W^{cons}}{\partial P^{IT}} =B(T)q } \\]

This distinction matters because a scheduler is deciding where to place additional work, not necessarily comparing average resource use.

There is another interesting result: if all candidate schedules keep the tower operating and the regression remains positive, a weather-dependent intercept contributes the same cost to every schedule. It can change reported water totals without changing the optimal workload allocation.

This is one possible explanation for why water-model prediction differences do not translate into equally large scheduling differences.

It remains to be tested in the actual scenarios.

## **7.3 Optimization results**

| Water model | Infeasible plans | Maximum regret |
| ----------- | ---------------- | -------------- |
| P3–W1–C3    | 0/75             | 0.1%           |
| P3–W3–C3    | 0/75             | 0.1%           |
| P3–W0–C3    | Reference        | Reference      |

W2 is included in the full factorial experiment, but the latest summarized one-model-at-a-time table does not provide its corresponding statistics. We should retrieve them from the simulation outputs rather than infer them.

**Main insight:** For the tested electricity and water prices, workload profiles and equipment limits, W1 and W3 appear nearly equivalent in operating-cost regret, despite large differences in water prediction.

This does not establish that W1 is sufficient when water is itself constrained or becomes the dominant objective.

### **What should we investigate next for water?**

Test all water models under increasingly water-focused objectives and under explicit water budgets.

For example:

\\[ \sum_t W_t^{cons}\Delta t\leq\overline V^{cons} \\]

An underestimated water requirement could then cause a water-budget violation, just as P2 currently causes power-limit violations.

That is an important experiment we have not yet performed.

# **8. Detailed analysis: cooling models**

## **8.1 C1 — Constant COP**

C1 is the simplest cooling representation.

It assumes:

\\[ P^{comp}=\frac{Q^{plant}}{COP\_{rated}} \\]

It ignores temperature-dependent COP and economizer operation.

In tower-only simulations, C1 predicts approximately:

| Quantity                   | Difference from C3 reference |
| -------------------------- | ---------------------------- |
| Daily facility electricity | +4% to +17%                  |
| Daily water consumption    | +4% to +18%                  |

These differences grow in colder conditions because C1 cannot exploit lower chiller lift or free cooling.

In the two-plant sweep, C1 also misses feasible plans in 5 of 75 scenarios and has maximum regret of 13.7% among feasible schedules.

**Main insight:** Constant COP removes physically meaningful opportunities for flexible operation and can make equipment appear insufficient even when the reference model finds a feasible solution.

## **8.2 C2 — Temperature-dependent analytical cooling**

C2 captures two major mechanisms:

\\[ T^{wb}\rightarrow COP \\]

\\[ T^{wb}\rightarrow\phi \\]

At fixed load and with free cooling enabled, its compressor electricity per unit of IT power is:

\\[ e(T^{wb})= \begin{cases} 0,&T^{wb}\leq6.5\\\\[3pt] 0.01245(T^{wb}-6.5),&6.5\<T^{wb}<12.5\\\\[3pt] 0.0747,&12.5\leq T^{wb}\leq14\\\\[3pt] 0.00498(T^{wb}+1),&T^{wb}>14 \end{cases} \\]

C2 compressor electricity requirement

0459013518008162430

Analytical result assuming the economizer is enabled and the design temperature differences are maintained.

This gives three useful properties by construction:

- Compressor power is continuous and nondecreasing with wet-bulb temperature.
- At fixed weather and mode, cooling electricity scales proportionally with IT power above minimum flow.
- Enabling free cooling cannot increase total cooling electricity.

The third property is particularly important because the more detailed model does not preserve it.

### **Prediction and decision quality**

C2 agrees with C3 within approximately:

| Metric               | Maximum daily difference in tower-only study |
| -------------------- | -------------------------------------------- |
| Facility electricity | 2.4%                                         |
| Water consumption    | 1.4%                                         |

In the two-plant sweep, C2 produces no infeasible schedules in the reported comparison and has maximum regret of 2.1%.

C2 is therefore a reasonable candidate for simplified planning within the tested settings.

However, those daily totals compare independently optimized model runs. They combine prediction differences with differences in decisions. We should also compare C2 and C3 under identical workload and cooling decisions to isolate the physical approximation error.

## **8.3 C3 — Physical equipment response**

C3 adds the effects that C2 cannot represent:

| Mechanism                  | Consequence                                                |
| -------------------------- | ---------------------------------------------------------- |
| Variable tower approach    | Free cooling may be less available than C2 predicts        |
| Chiller staging            | Compressor electricity can change discontinuously          |
| Part-load efficiency       | Electricity per unit of cooling varies with load           |
| Cubic tower fan            | Colder tower water can require substantial fan electricity |
| Mode-dependent evaporation | More free cooling can increase water use                   |

These are important differences in operating behavior, not just differences in coefficients.

### **Finding A: free-cooling thresholds depend on load**

| Cooling load | C3 full free cooling available below approximately |
| ------------ | -------------------------------------------------- |
| 30%          | 6.1°C wet-bulb                                     |
| 60%          | 4.1°C wet-bulb                                     |
| 90%          | 0.2°C wet-bulb                                     |

C2 predicts 6.5°C independently of load under its design assumptions.

**Insight:** A weather-only free-cooling fraction can overestimate availability at high load because it ignores tower performance.

### **Finding B: free cooling can consume more electricity**

At 60% load, the reported detailed model gives three operating regions.

10.4–12.1°C: forced economizer operation can cost both electricity and water.

Approximate regimes from the reported C3/W0 experiment at 60% load and a 4 K approach target; boundaries vary with load and controls.

The mechanism is straightforward: compressor savings can be smaller than the extra tower-fan electricity required to produce colder water.

C2 cannot reproduce this behavior because its fan electricity is proportional to rejected heat.

### **Finding C: free cooling can reduce rejected heat but increase water use**

We can now strengthen this observation using the actual code.

At fixed wet cooling load:

\\[ Q^{rej}=Q^{wet}+P^{ch,wet}+Q^{CW,pump} \\]

The implemented pump-flow calculation is nondecreasing in the heat entering the condenser-water loop.

Therefore, if the wet compressor requires less power:

\\[ P^{ch,wet}\_{on}\<P^{ch,wet}\_{off} \\]

then, under the implemented pump model:

\\[ Q^{rej}\_{on}\<Q^{rej}\_{off} \\]

This establishes the rejected-heat ordering mathematically, conditional on the compressor saving.

If the reported detailed simulation simultaneously gives:

\\[ W\_{on}>W\_{off} \\]

then no nondecreasing water model of the form

\\[ \widehat W=f(Q^{rej},T) \\]

can reproduce both modes at fixed weather using the correct rejected heat values.

I would still export the paired numerical heat values from E1 to demonstrate the reversal explicitly.

**This is one of our most promising structural findings.** The problem cannot necessarily be corrected by fitting W1–W3 more accurately. It requires information about the tower's operating state.

### **Finding D: joint tower-target optimization**

The reported E7–E8 experiments allow the economizer controller to choose among six tower approaches from 4 to 10 K.

The principal results are:

- The inefficient economizer region persists under the tested control alternatives.
- Joint control can improve hourly cost by around 2% in favorable conditions.
- The daily benefits are small across the ten tested days.

**Interpretation:** The existing 4 K rule appears reasonably effective for daily cost minimization in these scenarios, but neither controller establishes globally optimal physical tower operation.

### **What should we investigate next for cooling?**

Compare the models on the correctness of the economizer decision itself, not only the resulting daily electricity and water totals.

The most useful outcome would be identifying the minimum additional equipment information needed to reproduce C3's mode decisions.

# **9. Combined model-complexity results**

This should become the central numerical table of the summary.

The simulation has three independent model layers:

\\[ \boxed{P_i-W_j-C_k} \\]

and evaluates:

\\[ 3\times4\times3=36 \\]

combinations.

The full two-plant NYC sweep covers five days, five electricity-price adders and three installed tower-capacity shares:

\\[ 5\times5\times3=75 \\]

scenario-days per combination.

This gives 2,700 optimization cases across all 36 combinations in that sweep.

## **9.1 One-model-at-a-time results**

| Model    | No plan found | Infeasible under reference | Max regret\* |
| -------- | ------------- | -------------------------- | ------------ |
| P1–W0–C3 | 0/75          | 0/75                       | 1.2%         |
| P2–W0–C3 | 0/75          | 45/75                      | 0.2%         |
| P3–W1–C3 | 0/75          | 0/75                       | 0.1%         |
| P3–W3–C3 | 0/75          | 0/75                       | 0.1%         |
| P3–W0–C1 | 5/75          | 0/70                       | 13.7%        |
| P3–W0–C2 | 0/75          | 0/75                       | 2.1%         |

\*Among schedules that remain feasible under the reference evaluation. Latest documented results; some older PDFs contain earlier counts.&#x20;

Pasted text(20261124-015833).txt

Percentage of scenarios with unsuccessful plans

Includes no plan found or a plan that violates reference limits.

P1

0.0%

P2

60.0%

W1

0.0%

W3

0.0%

C1

6.7%

C2

0.0%

This comparison reveals two distinct failure modes:

**False feasibility:** P2 produces a solution that the reference model considers infeasible.

**False infeasibility:** C1 finds no solution even though the reference model finds one.

Both matter in practice, but they have different consequences.

## **9.2 Tower-only versus two-plant results**

In the tower-only study, the maximum reported regret across the 36 combinations is 0.44%.

In the two-plant study, the regret and feasibility problems are much larger.

One plausible explanation is that the two-plant problem has another important decision—the cooling split—and therefore more opportunities for model errors to change the solution.

However, there are also differences in facility boundaries, equipment capacities and scenarios. We cannot yet attribute the entire difference to the additional cooling decision.

**Recommended experiment:** Hold the facility boundary, workload and capacities fixed, and progressively introduce scheduling flexibility and cooling-control flexibility. This would isolate which additional decision makes model complexity more important.

## **9.3 What is still missing from the factorial analysis?**

We currently have a strong one-layer-at-a-time comparison, but not a complete interpretation of the interactions among model layers.

For example:

- Does C1's tendency to overestimate cooling electricity offset P2's power underestimation?
- Does W3 improve decisions only when combined with C3?
- Can two individually acceptable simplifications become unacceptable when used together?
- Which combinations remain effective across different objectives?

The existing code generates the necessary combination-level outputs. The full CSV results were not supplied here, so I cannot responsibly rank all 36 combinations numerically.

I would prioritize this analysis before adding further models.

# **10. Electricity–water optimization trade-offs**

## **10.1 The wet/dry frontier**

The code fixes the workload schedule and then changes the water scarcity penalty, re-optimizing hourly cooling decisions.

The reported results show that raising the scarcity value from $0 to $50/m³ reduces tower water consumption by approximately 38–61% in the responsive synthetic cases.

The associated electricity requirement is approximately:

| Experiment                        | Additional electricity per m³ consumed on site saved |
| --------------------------------- | ---------------------------------------------------- |
| Synthetic operating shifts        | 60–85 kWh                                            |
| NYC operating shifts              | 58–64 kWh                                            |
| Reducing installed tower capacity | 26–32 kWh                                            |

These are different types of decisions. The first two are operational, whereas the third changes installed capacity and re-optimizes schedules.

## **10.2 Economic break-even**

If shifting toward dry cooling saves \\(\Delta V\\) m³ and adds \\(\Delta E\\) kWh, it reduces operating cost at a common electricity price when:

\\[ \boxed{ c_w>c_e\frac{\Delta E}{\Delta V} } \\]

This is a useful relationship for interpreting the optimization.

For example, using an electricity price of $0.10/kWh:

### **Economic break-even for dry cooling**

Electricity price

$0.10/kWh

Additional electricity per m³ saved

70 kWh

Break-even effective water price

# **$7.00/m³**

At the default modeled water price of $13.50/m³, this feasible cooling shift would lower modeled operating cost.

The full optimizer still has to consider hourly prices, capacity constraints and changes in marginal equipment efficiency.

## **10.3 A property of the optimization frontier**

Suppose:

\\[ \min_x C_E(x)+c_wV(x) \\]

with a fixed feasible set and globally optimal solutions.

Increasing \\(c_w\\) cannot increase optimal water consumption.

This follows directly from comparing the optimality conditions at two different water prices.

However:

- Electricity **cost** cannot decrease under the corresponding assumptions.
- Electricity **consumption** need not increase when prices vary across hours.
- Off-site water and CO₂ need not behave monotonically.

This is a standard optimization property, but it is useful for checking the simulation frontier.

The current scarcity-price sweep does not remove ordinary water withdrawal and discharge charges when the scarcity value is zero. That case still includes an effective water tariff of $3.50/m³ consumed.

# **11. Off-site water and carbon**

The uploaded `offsite_accounting.py` confirms that the current study calculates these quantities after the scheduling and cooling optimization.

The estimated New York grid intensities are approximately:

| Quantity                                | Central estimate |
| --------------------------------------- | ---------------- |
| Water consumption                       | 0.24 L/kWh       |
| Consumption including hydro evaporation | 3.9 L/kWh        |
| Water withdrawal                        | 37 L/kWh         |
| CO₂                                     | 0.219 kg/kWh     |

The main data-center results for the NYC tower-only days are:

| Per kWh IT                                  | Reported result            |
| ------------------------------------------- | -------------------------- |
| On-site water consumption                   | 1.11–1.25 L                |
| Off-site consumption                        | 0.26–0.28 L                |
| Off-site consumption with hydro attribution | 4.2–4.4 L                  |
| Off-site withdrawal                         | 39–42 L                    |
| Electricity-related CO₂                     | Approximately 0.22–0.26 kg |

The off-site script computes the daily environmental outcomes from hourly facility electricity and grid intensities. It also re-solves the cooling frontier and capacity scenarios for the hourly comparisons.&#x20;

offsite_accounting.py



## **11.1 Why the water objective matters**

Let:

\\[ R=\frac{\Delta E}{\Delta V^{cons}} \\]

be additional electricity per m³ of on-site consumption saved.

With fixed COC and grid intensities:

\\[ \Delta V^{total,cons} =-1000+\omega^{cons}R \\]

\\[ \Delta V^{total,wd} =-1000\frac43+\omega^{wd}R \\]

where the changes are expressed in liters per m³ of on-site consumption saved.

This gives the two thresholds:

\\[ R\_{cons}^\*=\frac{1000}{\omega^{cons}} \\]

\\[ R\_{wd}^\*=\frac{1000(4/3)}{\omega^{wd}} \\]

For NY's average grid withdrawal estimate:

\\[ R\_{wd}^\*\approx36\text{ kWh/m}^3 \\]

Comparison with the withdrawal break-even threshold

Average-attribution comparison at 37 L/kWh of grid withdrawal and COC = 4.

The key conclusion is that drier cooling reduces attributed total consumption in the tested NY cases, but can increase or decrease withdrawal depending on the electricity–water trade-off.

It also adds approximately 6–19 kg of attributed CO₂ per m³ of on-site consumption saved across the reported operational and capacity comparisons.

This is a particularly useful motivation for extending the objective functions.

## **11.2 Small accounting-code issues worth checking**

The off-site code maps both EIA's “Other Fuel Sources” and “Unknown Fuel Sources” to the same dictionary key. As written, one category can overwrite the other rather than be aggregated.

It also uses NY per-fuel intensity factors for Ontario's generation mix, which should remain an explicit approximation.

Finally, `tower_results_figs.py` still contains an older off-site calculation based on published median factors. The newer `offsite_accounting.py` should be the authoritative source of off-site results.

These issues are worth cleaning up for reproducibility, although their effect on the reported conclusions has not been quantified here.

# **12. Sensitivity results: what assumptions matter most?**

The sensitivity experiments are valuable because they distinguish model complexity from uncertainty in the model parameters.

| Assumption                         | Reported consequence                                |
| ---------------------------------- | --------------------------------------------------- |
| GPU node power multiplier: 1.3–1.7 | Approximately ±8% facility energy                   |
| Network and storage: 5–10%         | Approximately −2% to +3% energy in tower-only       |
| Tower fan always at full speed     | Tower-only water +3% on average, up to +9.1%        |
| Tower fan always at full speed     | Larger water effects in the two-plant study         |
| COP ±10%                           | Relatively small tower-only facility-energy changes |
| Minimum flow: 30% → 40%            | No material change in tested tower-only cases       |
| COC: 4 → 6                         | Withdrawal −10% at fixed consumption                |
| COC: 4 → 3                         | Withdrawal +12.5% at fixed consumption              |

The code compares fixed schedules under changed assumptions with schedules that have been re-optimized. This is the correct distinction to make.&#x20;

cooling_sim.py



**Main insight:** Parameter uncertainty can matter more than adding another layer of mathematical complexity.

For example, improving the GPU power curve from P3 to a more complex model may be of limited benefit if the assumed GPU-node overhead remains highly uncertain.

Similarly, accurate evaporation modeling requires credible tower fan control assumptions.

# **13. The most useful theoretical results**

Having reviewed the optimization structure and all three physical layers, I would prioritize four theoretical results.

## **13.1 Structural limitations of simplified models**

Under C2, at fixed workload and weather, enabling feasible free cooling cannot increase electricity consumption.

Under a nondecreasing, mode-independent water model, a reduction in rejected heat cannot increase predicted consumption.

These restrictions hold independently of parameter fitting.

Therefore, if C3/W0 exhibits the opposite behavior, the simplified model class cannot reproduce it without changing its functional structure.

This is a useful result about **model selection for cooling control**.

## **13.2 Model errors and scheduling regret**

Let \\(d\\) denote an entire schedule, \\(C(d)\\) its reference cost, and \\(\widehat C(d)\\) its simplified-model cost.

Define:

\\[ \delta(d)=\widehat C(d)-C(d) \\]

Suppose the two models have the same feasible decision set. If \\(d^\*\\) and \\(\widehat d^\*\\) minimize the respective objectives, then:

\\[ \boxed{ C(\widehat d^\*)-C(d^\*) \leq \max_d\delta(d)-\min_d\delta(d) } \\]

This follows from the optimality of \\(\widehat d^\*\\) under the simplified cost.

The important property is that a constant cost-prediction error does not affect optimal decisions. What matters is the variation in error across competing schedules.

This is more general than the previous regret proposition restricted to schedules with equal IT energy.

The bound is established mathematically, but its usefulness for our particular numerical results still needs testing.

## **13.3 Model errors and feasibility**

Suppose the facility power prediction satisfies:

\\[ |P_t^{fac}(d)-\widehat P_t^{fac}(d)| \leq\epsilon_t \\]

over the relevant candidate decisions.

Then:

\\[ \boxed{ \widehat P_t^{fac}(d) \leq\overline P^{fac}-\epsilon_t } \\]

is sufficient to guarantee the reference facility power limit.

An analogous guarantee applies to cooling capacity.

The challenge is to obtain defensible error bounds, rather than merely use average WAPE.

This provides a direct theoretical connection to the observed P2 infeasibility.

## **13.4 Model errors and cooling-mode decisions**

Consider two feasible cooling modes, A and B.

Let:

\\[ D=C_A-C_B \\]

and

\\[ \widehat D=\widehat C_A-\widehat C_B \\]

If:

\\[ |\widehat D-D|\leq\epsilon \\]

then the simplified model is guaranteed to preserve the preferred mode whenever:

\\[ \boxed{|D|>\epsilon} \\]

This leads to a natural way to evaluate cooling models: focus on the accuracy of the **difference between competing modes**, especially when the cost difference is small.

Together, these propositions give a unified interpretation of the simulation results.

| Decision               | Relevant modeling error                         |
| ---------------------- | ----------------------------------------------- |
| Workload scheduling    | Variation in cost error across schedules        |
| Cooling-mode selection | Error in the difference between operating modes |
| Equipment feasibility  | Error relative to remaining capacity            |

The mathematical arguments are standard in form. Their value here is connecting them to the physical structure and actual decision problems of data centers.

# **14. What should we conclude from each model?**

| Model  | Main conclusion from the current study                                                   |
| ------ | ---------------------------------------------------------------------------------------- |
| **P1** | Simple linear power can be sufficient for the tested scheduling problem.                 |
| **P2** | Better average prediction than P1 does not guarantee better feasibility.                 |
| **P3** | Better utilization-only prediction and the chosen power reference.                       |
| **P4** | Improves unseen-job predictions; operational benefits remain untested.                   |
| **W1** | Weak water accounting across climates, but low regret under current objectives.          |
| **W2** | Adds weather but cannot represent weather-dependent marginal water use.                  |
| **W3** | Captures heat–weather interactions; still omits important tower operating states.        |
| **W0** | Represents mode-dependent tower behavior; remains an unvalidated physical reference.     |
| **C1** | Omits major cooling opportunities and can produce false infeasibility.                   |
| **C2** | Good candidate for simplified planning, but structurally limited for economizer control. |
| **C3** | Captures additional operating behavior relevant to cooling decisions and feasibility.    |

This is the model-by-model message I would want the summary to convey.

# **15. Most important next steps**

I would prioritize the following in this order.

| Priority | Work                                                                          | Purpose                                                        |
| -------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------- |
| 1        | Correct hourly mode-feasibility filtering                                     | Ensure the optimizer solves the intended finite-grid problem   |
| 2        | Analyze all 36 combinations separately                                        | Identify individual and interacting effects of simplifications |
| 3        | Compare electricity-, water- and combined-cost objectives                     | Determine whether model suitability depends on the objective   |
| 4        | Introduce explicit water budgets                                              | Test water-model errors as feasibility problems                |
| 5        | Evaluate fixed cooling decisions and reference-controller recourse separately | Distinguish scheduling quality from control quality            |
| 6        | Vary workload flexibility and equipment headroom                              | Identify when simplification becomes consequential             |
| 7        | Test manufacturer equipment curves and measured data                          | Establish physical credibility                                 |

For these experiments, I would use the same underlying workload, weather, equipment and reference evaluator whenever we compare model combinations.

# **Final assessment**

Your proposed focus on **models, optimization, simulations and model-combination insights** is the right direction.

The current study already contains several valuable findings:

1. Better prediction does not necessarily produce better scheduling decisions.
2. Small cost regret can conceal serious feasibility failures.
3. Some simplified cooling and water models cannot represent important operating behavior.
4. Water-model accuracy may matter substantially more when water becomes a constraint or dominant objective.
5. Consumption, withdrawal and electricity-related emissions can favor different cooling decisions.

The first three have direct analytical or experimental support within the current study. The fourth is a research hypothesis worth testing. The fifth follows from the accounting relationships and reported scenarios.

**The strongest next step is not another physical model. It is a systematic comparison of the existing models under different objectives and constraints, using a verified optimization formulation and a consistent reference evaluator.**

That would turn the current collection of modeling experiments into a coherent investigation of how physical model complexity affects optimal data-center decisions.


---


# Reviewer's response:

The local agent's review is sound. I agree with the refinements, particularly the stronger conclusion about free cooling and the distinction between scheduling quality and cooling-control quality.

I would make the following changes before proceeding with additional experiments.

## **1. Correct the implementation**

| Issue                                               | Action                                                                         | Priority |
| --------------------------------------------------- | ------------------------------------------------------------------------------ | -------- |
| Economizer selection before checking facility power | Check all applicable capacity constraints before choosing the cheapest mode    | Critical |
| Reference controller reselects economizer mode      | Retain this evaluation, but add a separate evaluation with all decisions fixed | Critical |
| Other/Unknown grid generation                       | Aggregate rather than overwrite                                                | Moderate |
| Older off-site calculation                          | Remove or replace with the authoritative calculation                           | Moderate |
| Two different definitions of W0                     | Rename the evaporation-only approximation                                      | Minor    |

After fixing the optimizer, rerun the existing experiments and quantify whether any schedules, feasibility counts or regret values change. We should not assume that the bug affected the reported results, but we should establish whether it did.

## **2. Strengthen the free-cooling proposition**

I agree that the rejected-heat caveat can be dropped **within the simulated model**.

The code establishes:

\\[ Q^{rej}=Q^{wet}+P^{comp}+P^{pump,shaft} \\]

The pump work is nondecreasing in the heat entering the condenser-water loop under the implemented pump law. Therefore, at fixed cooling load:

\\[ P^{comp}\_{on}\<P^{comp}\_{off} \Rightarrow Q^{rej}\_{on}\<Q^{rej}\_{off} \\]

This follows directly from `loop()` and `tower()` in the supplied code.&#x20;

cooling_sim.py



Combined with the reported simulation results:

\\[ \boxed{ Q^{rej}\_{on}\<Q^{rej}\_{off}, \qquad W\_{on}>W\_{off} } \\]

This is an established reversal within C3/W0, not merely a hypothesis.

### **What makes this finding important?**

| Model | Structural limitation                                                           |
| ----- | ------------------------------------------------------------------------------- |
| W1    | Cannot reproduce the water reversal                                             |
| W2    | Cannot reproduce it through additive weather terms                              |
| W3    | Cannot reproduce it through heat–weather interactions alone                     |
| C2    | Cannot reproduce the increase in cooling electricity from enabling free cooling |
| C3/W0 | Can represent both reversals                                                    |

For W1–W3, the result assumes a nonnegative marginal water response to rejected heat and the correct rejected-heat inputs.

We can go further than establishing prediction limitations.

Suppose free cooling saves \\(S_E>0\\) kWh but consumes an additional \\(D_V>0\\) m³ of water. The reference model prefers disabling free cooling when:

\\[ \boxed{c_w>\frac{c_eS_E}{D_V}} \\]

However, under C2 and a monotone water model, enabling free cooling weakly reduces both resource requirements.

**Consequently, there are conditions under which C2/W1–W3 necessarily select the wrong cooling mode**, assuming both modes are feasible and the simplified model strictly favors enabling it.

This is stronger than saying the models predict different quantities. It establishes a decision error under explicit conditions, regardless of parameter fitting.

## **3. Separate the optimization evaluations**

I recommend reporting three types of comparison.

| Evaluation                | Decisions held fixed                          | What it establishes                                     |
| ------------------------- | --------------------------------------------- | ------------------------------------------------------- |
| Physical prediction       | All operating decisions                       | Accuracy of resource predictions                        |
| Scheduling quality        | Workload timing and wet/dry split             | Quality of planning with a reference cooling controller |
| Complete decision quality | Workload, split, economizer mode and approach | Quality of the entire operating policy                  |

Our current regret results correspond to the second evaluation.

This distinction is particularly important because reference-controller recourse may correct some of the cooling-control mistakes made by simplified models.

Also, fixing the optimizer bug does not automatically make the feasible sets identical across models. The theoretical regret bound still requires that assumption to hold separately.

## **4. Refine the existing model conclusions**

| Model | Most precise conclusion                                                                                                                                     |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| P1    | Lower benchmark accuracy than P2, but better feasibility in the tested scheduling scenarios.                                                                |
| P2    | Low conditional regret conceals significant feasibility failures.                                                                                           |
| P3    | Best tested utilization-only power model; selected reference.                                                                                               |
| P4    | Unseen-job error falls from 11.5% to 7.4% with memory and FP32 activity, and to 6.2% with utilization also included. Optimization benefits remain untested. |
| W1    | Low scheduling regret despite substantial water-prediction errors.                                                                                          |
| W2    | Additional weather variables do not necessarily improve predictions or capture marginal weather effects.                                                    |
| W3    | Captures weather-dependent marginal water use but cannot represent the demonstrated mode-dependent reversal.                                                |
| W0    | Represents the relevant tower operating behavior within the assumed physical model.                                                                         |
| C1    | Can produce false infeasibility and substantial cost regret.                                                                                                |
| C2    | Good planning performance in tested scenarios, but structurally limited for cooling control.                                                                |
| C3    | Captures additional equipment behavior that can change optimal decisions.                                                                                   |

The water-regression intercept result should also retain the condition that tower activation does not change between competing schedules.

## **5. What I would do next**

In this order:

1. **Fix the implementation and reproduce all existing results.**
2. **Export the full comparison of all 36 model combinations**, including prediction errors, feasibility, regret and resource outcomes.
3. **Separate planning regret from complete operating-policy regret.**
4. **Compare model combinations under different objective weights and resource constraints.**
5. **Derive and test conditions under which simpler models preserve or change optimal decisions.**

I would not add another physical model yet.

## **Main research conclusions so far**

We now have three particularly compelling results:

- **Model complexity is not a reliable indicator of decision quality.** P2 versus P1 demonstrates this.
- **Model suitability depends on the decision and objective.** Low scheduling regret does not establish accurate water accounting, cooling control or feasibility.
- **Some decision errors cannot be eliminated through calibration alone.** The economizer reversal demonstrates a structural limitation of the simplified models.

The last result is especially promising theoretically. The first two provide the broader motivation for systematically comparing the model combinations.

Together, they give the study a coherent focus: **understanding which physical relationships are necessary for reliable optimization, and which can be simplified without materially changing the decisions.**

---

# Response 2:

I agree with all three refinements. They make the conclusions more precise without changing the research direction. I would consider the conceptual review complete and move on to correcting the code and analyzing the results.

## **1. Final conclusions we can defend**

| Finding                                                                         | What is established                                                                                                                                                |
| ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Model complexity and prediction accuracy do not guarantee better decisions.** | P1 produces more reliable feasibility outcomes than P2 in the tested scenarios, despite higher benchmark prediction errors.                                        |
| **Some model limitations are structural.**                                      | C2 cannot reproduce the electricity reversal from free cooling. Monotone, mode-independent W1–W3 cannot reproduce the water reversal when rejected heat decreases. |
| **Structural limitations can cause incorrect decisions.**                       | C2/W1–W3 favor free cooling under conditions where C3/W0 prefers disabling it, assuming both modes are feasible and electricity prices are positive.               |
| **Different decisions require different model accuracy.**                       | Scheduling cost, equipment feasibility and cooling-mode selection require separate evaluations.                                                                    |
| **The objective matters.**                                                      | Electricity cost, on-site water consumption and total attributed water withdrawal can favor different cooling decisions.                                           |

All these conclusions should remain conditional on the modeled equipment and tested operating conditions.

## **2. The most interesting theoretical finding**

I would formalize the free-cooling result as a proposition.

**Proposition — Structural limitations can cause unavoidable cooling-control errors.**

Assume fixed workload and weather, both economizer modes feasible, positive electricity prices, nonnegative water prices, and a nondecreasing heat-to-water model.

Whenever C2 predicts positive free cooling, C2/W1–W3 strictly prefer enabling the economizer.

However, if the reference model predicts electricity savings \\(S_E>0\\) and additional water consumption \\(D_V>0\\), it prefers disabling the economizer when:

\\[ c_w>\frac{c_eS_E}{D_V} \\]

Under these conditions, the simplified and reference models necessarily disagree.

This is demonstrated within the E1 experiments at 60% load, a 4 K approach target and \\(T\_{db}=T\_{wb}+5\\).

The significance is that **improving parameter estimation alone cannot resolve this decision error while preserving the model's structural assumptions**.

C2/W0 is not covered by the water-related part of this proposition because W0 receives operating-mode information.

## **3. What should we do now?**

I would stop refining the theoretical discussion temporarily and prioritize the following work:

| Priority | Task                                                                        | Main question                                                         |
| -------- | --------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| 1        | Fix the facility-power filtering bug and rerun existing experiments         | Do the reported results change?                                       |
| 2        | Evaluate all 36 model combinations                                          | Which combinations perform best, and how do simplifications interact? |
| 3        | Evaluate complete operating decisions without reference-controller recourse | How costly are incorrect cooling decisions?                           |
| 4        | Vary electricity and water objective weights                                | Does the preferred model change with the objective?                   |
| 5        | Vary workload flexibility and equipment headroom                            | Under what conditions does model complexity matter?                   |
| 6        | Introduce water-budget constraints                                          | Can water-model errors cause feasibility failures?                    |

## **4. What remains unknown?**

We should distinguish what we have established from what we still need to discover.

**Established:** Structural limitations, differences in prediction accuracy, and differences in scheduling performance and feasibility within the tested scenarios.

**Not yet established:** The economic significance of incorrect economizer decisions, the minimum sufficient model complexity for each objective, and whether the conclusions generalize across equipment and operating conditions.

**Novelty:** Promising, but not yet confirmed against the literature.

My recommendation is to proceed with the experiments rather than add more propositions. The next set of results should determine which theoretical relationships deserve the most attention and which insights should become the main research contributions.