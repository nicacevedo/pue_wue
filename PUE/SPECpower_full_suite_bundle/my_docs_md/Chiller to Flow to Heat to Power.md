
### 1. Heat flow: IT → CRAH → chiller → tower

**Assumption:** Chiller + economizer + Cooling Tower. ==**(Update)**== Chiller-only case with $\textcolor{blue}{Q^{IT}}$ as the load; section 3 adds free cooling, section 5 gives the final full chain.

==**(Addition)**== **The full chain.** Model above each arrow, and extra inputs added below the arrow. Changing inputs: $\textcolor{blue}{Q^{IT}}$, $\textcolor{blue}{T_{air}^{wb}}$, $\textcolor{blue}{T_{air}^{db}}$. Side output: cooling electricity $\textcolor{blue}{P^{cooling}}=\textcolor{blue}{P^{compressor}_{chiller}}+\textcolor{blue}{P^{pump}_{tower-water}}$.
$$\begin{aligned}&\textcolor{blue}{Q^{IT}}\xrightarrow[\;\textcolor{blue}{T_{air}^{wb}}\;]{\text{chiller, }COP}\textcolor{blue}{Q_{tower-water}^{cond}}\xrightarrow[\;\textcolor{red}{\Delta p_{tower-water}},\textcolor{red}{\eta_{hydraulic}},\textcolor{red}{\Delta T_{tower-water}^{design}}\;]{\text{pump heat}}\textcolor{blue}{Q_{tower}^{rej}}&&(1),(2)\\&\textcolor{blue}{Q_{tower}^{rej}}\xrightarrow[\;\textcolor{blue}{T_{air}^{wb}},\textcolor{blue}{T_{air}^{db}}\;]{\text{W0–W3}}\textcolor{blue}{W^{cons}}\xrightarrow[\;\textcolor{red}{COC},\textcolor{red}{d}\;]{\text{water balance}}\textcolor{blue}{W^{wd}}&&(3),(4)\end{aligned}$$
==**(Update)**== Final chain (section 5): $\textcolor{blue}{P^{IT}}\to(\textcolor{blue}{\phi},\,\textcolor{blue}{COP})\to \textcolor{blue}{P^{compressor}_{chiller}}\to \textcolor{blue}{Q_{tower}^{rej}}\to \textcolor{blue}{W^{cons}}\to \textcolor{blue}{W^{wd}}$, and $\textcolor{blue}{P^{fac}}=\textcolor{blue}{P^{IT}}+\textcolor{blue}{P^{cooling}}$.

| Full idea                                            | Chiller-Tower details            |
| ---------------------------------------------------- | -------------------------------- |
| ![](../Cooling-System-Components-in-a-data-center.webp) | <img src="../chiller_to_tower.jpeg" width="400"> |

==**(Update)**== Illustrative only: our model has no airside economizer, and its HX is cooled by tower water (section 3).

-  $\textcolor{blue}{\text{blue}}$ = things that change every hour and that we use to get the tower heat and the water 
- $\textcolor{red}{\text{red}}$ = fixed constants or things we assume 
- black = just explanation/accounting, but don't really use at the end
- ==**(Addition)**== Units: heat and power in kW, water flow in m³/s, temperatures in °C (differences in K).
-  $c_p$ here is always the volumetric heat capacity, because $\dot V$ is a volume flow. <sup><a href="https://openlibrary.org/isbn/9781259822674">1</a></sup>

1. **IT heat.** $\textcolor{blue}{P^{IT}}\approx\textcolor{blue}{Q^{IT}}$. <sup><a href="https://www.ashrae.org/technical-resources/bookstore/datacom-series">2</a></sup>
   - Same $\textcolor{blue}{Q^{IT}}$ in the room air and the CRAH water.
   - Not used: the air side, $Q^{IT}=\dot V_{room-air}c_p^{air}\Delta T_{air}$. <sup><a href="https://openlibrary.org/isbn/9781259822674">1</a></sup>
   - Not used: the CRAH-water side, $Q^{IT}=\dot V_{CRAH-water}c_p^{water}\Delta T_{CRAH-water}$, with $\Delta T_{CRAH-water}=T_{CRAH-water}^{out(CRAH)}-T_{CRAH-water}^{in(CRAH)}$. <sup><a href="https://openlibrary.org/isbn/9781259822674">1</a></sup>
	- ==**(Update)**== Electrical losses, hall fans and CRAH-water pump heat are neglected in this simplified model (section 5).

2. **Evaporator heat.** $\textcolor{blue}{Q_{refrigerant}^{evap}}=\textcolor{blue}{Q^{IT}}$. <sup><a href="https://openlibrary.org/isbn/9781259822674">3</a></sup>
   - Not used: the refrigerant balance, $Q_{refrigerant}^{evap}=\dot m_{refrigerant}(h_{refrigerant}^{out(evap)}-h_{refrigerant}^{in(evap)})$, where $\dot m$ is the refrigerant mass flow and $h$ its specific enthalpy. <sup><a href="https://openlibrary.org/isbn/9781259822674">3</a></sup>


3. **Compressor power.** $\textcolor{blue}{P^{compressor}_{chiller}}=\textcolor{blue}{Q^{compressor}_{chiller}}=\textcolor{blue}{Q_{refrigerant}^{evap}}/\textcolor{blue}{COP}(\textcolor{red}{T_e},\textcolor{blue}{T_c})$. <sup><a href="https://openlibrary.org/isbn/9781259822674">3</a></sup>
   - ==**(Update)**== $\textcolor{blue}{Q^{compressor}_{chiller}}$: the compressor power, added to the refrigerant as heat. $\textcolor{blue}{COP}$: heat removed per unit of compressor power. $\textcolor{red}{T_e}$, $\textcolor{blue}{T_c}$: refrigerant evaporating and condensing temperatures (section 2).
   - Not used: the refrigerant balance, $P^{compressor}_{chiller}=\dot m_{refrigerant}(h_{refrigerant}^{out(compressor)}-h_{refrigerant}^{in(compressor)})$. <sup><a href="https://openlibrary.org/isbn/9781259822674">3</a></sup>
   - Evaporating: $\textcolor{red}{T_e}=\textcolor{red}{T_{CRAH-water}^{out(chiller)}}-\textcolor{red}{\Delta T_{evap}}$. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">7</a></sup>
   - Tower and condenser: tower approach $\textcolor{red}{A_{tower}}=4$ K, tower range $\textcolor{red}{\Delta T_{tower-water}^{design}}=5$ K, condenser approach $\textcolor{red}{\Delta T_{cond}}=2$ K, minimum condensing temperature $\textcolor{red}{T_c^{min}}=25$ °C. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">7</a>,<a href="https://www.ashrae.org/technical-resources/ashrae-handbook">8</a></sup>
   - Condensing: $\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}})=\max(\textcolor{blue}{T_{tower-water}^{out(tower)}}+\textcolor{red}{\Delta T_{tower-water}^{design}}+\textcolor{red}{\Delta T_{cond}},\textcolor{red}{T_c^{min}})$. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">7</a></sup>

4. **Condenser heat.** $\textcolor{blue}{Q_{tower-water}^{cond}}=\textcolor{blue}{Q_{refrigerant}^{evap}}+\textcolor{blue}{P^{compressor}_{chiller}}$. <sup><a href="https://openlibrary.org/isbn/9781259822674">3</a></sup>
	- ==**(Update)**== Tower flow and pump heat are computed (below; `loop()` in `cooling_sim.py`). C3 also sets the tower target temperature and fan speed (section 3).
		- ==**(Update)**== Hydraulic pump power: $\textcolor{blue}{P_{tower-water}^{hydraulic}}=\textcolor{blue}{\dot V_{tower-water}}\,\textcolor{red}{\Delta p_{tower-water}}$, with $\textcolor{blue}{\dot V_{tower-water}}$ the water flow going around the condenser–tower loop and $\textcolor{red}{\Delta p_{tower-water}}$ the pressure rise from hydraulic resistance. <sup><a href="https://mheducation.com/highered/product/fluid-mechanics-fundamentals-applications-cengel-cimbala/M9781259696534.html">5</a></sup>
			- Note: all pump shaft power ends up as heat in the water; motor losses go outside the loop.
		- **==(Update)==** Heat added from pump: $\textcolor{blue}{Q_{tower-water}^{pump}}=\textcolor{blue}{P_{tower-water}^{hydraulic}}/\textcolor{red}{\eta_{hydraulic}}$, with $\textcolor{red}{\eta_{hydraulic}}$ = hydraulic power ÷ shaft power. <sup><a href="https://mheducation.com/highered/product/fluid-mechanics-fundamentals-applications-cengel-cimbala/M9781259696534.html">5</a></sup> 
			- (Extra) Motor to get the power consumption $\textcolor{blue}{P^{pump}_{tower-water}}=\textcolor{blue}{Q^{pump}_{tower-water}}/\textcolor{red}{\eta_{pump-motor}}$, i.e., electrical to mechanical efficiency of the motor (This one doesn't go into the cooling tower) 

5. **Tower heat.** $\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{blue}{Q_{tower-water}^{cond}}+\textcolor{blue}{Q_{tower-water}^{pump}}$. <sup><a href="https://bigladdersoftware.com/epx/docs/9-6/engineering-reference/pumps.html">4</a></sup> (heat the tower rejects: condenser heat plus pump heat)
   - **Tower heat to water flow**: $\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{blue}{\dot V_{tower-water}}\,\textcolor{red}{c_p^{water}}\,\textcolor{red}{\Delta T_{tower-water}^{design}}$, with tower range $\textcolor{red}{\Delta T_{tower-water}^{design}}=\textcolor{blue}{T_{tower-water}^{in(tower)}}-\textcolor{blue}{T_{tower-water}^{out(tower)}}$ ==**(Update)**== is assumed constant for now. <sup><a href="https://openlibrary.org/isbn/9781259822674">1</a></sup>
   - ==**(Update)**== Combining the pump equations in the condenser with the heat rejection: $\textcolor{blue}{Q_{tower-water}^{pump}}=\textcolor{blue}{Q_{tower}^{rej}}\,\dfrac{\textcolor{red}{\Delta p_{tower-water}}}{\textcolor{red}{\eta_{hydraulic}}\,\textcolor{red}{c_p^{water}}\,\textcolor{red}{\Delta T_{tower-water}^{design}}}$, so $\textcolor{blue}{Q_{tower}^{rej}}=\dfrac{\textcolor{blue}{Q_{tower-water}^{cond}}}{1-\textcolor{red}{\Delta p_{tower-water}}/(\textcolor{red}{\eta_{hydraulic}\,c_p^{water}}\,\textcolor{red}{\Delta T_{tower-water}^{design}})}$.

### 2. Simplified C2: cooling load → tower heat

All the cooling load goes through a water-cooled chiller (no free cooling; flows above the 30% minimum). Changing inputs: cooling load $\textcolor{blue}{Q^{load}}$ and outdoor wet-bulb $\textcolor{blue}{T_{air}^{wb}}$. Fixed:

- ==**(Addition)**== Cooling load: $\textcolor{blue}{Q^{load}}=\textcolor{blue}{Q^{IT}}=\textcolor{blue}{P^{IT}}$ (simplified: no electrical losses, hall fans or CRAH-water pump heat).
- Evaporator: CRAH-water supply $\textcolor{red}{T_{CRAH-water}^{out(chiller)}}=12$ °C, approach $\textcolor{red}{\Delta T_{evap}}=2$ K. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">7</a></sup>
- Tower and condenser: tower approach $\textcolor{red}{A_{tower}}=4$ K, tower range $\textcolor{red}{\Delta T_{tower-water}^{design}}=5$ K, condenser approach $\textcolor{red}{\Delta T_{cond}}=2$ K, minimum condensing temperature $\textcolor{red}{T_c^{min}}=25$ °C. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">7</a>,<a href="https://www.ashrae.org/technical-resources/ashrae-handbook">8</a></sup>
- Chiller: rated $\textcolor{red}{COP_{ref}}=6.1$ at $\textcolor{red}{T_e^{ref}}=4.7$ °C and $\textcolor{red}{T_c^{ref}}=37$ °C. <sup><a href="https://www.ahrinet.org/system/files/2023-06/ANSI%20AHRI%20Standard%20550%20590-2023%20%28I-P%29.pdf">9</a>,<a href="https://www.energy.gov/femp/articles/minimum-efficiency-requirements-tables-heating-and-cooling-product-categories">10</a></sup>
- ==**(Update)**== Tower water: $\textcolor{red}{\Delta p_{tower-water}}=150$ kPa, $\textcolor{red}{c_p^{water}}=4180$ kJ/(m³K), $\textcolor{red}{\eta_{hydraulic}}=0.70$. <sup><a href="https://openlibrary.org/isbn/9781259822674">1</a>,6</sup>

1. **Heat into the chiller.** $\textcolor{blue}{Q_{refrigerant}^{evap}}=\textcolor{blue}{Q^{load}}$.
2. **Temperatures.**
	- Evaporating: $\textcolor{red}{T_e}=\textcolor{red}{T_{CRAH-water}^{out(chiller)}}-\textcolor{red}{\Delta T_{evap}}$. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">7</a></sup>
	- Tower leaving water: $\textcolor{blue}{T_{tower-water}^{out(tower)}}=\textcolor{blue}{T_{air}^{wb}}+\textcolor{red}{A_{tower}}$. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">8</a></sup>
		- ==**(Addition)**== Assumed: the tower always has enough capacity to hold $\textcolor{red}{A_{tower}}$. $\textcolor{blue}{Q_{tower}^{rej}}$ is set by the heat in, not by weather; weather sets the leaving water and the water use (section 4). C3 drops this: if the Braun tower cannot reach the target at 100% fan, the water leaves warmer (lower $\textcolor{blue}{COP}$ and $\textcolor{blue}{\phi}$).
	- Condensing: $\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}})=\max(\textcolor{blue}{T_{tower-water}^{out(tower)}}+\textcolor{red}{\Delta T_{tower-water}^{design}}+\textcolor{red}{\Delta T_{cond}},\textcolor{red}{T_c^{min}})$. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">7</a></sup>
3. **Chiller efficiency.** Rated COP scaled by the Carnot COP: $\textcolor{blue}{COP}(\textcolor{red}{T_e},\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}}))=\textcolor{red}{COP_{ref}}\dfrac{\textcolor{red}{T_e}+273.15}{\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}})-\textcolor{red}{T_e}}\dfrac{\textcolor{red}{T_c^{ref}}-\textcolor{red}{T_e^{ref}}}{\textcolor{red}{T_e^{ref}}+273.15}$. <sup><a href="https://openlibrary.org/isbn/9781259822674">11</a></sup>
4. **Compressor power.** $\textcolor{blue}{P^{compressor}_{chiller}}(\textcolor{blue}{Q^{load}},\textcolor{red}{T_e},\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}}))=\textcolor{blue}{Q^{load}}/\textcolor{blue}{COP}(\textcolor{red}{T_e},\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}}))$. With the constants below:
$$\textcolor{blue}{P^{compressor}_{chiller}}=\textcolor{blue}{Q^{load}}\,\textcolor{red}{k}\left[\textcolor{red}{a}-\textcolor{red}{T_e}+\max(\textcolor{blue}{T_{air}^{wb}},\textcolor{red}{T^{*}})\right] \qquad (1)$$
5. ==**(Addition)**== **Condenser heat.** $\textcolor{blue}{Q_{tower-water}^{cond}}=\textcolor{blue}{Q^{load}}+\textcolor{blue}{P^{compressor}_{chiller}}=\textcolor{blue}{Q^{load}}(1+1/\textcolor{blue}{COP})$.
6. ==**(Addition)**== **Pump heat and tower water flow.** $\textcolor{blue}{Q_{tower-water}^{pump}}=\textcolor{blue}{\dot V_{tower-water}}\,\textcolor{red}{\Delta p_{tower-water}}/\textcolor{red}{\eta_{hydraulic}}$, with $\textcolor{blue}{\dot V_{tower-water}}=\textcolor{blue}{Q_{tower}^{rej}}/(\textcolor{red}{c_p^{water}}\,\textcolor{red}{\Delta T_{tower-water}^{design}})$.
7. ==**(Update)**== **Tower heat.** $\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{blue}{Q_{tower-water}^{cond}}+\textcolor{blue}{Q_{tower-water}^{pump}}$, with steps 5–6:

$$\begin{aligned}\textcolor{blue}{Q_{tower}^{rej}}&=\frac{\textcolor{blue}{Q^{load}}\left(1+\dfrac{1}{\textcolor{blue}{COP}(\textcolor{red}{T_e},\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}}))}\right)}{1-\dfrac{\textcolor{red}{\Delta p_{tower-water}}}{\textcolor{red}{\eta_{hydraulic}}\,\textcolor{red}{c_p^{water}}\,\textcolor{red}{\Delta T_{tower-water}^{design}}}}\\\textcolor{blue}{Q_{tower}^{rej}}&=\textcolor{blue}{Q^{load}}\left[\textcolor{red}{\alpha}+\textcolor{red}{\gamma}\,\max\!\left(\textcolor{blue}{T_{air}^{wb}},\,\textcolor{red}{T^{*}}\right)\right] \qquad (2)\end{aligned}$$

---

Constants:
- $\textcolor{red}{a}=\textcolor{red}{A_{tower}}+\textcolor{red}{\Delta T_{tower-water}^{design}}+\textcolor{red}{\Delta T_{cond}}=11$ K and $\textcolor{red}{T^{*}}=\textcolor{red}{T_c^{min}}-\textcolor{red}{a}=14$ °C, so $\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}})=\textcolor{red}{a}+\max(\textcolor{blue}{T_{air}^{wb}},\textcolor{red}{T^{*}})$.
- $\textcolor{red}{k}=\dfrac{\textcolor{red}{T_e^{ref}}+273.15}{\textcolor{red}{COP_{ref}}\,(\textcolor{red}{T_e}+273.15)(\textcolor{red}{T_c^{ref}}-\textcolor{red}{T_e^{ref}})}=0.00498$ K⁻¹, so that $1/\textcolor{blue}{COP}=\textcolor{red}{k}(\textcolor{blue}{T_c}(\textcolor{blue}{T_{air}^{wb}})-\textcolor{red}{T_e})$.
- ==**(Update)**== $\textcolor{red}{\beta}=\left(1-\dfrac{\textcolor{red}{\Delta p_{tower-water}}}{\textcolor{red}{\eta_{hydraulic}}\,\textcolor{red}{c_p^{water}}\,\textcolor{red}{\Delta T_{tower-water}^{design}}}\right)^{-1}=1.0104$ (pump heat).
- ==**(Update)**== $\textcolor{red}{\alpha}=\textcolor{red}{\beta}\left[1+\textcolor{red}{k}(\textcolor{red}{a}-\textcolor{red}{T_e})\right]=1.0104\times(1+0.00498\times(11-10))=1.0154$.
- ==**(Update)**== $\textcolor{red}{\gamma}=\textcolor{red}{\beta}\,\textcolor{red}{k}=1.0104\times0.00498=0.00503$ K⁻¹.

---

==**(Update)**== Cooling electricity: $\textcolor{blue}{P^{cooling}}=\textcolor{blue}{P^{compressor}_{chiller}}+\textcolor{blue}{P^{pump}_{tower-water}}$, with $\textcolor{blue}{P^{pump}_{tower-water}}=\textcolor{blue}{Q^{pump}_{tower-water}}/\textcolor{red}{\eta_{pump-motor}}$. Not included: tower fans, facility electrical losses, data-hall fan and CRAH-water pump heat, minimum flows, staging, free cooling (section 3). Tower approach and range are fixed. ==**(Addition)**== Section 5 adds the tower fan.

---

(Updates for Nov 23 from here)

### 3. ==**(Addition)**== Simplified free cooling: cooling load → heat exchanger → tower heat


|                                                                                                                      |                                                                             |
| -------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| ![Deppmann](https://www.deppmann.com/wp-content/uploads/2023/06/water-side-economizers-chilled-water-flow-chart.png) | ![](../fig1_watersideecon.jpg)                                                 |
| ![MEP Academy](https://mepacademy.com/wp-content/uploads/2023/03/Plate-Heat_Exchanger-Waterside-Economizer.png)      |                                                                             |
| ![](https://mepacademy.com/wp-content/uploads/2023/03/Chilled-Water_Central_Plant.png)                               | ![](https://mepacademy.com/wp-content/uploads/2023/03/Fluid-Economizer.png) |


==**(Addition)**== Figures: [Deppmann](https://www.deppmann.com) (top left), [MEP Academy](https://mepacademy.com/how-waterside-economizers-work/) (other web images). Source of `fig1_watersideecon.jpg`: to add.

==**(Addition)**== **Assumed: integrated water-side economizer.** On the CRAH-water side the HX is in series with the chiller (it pre-cools the return); on the tower-water side it is in parallel with the condenser. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">15</a></sup> We keep one tower balance and a fixed 5 K range. The HX branch reaches a 5 K rise only if $\textcolor{blue}{T_{air}^{wb}}+\textcolor{red}{A_{tower}}+5\le18-\textcolor{red}{\Delta T_{HX}}$, i.e. $\textcolor{blue}{T_{air}^{wb}}\le7.5$ °C. From 7.5 to 12.5 °C it needs more flow (up to 1.8× the tower flow), so pump heat and electricity are underestimated and $\textcolor{red}{\beta}$ is approximate; tower heat changes < 1%. Not modeled: branch flows and branch minimum flows, HX capacity, freeze protection, detailed head-pressure control.

Cold weather: a plate heat exchanger (HX) between the CRAH water and the tower water does all the cooling; the chiller is bypassed and off. Changing inputs: $\textcolor{blue}{Q^{load}}$ and $\textcolor{blue}{T_{air}^{wb}}$. Fixed: same as section 2, plus HX approach $\textcolor{red}{\Delta T_{HX}}=1.5$ K. <sup><a href="https://www.ashrae.org/technical-resources/ashrae-handbook">15</a>,6</sup>

1. **Heat into the HX.** $\textcolor{blue}{Q^{HX}}=\textcolor{blue}{Q^{load}}$.
2. **When it works.** The tower water plus the HX approach must reach the CRAH-water supply: $\textcolor{blue}{T_{tower-water}^{out(tower)}}+\textcolor{red}{\Delta T_{HX}}\le\textcolor{red}{T_{CRAH-water}^{out(HX)}}$, with $\textcolor{red}{T_{CRAH-water}^{out(HX)}}=12$ °C and $\textcolor{blue}{T_{tower-water}^{out(tower)}}=\textcolor{blue}{T_{air}^{wb}}+\textcolor{red}{A_{tower}}$:
$$\textcolor{blue}{T_{air}^{wb}}\le\textcolor{red}{T_{CRAH-water}^{out(HX)}}-\textcolor{red}{A_{tower}}-\textcolor{red}{\Delta T_{HX}}=6.5\text{ °C}$$
   - ==**(Update)**== Otherwise: partial free cooling at 6.5–12.5 °C (note below), chiller only above 12.5 °C.
3. **Compressor power.** $\textcolor{blue}{P^{compressor}_{chiller}}=0$ ($\textcolor{red}{T_c^{min}}$ no longer applies).
4. **Heat into the tower water.** $\textcolor{blue}{Q_{tower-water}^{HX}}=\textcolor{blue}{Q^{load}}$.
5. **Pump heat and tower water flow.** Same as section 2, step 6.
6. **Tower heat.** $\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{blue}{Q_{tower-water}^{HX}}+\textcolor{blue}{Q_{tower-water}^{pump}}$, so
$$\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{red}{\beta}\,\textcolor{blue}{Q^{load}}=1.0104\,\textcolor{blue}{Q^{load}} \qquad (5)$$

Cooling electricity: $\textcolor{blue}{P^{cooling}}=\textcolor{blue}{P^{pump}_{tower-water}}=(\textcolor{red}{\beta}-1)\,\textcolor{blue}{Q^{load}}/\textcolor{red}{\eta_{pump-motor}}$. Same exclusions as section 2.

==**(Update)**== Water, all modes: (3) and (4), with $\textcolor{blue}{Q_{tower}^{rej}}$ from (2), (5) or (6).

- **Partial free cooling** (as in `cooling_sim.py`). The CRAH water returns at $12+\textcolor{red}{\Delta T_{CRAH-water}}=18$ °C ($\textcolor{red}{\Delta T_{CRAH-water}}=6$ K). The HX pre-cools it (economizer share $\textcolor{blue}{\phi}$) and the chiller does the rest ($1-\textcolor{blue}{\phi}$): $\textcolor{blue}{\phi}=\min\!\left(1,\max\!\left(0,\dfrac{18-(\textcolor{blue}{T_{air}^{wb}}+\textcolor{red}{A_{tower}}+\textcolor{red}{\Delta T_{HX}})}{\textcolor{red}{\Delta T_{CRAH-water}}}\right)\right)=\min\!\left(1,\max\!\left(0,\dfrac{12.5-\textcolor{blue}{T_{air}^{wb}}}{6}\right)\right)=\mathrm{clip}\!\left(\dfrac{12.5-\textcolor{blue}{T_{air}^{wb}}}{6},0,1\right)$, with $\mathrm{clip}(x,0,1)=\min(1,\max(0,x))$, so $0<\textcolor{blue}{\phi}<1$ at 6.5–12.5 °C (design 6 K rise), and $\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{red}{\beta}\,(\textcolor{blue}{Q^{load}}+\textcolor{blue}{P^{compressor}_{chiller}})$. ==**(Addition)**== The chiller still supplies 12 °C ($\textcolor{red}{T_e}$ unchanged), so its power is (1) times $(1-\textcolor{blue}{\phi})$:
$$\textcolor{blue}{P^{compressor}_{chiller}}=(1-\textcolor{blue}{\phi})\,\textcolor{blue}{Q^{load}}\,\textcolor{red}{k}\left[\textcolor{red}{a}-\textcolor{red}{T_e}+\max(\textcolor{blue}{T_{air}^{wb}},\textcolor{red}{T^{*}})\right]$$
==**(Addition)**== Tower heat, partial mode:
$$\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{blue}{Q^{load}}\left[\textcolor{red}{\beta}+(1-\textcolor{blue}{\phi})\left(\textcolor{red}{\alpha}-\textcolor{red}{\beta}+\textcolor{red}{\gamma}\,\max(\textcolor{blue}{T_{air}^{wb}},\textcolor{red}{T^{*}})\right)\right] \qquad (6)$$
$\textcolor{blue}{\phi}=1$ gives (5); $\textcolor{blue}{\phi}=0$ gives (2).
- ==**(Addition)**== Check ($\textcolor{blue}{Q^{load}}=1000$ kW):

| $\textcolor{blue}{T_{air}^{wb}}$ | Mode | $\textcolor{blue}{\phi}$ | $\textcolor{blue}{P^{compressor}_{chiller}}$ (kW) | $\textcolor{blue}{Q_{tower}^{rej}}$ (kW) |
| ---: | --- | ---: | ---: | ---: |
| ≤ 6.5 °C | Free cooling, (5) | 1 | 0 | 1010.4 |
| 10 °C | Partial | 0.417 | 43.6 | 1054.4 |
| 15 °C | Chiller, (2) | 0 | 79.7 | 1090.9 |

- ==**(Update)**== Code: C2 in `cooling_sim.py` matches sections 2–3 above minimum flow (`test_tower_modes.py`). C3 takes $\textcolor{blue}{\phi}$ from the Braun tower's leaving water: in economizer hours the tower targets $\max(\textcolor{blue}{T_{air}^{wb}}+\textcolor{red}{A_{tower}},\,12-\textcolor{red}{\Delta T_{HX}})$ (no colder than full free cooling needs; fans up to 100%), and the 18 °C minimum applies only to the condenser water (bypass valve). The HX runs only in hours where it lowers that hour's electricity + water cost (C2, C3).

### 4. Water: evaporated, consumed, withdrawn

==**(Update)**== One tower. Inputs: $\textcolor{blue}{Q_{tower}^{rej}}$ (kW), outdoor dry-bulb $\textcolor{blue}{T_{air}^{db}}$ and wet-bulb $\textcolor{blue}{T_{air}^{wb}}$ temperatures, $\textcolor{blue}{\dot V_{tower-water}}$ (sections 2–3, in m³/s; ×3.6·10⁶ for L/h). All water quantities in L/h. Fixed: cycles of concentration $\textcolor{red}{COC}=4$ (minerals in tower water ÷ makeup water), drift fraction $\textcolor{red}{d}$ (share of the circulating flow lost as droplets, no units; $\textcolor{red}{d}=0$ in the code). <sup>6</sup>

1. ==**(Update)**== **Consumed.** $\textcolor{blue}{W^{cons}}=\textcolor{blue}{W^{evap}}+\textcolor{blue}{W^{drift}}$, with $\textcolor{blue}{W^{evap}}$ the water evaporated in the tower and ==**(Update)**== $\textcolor{blue}{W^{drift}}=3.6\cdot10^{6}\,\textcolor{red}{d}\,\textcolor{blue}{\dot V_{tower-water}}$ (m³/s → L/h). <sup><a href="https://www.energy.gov/node/849241">14</a></sup>
2. ==**(Update)**== **Withdrawn.** $\textcolor{blue}{W^{wd}}=\dfrac{\textcolor{red}{COC}}{\textcolor{red}{COC}-1}\,\textcolor{blue}{W^{evap}}$. <sup><a href="https://www.energy.gov/node/849241">14</a></sup>
   - From the water balance $\textcolor{blue}{W^{wd}}=\textcolor{blue}{W^{evap}}+\textcolor{blue}{W^{drift}}+\textcolor{blue}{W^{dis}}$ and the mineral balance $\textcolor{blue}{W^{wd}}=\textcolor{red}{COC}\,(\textcolor{blue}{W^{dis}}+\textcolor{blue}{W^{drift}})$ (evaporation leaves the minerals behind).
3. ==**(Update)**== **Discharged.** $\textcolor{blue}{W^{dis}}=\dfrac{\textcolor{blue}{W^{evap}}}{\textcolor{red}{COC}-1}-\textcolor{blue}{W^{drift}}$. <sup><a href="https://www.energy.gov/node/849241">14</a></sup>

Circulating tower water is reused: not withdrawn, not consumed.

==**(Addition)**== **Heat split: latent and sensible (a check only; it changes no output).** The tower rejects heat in two ways: evaporation (latent) and direct water-to-air transfer (sensible). Any water model gives the latent part: <sup><a href="https://openlibrary.org/isbn/9781259822674">1</a>,<a href="https://www.ashrae.org/technical-resources/ashrae-handbook">8</a></sup>
$$\textcolor{blue}{Q_{tower}^{lat}}=\frac{\textcolor{blue}{W^{evap}}\,\textcolor{red}{h_{fg}}}{3600},\qquad \textcolor{blue}{Q_{tower}^{sens}}=\textcolor{blue}{Q_{tower}^{rej}}-\textcolor{blue}{Q_{tower}^{lat}},\qquad \textcolor{blue}{f_{lat}}=\frac{\textcolor{blue}{Q_{tower}^{lat}}}{\textcolor{blue}{Q_{tower}^{rej}}}$$
- $\textcolor{red}{h_{fg}}=2430$ kJ/kg (latent heat of water at ≈ 30 °C), and 1 L of water = 1 kg. $\textcolor{blue}{W^{evap}}$ is in L/h and the 3600 turns it into kg/s, so $\textcolor{blue}{Q_{tower}^{lat}}$ is in kW.
- If all the heat left by evaporation ($\textcolor{blue}{f_{lat}}=1$): $\textcolor{blue}{W^{evap}}=3600\,\textcolor{blue}{Q_{tower}^{rej}}/\textcolor{red}{h_{fg}}=1.48$ L/kWh. In the code this is `V_thermo`, and `evap_vs_thermo` is the daily $\textcolor{blue}{f_{lat}}$ (ratio of daily sums, with $\textcolor{red}{d}=0$).
- Typical values: W1 gives a constant 0.76. W3 gives 0.76 at mean weather ($1.12\times2430/3600$). W0 changes with weather (full load, fan holding the setpoint): 0.6–0.75 in cold air, ≈ 1.0 at design (35/24 °C), and 1.3 in hot, dry air (44/22 °C).
- $\textcolor{blue}{Q_{tower}^{sens}}<0$ ($\textcolor{blue}{f_{lat}}>1$) is real. Hot, dry air is warmer than the water, so it heats the water, and that extra heat also leaves by evaporation. More water then evaporates than the heat load alone needs. W1 cannot show this, and W3 shows it only through its fitted weather terms.

==**(Addition)**== **W0: physical tower (Braun e-NTU, reference model).** <sup><a href="https://scholar.google.com/scholar?q=Braun+Klein+Mitchell+1989+Effectiveness+models+for+cooling+towers+and+cooling+coils">12</a></sup> Counterflow tower, Lewis number = 1 (`refine_water_validation.py`, `braun_hour`). Each hour it takes $\textcolor{blue}{Q_{tower}^{rej}}$, $\textcolor{blue}{T_{air}^{db}}$, $\textcolor{blue}{T_{air}^{wb}}$, the water flow $\textcolor{blue}{\dot m_{water}}=1000\,\textcolor{blue}{\dot V_{tower-water}}$ (kg/s) and the air flow $\textcolor{blue}{\dot m_{air}}=\textcolor{blue}{s}\,\textcolor{red}{\dot m_{air}^{des}}$ (kg/s dry air; $\textcolor{blue}{s}$ is the fan airflow fraction, section 5):
1. $\textcolor{blue}{NTU}=\textcolor{red}{c}\,(\textcolor{blue}{\dot m_{water}}/\textcolor{blue}{\dot m_{air}})^{0.4}$. NTU measures how much contact the air and water get in the fill: higher NTU means more heat and moisture transfer.
2. Air-side effectiveness: $\textcolor{blue}{\varepsilon_a}=\dfrac{1-e^{-NTU(1-m^*)}}{1-m^*e^{-NTU(1-m^*)}}$. Here $m^*=\dfrac{\dot m_{air}\,c_s}{\dot m_{water}\,c_p^{water}}$, with $c_p^{water}$ per kg here (4.18 kJ/(kg K)) and $c_s$ the slope of the saturated-air enthalpy between the leaving and entering water temperatures.
3. Heat: $\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{blue}{\varepsilon_a}\,\textcolor{blue}{\dot m_{air}}\left[h_{sat}(\textcolor{blue}{T_{tower-water}^{in(tower)}})-\textcolor{blue}{h_{air}^{in}}\right]$. This is solved for $\textcolor{blue}{T_{tower-water}^{out(tower)}}$, so the approach is an output (not fixed at 4 K). $h$ is moist-air enthalpy (kJ/kg dry air); $\textcolor{blue}{h_{air}^{in}}$ comes from $\textcolor{blue}{T_{air}^{db}}$ and $\textcolor{blue}{T_{air}^{wb}}$.
4. Evaporation: $\textcolor{blue}{W^{evap}}=3600\,\textcolor{blue}{\dot m_{air}}(\textcolor{blue}{\omega_{out}}-\textcolor{blue}{\omega_{in}})$ (L/h). $\omega$ is the humidity ratio (kg water per kg dry air). $\textcolor{blue}{\omega_{out}}$ comes from Braun's effective-saturation state and is capped at saturation.
- Calibration: $\textcolor{red}{c}$ is set so that the approach is 4 K at the design point (35/24 °C, full load, range 5 K, $\textcolor{red}{\dot m_{water}^{des}}/\textcolor{red}{\dot m_{air}^{des}}=1.25$). The water flow follows the condenser loop: $\max(0.3,\textcolor{blue}{Q_{tower}^{rej}}/\textcolor{red}{CAP^{rej}})\times$ design flow.
- W0 is not fitted to water data. It gives $\textcolor{blue}{W^{evap}}$, $\textcolor{blue}{T_{tower-water}^{out(tower)}}$ and $\textcolor{blue}{s}$ together, from one heat and mass balance. In the code, an hourly lookup table (`braun_op`) replaces solving it each hour.

==**(Addition)**== **Final form.** If we use W1–W3 (already trained), they give $\textcolor{blue}{W^{cons}}$ directly. <sup><a href="https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4">13</a></sup>
1. Water consumption:
$$\begin{aligned}\textcolor{blue}{W^{cons}}=&\ \textcolor{red}{c_0}+\textcolor{red}{c_{wb}}(\textcolor{blue}{T_{air}^{wb}}-\textcolor{red}{\bar T^{wb}})+\textcolor{red}{c_{db}}(\textcolor{blue}{T_{air}^{db}}-\textcolor{red}{\bar T^{db}})\\&+\textcolor{blue}{Q_{tower}^{rej}}\left[\textcolor{red}{b_Q}+\textcolor{red}{b_{Q,wb}}(\textcolor{blue}{T_{air}^{wb}}-\textcolor{red}{\bar T^{wb}})+\textcolor{red}{b_{Q,db}}(\textcolor{blue}{T_{air}^{db}}-\textcolor{red}{\bar T^{db}})\right] \qquad (3)\end{aligned}$$
2. Water withdrawal:
$$\begin{aligned}\textcolor{blue}{W^{wd}}&=\frac{\textcolor{red}{COC}}{\textcolor{red}{COC}-1}\left(\textcolor{blue}{W^{cons}}-3.6\cdot10^{6}\,\textcolor{red}{d}\,\textcolor{blue}{\dot V_{tower-water}}\right) \qquad (4) \end{aligned}$$
- In my case: ${ \textcolor{blue}{W^{wd}} = \frac{4}{3}\,\textcolor{blue}{W^{cons}} \qquad \left(\text{if } \textcolor{red}{d}=0,\ \textcolor{red}{COC}=4\right) }$
- $\textcolor{red}{\bar T^{wb}}$, $\textcolor{red}{\bar T^{db}}$: mean wet- and dry-bulb temperature of the fit data.
- For W1 and W2: $\textcolor{red}{b_{Q,wb}}=\textcolor{red}{b_{Q,db}}=0$.
- Note: $\textcolor{blue}{W^{cons}}=0$ if $\textcolor{blue}{Q_{tower}^{rej}}=0$ (tower off), and clipped at 0 when the tower is on.

$\textcolor{red}{c}$'s and $\textcolor{red}{b}$'s: fitted coefficients of (3). Units: $c_0$ L/h, $c_{wb},c_{db}$ L/h per K (per kW of tower capacity in the section 5 table), $b_Q$ L/kWh, $b_{Q,wb},b_{Q,db}$ L/kWh per K. Our fit to the USGS data. <sup><a href="https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4">13</a></sup> ==**(Addition)**== USGS data are monthly estimates for power-plant towers; hourly, data-center and cold-weather use are extrapolations.

==**(Addition)**== ==**Note**:== Towers of different sizes: the fit is per kW of tower capacity, so $\textcolor{red}{c_0}$, $\textcolor{red}{c_{wb}}$, $\textcolor{red}{c_{db}}$ scale with each tower's capacity. (3)–(4) apply in all modes.


### 5. ==**(Addition)**== Final tower chain (simplified): IT power → electricity, heat, water

Physical inputs: $\textcolor{blue}{P^{IT}}$, $\textcolor{blue}{T_{air}^{wb}}$, $\textcolor{blue}{T_{air}^{db}}$. Control inputs: hourly electricity and water prices (they set $\textcolor{blue}{h}$ below). Boundary: IT plus the cooling plant (chiller, tower-water pump, tower fan). Electrical losses, hall fans, CRAH-water pump and fixed loads are left out (later extensions). $\textcolor{blue}{P^{fac}}$, PUE and WUE refer to this simplified boundary. As in `cooling_sim.py --tower-only`.

1. **Cooling load.** $\textcolor{blue}{Q^{load}}=\textcolor{blue}{P^{IT}}$.
2. **Economizer, compressor and tower heat** (sections 2–3). $\textcolor{blue}{\phi}=\textcolor{blue}{h}\,\textcolor{blue}{\phi_{pot}}$: $\textcolor{blue}{\phi_{pot}}$ is the share given by the temperature-approach formula (section 3), and $\textcolor{blue}{h}\in\{0,1\}$ is 1 only if the HX lowers the hour's electricity + water cost. C2: $1/\textcolor{blue}{COP}=\textcolor{red}{k}\,[\max(\textcolor{blue}{T_{air}^{wb}}+11,25)-10]$, so wet-bulb acts twice, through $\textcolor{blue}{\phi}$ and through COP. With $\textcolor{blue}{e}=(1-\textcolor{blue}{\phi})/\textcolor{blue}{COP}$: $\textcolor{blue}{P^{compressor}_{chiller}}=\textcolor{blue}{e}\,\textcolor{blue}{P^{IT}}$, $\textcolor{blue}{Q_{tower}^{rej}}=\textcolor{red}{\beta}(1+\textcolor{blue}{e})\,\textcolor{blue}{P^{IT}}$.
3. **Electricity.**
   - Pump: $\textcolor{blue}{P^{pump}_{tower-water}}=\textcolor{blue}{Q^{pump}_{tower-water}}/\textcolor{red}{\eta_{pump-motor}}=(\textcolor{red}{\beta}-1)(1+\textcolor{blue}{e})\,\textcolor{blue}{P^{IT}}/\textcolor{red}{\eta_{pump-motor}}$, $\textcolor{red}{\eta_{pump-motor}}=0.93$.
   - Tower fan: C2 $\textcolor{blue}{P^{fan}_{tower}}=\textcolor{red}{k_{fan}}\,\textcolor{blue}{Q_{tower}^{rej}}$, $\textcolor{red}{k_{fan}}=0.01$ (C2 has no airflow variable). ==**(Update)**== C3: $\textcolor{blue}{P^{fan}_{tower}}=\textcolor{red}{k_{fan}}\,\textcolor{red}{CAP^{rej}}\,\textcolor{blue}{s}^3$, with $\textcolor{blue}{s}=\textcolor{blue}{\dot m_{air}}/\textcolor{red}{\dot m_{air}^{des}}\in[0.15,1]$ the airflow fraction. The simulation assumes the ideal fan laws (airflow ∝ fan speed, power ∝ speed³), so $\textcolor{blue}{s}$ is also the fan-speed fraction. Real fans deviate: the Almería pilot's power exponent is about 2.2 (section 6). <sup><a href="https://mheducation.com/highered/product/fluid-mechanics-fundamentals-applications-cengel-cimbala/M9781259696534.html">5</a></sup>
   - ==**(Addition)**== C3 fan control. $\textcolor{blue}{s}$ is not a separate decision. Each hour it is the lowest airflow at which W0's leaving water reaches the setpoint $\textcolor{blue}{T^{set}}=\max(\textcolor{blue}{T_{air}^{wb}}+\textcolor{red}{A^{target}},\,\textcolor{red}{T^{floor}})$.
     - $\textcolor{red}{T^{floor}}=18$ °C in chiller hours and $12-\textcolor{red}{\Delta T_{HX}}=10.5$ °C in HX hours.
     - $\textcolor{blue}{A^{target}}=4$ K by default. With `--joint-tower` it is chosen each hour, in HX and chiller hours, from {2, 3, 4, 5, 6, 7, 8, 10} K. Values below 4 K mean more fan and colder water, which the tower can reach at part load.
     - If even $\textcolor{blue}{s}=1$ cannot reach $\textcolor{blue}{T^{set}}$, the water leaves warmer and the approach is above target.
     - The setpoint is what the operator chooses; $\textcolor{blue}{s}$, fan power and water then follow from it. Choosing $\textcolor{blue}{s}$ as well would set the same thing twice.
   - $\textcolor{blue}{P^{cooling}}=\textcolor{blue}{P^{compressor}_{chiller}}+\textcolor{blue}{P^{pump}_{tower-water}}+\textcolor{blue}{P^{fan}_{tower}}$; $\textcolor{blue}{P^{fac}}=\textcolor{blue}{P^{IT}}+\textcolor{blue}{P^{cooling}}$; $PUE=\sum\textcolor{blue}{P^{fac}}/\sum\textcolor{blue}{P^{IT}}$.
4. **Water.** Section 4 with $\textcolor{blue}{Q_{tower}^{rej}}$. $WUE=\sum\textcolor{blue}{W^{wd}}/\sum\textcolor{blue}{P^{IT}}$ (L/kWh; withdrawal = tower makeup). Report consumption $\sum\textcolor{blue}{W^{cons}}/\sum\textcolor{blue}{P^{IT}}$ separately.

**Marginal responses** (C2, fixed weather, tower on, flows above minimum; $\textcolor{blue}{e}$ breaks at 6.5, 12.5 and 14 °C):
$$\textcolor{blue}{P^{fac}}=\left[1+\textcolor{blue}{e}+\frac{(\textcolor{red}{\beta}-1)(1+\textcolor{blue}{e})}{\textcolor{red}{\eta_{pump-motor}}}+\textcolor{red}{k_{fan}}\,\textcolor{red}{\beta}(1+\textcolor{blue}{e})\right]\textcolor{blue}{P^{IT}},\qquad\frac{\partial \textcolor{blue}{Q_{tower}^{rej}}}{\partial \textcolor{blue}{P^{IT}}}=\textcolor{red}{\beta}(1+\textcolor{blue}{e}),\qquad\frac{\partial \textcolor{blue}{W^{cons}}}{\partial \textcolor{blue}{P^{IT}}}=\textcolor{red}{\beta}(1+\textcolor{blue}{e})\,\textcolor{blue}{B}$$
with $\textcolor{blue}{B}=\textcolor{red}{b_Q}+\textcolor{red}{b_{Q,wb}}(\textcolor{blue}{T_{air}^{wb}}-\bar T^{wb})+\textcolor{red}{b_{Q,db}}(\textcolor{blue}{T_{air}^{db}}-\bar T^{db})$ from (3), where the fitted rate is positive. Withdrawal and discharge: × $\frac{COC}{COC-1}$ and × $\frac{1}{COC-1}$.

**Fitted coefficients of (3)** (USGS; $c$'s per kW of tower capacity $\textcolor{red}{CAP^{rej}}$; $\bar T^{wb}=10.43$, $\bar T^{db}=14.81$ °C):

| Model | $c_0$ | $c_{wb}$ | $c_{db}$ | $b_Q$ (L/kWh) | $b_{Q,wb}$ | $b_{Q,db}$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W1 | −0.00095 | 0 | 0 | 1.12522 | 0 | 0 |
| W2 | 0.00779 | −0.01321 | 0.02073 | 1.10926 | 0 | 0 |
| W3 | −0.00055 | 0.00019 | 0.00003 | 1.12032 | −0.02378 | 0.03601 |

- The intercept $A=c_0+c_{wb}(\cdot)+c_{db}(\cdot)$ (× capacity) applies whenever the tower runs; the full fitted rate is clipped at 0. For W2 it reaches ≈ 0.4 × capacity L/h in hot-dry hours, a third of the full-load term. It biases totals; it changes schedules only if the tower can turn off. W3's intercept is negligible. Reference water model: W0 (Braun, ref. 12); W2/W3 are benchmarks. ==**(Addition)**== W4 (measured tower, with fan speed) is in section 6.
- C3 differs from this chain: Braun tower (it sets the approach: often > 4 K in cold air, so lower $\textcolor{blue}{\phi}$), chiller staging and part load, 30% minimum flow (equations in section 6). Both use one tower flow (no branch flows).
- ==**(Addition)**== **C3 + W0 use one tower operating point per hour.** The same Braun solution ($\textcolor{blue}{s}$, $\textcolor{blue}{T_{tower-water}^{out(tower)}}$, $\textcolor{blue}{W^{evap}}$) sets three things: the fan power, the COP and $\textcolor{blue}{\phi}$, and the water use (`chain()`, `cooling_sim.py`). This needs a loop: $\textcolor{blue}{Q_{tower}^{rej}}$ depends on the COP, the COP on the leaving water, and the leaving water on $\textcolor{blue}{Q_{tower}^{rej}}$. C3 solves it by fixed-point iteration (leaving water → $\textcolor{blue}{\phi}$, COP → $\textcolor{blue}{Q_{tower}^{rej}}$ → leaving water, 4 passes; the remaining error is reported as `conv_T`). ==**(Update)**== The check now covers every option the optimizer evaluates (all hours, splits, HX modes and approaches), not only the chosen ones, and measures the quantities the chiller and HX use (condenser water ≥ 18 °C, its range, the HX share): the largest last-pass change is ≤ 0.002 K in every run (`convergence_all_candidates.csv`). This is how the model captures the trade-off between fan electricity, chiller efficiency, free cooling and water. With C3 and W1–W3, the water ignores $\textcolor{blue}{s}$.

### 6. ==**(Addition)**== Equipment limits, model levels (C1–C3) and the hourly decision

Sections 2–5 give the physics. This section gives what the installed equipment can do and what is chosen each hour (`cooling_sim.py --tower-only`). Values in brackets are for our design profile.

**Capacity and design flows** (the 20% margin is our assumption):
- Plant: $\textcolor{red}{CAP}=1.2\,\textcolor{red}{P^{IT}_{peak}}$ [$=1.2\times2154=2584$ kW; peak IT at full load, including network and storage].
- Tower: $\textcolor{red}{CAP^{rej}}=\textcolor{red}{CAP}\,(1+1/\textcolor{red}{COP_{ref}})\,\textcolor{red}{\beta}$ [3039 kW], the heat rejected at full load at the rating point.
- Design flows: $\textcolor{red}{\dot V_{tower-water}^{des}}=\textcolor{red}{CAP^{rej}}/(\textcolor{red}{c_p^{water}}\cdot5)$ and $\textcolor{red}{\dot V_{CRAH-water}^{des}}=\textcolor{red}{CAP}/(\textcolor{red}{c_p^{water}}\cdot6)$.
- An hour is feasible only if $\textcolor{blue}{Q^{load}}\le\textcolor{red}{CAP}$, $\textcolor{blue}{Q_{tower}^{rej}}\le\textcolor{red}{CAP^{rej}}$ and $\textcolor{blue}{P^{fac}}\le\textcolor{red}{P_{DC}^{max}}=2550$ kW. ==**(Update)**== C3 adds two equipment limits: the chillers' available capacity, $\textcolor{blue}{Q_c}\le4\,\textcolor{blue}{Cap}(\textcolor{blue}{T_{cd}})$ (below), and the maximum water entering the condenser, $\textcolor{blue}{T_{tower-water}^{out(tower)}}\le\textcolor{red}{T^{max}}=32$ °C whenever a wet chiller runs. Both are hard limits for every option, the 4 K default included. C1 and C2 do not know them (part of their simplification), so their plans can break them when scored with C3.
- ==**(Addition)**== Planning margin (experiment R4, *Robustness - Results.md*): a model can plan with every limit scaled by $(1-\textcolor{red}{\varepsilon})$; plans are always scored at the true limits. Experiment R8 applies the same rule to the daily water budget, and chooses $\textcolor{red}{\varepsilon}$ on calibration days before scoring it on held-out days.

**Minimum flow** (both water loops, C1–C3). Each loop's flow is $\textcolor{blue}{\dot V}=\max\!\left(0.3\,\textcolor{red}{\dot V^{des}},\,\textcolor{blue}{Q}/(\textcolor{red}{c_p^{water}}\,\textcolor{red}{\Delta T^{design}})\right)$, where $\textcolor{blue}{Q}$ is the heat the loop carries, including its pump heat. The actual temperature change is then $\textcolor{blue}{\Delta T}=\textcolor{blue}{Q}/(\textcolor{red}{c_p^{water}}\,\textcolor{blue}{\dot V})\le\textcolor{red}{\Delta T^{design}}$. The minimum binds only below 30% of design heat. When it binds:
- Pump heat stays constant (fixed $\textcolor{red}{\Delta p}$), so the constant-$\textcolor{red}{\beta}$ forms (2), (5) and (6) are no longer exact.
- The CRAH-water rise $\textcolor{blue}{\Delta T_{CRAH-water}}$ drops below 6 K. The general free-cooling share is $\textcolor{blue}{\phi_{pot}}=\mathrm{clip}\!\left(\dfrac{12+\textcolor{blue}{\Delta T_{CRAH-water}}-\textcolor{blue}{T_{tower-water}^{out(tower)}}-\textcolor{red}{\Delta T_{HX}}}{\textcolor{blue}{\Delta T_{CRAH-water}}},0,1\right)$. Section 3's 18 °C return and 12.5 °C threshold are its 6 K case.
- In the tower-only runs $\textcolor{blue}{Q^{load}}\ge0.43\,\textcolor{red}{CAP}$, so the minimum never binds: the rises are 6 K and 5 K in every hour.

**C3 chiller: equipment performance curves** (==**(Update, Nov 27)**== replaces the Carnot-scaled COP, the generic part-load curve and the "add a chiller only when the others are full" staging; C2 is in section 2). The EnergyPlus `Chiller:Electric:EIR` model, with matched curves for one machine:
- Inputs: $\textcolor{red}{T_{chw}}=12$ °C (chilled-water supply) and the condenser-side temperature $\textcolor{blue}{T_{cd}}$: the water entering the condenser, $\max(\textcolor{blue}{T_{tower-water}^{out(tower)}},18)$, from W0 (Braun) for the wet plant; the outdoor dry-bulb for the air-cooled plant.
- Available capacity per chiller (it derates in hot conditions):
$$\textcolor{blue}{Cap}=\frac{\textcolor{red}{CAP}}{4}\,\frac{CAPFT(\textcolor{red}{T_{chw}},\textcolor{blue}{T_{cd}})}{CAPFT(\textcolor{red}{T_{chw}},\textcolor{red}{T_{cd}^{des}})},\qquad \textcolor{red}{T_{cd}^{des}}=29.4\ \text{°C (wet)},\ 35\ \text{°C (air)}$$
- Power with $\textcolor{blue}{n}$ chillers on, load shared equally:
$$\textcolor{blue}{P^{compressor}_{chiller}}(\textcolor{blue}{n})=\textcolor{blue}{n}\,\textcolor{blue}{Cap}\;\textcolor{red}{EIR_{ref}}\;EIRFT(\textcolor{red}{T_{chw}},\textcolor{blue}{T_{cd}})\;EIRFPLR\!\left(\max(\textcolor{blue}{r},\textcolor{red}{PLR_{min}})\right)\min\!\left(1,\frac{\textcolor{blue}{r}}{\textcolor{red}{PLR_{min}}}\right),\qquad \textcolor{blue}{r}=\frac{\textcolor{blue}{Q_c}}{\textcolor{blue}{n}\,\textcolor{blue}{Cap}},\quad \textcolor{blue}{Q_c}=(1-\textcolor{blue}{\phi})\,\textcolor{blue}{Q^{load}}$$
  - $CAPFT$ and $EIRFT$ are biquadratic, $c_0+c_1x+c_2x^2+c_3y+c_4y^2+c_5xy$ with $x=\textcolor{red}{T_{chw}}$, $y=\textcolor{blue}{T_{cd}}$; $EIRFPLR(r)=c_0+c_1r+c_2r^2$. Below $\textcolor{red}{PLR_{min}}$ the chiller cycles on and off, so its power falls linearly to zero (the last factor; EnergyPlus's cycling ratio). ==**(Update)**== Earlier versions false-loaded instead (full power at $\textcolor{red}{PLR_{min}}$ for any small load). In these machines' EnergyPlus data the minimum part-load ratio equals the minimum unloading ratio, so there is no false-loading range.
  - $\textcolor{red}{EIR_{ref}}=1/\big(\textcolor{red}{COP_{ref}}\,EIRFT(6.67,\textcolor{red}{T_{cd}^{AHRI}})\,EIRFPLR(1)\big)$: every curve gives the same rated COP (6.1 wet, 2.9 air) at the AHRI full-load point (6.67 °C; 29.44 °C water or 35 °C air). The machines differ only in how COP changes with lift and load.
- **Staging: the number of chillers with the least power**, $\textcolor{blue}{n}^*=\arg\min_{\textcolor{blue}{n}\ge\lceil\textcolor{blue}{Q_c}/\textcolor{blue}{Cap}\rceil,\ \textcolor{blue}{n}\le4}\textcolor{blue}{P^{compressor}_{chiller}}(\textcolor{blue}{n})$. For a quadratic $EIRFPLR$ the power per kW of cooling, $EIRFPLR(r)/r$, is lowest at $r^*=\sqrt{c_0/c_2}$ (0.40 for the variable-speed machine, 0.72 for the constant-speed one), so running more chillers at part load can use less power. The previous rule ($\textcolor{blue}{n}=\lceil\textcolor{blue}{Q_c}/\textcolor{blue}{Cap}\rceil$) made compressor power fall when a chiller staged on, the 8–10% steps of the earlier results.
- Curves (`equipment_curves/`, `CURVES` in `cooling_sim.py`):

| Plant | Machine (source) | Curve range of $\textcolor{blue}{T_{cd}}$ | $\textcolor{red}{PLR_{min}}$ | COP at 12 °C, full load: 18 / 25 / 31 °C |
| --- | --- | --- | --- | --- |
| wet, reference | Trane CVHE 1442 kW, variable-speed centrifugal (EnergyPlus `Chillers.idf`) | 12.8–35 °C | 0.10 | 9.5 / 7.7 / 6.6 |
| wet, variant | York YT 1055 kW, constant-speed centrifugal, inlet vanes (same) | 12.8–35 °C | 0.10 | 9.4 / 7.6 / 6.4 |
| air (dry plant) | ASHRAE 90.1-2010 Path A air-cooled, >150 tons (OpenStudio-Standards) | 12.7–51.7 °C | 0.25 | 5.2 at 10 °C, 3.3 at 35 °C, 2.8 at 41 °C |
| previous C3 (variant) | Carnot-scaled from the rating (section 2) | – | 0.25 | 13.4 / 9.1 / 7.2 |

  - $\textcolor{blue}{T_{cd}}$ is clamped to the curve range (the EnergyPlus convention; for the air-cooled chiller it stands for head-pressure control below 12.7 °C). The curves end at 8.9–10 °C chilled water, so they are extrapolated to 12 °C (≈2.7% COP per K, inside the 2–3%/K usual for chillers). Bound: holding $x$ at the top of the fitted range (`CHWS_CLAMP`) gives full-load COP 8.8 / 7.2 / 6.2 instead of 9.5 / 7.7 / 6.6 at 18 / 25 / 31 °C (−6 to −8%), moves no free-cooling breakpoint, and leaves the model ranking unchanged (*Robustness - Results.md* R1, R2, R6).
  - Check against 160 EnergyPlus chillers normalized the same way: median full-load COP at 12 °C is 9.0 / 7.7 / 7.2 at 18 / 25 / 31 °C (25–75%: 8.4–9.9 at 18 °C). The previous Carnot-scaled value (13.4 at 18 °C) was above every quartile at low lift. At part load the variable-speed machine reaches COP ≈ 12 at 18 °C, so the earlier "COP ≈ 13" was too high at full load but close at part load.
- Other C3 details: the condenser range is the actual one, $\textcolor{blue}{\Delta T_{tower-water}}=\textcolor{blue}{Q_{tower}^{rej}}/(\textcolor{red}{c_p^{water}}\textcolor{blue}{\dot V_{tower-water}})$; 18 °C is the minimum condenser water (bypass valve); the condenser range is taken equal to the tower range (no branch flows). The "carnot" variant keeps $\textcolor{blue}{T_c}=\max(25,\ \max(\textcolor{blue}{T_{tower-water}^{out(tower)}},18)+\textcolor{blue}{\Delta T_{tower-water}}+2)$ with $EIR(PLR)=0.0637+0.5849\,PLR+0.3528\,PLR^2$.
- **Plate-HX pumping (sensitivity).** In free-cooling hours the tower water also passes the plate HX, so the condenser pump's head is $\textcolor{red}{\Delta p_{tower-water}}+\textcolor{red}{\Delta p_{HX}}$, with $\textcolor{red}{\Delta p_{HX}}=0$ by default and 35–70 kPa as a sensitivity (`DP_HX`). This stands in for branch hydraulics; it does not model them.

**Model levels** (`cop()`, `chiller()`, `chain()`):

| | C1 | C2 | C3 |
| --- | --- | --- | --- |
| COP | constant 6.1 | Carnot-scaled; $\textcolor{blue}{T_{air}^{wb}}+4$, 5 K range | equipment curve; Braun leaving water |
| Chiller power | $\textcolor{blue}{Q_c}/\textcolor{blue}{COP}$ | $\textcolor{blue}{Q_c}/\textcolor{blue}{COP}$ | least-power staging + $EIRFPLR(PLR)$ |
| Chiller capacity | fixed | fixed | derates with $\textcolor{blue}{T_{cd}}$ ($CAPFT$) |
| Economizer (HX) | none | $\textcolor{blue}{\phi}$ from $\textcolor{blue}{T_{air}^{wb}}+4$ | $\textcolor{blue}{\phi}$ from Braun leaving water |
| Tower fan | $0.01\,\textcolor{blue}{Q_{tower}^{rej}}$ | $0.01\,\textcolor{blue}{Q_{tower}^{rej}}$ | $0.01\,\textcolor{red}{CAP^{rej}}\textcolor{blue}{s}^3$ |
| One tower state with W0 | no | no | yes |

With W0, C1 and C2 are hybrids. Their water comes from Braun's setpoint-controlled tower, but their fan power and COP use a fixed 4 K approach. This is fine for water totals, but not for the trade-off between fan power and water.

**Hourly decision** (the hour's load is given; the workload schedule is chosen separately, by dynamic programming):
$$\min_{\textcolor{blue}{h},\,\textcolor{blue}{A^{target}}}\ \textcolor{blue}{c_e}\,\textcolor{blue}{P^{fac}}+\textcolor{red}{c_{wd}}\,\textcolor{blue}{W^{wd}}+\textcolor{red}{c_{dis}}\,\textcolor{blue}{W^{dis}}+\textcolor{red}{c_{sc}}\,\textcolor{blue}{W^{cons}}\quad(\$/\text{h})$$
- Prices: $\textcolor{blue}{c_e}$ is the hourly electricity price (\$/kWh). The water prices are $\textcolor{red}{c_{wd}}=2.0$, $\textcolor{red}{c_{dis}}=2.5$ and $\textcolor{red}{c_{sc}}=10$ \$/m³ (assumed; scarcity is swept), with water in m³/h here.
- The decision is solved by enumeration. Each hour compares HX off ($\textcolor{blue}{h}=0$) with HX on ($\textcolor{blue}{h}=1$). In C3 with `--joint-tower` it compares every pair $(\textcolor{blue}{h},\textcolor{blue}{A^{target}})$ with $\textcolor{blue}{A^{target}}\in\{2,3,4,5,6,7,8,10\}$ K, in HX and chiller hours; this is the tower fan decision. Otherwise $\textcolor{blue}{A^{target}}=4$ K.
- It keeps the cheapest option that meets the feasibility limits above (C3: including the chiller capacity and the 32 °C condenser-water limit). Exact ties keep the default (HX off, 4 K). If no option is feasible, the hour is infeasible and the schedule is rejected. C1 has no choice to make.
- Stored decision (`tower_app`, a signed approach): $+a$ means the HX ran at approach $a$, $-a$ means chiller only at approach $a$, and 0 means chiller only at 4 K. Feeding it back as `flows(..., mode=tower_app)` replays the same hours exactly.

**W0 lookup limits.** `braun_op` interpolates a table, trilinearly, with these ranges:
- load fraction $\textcolor{blue}{Q_{tower}^{rej}}/\textcolor{red}{CAP^{rej}}$: 0.05–1;
- $\textcolor{blue}{T_{air}^{db}}$: −4 to 46 °C;
- $\textcolor{blue}{T_{air}^{wb}}$: −6 to 32 °C (1 K steps), with $\textcolor{blue}{T_{air}^{wb}}\le\textcolor{blue}{T_{air}^{db}}$.

Inputs outside these ranges are clamped to the edge, not extrapolated. The current inputs (the five synthetic days and NYC, May 2024) stay inside, and the tower load fraction is at least 0.37, so nothing is clamped now. Check this again for new climates.

**Tower fan speed as a decision.** Changing $\textcolor{blue}{s}$ at a given load and weather has three effects, and a fan decision is unbiased only if the model has all three:

| Effect of $\textcolor{blue}{s}$ | C1 | C2 | C3 |
| --- | --- | --- | --- |
| Fan power $\propto\textcolor{blue}{s}^3$ | could be added | could be added | yes |
| Leaving water → COP, $\textcolor{blue}{\phi}$, $\textcolor{blue}{Q_{tower}^{rej}}$ | leaving water drives nothing | **missing** (fixed at $\textcolor{blue}{T_{air}^{wb}}+4$) | yes (Braun) |
| Water use | W0 or W4 only | W0 or W4 only | W0 (W4 possible) |

- C1 and C2 use prescribed fan-power rules ($\textcolor{red}{k_{fan}}\,\textcolor{blue}{Q_{tower}^{rej}}$), not fan speeds. If $\textcolor{blue}{s}$ were chosen in them, the optimizer would see only the fan power saved by lowering $\textcolor{blue}{s}$. It would not see the warmer condenser water that follows, so it would drift to minimum fan, and nothing would require the tower to reject its heat at a usable temperature. So C1 and C2 keep their fan rules and are benchmarks, not fan-optimization models.
- The effect on water is not one-sided. Lower $\textcolor{blue}{s}$ raises compressor heat, which raises $\textcolor{blue}{Q_{tower}^{rej}}$, but in dry air it can lower the water per kWh rejected. Only a model with all three effects (C3 + W0) gives the net result.
- C3 does not choose $\textcolor{blue}{s}$ directly. It chooses $\textcolor{blue}{A^{target}}$, and $\textcolor{blue}{s}$ follows (section 5). This is equivalent to choosing $\textcolor{blue}{s}$, except at the limits $\textcolor{blue}{s}=1$ and $\textcolor{blue}{s}=0.15$ and at the 18 °C or 10.5 °C floor. With `--joint-tower`, $\textcolor{blue}{A^{target}}$ is chosen in every hour, HX and chiller hours alike. In chiller hours the trade-off is colder condenser water (better COP, less $\textcolor{blue}{Q_{tower}^{rej}}$) against more fan power and the change in water.
- Limit: no option may raise the condenser water above $\textcolor{red}{T^{max}}=32$ °C (the chiller's maximum entering condenser water) while a chiller runs. ==**(Update)**== This is now a hard limit, the 4 K default included; before, the default was exempt. The highest value in the current runs is below 32 °C, so no result changed, but hotter climates would.
- Caveat: in W0, less airflow saves water mainly in hot, dry air, through W0's dryness effect at cold-water conditions. Real pilot data confirm the direction (water per kWh rises with fan speed: +0.31 L/kWh from 0 to 100%, CI +0.05 to +0.49). The pilot runs warmer water than a data-center tower, so it can neither confirm nor refute the size of the effect at our conditions.

**W4: measured-tower water model with fan speed (`cooling_sim.py`, `evap(m=4)`; with C3 only).** It is fitted on the Almería wet-tower campaigns 2019–23 (147 points with measured fan speed; `SustainDatasetRen/water_models_extended_final.ipynb`, sections L–M):
$$\textcolor{blue}{W}/\textcolor{blue}{Q_{tower}^{rej}}=1.115+0.0113\,\textcolor{blue}{T_{air}^{wb}}-0.0025\,\textcolor{blue}{D}-0.280\,\textcolor{blue}{f}+0.0592\,\textcolor{blue}{f}\,\textcolor{blue}{D}\quad(\text{L/kWh})$$
Here $\textcolor{blue}{D}=\textcolor{blue}{T_{air}^{db}}-\textcolor{blue}{T_{air}^{wb}}$ and $\textcolor{blue}{f}$ is the fan's frequency fraction (0–1).
- Results on the independent 2024–25 campaign (22 points from a full-factorial design):
  - Error 6.0 L/h, against 9.5 for a W3 refit and 13.1 for the USGS W3. The difference from the W3 refit is −3.6 L/h (90% CI −6.3, −1.0).
  - Fan power works as a stand-in for fan speed once its exponent is calibrated: 6.0 L/h, the same as the measured fan. The exponent is 2.2 at this pilot, not 3, and it was fitted on the same campaign, so this result is optimistic.
  - Fan speed guessed from the heat load is not usable: 19.0 L/h, twice the error of ignoring the fan.
- Limits:
  1. It fails outside its data range (Exp2 → Exp1: 22 L/h, worse than W3).
  2. In the training data, load and weather explain 75% of the fan-speed variation, so the fan coefficient is less certain than the fit suggests, and it is untested on another tower.
  3. Its water target is the measured consumption, about 1.12× Braun evaporation (likely drift and blowdown), so applying $\textcolor{red}{COC}$ on top may double-count blowdown.
  4. C3's $\textcolor{blue}{s}$ is an airflow fraction, not a frequency fraction. At the pilot, airflow is not proportional to fan frequency. Its fan curve gives $\textcolor{blue}{s}\approx0.6$ at $\textcolor{blue}{f}=0.5$, reading the curve's input as Hz (the dataset README says %, but read as % the curve is not monotonic). So C3's $\textcolor{blue}{s}$ must be converted before it is used as $\textcolor{blue}{f}$.
- In the simulation: W4 is divided by 1.119 (the pilot's measured loss / Braun evaporation) to the same evaporation basis as W0–W3, and $\textcolor{blue}{f}$ is C3's Braun airflow fraction $\textcolor{blue}{s}$ of the same hour. It runs as P1–P3 × W4 × C3; C1/C2 have no fan state.
- Results ([Results/model_combinations.md](Results/model_combinations.md)):
  - **Water level:** P3-W4-C3 predicts −7.3% (synthetic) / −7.0% (NYC) water vs P3-W0-C3.
  - **Decisions:** regret ≤ 0.01%, and 92–95% of hours have the same HX on/off as W0.
  - **Fan decision:** W4 picks colder water than W0 in 61 / 89 of 120 hours, because its fan term is negative in humid air (D < 4.7 K). It predicts a water saving of −2.7% / −0.1%, against W0's −5.3% / −1.2%. Scored with W0, its choices save the same, with regret ≤ 0.01%.
  - **Reading:** the size of the fan decision's water saving depends on the water model; the cost-optimal choices barely do.

**Model pairings:**

| Pairing | Purpose | Fan optimization |
| --- | --- | --- |
| C1 + W1 | basic benchmark | no |
| C2 + W3 | analytical, weather-dependent benchmark | no |
| C3 + W0 | physically coupled reference (one tower state) | yes (through $\textcolor{blue}{A^{target}}$) |
| C3 + W4 | real-data water model in the optimizer (different, smaller tower) | yes; a check on the size of W0's fan saving |

A lighter surrogate for Braun (approach and water each fitted to the same tower as a function of $\textcolor{blue}{s}$) is optional, and worth it only if speed or closed-form results matter.

---
### References

1. **Çengel, Boles & Kanoğlu (2019).** [*Thermodynamics: An Engineering Approach*, 9th ed.](https://openlibrary.org/isbn/9781259822674) McGraw-Hill, Ch. 5 and Table A-3.
   - $Q=\dot V c_p\Delta T$, the steady-flow energy balance with volumetric $c_p$.
   - For water, $c_p^{water}\approx1000\text{ kg/m}^3\times4.18\text{ kJ/(kg K)}=4180$ kJ/(m³K).
   - ==**(Addition)**== Table A-4: the latent heat of water at 30 °C is $h_{fg}\approx2430$ kJ/kg.
2. **ASHRAE TC 9.9 (2021).** [*Thermal Guidelines for Data Processing Environments*, 5th ed.](https://www.ashrae.org/technical-resources/bookstore/datacom-series)
   - $P^{IT}\approx Q^{IT}$: the IT electricity becomes heat.
3. **Çengel, Boles & Kanoğlu (2019),** [Ch. 11 "Refrigeration Cycles"](https://openlibrary.org/isbn/9781259822674).
   - $Q=\dot m_{refrigerant}\,\Delta h$ for any component.
   - $COP=Q_{refrigerant}^{evap}/P^{compressor}_{chiller}$, so $P^{compressor}_{chiller}=Q_{refrigerant}^{evap}/COP$.
   - $Q_{tower-water}^{cond}=Q_{refrigerant}^{evap}+P^{compressor}_{chiller}$.
4. **EnergyPlus Engineering Reference,** [“Pumps”](https://bigladdersoftware.com/epx/docs/9-6/engineering-reference/pumps.html).
   - The shaft power of the pump ends up as heat in the water, so $Q_{tower}^{rej}=Q_{tower-water}^{cond}+Q_{tower-water}^{pump}$.
5. **Çengel & Cimbala (2018).** [*Fluid Mechanics: Fundamentals and Applications*, 4th ed.](https://mheducation.com/highered/product/fluid-mechanics-fundamentals-applications-cengel-cimbala/M9781259696534.html) McGraw-Hill, Ch. 14.
   - $P_{tower-water}^{hydraulic}=\dot V_{tower-water}\Delta p_{tower-water}$ and $Q_{tower-water}^{pump}=P_{tower-water}^{hydraulic}/\eta_{hydraulic}$.
   - ==**(Addition)**== Fan laws (affinity laws): airflow ∝ fan speed, power ∝ speed³, so $P^{fan}_{tower}\propto s^3$.
6. **Our assumption.**
   - $\Delta p_{tower-water}=150$ kPa, $\eta_{hydraulic}=0.70$, $\eta_{pump-motor}=0.93$, $COC=4$, $d=0$.
7. **ASHRAE (2020).** [*ASHRAE Handbook—HVAC Systems and Equipment*](https://www.ashrae.org/technical-resources/ashrae-handbook), chapter “Liquid-Chilling Systems”.
   - $T_e=T_{CRAH-water}^{out(chiller)}-\Delta T_{evap}$ and $T_c=T_{tower-water}^{out(chiller)}+\Delta T_{cond}$: the refrigerant is one approach below/above the water.
   - Our values: $T_{CRAH-water}^{out(chiller)}=12$ °C, $\Delta T_{evap}=\Delta T_{cond}=2$ K, and $T_c\ge T_c^{min}=25$ °C.
8. **ASHRAE (2020).** [*ASHRAE Handbook—HVAC Systems and Equipment*](https://www.ashrae.org/technical-resources/ashrae-handbook), chapter “Cooling Towers”.
   - $T_{tower-water}^{out(tower)}=T_{air}^{wb}+A_{tower}$ (approach) and $\Delta T_{tower-water}^{design}=T_{tower-water}^{in(tower)}-T_{tower-water}^{out(tower)}$ (range).
   - Makeup = evaporation + drift + blowdown, and $COC=W^{wd}/(W^{dis}+W^{drift})$.
   - Our values: $A_{tower}=4$ K, $\Delta T_{tower-water}^{design}=5$ K.
9. **AHRI (2023).** [*ANSI/AHRI Standard 550/590 (I-P)*](https://www.ahrinet.org/system/files/2023-06/ANSI%20AHRI%20Standard%20550%20590-2023%20%28I-P%29.pdf).
   - The rating point is 6.7 °C (44 °F) chilled water leaving and condenser water 29.4 °C (85 °F) entering, 34.6 °C (94.3 °F) leaving (5.2 K range); the flow follows from these.
   - With our approaches this gives $T_e^{ref}=6.7-2=4.7$ °C and $T_c^{ref}\approx29.4+5.2+2\approx37$ °C.
10. **ASHRAE 90.1-2019, Table 6.8.1-3,** as reproduced in the [DOE FEMP minimum-efficiency tables](https://www.energy.gov/femp/articles/minimum-efficiency-requirements-tables-heating-and-cooling-product-categories).
    - Minimum chiller efficiency is given in kW/ton, and $COP=3.517/(\text{kW/ton})$.
    - For example, a water-cooled centrifugal chiller under 150 tons (Path A) needs 0.610 kW/ton, or COP 5.8. Our $COP_{ref}=6.1$ is close.
11. **Çengel, Boles & Kanoğlu (2019),** [Ch. 6](https://openlibrary.org/isbn/9781259822674).
    - $COP_{Carnot}=\dfrac{T_e+273.15}{T_c-T_e}$.
    - Our simplification: $COP=COP_{ref}\,\dfrac{COP_{Carnot}(T_e,T_c)}{COP_{Carnot}(T_e^{ref},T_c^{ref})}$; this means the chiller always keeps the same fraction of the Carnot efficiency.
12. **Braun, Klein & Mitchell (1989).** [“Effectiveness models for cooling towers and cooling coils.”](https://scholar.google.com/scholar?q=Braun+Klein+Mitchell+1989+Effectiveness+models+for+cooling+towers+and+cooling+coils) *ASHRAE Transactions* 95(2): 164–174.
    - An effectiveness-NTU tower model that gives $W^{evap}$ from $Q_{tower}^{rej}$, $T_{air}^{db}$, $T_{air}^{wb}$ and the air and water flows (W0).
13. **USGS.** [Thermoelectric power plant water use, monthly data](https://www.sciencebase.gov/catalog/item/63adc826d34e92aad3ca5af4).
    - The data behind the W1–W3 regressions, $W=f_W(Q,T_{air}^{db},T_{air}^{wb})$, fitted to plants with cooling towers.
14. **U.S. DOE FEMP.** [*Best Management Practice #10: Cooling Tower Management*](https://www.energy.gov/node/849241).
    - $W^{wd}=W^{evap}+W^{drift}+W^{dis}$ and $COC\approx W^{wd}/W^{dis}$.
15. **ASHRAE (2019).** [*ASHRAE Handbook—HVAC Applications*](https://www.ashrae.org/technical-resources/ashrae-handbook), chapter “Data Centers and Telecommunication Facilities”.
    - Water-side economizer: a plate heat exchanger between the tower water and the chilled (CRAH) water replaces the chiller when the outdoor wet-bulb is low enough.
    - Our value: $\Delta T_{HX}=1.5$ K (assumption, as in `cooling_sim.py`).
    - ==**(Addition)**== Same handbook, “Design and Application of Controls”: integrated economizer piping and condenser head-pressure control.

---

