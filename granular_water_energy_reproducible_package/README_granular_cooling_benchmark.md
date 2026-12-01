# Hourly/minutely water↔energy: best public empirical sources and executable benchmark

**Status:** Modeling code produced and syntax-validated. The actual 15 MB observational CSV **could not be downloaded** into the present execution environment (external network restricted). The actual numerical holdout scores **have not been computed** and must not be represented as completed research results.

## Primary source — cooling-system measured data
- H. Johra, Aalborg University, *Operation data of a desiccant evaporative cooling system implemented in an office building in Denmark during spring and summer 2022* — https://zenodo.org/records/10780454
- 30-second time step, May 8–September 1, 2022; water flow, temperature, RH, air pressure, airflow, system energy use; original CSV `Dataset.csv` ~15 MB.
- This is **office building evaporative cooling**, not a data center, and a cooling-system model must not be interpreted as total site water usage effectiveness (WUE).

## Alternative complementary sources (not mixed into fit)
- NLR HPC Facility Power Usage Effectiveness, real data center power, cooling, pump and site weather, 5-min resolution, **no measured water consumption**: https://data.nlr.gov/submissions/300
- Building Data Genome 2, hourly electricity, metered non-IT water, and weather for commercial buildings in 2016–17; not a data center. https://github.com/buds-lab/building-data-genome-project-2
- AMPds2 residential site, 1-min paired water/electricity and hourly weather 2012–14; strongest metering granularity but **poor physical proxy for cooling tower water**. https://doi.org/10.7910/DVN/FIE0S4

## How to run
1. Open `granular_cooling_real_data_colab.ipynb` in Google Colab (internet-enabled), or download the original Zenodo `Dataset.csv` into the same directory as the script.
2. Run `python run_granular_cooling_benchmark.py --inspect` to see actual measured column names and units.
3. Map **measured flow** (L/h), **electrical input** (kW), outdoor temperature (°C), and RH (%) explicitly and call the script with these flags. Sensor names and exact measurement semantics have not been independently verified because the CSV was inaccessible; do not conflate thermal cooling power with electrical demand.
4. The script resamples 30 seconds to 5-minute means, holds out 4 full representative days (cool, typical, hot, humid), and trains on the other days.
5. Outputs: `metrics.csv` with R², MAE, RMSE, MAPE on nonzero actuals, WAPE, bias and covariance/correlation of actual-minus-prediction residual with observed targets; `native_feature_importance.csv` with full feature importances for RF and GB; `holdout_predictions.csv`, `measured_5min_data.csv`, four representative dates, plots for each prediction direction.

## Fitting choices
- Each direction (water from electrical power, electricity from water flow) is fit separately.
- Stepwise linear: opposing target alone; + outdoor temperature; + relative humidity; + daily phase (sin/cos hour); + optional measured airflow/pressure.
- RF all features: `RandomForestRegressor(140 trees, min_samples_leaf=10, random_state=42)`.
- GB all features: `GradientBoostingRegressor(180 estimators, max_depth=3, learning_rate=0.05, min_samples_leaf=10, random_state=42)`.
- Four nonoverlapping held-out full days selected by observed WEATHER, never using target values. Units water L/h and electricity kW, not L/kWh of IT.

**Reminder:** The actual measured-data model results are pending data retrieval. Do not cite syntax tests as empirical metrics.
