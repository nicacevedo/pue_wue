# Simulation iteration 2 figures

Generated from the included snapshot of `cooling_sim.py` using illustrative hourly workloads, weather and prices. Three days and 36 model combinations (P1–P3, W0–W3, C1–C3) are simulated. The reference is P3–W0–C3; W0 is the Braun tower with setpoint fan control. W1–W3 are retained as empirical alternatives. The snapshot redirects output and Braun cache paths to this directory.

- `inputs.png` shows assumptions; `*_operation.png` shows reference schedules and power; `*_models.png` compares selected model combinations; `frontier.png` shows the energy–water trade-off at a fixed workload schedule; `pue_wue_timeseries.png` shows hourly PUE, WUE and circulation.
- `*_accounting.png` adds plant and tower heat, chilled and condenser circulation, water withdrawal/evaporation/discharge, and facility power components. Circulation is reused water, not consumption. The heat and electricity curves are not additive.
- `water_sensitivity.png` compares water models and Braun fan assumptions on the same reference schedule, and cycles of concentration (COC) 3, 4 and 6. The fan assumption changes Braun evaporation only; it does not change tower-fan electricity here. These are fixed-schedule comparisons, not re-optimized scenarios.
- CSV files contain hourly results, daily totals, frontier results and sensitivity values. `run.log` records the run. `accounting_figures.py` generates the additional figures and checks.

For all simulated hours, withdrawal minus evaporation minus discharge is within 2.3e-16 m³/h, facility power minus its reported components is zero at displayed precision, and no simulated cooling capacity violations were reported. These are accounting checks, not independent validation or a comprehensive heat-balance audit. No metered plant data are used; results describe model behavior under the stated assumptions.

Run from the project root with an environment containing NumPy, pandas, SciPy and Matplotlib: `PYTHONPATH=. python SimulationIteration2/Sim_figs/simulation_snapshot.py`, then `python SimulationIteration2/Sim_figs/accounting_figures.py`. The snapshot imports `refine_water_validation.py` from the project root when Braun tables need to be generated.
