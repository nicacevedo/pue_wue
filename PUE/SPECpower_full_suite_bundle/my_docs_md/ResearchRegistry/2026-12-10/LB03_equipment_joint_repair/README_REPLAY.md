# LB03 reproducibility

See REPORT.md. Use Python 3.13.5 and requirements.txt. Directory `benchmark/` contains exact previous LB01 adapter, workload definitions and shared weather. From this directory:

```
python joint_projection.py benchmark
python event_counts.py benchmark
python source_plan_eval.py benchmark
python warm_map.py benchmark
python domain_demand.py benchmark
python check_watersplit.py benchmark
python flow_lift_validation.py
```

The main MILP time limit is 5 s per solve; the recorded run had 48 optimal and 4 proven-infeasible solves. Slower machines may need a longer limit; retain status and gap, do not interpret timeouts as infeasible. The full local archive contains screened RP1043 point data; the core archive excludes those input-derived point records. To reconstruct from the original project-supplied workbooks, extract `DC Modeling/Chiller Data/` from `DC Modeling.zip` to `raw/` (so `raw/Benchmark Tests`, `raw/Reduced condenser water flow`, `raw/Reduced evaporator water flow` exist), install FreeXL headers/library and run `gcc readxls.c -o readxls -lfreexl`, then `python chiller_validate.py`. Check raw hash list in SOURCE_MANIFEST.json. The code is not a native full-plant simulation or an equipment certification. No redistribution of original RP1043 workbooks.

For SOLhycool, extract supplied `SOLhycool_modeling_subset_baaff50.zip` from Archive.zip and run `python solhycool_component_replay.py <path/to/SOLhycool_baaff50/modeling/data>`. Full MATLAB code not bundled or executed; original source license and source URL in report. Exact native WaterSplit `hybrid_model.py` and MIT notice included. Full job scheduler and full SOLhycool native model remain blocked. All previous LB01/LB02 source and result files remain unchanged. Verify SHA256SUMS (or SHA256SUMS_CORE for remote subset). All values are in physical units defined in CSV headers and report; scenario flags and reference limitations retained.
