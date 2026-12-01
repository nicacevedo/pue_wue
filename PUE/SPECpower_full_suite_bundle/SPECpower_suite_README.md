# SPECpower full experiment suite

## Files
- `SPECpower_full_experiment_suite.ipynb`: executed pilot and E1b five-model comparison, exploratory MQ+T ablation, E2 cohort analysis, E3 controlled-temperature evaluation, E4 controlled-GPU evaluation, physical electricity–water sensitivity chain.
- `SPECpower_pilot_input.csv`: published 11-point SPECpower ASUS ESC4000-E11 run. Primary source URL provided per row.
- `SPECpower_E3_temperature_template.csv`: empty schema for controlled server-temperature sweeps.
- `GPU_E4_controlled_template.csv`: empty schema for independent GPU repetitions.

## How to run
Place files in one directory and run the notebook top to bottom with Python 3 and numpy/pandas/matplotlib/IPython. Optional datasets are intentionally absent: the notebook will print *pending* rather than fabricate observations.

To run E2, provide `SPECpower_cohort.csv` matching the pilot columns, with 20–30 distinct single-node hardware configurations; choose one result per independent configuration.

To run E3, provide `SPECpower_E3_temperature_data.csv` matching its template (minimum required: run_id, hardware_group, target_pct, actual_pct, ops_s, power_W, temp_setpoint_C, inlet_mean_C). `run_id` should be unique **per full sweep** within each hardware group. Target loads are 0,10,...,100 percent for SPEC benchmark runs. Supply >=3 independent full sweeps for >=3 experimentally set inlet temperatures spanning >=5C in measured mean inlet. Include min/max inlet, clock and fan variables when available. Temperature conditions must be safe for the device. Check absolute throughput across conditions.

To run E4, provide `GPU_E4_controlled_data.csv` matching its template (minimum required: gpu_id, workload_type, run_id, requested_pct, core_util_pct, board_power_W, gpu_temp_C, core_clock_MHz, throughput). `run_id` should be unique per independent run within a GPU/workload group. Provide >=3 runs with load levels 0,20,40,60,80,100 percent for each type.

## What you may claim today
The published pilot favors MQ over the five originally specified SPECpower forms on four held-out load points; the exploratory MQ+T ablation improves within-sweep prediction further, but its alleged thermal response is unidentified. Nothing in these files is a new measured controlled temperature/GPU experiment. No water-use numbers have been inferred from SPECpower.
