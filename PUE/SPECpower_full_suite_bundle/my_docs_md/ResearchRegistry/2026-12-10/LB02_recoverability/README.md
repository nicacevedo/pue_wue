# LB01-PROJ01 + LB02 reproducibility package

Run from this directory (tested Python 3.13, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0):

```
python projection_pilot/run_projection.py benchmark
python projection_pilot/power_cap_stress.py benchmark
python LB02/run_literature_repairs.py benchmark
```

See LB02/REPORT.md for methods, findings and caveats. `benchmark` is a minimal copy of the previously archived LB01 adapter, inputs and derived results, not a native full-facility model. Original source licenses and pins retained. Output files are saved from the executed runs. Summary CSVs were aggregated from the raw outputs; compact CSV rounded to 5 decimal places. No previous results overwritten. Full LB01 original report and source archive remain separate. Do not claim validated physical costs: C3 domain warnings persist. `SHA256SUMS` identifies every included file except itself.
