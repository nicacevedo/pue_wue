# Cooling-Tower Water Model Validation

All values: evaporation / heat rejected (L/kWh_th), energy-weighted. Verdicts are computed in `refine_water_validation.py` (consistent = within +/-5%).

## 1. Results

| Dataset | Mean T_db / T_wb (C) | Braun, fan holds setpoint | Braun, fan 100% | SatExit band | W3 | W3 err (setpoint / fan 100%) | E+ LossFactor 0.20%/K | W1 | W0 (0.85) |
|---|---|---|---|---|---|---|---|---|---|
| Real NYC (May) | 15.8 / 13.5 | 1.08 | 1.09 | [1.06, 1.14] | 1.08 | +1% / -1% | 1.72 | 1.12 | 1.25 |
| Real Houston (July) | 27.1 / 24.8 | 1.25 | 1.25 | [1.19, 1.24] | 1.23 | -1% / -2% | 1.72 | 1.12 | 1.25 |
| Real Phoenix (July) | 36.9 / 22.3 | 1.69 | 2.06 | [1.47, 2.06] | 1.64 | -3% / -20% | 1.72 | 1.12 | 1.25 |
| Synthetic Mild | 13.0 / 8.0 | 1.09 | 1.20 | [1.13, 1.47] | 1.13 | +3% / -5% | 1.72 | 1.12 | 1.25 |
| Synthetic Hot-Humid | 31.0 / 25.0 | 1.46 | 1.51 | [1.28, 1.49] | 1.38 | -6% / -9% | 1.72 | 1.12 | 1.25 |
| Synthetic Hot-Dry | 33.0 / 19.0 | 1.53 | 1.97 | [1.48, 2.15] | 1.61 | +5% / -18% | 1.72 | 1.12 | 1.25 |

Braun e-NTU tower: mean over design L/G {1.0, 1.25, 1.5} (L/G changes results by <= 0.08 L/kWh), each calibrated to approach 4 C / range 5 C at T_wb 24 C; per-configuration values in `braun_reference_summary.csv`. SatExit band = approach {3,4,6,8} C x range {4,5,8} C. Load: 700-1200 kW_th (BitBrains CPU trace; tower design 1600 kW_th).

## 2. Verdicts

**(a) W3 matches tower physics in mild/humid weather: Supported.** W3 error on real traces: NYC +1%, Houston -1% (both fan modes agree within 1%).

**(b) W3 underpredicts in hot-dry weather: Inconclusive.** Phoenix: -3% vs a setpoint-controlled tower, -20% vs a constant full-speed fan; synthetic hot-dry: +5% / -18%. Excess airflow in dry air over-cools the water; the air's sensible heat then drives extra evaporation. Variable-speed fans hold the setpoint and avoid this. The verdict therefore hinges on the site's fan control, not on W3's weather terms.

**(c) A fixed E+ LossFactor is biased across climates: Supported.** Bias vs setpoint-controlled tower: NYC +60%, Houston +38%, Phoenix +2%. The 0.20%/K default fits hot-dry summers only; EnergyPlus expects users to set it per climate or use SaturatedExit mode.

## 3. Air dryness alone does not cause the W3 error

Hourly W3 bias vs Braun (L/G 1.25, setpoint control), all datasets pooled, binned by T_db - T_wb:

| T_db - T_wb (C) | Hours | W3 bias |
|---|---|---|
| 0-3 | 205 | +1% |
| 3-6 | 99 | -2% |
| 6-10 | 50 | -2% |
| 10-15 | 83 | -1% |
| 15-25 | 91 | -3% |

With setpoint fan control, W3 stays within about 3% at every dryness level on pooled hours. The large hot-dry gap appears only when the fan does not modulate, so W3 effectively represents a controlled tower. Daily aggregates outside +/-5% under setpoint control: synthetic hot-humid (-5.8%) and synthetic hot-dry (+5.4%), both marginal.

## 4. Sources (verified only)

- W1-W3 coefficients: USGS SIR 2013-5188 (Diehl et al., 2013), thermoelectric cooling-tower regressions.
- EnergyPlus Input-Output Reference, CoolingTower objects: Evaporation Loss Factor default 0.2 %/K.
- Braun, Klein & Mitchell (1989), ASHRAE Trans. 95(2): effectiveness-NTU cooling-tower model used here.
- Rule of thumb: ~1% of circulating water evaporates per ~5.6 C (10 F) of range, i.e. ~1.55 L/kWh_th.
- Citations in the earlier draft (Macknick 2012, Siddik 2021, Hensley 2009, specific WUE ranges) were removed pending verification against the original papers.

## 5. Limitations

- Model-vs-model only: no metered tower makeup/blowdown data. This is the remaining gap for any empirical claim.
- Tower design is assumed (NTU exponent -0.6, 28 C setpoint, 15% minimum fan speed); fan control is the dominant unknown in hot-dry climates.
- One week per climate; wet-bulb for Phoenix/Houston derived from T_db + RH (Stull 2011).
- Drift loss ignored; blowdown/makeup follow evap/(COC-1) and evap*COC/(COC-1) with COC = 4.
