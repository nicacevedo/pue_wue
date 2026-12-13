# Johra 2022 office desiccant cooler: native-counter diagnostic

Executed on the complete committed CSV through 12 connector line slices (not local clone). Source file `granular_water_energy_reproducible_package/Dataset.csv`, Git blob 7c976aee7ca0266b9b82d1282973c3fcf609f5d9, parent 88e65ffd4c112268aff02f3cb3297d995b86857f. Source dataset https://zenodo.org/records/10780454; companion Zeoli et al. ECOS 2024 https://doi.org/10.52202/077185-0034, pp.395–397. The paper documents upstream water meters, internal storage/drain and airflow inferred from fan curves; actual sensor dictionary PDF in repo could not be read in this runtime. Do not assume the paper's schematic numbering matches CSV labels. Vw_1–3 are monotonic in the file, not instantaneous flow; their physical units and overlap are not verified. Do not sum them or interpret deltas as evaporation. P/E scaling is an internal arithmetic diagnostic, not independent calibration or confirmed electrical meter topology. No airflow-to-power regression because the source reports derived airflow. No IT energy or DC WUE.

## Method
Parse semicolon/decimal-comma CSV, preserve input order, date dd-mm-yyyy and minute labels. Require exactly two rows per minute across each of 60 minutes and two at the next hour boundary; first-to-next-first counter difference; power/temperature/humidity arithmetic mean across 120 rows. The nominal cadence is 30s but exact sub-minute phase and timezone are unavailable; pseudo-UTC labels are only naive sorting labels, not verified UTC. No gap filling. Exclude hours with negative E or Vw differences. Use first 70% of distinct accepted days for training and remaining days for chronological test, no random split. Regression models fit nonnegative-clipped linear predictions; features standardized on training only, ridge 1e-6 for slope numerical regularization. P_1, P_1–4, T_1/RH_1/T_10/RH_10, their combination, and all available air-state channels compared with training mean. No physical unit assignments or claim these temperature/RH pairs are outdoor; contemporaneous other sensors may encode control/outcome. Conditional observational association only, not prospective causal validation. No model selection after test to claim generalization; keep all results. WAPE on sum of native counter differences; never compare MAE across meter units. Separate each Vw target. No evidence of independent field calibration.

## Results
{
  "raw_rows": 55029,
  "malformed": 0,
  "distinct_dates": 48,
  "distinct_minutes": 27603,
  "minute_multiplicity": {
    "1": 177,
    "2": 27426,
    "3": 0,
    "4": 0
  },
  "complete_hour_blocks": 381,
  "rejected_calendar_hours": 2404,
  "train_hours": 276,
  "test_hours": 105,
  "train_days": 33,
  "test_days": 15,
  "test_start": "2022-07-21",
  "first": "2022-05-08T20:00",
  "last": "2022-09-01T13:00"
}

See scores.csv, energy_counter_check.json, hourly_blocks.csv and predictions.csv. All scores calculated in connector JS from retrieved records. Offline replay script runs the same pure calculation using the full local file and verifies Git blob SHA; this CLI wrapper itself was not run locally because DNS blocks clone. Full source already in repo; not duplicated. Raw PDF dictionary, independent sensor placement and units, stage control, inlet/outlet mapping and water reservoir dynamics must be resolved before physical model fit. The older granular benchmark's optional airflow/pressure assignment aligns RangeIndex series to a timestamp-indexed frame (would yield missing values); and it assumes instantaneous water flow. Do not use it with these cumulative counters until corrected. No frozen results or old source code changed.
