### 1. Plant-weighted intensities, Jan–Jun 2024 (EIA cooling water file; EPA CO2 factors)

Central: wet-cooled plants without water data take their cooling type's reported rate. Low: they take zero. High: central, plus once-through nuclear plants reporting zero consumption at Macknick's once-through median (1.02 L/kWh). Dry-cooled plants take zero. NYIS and ISNE gas/oil: generation outside the file (EIA-930 total; mostly combustion turbines) takes zero water.

| region | fuel | consumption central / low / high (L/kWh) | withdrawal central / low (L/kWh) | CO2 (kg/kWh) | generation (TWh) | in file | water known | dry-cooled |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| NYIS | Natural Gas | 0.09 / 0.09 / 0.09 | 37.4 / 37.4 | 0.439 | 30.9 | 68% | 68% | 44% |
| NYIS | Nuclear | 0.61 / 0.61 / 1.27 | 71.4 / 71.4 | 0.000 | 13.7 | 100% | 100% | 0% |
| NYIS | Petroleum | 0.00 / 0.00 / 0.00 | 59.2 / 59.2 | 0.907 | 0.2 | 15% | 15% | 0% |
| ISNE | Coal | 0.00 / 0.00 / 0.00 | 0.0 / 0.0 | 1.103 | 0.0 | 100% | 0% | 0% |
| ISNE | Natural Gas | 0.25 / 0.25 / 0.25 | 13.8 / 6.5 | 0.361 | 25.8 | 91% | 84% | 43% |
| ISNE | Nuclear | 0.00 / 0.00 / 1.02 | 121.1 / 121.1 | 0.000 | 14.3 | 100% | 100% | 0% |
| ISNE | Other | 3.52 / 3.52 / 3.52 | 16.7 / 16.7 | 0.246 | 0.4 | 100% | 100% | 0% |
| ISNE | Petroleum | 0.47 / 0.47 / 0.47 | 209.6 / 153.0 | 0.824 | 0.1 | 72% | 55% | 0% |
| PJM | Coal | 1.44 / 1.44 / 1.44 | 44.4 / 44.4 | 0.986 | 44.5 | 100% | 100% | 1% |
| PJM | Natural Gas | 0.55 / 0.50 / 0.55 | 4.7 / 4.2 | 0.352 | 144.9 | 100% | 91% | 26% |
| PJM | Nuclear | 1.11 / 1.11 / 1.51 | 102.9 / 102.9 | 0.000 | 80.3 | 100% | 100% | 0% |
| PJM | Other | 32.60 / 32.60 / 32.60 | 259.8 / 259.8 | 0.737 | 1.3 | 100% | 100% | 0% |
| PJM | Petroleum | 0.06 / 0.06 / 0.06 | 1177.4 / 1177.4 | 1.038 | 0.1 | 100% | 100% | 0% |

NY nuclear by plant, 2024 (L/kWh): James A Fitzpatrick (ON): cons 0.00, wd 107; Nine Mile Point Nuclear Station (ON): cons 1.21, wd 38; R E Ginna Nuclear Power Plant (ON): cons 0.00, wd 134

### 2. NYIS hourly intensity, May 13–17 2024 (EIA-930; imports incl. Ontario from IESO)

EIA-930 NYIS generation shares: Hydro 22.2%, Natural Gas 48.7%, Nuclear 23.8%, Other 2.0%, Petroleum 0.1%, Wind 3.2%. Imports = 10.6% of supply (HQT 3%, IESO 23%, ISNE 7%, PJM 67%). Ontario mix (IESO): Hydro 32%, Natural Gas 16%, Nuclear 46%, Solar 1%, Wind 6%.

| basis | gas/nuclear water | hydro | consumption (L/kWh) | withdrawal (L/kWh) | CO2 (kg/kWh) |
|---|---|---|---:|---:|---:|
| generation | central | 0 | 0.19 | 35.3 | 0.214 |
| consumption (imports) | central | 0 | 0.28 | 36.8 | 0.216 |
| generation | low | 0 | 0.19 | 35.3 | 0.214 |
| consumption (imports) | low | 0 | 0.28 | 36.7 | 0.216 |
| generation | high | 0 | 0.35 | 35.3 | 0.214 |
| consumption (imports) | high | 0 | 0.44 | 36.8 | 0.216 |
| generation | central | evaporation | 3.96 | 35.3 | 0.214 |
| consumption (imports) | central | evaporation | 3.88 | 36.8 | 0.216 |

EIA published CO2 intensity (benchmark): generated 0.225, consumed 0.233 kg/kWh (ours: 0.214, 0.216); hourly correlation (consumed) 0.97.

### 3. Tower-only data center, NYC week: on-site vs off-site (per kWh IT; off-site consumption-based)

| day | on-site cons (L) | on-site wd (L) | off-site cons, central / low / high (L) | off-site cons, hydro evap. (L) | off-site wd, central / low (L) | CO2 (kg) |
|---|---:|---:|---:|---:|---:|---:|
| 2024-05-13 | 1.12 | 1.49 | 0.31 / 0.31 / 0.49 | 4.27 | 38.9 / 38.9 | 0.214 |
| 2024-05-14 | 1.20 | 1.60 | 0.29 / 0.29 / 0.47 | 4.41 | 39.8 / 39.7 | 0.231 |
| 2024-05-15 | 1.15 | 1.53 | 0.32 / 0.32 / 0.50 | 4.31 | 42.1 / 42.1 | 0.254 |
| 2024-05-16 | 1.17 | 1.57 | 0.34 / 0.34 / 0.52 | 4.29 | 42.6 / 42.6 | 0.255 |
| 2024-05-17 | 1.26 | 1.68 | 0.29 / 0.29 / 0.47 | 4.19 | 41.1 / 41.0 | 0.243 |

### 4. Wet → dry: break-even grid water intensity

Moving heat from the tower to the dry plant saves on-site water ΔW but uses ΔE more electricity. Total water falls only if the grid's water intensity is below ω* = ΔW/ΔE.

| case | kWh per m³ saved | ω* consumption (L/kWh) | ω* withdrawal (L/kWh) | CO2 per m³ saved (kg) |
|---|---:|---:|---:|---:|
| synthetic hot-dry: water value $0 → $50/m³ | 75 | 13.2 | 17.7 | 16 |
| synthetic hot-humid: water value $0 → $50/m³ | 72 | 14.0 | 18.6 | 15 |
| synthetic mild: water value $0 → $50/m³ | 75 | 13.4 | 17.9 | 16 |
| synthetic shoulder: water value $0 → $50/m³ | 59 | 16.8 | 22.4 | 13 |
| NYC 2024-05-13: water value $0 → $50/m³ | 62 | 16.2 | 21.6 | 13 |
| NYC 2024-05-14: water value $0 → $50/m³ | 57 | 17.5 | 23.3 | 12 |
| NYC 2024-05-15: water value $0 → $50/m³ | 57 | 17.7 | 23.6 | 12 |
| NYC 2024-05-16: water value $0 → $50/m³ | 54 | 18.4 | 24.5 | 12 |
| NYC 2024-05-17: water value $0 → $50/m³ | 58 | 17.3 | 23.1 | 12 |
| NYC 5 days: tower capacity 75% → 25% (adder $0.00) | 65 | 15.3 | 20.4 | 14 |
| NYC 5 days: tower capacity 75% → 25% (adder $0.12) | 65 | 15.4 | 20.5 | 14 |
| NYC 5 days: tower capacity 75% → 25% (adder $0.24) | 61 | 16.3 | 21.8 | 13 |

CO2 per m³ uses the NYIS consumption-based average 0.216 kg/kWh. ω* withdrawal assumes on-site withdrawal = 4/3 × consumption (C = 4).

**Hourly total-water change, NYC two-plant, water value $0 → $50/m³** (−ΔW on-site + Σ ω_t ΔE_t; L per m³ of on-site water saved; < 0: total falls)

| day | consumption: central | low | high | hydro evap. | withdrawal: central | low | CO2 (kg per m³) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2024-05-13 | -985 | -985 | -975 | -752 | +815 | +813 | 13 |
| 2024-05-14 | -986 | -986 | -977 | -767 | +722 | +719 | 13 |
| 2024-05-15 | -985 | -985 | -976 | -779 | +764 | +763 | 13 |
| 2024-05-16 | -984 | -985 | -976 | -784 | +702 | +701 | 13 |
| 2024-05-17 | -987 | -987 | -978 | -772 | +733 | +729 | 13 |

**Hourly total-water change, NYC 5 days, tower capacity 75% → 25%** (schedules re-solved; L per m³ of on-site water saved)

| price adder | consumption: central | low | high | hydro evap. | withdrawal: central | low | CO2 (kg per m³) |
|---|---:|---:|---:|---:|---:|---:|---:|
| $0.00 | -982 | -982 | -972 | -747 | +1080 | +1077 | 14 |
| $0.12 | -982 | -982 | -972 | -747 | +1066 | +1064 | 14 |
| $0.24 | -984 | -984 | -974 | -761 | +922 | +920 | 13 |

### 5. Marginal bounds: total water change if one kind of gas unit supplies the extra electricity

Gas units in NY + ISO-NE + PJM core states by cooling technology (EIA 2024 Jan-Jun, generation-weighted, rows with water reported):

| technology | plants | TWh | consumption (L/kWh) | withdrawal (L/kWh) |
|---|---:|---:|---:|---:|
| dry or no cooling water | 31 | 61.7 | 0.00 | 0.0 |
| once-through | 13 | 4.7 | 0.65 | 247.5 |
| recirculating (tower) | 58 | 100.9 | 0.75 | 1.0 |

Total change per m³ of on-site water saved (L): consumption −1000 + ω_cons·(kWh/m³); withdrawal −1333 + ω_wd·(kWh/m³) (C = 4).

| case | kWh per m³ | dry or no cooling water: cons / wd | once-through: cons / wd | recirculating (tower): cons / wd |
|---|---:|---:|---:|---:|
| synthetic hot-dry: water value $0 → $50/m³ | 75 | -1000 / -1333 | -951 / +17351 | -943 / -1260 |
| synthetic hot-humid: water value $0 → $50/m³ | 72 | -1000 / -1333 | -954 / +16376 | -946 / -1263 |
| synthetic mild: water value $0 → $50/m³ | 75 | -1000 / -1333 | -952 / +17150 | -944 / -1260 |
| synthetic shoulder: water value $0 → $50/m³ | 59 | -1000 / -1333 | -961 / +13392 | -955 / -1275 |
| NYC 2024-05-13: water value $0 → $50/m³ | 62 | -1000 / -1333 | -960 / +13942 | -954 / -1273 |
| NYC 2024-05-14: water value $0 → $50/m³ | 57 | -1000 / -1333 | -963 / +12819 | -957 / -1277 |
| NYC 2024-05-15: water value $0 → $50/m³ | 57 | -1000 / -1333 | -963 / +12651 | -958 / -1278 |
| NYC 2024-05-16: water value $0 → $50/m³ | 54 | -1000 / -1333 | -965 / +12141 | -959 / -1280 |
| NYC 2024-05-17: water value $0 → $50/m³ | 58 | -1000 / -1333 | -963 / +12942 | -957 / -1277 |
| NYC 5 days: tower capacity 75% → 25% (adder $0.00) | 65 | -1000 / -1333 | -958 / +14854 | -951 / -1269 |
| NYC 5 days: tower capacity 75% → 25% (adder $0.12) | 65 | -1000 / -1333 | -958 / +14770 | -951 / -1270 |
| NYC 5 days: tower capacity 75% → 25% (adder $0.24) | 61 | -1000 / -1333 | -960 / +13828 | -954 / -1273 |

Consumption falls for every technology. Withdrawal falls unless the responding unit is once-through, where it rises by an order of magnitude more than the on-site saving. The direction of the withdrawal change is therefore conditional on the marginal unit's cooling technology; average attribution (section 4) cannot settle it.
