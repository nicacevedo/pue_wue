# Advisor meeting evidence pack — 2026-12-10

Pinned baseline f12ace7625a57b9c8b554cf4664015b5423b2d3e. Answers the two advisor meetings, preserving the original detailed model, candidate equipment maps and prior literature evidence. No canonical simulator changes. New experiments are computational sensitivity tests, not independent field evidence or complete native original-paper reproductions.

## Artifacts
- [Self-contained advisor evidence pack](advisor_evidence_pack.html): 32 tables, 11 original embedded figures, four new charts and the existing physical-network SVG. Includes full previous integrated report.
- [Temporal checks](temporal_checks.mjs), [results](temporal_results.json); [subhour stress](temporal_stress.mjs), [results](temporal_stress_results.json); [input manifest](manifest.json).
- [One-factor complexity aggregation](one_factor_complexity.json), [summary script](one_factor_complexity.mjs), [time resolution cost CSV](temporal_summary.csv).
- Build HTML: python independent_reference_audit/advisor_week/build_report.py (BeautifulSoup dependency, prior integrated report in repository; summary arrays transcribed from pinned outputs). Exact HTML blob d2b80264b23379c2ab6597ceb2b5897368db437a. Rendered in Chromium on desktop/mobile, no horizontal document overflow, all 11 original images embedded.

## A1.1/A1.2: literature and conclusions
Use legacy P3-W0-C3 as fixed detailed comparison and separately label catalog-corrected C3. LB01–03 under PUE/SPECpower_full_suite_bundle/my_docs_md/ResearchRegistry/2026-12-10/. Sánchez 768/768 native common-weather states, 11 archived annual rounded values match; original annual weather not recovered. WaterSplit 8064 cooling states and 480 source-policy rows; original job profiles/scheduler not reproduced. Lei–Masanet approximate WUE 2.41744 vs 2.41739, PUE discrepancy +7.9%; SOLhycool native algebraic flow/power replay, not full MATLAB; FlexCoolDC/Karimi component only, Modelica pending. Preserve source model before repairs, matched inputs/boundaries then isolate extensions. Same 1MW rejected heat hot-humid: WaterSplit m1/m2 7.03/2.21 vs Braun 1.40 and W3 1.36 L/kWh rejected; water boundary unresolved. Same WB24, DB25–45: WaterSplit dry PUE constant 1.916 vs C3 1.506–1.722. Sánchez compressor heat route increases hot-dry WUE 14.3%; SOLhycool measured flow error 23.49 to 0.52%, distinct source saved-state mixing correction. Prior G03/G05 candidate domain recovery 10/10 vs strict original CHWS 1/10. Distinguish corroborated mechanisms, numerical extensions, and potential novelty. Do not claim novelty or annual reproduction without further evidence.

## A1.3: decision adequacy, one-factor comparison
Stored fixed-command reference evaluations, 5 synthetic and 5 historical days, 39 combinations/day, no new physics or independent evaluator. One factor changed from P3-W0-C3:
|variant|synthetic feasible/5|maximum feasible regret %|historical feasible/5|max feasible regret %|
|---|---:|---:|---:|---:|
|P3-W0-C1|3|12.4991|5|2.0883|
|P3-W0-C2|1|3.0259|5|.07470|
|P3-W0-C3|5|0|5|0|
|P1-W0-C3|5|.79915|5|.35285|
|P2-W0-C3|0|undefined|0|undefined|
|P3-W1-C3|5|.20366|5|.03667|
|P3-W2-C3|5|.21161|5|.01578|
|P3-W3-C3|5|.05779|5|.02081|
|P3-W4-C3|5|.13110|5|.03944|
No universal complexity ranking. Legacy reference itself lacks native temperature support. No hard daily water limit in these comparisons; LB03 separate hard-cap example 3 source-no-solution, 8/9 returned approximate plans infeasible, 7/8 cooling-only and 8/8 joint recoverable; max final regret .4148%, full hindsight. Measure fixed-command feasibility, violation size, unmet work, response error, feasible regret, repair distance and cost, runtime/data/parameter count. Keep infrastructure and actual useful work fixed; separate source no-solution, invalid evaluator domain and physical constraint violations. Re-evaluate with catalog reference before general claims.

## A1.4: new executed temporal and flexibility sensitivity
Scalar JS port of canonical C3/Braun, validated against all 120 original selected hourly states (max cost error 1.71e-13 USD/h, power 4.55e-13 kW, water 6.66e-16 m3/h). This is not native Python reexecution. Then switch to separate Gree/TICA full-load catalog candidate with borrowed legacy PLR. Fixed CPU schedule/nontraining IT hourly profile from original selected plans, training increment 528.079811 kW, 20 active hours of 24, fixed installed wet/dry branch limits, 11 wet heat shares, 2 wet HX permissions, 4 K approach, 2550 kW facility limit. Reoptimized binary training and cooling, NOT joint CPU scheduling; same information and 5-min state evaluation across all command resolutions. Fine weather samples original sinusoidal functions; coarse zero-order hold control repeated hourly inputs. Smooth profile vs artificial stress adds zero-mean within-hour +/-4% nontraining power and +/-20% electricity price. Stress is not observed telemetry and does not establish actual job throughput. Full hindsight, quasi-steady, no ramp/minimum run/off or checkpoint penalty. Costs include assumed electricity and water/scarcity. Run node independent_reference_audit/advisor_week/temporal_checks.mjs and temporal_stress.mjs from repository root; each 70 configurations, including repeated flat control, all explicitly optimized schedules feasible. Stored outputs are executed by JS against repository inputs; shell CLI not separately reexecuted in this turn. Flat control objective equality within 1.28e-11 USD.

|climate|smooth 60/5 min USD|stress 60/30/15/5 min USD|stress reduction %|invalid 5-min intervals of coarse sampled-weather plan under stress|
|---|---|---|---:|---:|
|hot-dry|6771.205/6771.205|7033.44/6889.46/6843.39/6798.24|3.344|70|
|hot-humid|6681.872/6681.866|6946.84/6798.56/6751.72/6708.26|3.434|59|
|mild|6115.937/6115.823|6260.93/6179.04/6156.45/6131.82|2.062|39|
|shoulder|6401.246/6401.181|6629.50/6501.48/6472.72/6447.03|2.752|52|
|cold|5508.375/5508.375|5528.90/5518.79/5516.10/5511.03|.323|37|
Aggregate 60->5 min smooth .0005825%, stress 2.4791%; smooth actual replay no violations. Stress coarse plan replay: 257/1440 intervals invalid (17.85%); 86 power, 15 wet transport, 162 dry transport flags (overlap). Maximum power exceedance 64.249 kW, cold 37 dry transport and zero power violations. Do not score raw infeasible cost as regret. Training transitions 60/5-min stress 3/16,1/18,4/14,3/16,2/12; cooling permission/share changes 10/80,9/93,9/55,10/57,6/36. These are commands not measured equipment starts. Finer cooling alone at hourly workload yields .203–.404% stress cost reduction by day. In smooth weather all savings are cooling refinement, not training. No universal 5-min recommendation.

Flexibility: 20 pool-hours fixed, cost-blind chronological feasible reference, up to 0/1/2/4 hours moved from baseline paused time, max possible 4h. Smooth 4h savings 3.353/3.323/3.364/3.170/3.206%; stress at hourly workload and 5min cooling 0.056/0/1.358/.025/3.213%. Stress feasible hourly slots constrain flexibility; no work reduction. Compare separately timing flexibility and resolution; finer control may create costly switching, so benchmark real data, thermal dynamics and checkpoint costs.

## A2: model equations and parameter provenance
See report equations and pinned MODEL_SPECIFICATION and simulator. Wet economizer fraction clip((Tr-WB-A_tower-A_HX)/(Tr-Ts),0,1), baseline 12/18C and 4+1.5K -> full potential WB<=6.5, partial 6.5–12.5; actual HX capacity/two-sided pinch needed. Dry equivalent DB+5K -> full <=7, partial 7–13; installed dry coil distinct from air-cooled chiller. Compressor duty divided by temperature/PLR COP; reject Q_ch+P_ch if inside condenser heat boundary. 1.3 multiplier implies COP3.33 only. Qrej_w=Q_w+P_ch_w+CW pump shaft; physical capacity depends on flow/airflow/weather/inlet temperature. Distinguish achieved temperature from commanded setpoint; actual fan and pump relationships. W1–W4 explicit coefficients, W0 humidity balance, direct water makeup/blowdown and indirect purchased electricity attribution in HTML. Prior measured conditional dry WAPE 7.85%, fan quadratic 8.07% vs cubic 14.99%; tower joint calibration still incomplete. Named catalog candidates not original native PLR/flow evidence. Parameter register separates ratings, model fits and assumptions, not validated defaults.

## Priority
Native original-paper reproduction register (exact inputs/source artifact/runtime) and authenticated equipment map/flow and joint tower calibration first. Then full corrected reference cross-evaluation with hard water and power caps, real subhour weather/load/prices, causal and dynamic controls, equivalent useful work, switching and checkpoint penalties, network/site water-source and grid coupling. No complete empirical validation, no unsupported novelty claim. 
