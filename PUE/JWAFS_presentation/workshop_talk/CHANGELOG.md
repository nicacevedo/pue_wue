# JWAFS workshop talk: changelog

## 2026-12-06: findings slides (old slides 10–11)

Applied by `revise_findings.py` to the deck as saved on Dec 2 (previous commit). Only slides 10–11 and their speaker notes changed.

### Order
- The temperature slide now comes first, as **Finding 2**, followed by dry cooling as **Finding 3**. The story is now: heat drives water use, then what an operator can do about it. Page numbers are swapped to match.

### Slide 10: Finding 2, heat raises water use more than electricity (was "Temperature matters more for water than for electricity")
- Title renamed to match the "Finding N" series.
- The subtitle now says "tower cooling only", so viewers don't expect dry cooling to soften the effect.
- India line: added "humidity changes how much". In our runs, the hot-humid day used less tower water than the hot-dry day (41 vs 59 m³/day).
- Speaker notes: same additions, plus a transition to Finding 3.

### Slide 11: Finding 3, dry cooling trades on-site water for electricity
- Subtitle: states the price change, "Raising the water price from $0 to $50/m³…". It was previously stated nowhere on the slide.
- Top table:
  - Added an **Extra electricity use** column (+% of facility electricity).
  - Added m³/day saved next to each % reduction.
  - Renamed the last column **Average per m³ saved**.
  - Cold row now explains its result: "No change (dry side full)".
  - Why: the % reduction mostly reflects how far each day starts above the dry-capacity limit, and kWh/m³ is an average over a rising marginal cost. The new columns show that the energy cost grows with the water saved.
- Footnote: "Extra electricity is facility use, not cost." The consumed/withdrawn definitions moved into the table's row labels.
- Red lines: "Dry cooling saves water on site but uses more electricity. / Power plants use water too, so the net effect depends on the grid."
- Bottom table:
  - The unit is in the corner cell ("Per 1 m³ of tower water saved").
  - The power-plant column shows its link to the top table (59–76 kWh).
  - The row labels define consumed and withdrawn.
  - The −1.33 m³ is explained (includes discharge).
  - The Net column says what each number means.
- **Correction:** net withdrawal changed from +0.8–1.5 m³ to **+0.8–1.4 m³** (−1.333 + 0.0366 × 59–76 kWh = +0.83 to +1.45).
- India note: now gives the net result, a saving of about 0.73–0.82 m³ per m³ (1 − 0.18–0.27).
- Speaker notes: the price range, "until the dry side is full", +1.6–5.2% electricity, and that kWh/m³ is an average.

### Numbers checked against source
| Slide value | Source | Recomputed |
|---|---|---|
| 61 / 60 / 57 / 45% reduction | `Sim_figs/cooling_sim_frontier.csv`, P3-W0-C3, scarcity 0 vs 50 | 60.9 / 60.4 / 56.6 / 44.6% |
| 36 / 25 / 19 / 10 m³/day saved | same | 36.25 / 24.92 / 18.88 / 10.23 |
| +5.2 / +3.3 / +2.2 / +1.6% electricity | same (`real_E_fac`, MWh/day) | +5.22 / +3.35 / +2.19 / +1.56% |
| 75 / 72 / 59 / 76 kWh/m³ | same; `my_docs_md/Results/offsite_accounting.md` §4 | 75.5 / 71.6 / 59.5 / 75.6 |
| "dry side full" | `cooling_sim.py:352` (`Q_dry ≤ CAPS["air"]`); tower share stops falling at scarcity 50–100 on every day | floor 0.24–0.27 |
| 0.014–0.018 / 2.2–2.8 m³ at power plants | 59–76 kWh × 0.24 / 36.6 L/kWh | 0.014–0.018 / 2.16–2.78 |
| 0.18–0.27 m³ (India) | 59–76 kWh × 3.0–3.5 L/kWh | 0.18–0.27 |
| 41.97 MWh, 47.75 m³; +4.0%, +14.2% at +7 °C | `Reference_sensitivity/grid_sweep_temp.csv`, dT 0 vs +7 | 41.97, 47.75; +3.96%, +14.19% |

Paths are relative to `PUE/SPECpower_full_suite_bundle/`.

### Layout check
PowerPoint rendering was not run. Every edited line and table cell was measured with Arial metrics against its box width and fits on one line (at most 94% of the width). Open the deck and look over slides 10–11 before presenting.
