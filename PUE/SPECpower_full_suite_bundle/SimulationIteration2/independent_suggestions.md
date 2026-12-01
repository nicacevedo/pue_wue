I would propose **three progressively more realistic models**, starting with a simple physics-based model that jointly predicts water circulation, water withdrawal, water consumption, and cooling electricity.

My recommended starting point is **Model 1: a water-cooled chiller with a cooling tower, fixed temperature differences, and variable water flow**.

The key is to model the entire system consistently, rather than predict water first and convert it directly into electricity.

## **1. Model 1 — Simplified physics-based accounting (my preferred starting point)**

**IT workload → IT power → Heat load**

\\(\dot Q\_{\mathrm{IT}}\approx P\_{\mathrm{IT}}\\)

**Chiller + cooling tower**

Fixed ΔT, variable flow, temperature-dependent chiller efficiency

**Water balance**

Circulation, evaporation, blowdown, makeup

**Power balance**

Chiller, pumps, cooling-tower fan

**Hourly water and electricity outputs**

L/h, m³/h, kW → total L, m³, kWh

### **Step A. Calculate the circulating water**

Use the heat balance:

\\[ \dot Q=\rho c_p\dot V\Delta T \\]

Therefore:

\\[ \boxed{\dot V=\frac{\dot Q}{\rho c_p\Delta T}} \\]

We fix \\(\Delta T\\) and allow \\(\dot V\\) to change with heat demand.

For a chiller system, distinguish two water loops:

- **Chilled-water loop:** Removes heat from IT equipment.
- **Condenser-water loop:** Carries heat from the chiller to the cooling tower.

This matters because the cooling tower must reject both the IT heat and the chiller's electrical input.

### **Step B. Calculate chiller electricity**

\\[ \boxed{P\_{\mathrm{chiller}}=\frac{\dot Q\_{\mathrm{IT}}}{COP}} \\]

For the first model, use a COP dependent on ambient wet-bulb temperature, with fixed chilled-water supply temperature and tower approach.

\\[ COP=f(T\_{\mathrm{wb}}) \\]

The cooling-tower heat rejection is approximately:

\\[ \boxed{\dot Q\_{\mathrm{tower}}=\dot Q\_{\mathrm{IT}}+P\_{\mathrm{chiller}}} \\]

You can now calculate condenser-water circulation using \\(\dot Q\_{\mathrm{tower}}\\) and its fixed design \\(\Delta T\\).

### **Step C. Calculate water losses and withdrawal**

For the cooling tower:

\\[ \boxed{E\approx 1.47\\,f_e\\,\dot Q\_{\mathrm{tower}}} \\]

Where \\(E\\) is evaporation in L/h, \\(\dot Q\_{\mathrm{tower}}\\) is kW, and \\(f_e\\) is the assumed fraction of heat rejected through evaporation.

For blowdown:

\\[ \boxed{B=\frac{E}{C-1}} \\]

Where \\(C\\) is the number of cycles of concentration.

Makeup water (withdrawal from the external water supply) is:

\\[ \boxed{M=E+B+D} \\]

Where \\(D\\) is drift and other water losses, initially assumed negligible if desired.

Therefore, track separately:

- **Water recirculation:** The flow through each loop.
- **Water withdrawal:** \\(M\\).
- **Consumptive water loss:** Approximately \\(E+D\\), assuming blowdown is discharged and returned to the water environment.
- **Discharged water:** \\(B\\).

These relationships are also consistent with the US Department of Energy's [cooling-tower water balance guidance](https://www.energy.gov/cmei/femp/best-management-practice-10-cooling-tower-management?utm_source=chatgpt.com).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.energy.gov\&sz=32)

Department of Energy+1



### **Step D. Calculate cooling electricity**

For pumps:

\\[ P\_{\mathrm{pumps}}=\sum_i\frac{\dot V_i\Delta p_i}{\eta_i} \\]

Using flow in m³/s and pressure in Pa gives watts.

For the first model, I would initially assume a fixed cooling-tower fan power when operating, then introduce a fan-speed curve later.

Finally:

\\[ \boxed{P\_{\mathrm{cooling}}=P\_{\mathrm{chiller}}+P\_{\mathrm{pumps}}+P\_{\mathrm{fans}}} \\]

This completes the first physically consistent accounting model.

## **2. Model 2 — Temperature- and load-dependent equipment performance**

Keep exactly the same water and heat balances, but improve equipment performance.

| Component         | Model 1                                          | Model 2                                             |
| ----------------- | ------------------------------------------------ | --------------------------------------------------- |
| Chiller           | COP depends on temperature                       | COP depends on temperature and part load            |
| Pumps             | Fixed pressure differential and efficiency       | Flow-dependent pressure and efficiency              |
| Cooling-tower fan | Fixed operating power                            | Variable speed, dependent on load and weather       |
| Water             | Evaporation fraction, fixed concentration cycles | Calibrated evaporation and water-loss relationships |

The chiller becomes:

\\[ COP=f(T\_{\mathrm{wb}},PLR) \\]

where \\(PLR\\) is part-load ratio.

For pump and fan curves, you could use calibrated equipment curves from EnergyPlus, manufacturer performance tables, or measurements.

This closely matches your co-PI's preferred hybrid model. EnergyPlus explicitly supports temperature- and part-load-dependent chiller curves.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://energyplus.readthedocs.io\&sz=32)

energyplus.readthedocs.io+1



## **3. Model 3 — Hybrid wet/dry cooling**

Once Model 2 works, extend it to two cooling technologies.

Introduce a decision variable \\(s\\), the share of heat handled by wet cooling:

\\[ \dot Q\_{\mathrm{wet}}=s\dot Q\_{\mathrm{IT}} \\]

\\[ \dot Q\_{\mathrm{dry}}=(1-s)\dot Q\_{\mathrm{IT}} \\]

The wet branch has both electricity use and water losses. The dry branch has electricity use but no direct evaporative tower losses.

Add their electricity consumption to obtain total cooling power. This lets you examine the energy–water trade-offs in your existing simulations without relying on arbitrary conversion factors.

## **4. A concrete example of Model 1**

Assume the following illustrative parameters:

| Parameter                                 | Value  |
| ----------------------------------------- | ------ |
| IT heat load                              | 100 kW |
| Chiller COP                               | 5      |
| Water temperature difference (both loops) | 5°C    |
| Evaporative fraction \\(f_e\\)            | 0.8    |
| Cycles of concentration                   | 4      |
| Pump electricity                          | 1.5 kW |
| Cooling-tower fan electricity             | 2 kW   |

MODEL OUTPUTS — ILLUSTRATIVE

Chilled-water circulation

# **17.2 m³/h**

Condenser-water circulation

# **20.7 m³/h**

Water withdrawal / makeup

# **188 L/h**

Water consumed (evaporation)

# **141 L/h**

Water discharged (blowdown)

# **47 L/h**

Total cooling electricity

# **23.5 kW**

The large circulating flows are reused, not consumed. The cooling electricity includes 20 kW chiller + 1.5 kW pumps + 2 kW fan.

## **5. What I would implement first**

**Start with Model 1 and then upgrade to Model 2.** Model 3 is for your subsequent optimization experiments.

For Model 1, you only need the IT heat load and ambient conditions as varying inputs, plus a small set of equipment parameters: two design temperature differences, COP performance, pump parameters, fan power, evaporative fraction, and cycles of concentration.

You can implement it immediately with explicitly stated assumptions, then replace those assumptions with calibrated parameters.

One important connection to your existing work: **your W3 model predicts USGS-estimated water consumption, not circulation or withdrawal.** I would use W3 as a benchmark against the new water-consumption output rather than using it to determine all three water quantities.&#x20;

Power & Water Models (merged) (2).pdf



The main research test then becomes whether a calibrated physical model can accurately predict both **cooling electricity and water consumption across different temperatures and IT loads**. That is the result your co-PI is looking for.