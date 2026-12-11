# C and E model evaluation — 11 Dec 2026

**Scope.** Executed catalog and pilot component comparisons with reproducible scripts. See README for exact sources, domains, metrics, and missing evidence. Catalog knots are ratings, not measured independent field observations. All percentages are WAPE unless otherwise labeled.

## COP: entire interior temperature levels held out

| dataset          |   Fit 0 |   Fit 1 |   Fit 2 |   Fit 3 |   C4 local map |
|:-----------------|--------:|--------:|--------:|--------:|---------------:|
| Daikin           |  13.88  |   0.721 |   0.092 |   0.015 |          0.242 |
| Gree             |  13.543 |   1.401 |   0.208 |   0.081 |          0.329 |
| Multistack_R134a |  11.412 |   0.785 |   0.068 |   0.056 |          0.231 |
| Multistack_R407C |  12.126 |   0.706 |   0.219 |   0.297 |          0.329 |
| TICA             |  18.818 |   4.571 |   4.264 |   1.943 |          1.26  |
| Trane            |  10.084 |   1.12  | nan     | nan     |          1.307 |
| Zhang_York       |  15.503 |   5.179 |   4.105 |   2.109 |          3.173 |

## capacity_kW: entire interior temperature levels held out

| dataset          |   Fit 0 |   Fit 1 |   Fit 2 |   Fit 3 |   C4 local map |
|:-----------------|--------:|--------:|--------:|--------:|---------------:|
| Daikin           |   7.242 |   0.529 |   0.065 |   0.015 |          0.158 |
| Gree             |  11.779 |   0.694 |   0.067 |   0.068 |          0.114 |
| Multistack_R134a |   8.163 |   0.319 |   0.025 |   0.028 |          0.119 |
| Multistack_R407C |   7.966 |   0.278 |   0.024 |   0.028 |          0.113 |
| TICA             |  10.089 |   3.201 |   1.494 |   0.677 |          0.716 |
| Trane            |   4.212 |   0.295 | nan     | nan     |          0.206 |

## Matched training and evaluation domains

| dataset          |   all_points |   common_support_points |   CHWS_levels |   sink_levels |
|:-----------------|-------------:|------------------------:|--------------:|--------------:|
| Daikin           |           30 |                      25 |             5 |             5 |
| Gree             |           63 |                      28 |             4 |             7 |
| Multistack_R134a |           25 |                      12 |             3 |             4 |
| Multistack_R407C |           25 |                      12 |             3 |             4 |
| TICA             |           54 |                       8 |             2 |             4 |
| Trane            |            8 |                       8 |             2 |             4 |
| Zhang_York       |           20 |                       5 |             1 |             5 |

### COP WAPE, strict same information benchmark

| dataset          |   C3 gain-fit |   C4 local map |   COMNET screw gain-fit |   COMNET scroll gain-fit |   E+ McQuay gain-fit |   E+ York vanes gain-fit |   Fit 0 |   Fit 1 |   Fit 2 |   Fit 3 |
|:-----------------|--------------:|---------------:|------------------------:|-------------------------:|---------------------:|-------------------------:|--------:|--------:|--------:|--------:|
| Daikin           |         1.893 |          0.254 |                   0.749 |                    0.836 |                2.087 |                  nan     |  13.658 |   0.722 |   0.09  |   0.014 |
| Gree             |         2.323 |          0.366 |                 nan     |                  nan     |              nan     |                    2.77  |  10.904 |   0.837 |   0.18  |   0.083 |
| Multistack_R134a |         1.686 |          0.204 |                 nan     |                  nan     |              nan     |                    1.661 |   6.827 |   0.347 |   0.094 | nan     |
| Multistack_R407C |         2.27  |          0.313 |                 nan     |                  nan     |              nan     |                    2.229 |   7.402 |   0.313 |   0.171 | nan     |
| TICA             |         1.118 |          1.224 |                   0.655 |                    0.646 |                1.421 |                  nan     |   8.511 |   1.296 | nan     | nan     |
| Trane            |         1.43  |          1.307 |                   1.606 |                    0.988 |                2.328 |                  nan     |  10.084 |   1.12  | nan     | nan     |
| Zhang_York       |         4.193 |        nan     |                 nan     |                  nan     |              nan     |                    4.312 |   2.291 | nan     | nan     | nan     |

## Sensitivity fidelity: adjacent interval secants, both endpoints withheld

Normalized slope RMSE (%) with observed RMS slope denominator. Inspect per-model counts and sign agreement in results/sensitivity_metrics.csv. Different map coverage, not an identical interval ranking.

### COP

|                                |   Fit 0 |   Fit 1 |   Fit 2 |   Fit 3 |   C4 local map |
|:-------------------------------|--------:|--------:|--------:|--------:|---------------:|
| ('Daikin', 'CHWS_C')           |     100 |  15.996 |   1.588 |   0.873 |          9.239 |
| ('Daikin', 'sink_C')           |     100 |   7.808 |   1.071 |   0.15  |          0.184 |
| ('Gree', 'CHWS_C')             |     100 |  17.88  |   3.955 |   3.286 |          6.175 |
| ('Gree', 'sink_C')             |     100 |  18.457 |   4.783 |   2.422 |          3.926 |
| ('Multistack_R134a', 'CHWS_C') |     100 |  12.731 |   1.586 |   1.435 |          4.038 |
| ('Multistack_R134a', 'sink_C') |     100 |   8.483 |   0.928 |   0.732 |          1.742 |
| ('Multistack_R407C', 'CHWS_C') |     100 |  11.818 |   7.013 |   7.338 |          9.023 |
| ('Multistack_R407C', 'sink_C') |     100 |   7.088 |   2.019 |   1.754 |          2.105 |
| ('TICA', 'CHWS_C')             |     100 |  57.116 |  20.381 |  16.433 |         38.25  |
| ('TICA', 'sink_C')             |     100 |  66.068 |  59.407 |  37.269 |         19.281 |
| ('Trane', 'CHWS_C')            |     100 |  42.164 | nan     | nan     |         31.789 |
| ('Trane', 'sink_C')            |     100 |   9.846 | nan     | nan     |         11.32  |
| ('Zhang_York', 'CHWS_C')       |     100 |  53.8   |  38.093 |  27.679 |         30.9   |
| ('Zhang_York', 'sink_C')       |     100 |  47.951 |  27.906 |  39.037 |         32.59  |

### capacity_kW

|                                |   Fit 0 |   Fit 1 |   Fit 2 |   Fit 3 |   C4 local map |
|:-------------------------------|--------:|--------:|--------:|--------:|---------------:|
| ('Daikin', 'CHWS_C')           |     100 |   7.392 |   1.229 |   0.61  |          3.193 |
| ('Daikin', 'sink_C')           |     100 |  12.633 |   1.717 |   0.437 |          0.577 |
| ('Gree', 'CHWS_C')             |     100 |  10.722 |   2.533 |   2.511 |          3.334 |
| ('Gree', 'sink_C')             |     100 |  13.593 |   4.627 |   4.535 |          6.406 |
| ('Multistack_R134a', 'CHWS_C') |     100 |   7.967 |   0.634 |   0.603 |          2.293 |
| ('Multistack_R134a', 'sink_C') |     100 |   8.37  |   0.942 |   0.839 |          1.114 |
| ('Multistack_R407C', 'CHWS_C') |     100 |   7.201 |   0.927 |   0.851 |          2.195 |
| ('Multistack_R407C', 'sink_C') |     100 |   6.94  |   0.875 |   0.869 |          1.522 |
| ('TICA', 'CHWS_C')             |     100 |  36.958 |  10.062 |   9.919 |         13.529 |
| ('TICA', 'sink_C')             |     100 |  72.727 |  40.57  |  19.009 |          9.319 |
| ('Trane', 'CHWS_C')            |     100 |   8.631 | nan     | nan     |          0.491 |
| ('Trane', 'sink_C')            |     100 |   7.308 | nan     | nan     |          0.695 |

## Zhang/York normalized part-load curve

| model                          |   n |   COP_WAPE_pct |   power_WAPE_pct |   n_secants |   secant_NRMSE_pct |   sign_pct |
|:-------------------------------|----:|---------------:|-----------------:|------------:|-------------------:|-----------:|
| C-Thermo normalized loss shape |   8 |          3.087 |            2.468 |           8 |             53.401 |       87.5 |
| C1/C2 constant                 |   8 |         14.137 |           16.279 |           8 |            100     |        0   |
| C3 wet VSD                     |   8 |          4.065 |            3.493 |           8 |             31.151 |       87.5 |
| Direct COP fit 1               |   8 |         10.654 |           11.215 |           8 |            113.191 |       50   |
| Direct COP fit 2               |   8 |          2.435 |            2.668 |           8 |             50.07  |       87.5 |
| Direct COP fit 3               |   8 |          0.577 |            0.475 |           8 |             15.169 |      100   |
| E+ York vanes                  |   8 |         20.342 |           20.638 |           8 |             48.651 |       75   |
| Inverse COP fit 1              |   8 |         11.295 |           12.07  |           8 |            119.589 |       50   |
| Inverse COP fit 2              |   8 |          2.889 |            2.865 |           8 |             53.089 |       87.5 |
| Inverse COP fit 3              |   8 |          1.232 |            0.993 |           8 |             37.941 |      100   |
| Local power map                |   8 |          1.192 |            1.277 |           7 |             11.657 |      100   |

## Conditional thermodynamics (observed cooling duty)

|                                                          |   n |   COP_WAPE_pct |   power_WAPE_pct |
|:---------------------------------------------------------|----:|---------------:|-----------------:|
| ('Daikin', 'C-Thermo full-load reduced')                 |  38 |          2.606 |            2.64  |
| ('Gree', 'C-Thermo full-load reduced')                   |  94 |          4.154 |            3.843 |
| ('Gree', 'Gordon-Ng simplified conditional')             |  94 |          2.985 |            2.783 |
| ('Multistack_R134a', 'C-Thermo full-load reduced')       |  30 |          2.001 |            2.075 |
| ('Multistack_R134a', 'Gordon-Ng simplified conditional') |  30 |          1.339 |            1.379 |
| ('Multistack_R407C', 'C-Thermo full-load reduced')       |  30 |          2.725 |            2.816 |
| ('Multistack_R407C', 'Gordon-Ng simplified conditional') |  30 |          1.804 |            1.883 |
| ('TICA', 'C-Thermo full-load reduced')                   |  78 |          8.478 |            7.774 |
| ('Trane', 'C-Thermo full-load reduced')                  |   4 |          2.976 |            2.844 |

## SOLhycool, conditional dry heat rejection

| model                              |   n |   WAPE_pct |   RMSE_kW |   bias_kW |
|:-----------------------------------|----:|-----------:|----------:|----------:|
| Capacity poly 1                    |  17 |     43.938 |    36.679 |    -7.381 |
| Capacity poly 2                    |  17 |     48.484 |    42.645 |    -6.567 |
| Capacity poly 3                    |  17 |     45.105 |    38.7   |    -4.934 |
| Constant capacity screened         |  17 |     35.717 |    32.577 |    -0.284 |
| Constant effectiveness             |  17 |     53.149 |    43.103 |   -14.138 |
| Crossflow NTU fitted airflow proxy |  17 |     10.254 |     7.974 |     1.415 |
| E5 fixed approach                  |  17 |    109.178 |    85.832 |   -39.718 |
| Variable-flow conductance (prior)  |  17 |      7.846 |     5.964 |    -0.01  |

## Almería, conditional wet tower heat rejection

| model                                  |   n |   WAPE_pct |   RMSE_kW |   bias_kW |
|:---------------------------------------|----:|-----------:|----------:|----------:|
| Capacity poly 1                        | 147 |     43.199 |    57.452 |    19.195 |
| Capacity poly 2                        | 147 |     43.069 |    55.712 |    24.691 |
| Capacity poly 3                        | 147 |     42.82  |    55.063 |    23.195 |
| Constant capacity screened             | 147 |     42.361 |    53.488 |    24.994 |
| Constant wet effectiveness             | 147 |     42.631 |    60.632 |    17.934 |
| Fixed wet approach                     | 147 |     62.414 |    90.617 |     8.335 |
| Variable-control wet conductance proxy | 147 |     12.053 |    18.329 |     8.508 |

### Reduced Merkel vs conductance on identical 51 states

| model                              |   n |   WAPE_pct |   RMSE_kW |   bias_kW |
|:-----------------------------------|----:|-----------:|----------:|----------:|
| Reduced Merkel mean-cp counterflow |  51 |      6.62  |    11.785 |     4.597 |
| Wet conductance proxy              |  51 |      7.187 |    15.394 |     6.557 |

### YorkCalc/CoolTools design admission

| model     |   design_approach_C |   min_default_approach_C |   max_default_approach_C | root_in_valid_flow_ratio   | design_approach_in_domain   |
|:----------|--------------------:|-------------------------:|-------------------------:|:---------------------------|:----------------------------|
| YorkCalc  |                  12 |                    4.047 |                    7.508 | False                      | True                        |
| CoolTools |                  12 |                    4.182 |                    7.656 | False                      | False                       |

## Existing laboratory and operational evidence

RP1043 (previous run, no raw workbooks here): 13,103 retained measurements, held-out conditional power WAPE 19.96% constant, 2.73% temperature/load, 2.34% with flow; flow model transfers poorly to fault experiments. Gate4: 40 runs feasible under own model; not common-reference regret. Do not compare pilot tower heat-rejection errors directly with chiller COP errors.

## Conclusions

1. Local maps and low-to-moderate-degree fits are strong within equipment support; cubic is not universally preferred. Independent PLR remains the largest chiller gap.
2. Sensitivities add independent information; especially TICA and warm York, small level error does not establish good slopes.
3. Fixed-flow EIR is not identifiable from variable-flow pilot data with missing isolated branch electrical power. E6/E7 are equivalent at fixed UA/flows. Keep physical capacity plus power closure; avoid unconditional EIR fit claims.
4. Variable controls dominate pilot capacity errors; more D-polynomial terms cannot replace missing airflow and water-flow dependence.
5. Complete C/E operational sufficiency and regret study needs common validated equipment/reference and compatible PLR and EIR data. Boundary stress is included, not a full optimization.

## Plots

Open `plot_gallery.html` after extracting the ZIP, or browse `plots/`. Native and calibrated plots separate. PLR panels without intermediate observations explicitly labeled hypothesis. No fake measured EIR curve.
