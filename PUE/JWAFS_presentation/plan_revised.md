# JWAFS talk: deck plan v3 (8 min + 5 min Q&A, Dec 2, 2026)

**Deck:** `JWAFS_draft_v3.pptx`, built by `build_v3.py` from the reviewer's `revised_docs/JWAFS_reviewed_draft.pptx`. Figures come from `figs/make_figs.py`. No new simulations: every number comes from the Nov 27 outputs listed below.

**Core message:** the right model detail depends on the question, the decision and the limits. A model can be good enough when water is priced and fail when water is capped.

| # | Title | Time | Visual |
|---|---|---:|---|
| 1 | Protecting community groundwater security | 0:10 | title |
| 2 | Data center infrastructure is expanding rapidly | 0:40 | US TWh, India GW, Vizag |
| 3 | Water demand is both on-site and upstream | 0:45 | 66 vs ~800 B L bars; Virginia |
| 4 | Computation couples electricity, heat and water | 0:35 | schematic |
| 5 | Outside researchers see only parts of the system | 0:40 | operators vs us; data by layer |
| 6 | Sufficient model detail depends on the question | 0:45 | P → C → W chain |
| 7 | We test models through the plans they produce | 0:40 | model → plan → reference |
| 8 | Small power errors can break capacity limits | 0:45 | P1–P3 table + **P2 headroom figure** |
| 9 | Water-model detail matters when water is capped | 0:50 | priced vs capped bars |
| 10 | Saving on-site water can require more electricity | 0:45 | 45–61%, 59–76 kWh/m³ |
| 11 | From facility models to groundwater-aware planning | 0:45 | now → next → then → goal |
| | **Total** | **7:20** | 40 s buffer |

**Backup slides** (12–21):
- model equations;
- prediction errors;
- the 36-combination matrix;
- which conclusions depend on model detail;
- **planning margins for water caps** (new);
- weather;
- **response curves** (redrawn);
- setup and limitations;
- 2 reference slides.

## Verified numbers

| Slide | Claim | Exact setting | Source |
|---|---|---|---|
| 8 | P1 0, P2 51, P3 0 of 75 plans break a limit; no no-plan cases | W0, C3 fixed; 75 NYC scenario-days | `Sim_figs/test/sweep_by_combo.csv` |
| 8 | Over capacity 12 of 24 h; error 6.6–7.4 kW vs slack 0.03–1.5 kW | P2 plan, May 15, 75% wet capacity, \$0.06 adder; dry plant 716 kW | `analysis_plots/p2_feasibility_hourly.csv` |
| 9 | Priced: regret ≤ 0.21% while daily water errors reach −37% to +26% (W1) | Same 10 days as the caps, P3–W1..3–C3 | `Sim_figs/cooling_sim_totals.csv` (+ `test/`) |
| 9 | Capped: W1 20/36 (56%, worst +53%), W2 26/37 (70%), W3 19/37 (51%); W4 36/36 | Daily cap on on-site consumption at 90/80/70/60% of uncapped use; 10 days; cold day allows only 90%, so 37 of 40 cases | `Robustness_figs/R3_budget_*.csv` |
| 10 | Tower water −61/−60/−57/−45%; 75/72/59/76 kWh/m³ | Hot-dry/hot-humid/shoulder/mild; two-plant, jobs fixed, \$0 → \$50/m³; cold unchanged | `Sim_figs/cooling_sim_frontier.csv` |
| B15 | Tower-only: 36/36 feasible; max re-pick regret 0.49% | Kept: C1 8.6%, C2 and C3 0.49%; 0.53% only with W4 | `Sim_figs/tower_only/by_combo_10days.csv` |
| B16 | Zero violations at 12.5% (W3), 20% (W2); W1 13% at 20% | Returned plans only (3–6 no-plan per model at 20%) | `Robustness_figs/R8_water_margin.csv` |

A withdrawal cap gives the same result as a consumption cap: withdrawal = 4/3 × consumption (fixed COC).

## Reviewer recommendations: what was applied

| Recommendation | Decision |
|---|---|
| Split power and water results; merge conclusions into the closing slide | Applied (reviewer deck kept as base) |
| Fewer tables; one evaluation diagram | Applied (reviewer deck) |
| Show a physical mechanism | Applied: slide 8 figure, same plan as predicted vs as the reference scores it |
| Link water caps to groundwater | Applied: slide 9 script and notes; "a first stand-in, not an aquifer model" |
| Verify 51/75 | Verified (W0, C3 fixed; no no-plan cases) |
| Verify water-cap denominators and metric | Verified: consumption cap; 37 of 40 cases; per-model counts on slide and in notes |
| Regret 0.44% vs 0.53% | Resolved: latest is 0.49% re-pick over the 36; 0.44% was pre-Nov 27; 0.53% was W4 |
| Verify 45–61% and 59–76 kWh/m³ | Verified; per-day values in notes and backup figure |
| Stale 60/85 kWh/m³ guides in figure | Figure redrawn without guides; per-day endpoint labels |
| Timing "7:30, not 7:40" | The old plan did sum to 7:40; moot now (7:20) |
| Safety margins in backup "once verified" | Added from R8a, with held-out caveat in notes |
| Confirm presenter/author line | **Open: your call with advisors** |

## Round 2 (reviewer's second assessment)

| Recommendation | Decision |
|---|---|
| Priced vs capped used different scenario sets | Fixed, not just qualified: priced regret now from the same 10 days (≤ 0.21%) |
| CPU error vs dry-cooling load error were conflated | Fixed: header "CPU benchmark error"; line names the dry-cooling load |
| Slide 8 figure too small | Larger fonts, legend "Predicted by P2" / "Reference" |
| Counts with percentages | Added: 56% (20/36), 70% (26/37), 51% (19/37) |
| Slide 9 spoken line overstated permits | Reworded: "when resource availability or permits limit extraction" |
| Intervention hidden on slide 10 | Subtitle: "Water value raised from \$0 to \$50/m³, workload fixed" |
| No scientific takeaway on slide 11 | Added: "What we learned: model detail must match the question, the decisions and the limits." |
| Margin title too strong | "Planning margins reduce water-cap violations" |
| Slide 7: same problem for all models | Added to notes |
| Skipped (no added value) | Slide 3 (already explicit), slide 4 arrows (text already says it), conceptual mechanism figure (real figure shows it), break-even price (average, not marginal) |

## Round 3 (reviewer's final pass)

| Recommendation | Decision |
|---|---|
| Confirm slide 9 controls | Confirmed in code: same days, prices, workloads, capacities, decision grid and limits; only the water term changes (\$10/m³ price → cap). Stated on the slide |
| 37% is vs the reference | Stated on the slide |
| "Level error cancels" too strong | Notes: "a water error that shifts all candidate plans alike barely changes which plan is cheapest" |
| Slide 8: IT error propagates to cooling | Line and script: "P2's IT power error becomes a ~1% under-prediction of dry-cooling load" |
| Slide 10: define withdrawal vs consumption | Added one line |
| Slide 11: say the takeaway aloud | Script now opens with it |
| Slide 4: electricity → cooling, water → wet tower | Added a top connector ("electricity also powers cooling") and a "Water supply" arrow |
| Slide 5: name datasets | SPECpower, EnergyPlus, pilot tower, USGS named |
| Slide 3: upstream water may be elsewhere | Added to script |
| Earlier summary said "P2 fits best" | Correction: P2 fits better than P1; P3 fits best (slide was already correct) |

## v4 (`JWAFS_draft_v4.pptx`, `build_v4.py`) — from the reviewer's plain-math revision

| Change | Why |
|---|---|
| Base: reviewer's math revision (tables instead of big numbers, thin flow connectors, typeset math, scenario table on slide 10) | Agrees with your comments 1–3; less "generated" look |
| Slide 7 rebuilt as a 4-step build (same slide number): Objective + Decisions → Workload → Capacity → Physics, Water cap, Evaluation | The reviewer's slide 7 was overcrowded; families with titles let the audience follow the math one block at a time |
| Symbols colored by role: decision green, input blue, constant red, computed black (legend top-right) | Same color code as the project notes; the decisions are visible at a glance |
| Notation aligned with the corrected formulation: x_Bt, c^E_t, V^con_t, λ_jt, D_j; no m on variables; M_m is the only model-specific part | The reviewer's slide used older notation (b_t, c_{e,t}, W^cons_{m,t}) |
| Backup 13 = full model (+ domains, regret) | One place for the complete formulation |
| Backup 18: two-column big numbers → small table | Same message, no "AI-style" numbers |
| Timing: slide 7 55 s, slide 6 40 s; total 7:30, 30 s buffer | Room to walk through the model |

### v4 coherence pass (results unchanged)
- Results stay as simulated ("as-run" model). Slide 7 says so: all work done by midnight, training pauses free.
- New backup 14: planned extensions with typeset equations: restart time δ with ≤ R pauses; carry-over past midnight on a 47-h horizon. Marked "not used in the results shown".
- Backup 13 retitled "optimization model as simulated"; setup/limitations backup states deadlines, midnight cut-off and free pauses.
- Slide 10 subtitle: the experiment raises the scarcity part of c_w ($0 → $50/m³ on top of tariffs), matching slide 7's objective.

## v5 (`JWAFS_draft_v5.pptx`, `build_v5.py`) — from the approved revision
| Change | Why |
|---|---|
| One equation renderer (Computer Modern), one fixed scale (~17 pt) for every equation | Same math size and font on every slide |
| Colors restored by role: decision green, input blue, constant red, fitted purple, computed black (legend on each math slide) | Decisions and inputs readable at a glance |
| Horizon written as T (and H = T + max D_j); T = 24 h stated once as the experimental value | General notation, no hard-coded 24/3.6/20 in the model |
| Slide 7: 3-step build in a ruled table (family title + meaning | equation): objective & decisions → workload & capacity → physics, water cap, evaluation | Lighter than one dense slide; constraints grouped by family |
| Slide 6: relationships typeset at the same scale; backup 12: model table (P1–P3, C1–C3, W1–W3, W0) with forms and what each captures | Models presented in a table |
| Backups 13–14 rebuilt in the same table style | Consistency |
| Figures regenerated in Arial with larger text: P2 headroom, 36-combination heatmaps, margins, weather, response curves | Match the deck font; readable when projected |

## v6 (`JWAFS_draft_v6.pptx`, `build_v6.py`, `omml.py`)
- Same content and layout as v5, but every equation is a native PowerPoint equation (Office Math), editable by double-click, with each symbol colored by role (decision green, input blue, constant red, fitted purple, computed black), Cambria Math 17 pt.
- Each equation also carries a picture fallback (the v5 render), the way PowerPoint stores equations, so Keynote, LibreOffice and PDF exporters still show it.
- Legends are editable colored text.
- To edit: open in PowerPoint, double-click an equation. To regenerate everything: `python figs/make_eqs.py && python build_v6.py` (equation content in `omml.py`).

### v6 fix pass (checked in PowerPoint's own PDF export)
- Fixed: equations missing on slide 7, P1/P2 forms incomplete, restart constraints with gaps. Cause: shared XML nodes in the equation builder were moved, not copied; each equation is now a fresh copy.
- Model table rows no longer wrap, so typeset forms stay aligned; Q̇ and V̇ dots restored; slide 7 setting note moved to the footer; unit note in plain words; extensions backup gap closed; one font size in the conclusions table.
- `JWAFS_draft_v6.pdf` is exported by PowerPoint (what the audience sees).

### v6 table borders
- Every table uses one academic style: light gray header band, dark rules at the top, under the header and at the bottom, thin light rules between rows, no vertical lines. The drawn model tables (slide 7, backups 13–14) use the same dark/light rules.
- PDF export: `tools/export_pdf.sh deck.pptx /abs/out.pdf` (PowerPoint, from a fresh copy to avoid a stale cached document).

### v6: objective with penalty weight, black delimiters, facility detail
- Objective: min Σ_t ( c^E_t P^fac_t Δt + (c^W + σ) V^con_t ), water in m³ (no /1000). c^W = $3.5/m³ water tariff per m³ consumed ($2 intake × 4/3 + $2.5 discharge × 1/3, COC 4); σ = scarcity penalty: $10/m³ baseline (13.5 total, as simulated), 0 in the cap runs, swept $0–50 for the trade-off (slide 10 now names it σ).
- Delimiters, sum signs, fraction bars and accents are pinned black (PowerPoint had inherited red from a neighboring symbol).
- Slide 4 boxes name their models: IT equipment (P), Cooling system (C, W). New backup "The simulated facility" (after the extensions backup, so backup references stay valid): electricity supply, IT equipment, cooling heat removal and heat rejection, with key values from cooling_sim.py.

## v7 (`JWAFS_draft_v7.pptx`, `build_v7.py`): zoom-in transitions
- Slide 6 is now the question only (totals, responses, decisions; 36 combinations against the reference).
- Three zoom-ins follow, all numbered 6 so no other slide or backup number changes. Same template on each: a context strip of the slide-4 chain with the active part dark; the transformation drawn with inputs (blue ovals), decisions (green ovals), the model box with its relationship, and outputs (black); then "Simpler → detailed" and "Data" rows; legend bottom right. All labels are editable PowerPoint math.
  - 6a Workload → IT power: λ_jt → scheduler (x_Bt, g_t) → u_t = u^web_t + x_Bt → P model → P^IT_t, Q^IT_t ≈ P^IT_t.
  - 6b Heat → cooling: Q^cool_t, ω_t and s_t, z_t, a_t → C model → P^cool_t, Q^rej_t; P^fac_t = P^IT_t + P^cool_t + P^other_t.
  - 6c Rejected heat → water: Q^rej_t, ω_t, a_t → W model → V^con_t; V^wd_t = COC/(COC−1) V^con_t; upstream water via facility electricity.
- Slide 7 script shortened (symbols already introduced); slides 3–5 scripts tightened. Main talk 7:40 (829 words, ~108 wpm).

## v7.1 — zoom-in redesign (8-point review)
- 6a: three pools as in pools(): CPU (u^CPU = u^web + x_Bt), training GPU (x_Gt = g_t → u^tr), inference GPU (fixed u^inf).
  Pool power P^k_t = Σ_h N_h P_h(u) (N_h constant, P_h fitted); P^IT = (1+f_net)ΣP^k; then heat Q^IT = (1+ℓ)P^IT, ℓ ≈ 5%.
  "u^GPU = u^inf + x_G" was NOT used: training and inference are separate pools in the simulator.
- 6b: wet/dry split box; wet plant (free cooling φ(z_t, T^wb), chillers P^ch = Q^ch/COP_t rated 6.1, tower fan a_t);
  dry plant (dry coil from T^db, C3 only; chillers rated 2.9). P^cool = chillers + all fans + pumps; P^other = electrical
  losses + fixed site load (verified in cooling_sim.py run()). COP_t shown as computed (weather-dependent in C2/C3).
- 6c: tower W model; makeup/blowdown (COC = 4: 1 → 1.33 withdrawn, 0.33 discharged); upstream lane (NY grid 0.24 / 36.6 L/kWh),
  marked "reported, not in the objective" (cooling_sim cost has no upstream term).
- Shape rule on every zoom: ovals = quantities (color = role), boxes = models/processes. Single legend (fitted on 6a).
- Objective written as three terms: c^E P^fac Δt + c^W V^con + σ V^con (c^W = 2.0·4/3 + 2.5·1/3 = 3.5 $/m³ evaporated).
- Slide 6: bullet list. Spoken total 830 words ≈ 7:41.

## v7.2 — steps, objective Ψ, related work (Nov 29)
- 6a: captions "web / inference: inflexible jobs", "flexible jobs" under the scheduler; P^IT ≈ P^CPU + P^tr + P^inf (no index k; pools ≠ job classes j).
  Fixed factors (+7% network/storage, +5% distribution losses) only in the footer.
- 6b: three fade-in steps: data hall (CRAH fans + CHW pumps; Q^cool ≈ Q^IT + P^hall) → wet/dry plants (split s_t; free cooling; chillers)
  → heat rejection (tower: fan a_t + condenser pump → Q^rej; air condenser → air) + P^cool = P^hall + P^ch + P^pump + P^fan.
  Verified in cooling_sim.py: all C levels have hall fans, CHW pumps, split, both chillers, condenser pump, tower fan; levels differ in COP and free cooling
  (none in C1; plate HX from C2; dry coil C3 only; tower approach chosen only in C3).
- Objective (main): Σ_t (c^E P^fac Δt + c^W V^con) + Ψ(V^con). Backup 13 keeps the as-run Ψ = σ ΣV^con. Each results slide states its objective
  (8: σ = 10; 9: priced σ = 10 vs capped σ = 0 + cap; 10: σ swept 0–50).
- Capacity written as u^CPU ≤ ū (matches 6a). Slide 7 footer: reference C3 also limits chiller capacity and condenser water (≤ 32 °C).
- Slide 5b (numbered 5): related work, inside (Radovanović 2023, Lazic 2018, Elsworth 2025 preprint) vs outside (Lei & Masanet 2022, Siddik 2021,
  Li 2025, Islam 2018); facts checked against DOIs/abstracts. Alissa et al. 2025 (Microsoft, Nature) left out: telemetry use unconfirmed.
  New backup 25: references with DOIs.
- Script trims (slides 2, 5, 8, 9, 10): spoken total 806 words ≈ 7:28.

## v7.3 — model-specific pieces, water steps, slide 5, review fixes (Nov 29)
- Purple legend renamed "model-specific" (what changes with the P/C/W level): P_h, φ_m, COP_m, W_m, ℳ_m.
- Objective: Σ(c^E P^fac Δt + c^W V^con) + Ψ(V^con, V^wd, V^up, P^peak); as run Ψ = σΣV^con (tags on slides 8–10).
  "Water lost" = consumption here (evaporation; drift not modeled), so no separate V^loss.
- 6b: COP_m(T^cd, PLR) wet / COP_m(T^db, PLR) dry; Q^rej (to tower, → 6c) and Q^air (to air, no water); level table C1–C3
  (COP inputs, free cooling, tower fan) verified in cooling_sim.py cop()/chain().
- 6c: three steps (evaporation → makeup/blowdown → upstream V^up = e^up P^fac Δt); level table W1–W3, W0 (evap()).
- 6a: level table P1–P3 (frac(): P3 own slope below 10% load, quadratic above); key line N_h, u.
- Slide 5: inside vs outside table (observe / can do / limits) + outside data table; slide 6: levels table P/C/W.
- Numbering: 5b, 6a, 6b, 6c.
- Independent review fixes: P3 "reference (0 by definition)"; WAPE defined; 75 = 5 days × 5 adders × 3 capacities;
  slide 9 title ("good enough for pricing can still break a cap"; W2 > W1 violations); 10 days = 5 synthetic + 5 NYC;
  slide 10 mechanism (59–76 kWh/m³ → +2.2–2.8 m³ withdrawn, +0.01–0.02 m³ consumed upstream); slide 11 scoped claim;
  5b claim softened ("these studies do not test…"); backup W2/W3 A(ω); makeup V^wd = V^con + V^dis; restart wording; notes m³.
  Not applied: training-as-quota (simulator uses λ_G = 20 pool-h at hour 0, D = 23: the deadline row is correct; wording clarified).
- Spoken total 822 words ≈ 7:37.

## v7.4 — second independent review, refinements only (no content removed, per author)
Applied: cooling title "Cooling uses electricity to move heat outdoors" (old title implied heat → electricity);
slide 7 states the tested objective (Ψ = σΣV priced, σ = 0 + cap) and that cooling options depend on the model; regret defined on
feasible plans; two builds instead of three; T = 24 hourly steps; slide 9 "on feasible plans" + "No simpler model reliably meets the
cap"; slide 10 resource balance (per m³ saved: on-site −1 / −1.33 m³; power plants +0.014–0.018 / +2.2–2.8 m³; net ≈ −0.98 / +0.8–1.5 m³);
slide 11 takeaway "model detail must match the decision and its resource limits"; 5b novelty claim removed ("Building on both, we ask…");
slide 5 gap wording (no absolute claim) + data roles (fit / checks / context); level tables 13 pt; slide 8 closing sentence.
Not applied (author decisions): moving zoom diagrams/literature to the appendix, removing objective tags, reducing role colors.
- v7.5: slide 7 back to three builds (optimize / limits / models + evaluation); fixed a later script override that still said only the physics changes.
- v7.6: all speaker notes rewritten in plain words (notes_final.py, applied last); no headers, timings or Q&A blocks. Q&A details stay in this plan and the appendix.
- v7.7: finer steps, one idea per click (faded preview): 6a 5 steps (workload, scheduler, pool power, IT power + heat, P levels); 6b 5 (data hall, plants, heat rejection, power totals, C levels); 6c 4 (evaporation, makeup/blowdown, upstream, W levels); slide 7 5 (minimize, choose, limits, models, water cap + evaluation). Notes one sentence per step; spoken 804 words ≈ 7:26.
- v7.8: plain-language wording pass (wording_final.py, applied last, every edit checked): simpler titles, one term for power-plant water, no internal file names or jargon in main slides, commas instead of separators in running text.
- v7.9: new result slide 9 (cooling: C1 over-predicts, no free cooling → up to 12.8% extra cost, 5 no-plan; C2 air-cooled COP ~60% too high in
  mild weather → 15/75 break the power limit; P3, W0 fixed; sweep_by_combo.csv + Robustness R4). COP written with model inputs:
  wet COP_m(ω_t, a_t, Q^ch_t), dry COP_m(T^db_t, Q^ch_t); chiller load Q^ch = (1 − φ)s Q^cool (wet), (1 − φ)(1 − s) Q^cool (dry);
  ω_t = (T^wb_t, T^db_t). Scope 2 water: V^up = Σ_k e_k g_kt P^fac Δt (as run: NY average). P4 and W4 noted in level tables;
  COC set by makeup-water quality. Slides 5 and 5b end with one bold point + one plain line. Appendix renumbered 13–26.
- v7.10: slide 7 back to the general model (horizon H = T + max D_j with carried-over work b⁰, training restart δ r_t, decision r_t);
  one "In our tests" line (Ψ = σΣV or cap; H = T, b⁰ = 0, δ = 0). New slide 7b (two steps): four plan outcomes (feasible, false feasibility,
  false infeasibility, true infeasibility; counts from the sweep) and regret (re-pick; kept similar, appendix 18). Slide 3 and slide 10
  redrawn as labeled color charts (figs/make_figs2.py; palette validated for CVD). Zoom boxes tinted per layer (power warm, cooling blue,
  water green). Outlook no longer promises facility data. Notes trimmed: 793 words ≈ 7:20.
- v7.11: slide 7b redesigned: colored 2×2 of outcomes (term + 3-word meaning) and a regret panel (equation centered, symbols defined as math); closing line corrected (true infeasibility is not a failure).
