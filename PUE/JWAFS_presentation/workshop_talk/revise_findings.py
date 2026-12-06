"""Revise the findings slides of the JWAFS workshop talk (2026-12-06). See CHANGELOG.md.

Run once on the Dec 2 deck:  python revise_findings.py JWAFS_workshop_talk.pptx
Every replacement checks the original text first, so a second run (or a different deck) stops with an error.
Numbers: SPECpower_full_suite_bundle/Sim_figs/cooling_sim_frontier.csv (P3-W0-C3, scarcity 0 vs 50) and
Reference_sensitivity/grid_sweep_temp.csv (dT 0 vs +7).
"""
import copy
import sys

from pptx import Presentation

path = sys.argv[1]
prs = Presentation(path)
DRY, TEMP = prs.slides[9], prs.slides[10]          # current slides 10 and 11


def shape(slide, name):
    return next(s for s in slide.shapes if s.name == name)


def set_para(para, old, new):
    """Replace a paragraph's text, keeping the first run's formatting."""
    assert para.text.strip() == old.strip(), f"expected {old!r}, found {para.text!r}"
    para.runs[0].text = new
    for r in para.runs[1:]:
        r._r.getparent().remove(r._r)


def set_box(slide, name, old_paras, new_paras):
    paras = shape(slide, name).text_frame.paragraphs
    assert len(paras) == len(old_paras), f"{name}: {len(paras)} paragraphs"
    for p, o, n in zip(paras, old_paras, new_paras):
        set_para(p, o, n)


def set_notes(slide, old_start, new):
    tf = slide.notes_slide.notes_text_frame
    assert tf.text.startswith(old_start), tf.text[:80]
    set_para(tf.paragraphs[0], tf.text, new)


# ---- Dry-cooling slide (becomes slide 11, Finding 3) ----
set_box(DRY, "TextBox 1", ["Finding 2: dry cooling trades on-site water for electricity"],
        ["Finding 3: dry cooling trades on-site water for electricity"])
set_box(DRY, "TextBox 3", ["10"], ["11"])
set_box(DRY, "TextBox 4",
        ["When water costs more, the schedule shifts heat from the cooling tower (wet) to air-cooled chillers (dry)."],
        ["Raising the water price from $0 to $50/m³ shifts heat from the cooling tower (wet) to air-cooled chillers (dry)."])

# Table 1: add an "Extra electricity use" column (copy of column 2) and add m³/day saved.
t = shape(DRY, "Table 5")._element.graphic.graphicData.tbl
grid = t.tblGrid
grid.insert(2, copy.deepcopy(grid[1]))
for tr in t.tr_lst:
    tr.insert(2, copy.deepcopy(tr.tc_lst[1]))
tbl = shape(DRY, "Table 5").table
for col, w in zip(tbl.columns, [2834640, 3017520, 2286000, 2834640]):
    col.width = w
rows = [  # (scenario, old reduction, new reduction, energy %, kWh/m3) -- energy and m3/day from cooling_sim_frontier.csv
    ("Hot-dry", "61%", "61% (36 m³/day)", "+5.2%", "75 kWh/m³"),
    ("Hot-humid", "60%", "60% (25 m³/day)", "+3.3%", "72 kWh/m³"),
    ("Shoulder (spring/fall)", "57%", "57% (19 m³/day)", "+2.2%", "59 kWh/m³"),
    ("Mild", "45%", "45% (10 m³/day)", "+1.6%", "76 kWh/m³"),
    ("Cold", "No change", "No change (dry side full)", "—", "—"),
]
for col, old, new in [(1, "Tower water reduction", "Tower water saved"),
                      (2, "Tower water reduction", "Extra electricity use"),
                      (3, "Extra electricity per m³ saved", "Average per m³ saved")]:
    set_para(tbl.cell(0, col).text_frame.paragraphs[0], old, new)
for i, (name, old, new, pct, kwh) in enumerate(rows, start=1):
    assert tbl.cell(i, 0).text == name and tbl.cell(i, 3).text == kwh, (tbl.cell(i, 0).text, tbl.cell(i, 3).text)
    set_para(tbl.cell(i, 1).text_frame.paragraphs[0], old, new)
    set_para(tbl.cell(i, 2).text_frame.paragraphs[0], old, pct)

set_box(DRY, "TextBox 6",
        ["Dry cooling saves water on site and costs electricity.",
         "How much water that electricity uses depends on the grid."],
        ["Dry cooling saves water on site but uses more electricity.",
         "Power plants use water too, so the net effect depends on the grid."])

# Table 2: units in the corner cell, definitions in the row labels, meaning in the Net column.
tbl2 = shape(DRY, "Table 9").table
for col, w in zip(tbl2.columns, [3044952, 2459736, 3017520, 2478023]):
    col.width = w
cells2 = [  # (row, col, old, new)
    (0, 0, "Per m³ of on-site consumption saved", "Per 1 m³ of tower water saved"),
    (0, 2, "Power plants (NY average)", "NY power plants (59–76 kWh)"),
    (1, 0, "Consumption", "Consumed (evaporated)"),
    (1, 3, "≈ −0.98 m³", "≈ −0.98 m³ (saving holds)"),
    (2, 0, "Withdrawal", "Withdrawn (from a source)"),
    (2, 1, "−1.33 m³", "−1.33 m³ (incl. discharge)"),
    (2, 3, "+0.8–1.5 m³", "+0.8–1.4 m³ (more taken)"),   # −1.333 + 0.0366 × (59–76) = +0.83 to +1.45
]
for r, c, old, new in cells2:
    set_para(tbl2.cell(r, c).text_frame.paragraphs[0], old, new)

set_box(DRY, "TextBox 10",
        ["New York’s grid: plants consume little water and withdraw much, so net withdrawal rises. India, at the regulatory limit of 3.0–3.5 L/kWh: about 0.18–0.27 m³ consumed at the plant per m³ saved on site (our arithmetic).",
         "For the project: a siting decision must count water at the facility and at the power plant, which may be in another basin."],
        ["New York’s plants consume little water but withdraw much. India, at the regulatory limit of 3.0–3.5 L/kWh: +0.18–0.27 m³ consumed at the plant per m³ saved, so the net saving falls to about 0.73–0.82 m³ (our arithmetic).",
         "For the project: a siting decision must count water at the facility and at the power plant, which may be in another basin."])
set_box(DRY, "TextBox 2",
        ["Most detailed model; facility with wet and dry cooling; synthetic days; hypothetical 2 MW site. New York averages: 36.6 L/kWh withdrawn, 0.24 L/kWh consumed. Withdrawn: taken from a source. Consumed: not returned to it."],
        ["Most detailed model; wet and dry cooling; synthetic days; hypothetical 2 MW site. Extra electricity is facility use, not cost. NY averages: 36.6 L/kWh withdrawn, 0.24 L/kWh consumed."])
set_notes(DRY, "How do you save water on site?",
          "How do you save water on site? When the water price rises from zero to 50 dollars per cubic meter, the schedule shifts heat from the cooling tower to the air-cooled chillers, until the dry side is full. That cuts tower water by 45 to 61 percent. Facility electricity use rises 1.6 to 5.2 percent, or 59 to 76 kilowatt-hours per cubic meter saved. That is an average: each extra cubic meter saved costs more electricity than the last. That electricity comes from power plants, and they use water for cooling. With New York’s grid, the plants consume little water but withdraw a lot, so net withdrawal rises. At India’s regulatory limit, the plant would consume about a fifth to a quarter of a cubic meter for each cubic meter saved on site. For the project: a siting decision must count water at the facility and at the power plant, which may be in another basin.")

# ---- Temperature slide (becomes slide 10, Finding 2) ----
set_box(TEMP, "TextBox 1", ["Temperature matters more for water than for electricity"],
        ["Finding 2: heat raises water use more than electricity"])
set_box(TEMP, "TextBox 3", ["11"], ["10"])
set_box(TEMP, "TextBox 4",
        ["One simulated day. Top: facility electricity. Bottom: water. Outdoor temperature shifted by ±3 and ±7 °C."],
        ["One simulated day, tower cooling only. Top: electricity. Bottom: water. Temperature shifted ±3 and ±7 °C."])
box8 = shape(TEMP, "TextBox 8").text_frame.paragraphs
set_para(box8[0], "For the project: Indian sites are hotter than our test days, so we expect more water per kWh there. We test that next.",
         "For the project: Indian sites are hotter than our test days, so we expect more water per kWh there; humidity changes how much. We test that next.")
set_notes(TEMP, "This shows one simulated day",
          "This shows one simulated day, with tower cooling only: facility electricity on top, water below. Shift the outdoor temperature 7 degrees warmer: electricity rises 4 percent, water rises 14 percent. Here is the mechanism. A cooling tower sheds heat in two ways: it warms the air passing through, and it evaporates water. Warm outdoor air can take up less heat by warming, so more of the heat must leave by evaporation. Warm weather also removes the hours when outdoor air alone can do the cooling, so the chillers run more. For the project: Indian sites are hotter than our test days, so we expect more water per kilowatt-hour; humidity changes how much. We test that next. The next finding shows what an operator can do about it.")

# ---- Order: temperature slide before dry-cooling slide ----
ids = prs.slides._sldIdLst
a, b = ids[9], ids[10]
ids.remove(b)
ids.insert(9, b)

prs.save(path)
print("revised", path)
