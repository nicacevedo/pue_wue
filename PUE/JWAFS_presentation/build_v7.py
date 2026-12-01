"""Build JWAFS_draft_v7.pptx (= v6 + three zoom-in slides replacing the slide-6 table) (= v5 with native, editable PowerPoint equations; image fallback for other viewers) from the approved revision (revised_docs/latest_revision/JWAFS_draft_v4_approved.pptx).
- All equations: one renderer, Computer Modern, one fixed scale (~17 pt), colored by role; horizon written as T (and H).
- Slide 7: optimization model as a 3-step build in a table layout (family title + meaning | equation).
- Slide 6 and backup 12: models in tables with typeset forms. Backups 13-14 rebuilt in the same style.
- Figures regenerated in Arial with larger text (figs/make_figs.py).
Run:  python figs/make_figs.py && python figs/make_eqs.py && python build_v5.py"""
import copy
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); import omml

HERE = Path(__file__).resolve().parent
EQ, FIG = HERE / "figs/eq", HERE / "figs"
SCALE = 0.00425                                          # inches per equation pixel, identical for every equation
p = Presentation(HERE / "revised_docs/latest_revision/JWAFS_draft_v4_approved.pptx")
S = {i + 1: s for i, s in enumerate(p.slides)}
DARK, GRAY, RULE = RGBColor(0x1E, 0x1E, 0x1E), RGBColor(0x5F, 0x5F, 0x5F), RGBColor(0xC8, 0xC8, 0xC8)


def shp(sl, sid): return next(sh for sh in sl.shapes if sh.shape_id == sid)


def tbox(sl, x, y, w, h, txt, size=17, bold=False, color=DARK):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, side, 0)
    lines = txt.split("\n")
    for k, line in enumerate(lines):
        para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        r = para.add_run(); r.text = line
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = "Arial", Pt(size), bold, color
    return tb


def eqimg(sl, name, x, y, center_h=None):
    path = EQ / f"{name}.png"; w, h = Image.open(path).size
    W, Hh = w * SCALE, h * SCALE
    if center_h is not None: y = y + (center_h - Hh) / 2
    if name in omml.EQS: omml.math_shape(sl, name, x, y, W, Hh, path)      # editable equation (+ picture fallback)
    else: sl.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(W), Inches(Hh))
    return Hh


def legend(sl, fitted=False, y=1.03):
    """Editable colored legend (Arial), right-aligned at the slide margin."""
    items = [("decision", "2E7D32"), ("input", "1F5FA8"), ("constant", "B23A2E")] + ([("model-specific", "7B3F9E")] if fitted else []) + [("computed", "111111")]
    tb = sl.shapes.add_textbox(Inches(6.68), Inches(y), Inches(6.0), Inches(0.3)); tf = tb.text_frame
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, side, 0)
    from pptx.enum.text import PP_ALIGN
    para = tf.paragraphs[0]; para.alignment = PP_ALIGN.RIGHT
    for k, (w, col) in enumerate(items):
        rr = para.add_run(); rr.text = ("    " if k else "") + w
        rr.font.name, rr.font.size, rr.font.color.rgb = "Arial", Pt(14), RGBColor.from_string(col)


DARKRULE, LIGHTRULE = RGBColor(0x40, 0x40, 0x40), RGBColor(0xD0, 0xD0, 0xD0)


def rule(sl, y, x0=0.65, x1=12.68, strong=False):
    ln = sl.shapes.add_connector(1, Inches(x0), Inches(y), Inches(x1), Inches(y))
    ln.line.color.rgb = DARKRULE if strong else LIGHTRULE; ln.line.width = Pt(1.25 if strong else 0.5)


def clear(sl, keep=(2, 3, 4)):
    for sh in list(sl.shapes):
        if sh.shape_id not in keep: sh._element.getparent().remove(sh._element)
    tree = sl.shapes._spTree                                   # also editable equations (mc:AlternateContent)
    for ac in list(tree.iter("{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent")):
        ac.getparent().remove(ac)


def set_text(sl, sid, txt):
    tf = shp(sl, sid).text_frame
    for extra in tf.paragraphs[1:]: extra._p.getparent().remove(extra._p)
    runs = tf.paragraphs[0].runs
    for r in runs[1:]: r._r.getparent().remove(r._r)
    runs[0].text = txt


def duplicate(src):
    new = p.slides.add_slide(src.slide_layout)
    for sh in list(new.shapes): sh._element.getparent().remove(sh._element)
    for sh in src.shapes:
        if sh.shape_type != 13: new.shapes._spTree.append(copy.deepcopy(sh._element))
    return new


def replace_picture(sl, sid, path, fit="width"):
    pic = shp(sl, sid); w, h = Image.open(path).size
    old = pic._element.blipFill.blip.rEmbed
    _, rId = pic.part.get_or_add_image_part(str(path)); pic._element.blipFill.blip.rEmbed = rId
    if old != rId: pic.part.drop_rel(old)
    if fit == "width": pic.height = int(pic.width * h / w)
    else: pic.width = int(pic.height * w / h)
    return pic


def table_rows(sl, rows, y0, label_w=2.15, x_eq=2.95, pad=0.13, label_size=17, marks=None):
    """rows: (title, meaning, [eq names or ('text', str, size)]). Draws a ruled two-column table; returns bottom y."""
    y = y0
    for title, meaning, items in rows:
        hs = []
        for it in items:
            if isinstance(it, tuple): hs.append(0.36 if it[2] >= 15 else 0.28)
            else: hs.append(Image.open(EQ / f"{it}.png").size[1] * SCALE)
        h_eq = sum(hs) + 0.08 * (len(hs) - 1)
        h_lab = 0.32 + (0.24 if meaning else 0)
        h = max(h_eq, h_lab)
        tbox(sl, 0.65, y + pad + (h - h_lab) / 2, label_w, 0.3, title, label_size, bold=True)
        if meaning: tbox(sl, 0.65, y + pad + (h - h_lab) / 2 + 0.32, label_w, 0.25, meaning, 12, color=GRAY)
        yy = y + pad + (h - h_eq) / 2
        for it, hh in zip(items, hs):
            if isinstance(it, tuple): tbox(sl, x_eq, yy, 12.68 - x_eq, hh, it[1], it[2], color=GRAY if it[2] < 15 else DARK)
            else: eqimg(sl, it, x_eq, yy)
            yy += hh + 0.08
        y += h + 2 * pad
        rule(sl, y, strong=(title == rows[-1][0]))
        if marks is not None: marks.append(y)
    return y


# ================= slide 7: optimization model, 3-step build =================
ROWS7 = [
    ("Objective", "cost plus water penalty", ["objective_H", ("text", "electricity and water bills (cᵂ = $3.5/m³) plus a penalty Ψ on water use or peak power", 13),
                                               ("text", "In our tests: Ψ = σ ΣVᶜᵒⁿ (priced water) or σ = 0 with a daily cap; H = T (all work done by midnight), b⁰ = 0, δ = 0", 13)]),
    ("Decisions", "hourly (green)", ["decisions_H", ("text", "batch work, training on or off, restart, wet share, free cooling, tower approach (options depend on the cooling model)", 13)]),
    ("Workload", "after arrival, before deadline", ["ext_c1", "wk_restart", ("text", "B = CPU batch, due within 12 h; G = GPU training, 20 pool-hours a day", 13),
                                               ("text", "H = T + maxⱼ Dⱼ lets late jobs finish the next day; b⁰ = work carried over; δ = restart time", 13)]),
    ("Capacity", "equipment limits", ["capacity_s"]),
    ("Physics", "m = P, C, W levels", ["physics_s"]),
    ("Water cap", "separate experiment", ["watercap_s"]),
]
STAGES = [1, 2, 3, 5, 6]       # rows in focus per click: minimize / choose / limits / models / water cap + evaluation
b1, b2 = S[7], S[8]
for sl in (b1, b2): clear(sl)
builds = [b1, b2] + [duplicate(b1) for _ in range(3)]
b3 = builds[-1]
B7_MARKS = []
for sl, n in zip(builds, STAGES):
    rule(sl, 1.30, strong=True)
    marks = []; bottom = table_rows(sl, ROWS7, 1.30, pad=0.02, marks=marks); B7_MARKS.append(marks)
    legend(sl, fitted=True, y=0.98)
for _b in builds: set_text(_b, 3, "Δt = 1 h, T = 24 h. The reference also limits chiller capacity and condenser water (≤ 32 °C). As simulated: backup 14; extensions: backup 15.")
NOTES7 = ("55 s — SPOKEN SCRIPT\n"
          "Every model solves the same hourly problem: minimize the day's electricity and water bills plus a water penalty. The decisions, in "
          "green, are when batch work and GPU training run, the wet/dry split, free cooling and the tower approach. [click] Work cannot run before "
          "it arrives and must finish by its deadline, within CPU, power and cooling capacity. [click] Each model maps decisions and weather to power, heat "
          "and water; only this mapping, and which cooling options exist, change between models. A daily water cap is a separate experiment. Then "
          "the detailed reference re-scores every plan.\n\n")
ref7 = b1.notes_slide.notes_text_frame.text.split("REFERENCE / Q&A ONLY (not spoken):", 1)
b1.notes_slide.notes_text_frame.text = NOTES7 + "REFERENCE / Q&A ONLY (not spoken):\n" + (
    "Δt = 1 h; P in kW; V^con in m³ consumed per hour; c^E in $/kWh. c^W = $3.5/m³ ($2 intake × 4/3 + $2.5 discharge × 1/3 per m³ "
    "consumed, COC 4). Ψ(V^con) = water penalty on the hourly consumption vector: a scarcity value, a water-accounting weight, or a "
    "time-varying scarcity index all fit here. As run: Ψ = σ Σ_t V^con_t with σ = $10/m³ (slides 8–9 priced), σ = 0 plus a daily cap "
    "(slide 9 capped), σ swept $0–50/m³ (slide 10); each results slide states its objective. Admissible controls Z_m, A_m "
    "depend on the cooling model. Discrete dynamic programming: optimal over the discretized choices. Backup 13: full model; backup 14: planned extensions.")
for k, sl in enumerate(builds[1:], 2):
    sl.notes_slide.notes_text_frame.text = f"Build step {k} of 3 (same slide 7). Script on step 1."

# ================= slide 6: relationships typeset in the table =================
s = S[6]
for sid in (9, 10, 11): shp(s, sid)._element.getparent().remove(shp(s, sid)._element)
tf6 = next(sh for sh in s.shapes if sh.has_table); t6 = tf6.table
for c, w in zip(t6.columns, (1.75, 3.95, 2.20, 4.10)): c.width = Inches(w)
y = tf6.top / 914400 + t6.rows[0].height / 914400
for r, name in zip(range(1, 4), ("rel_P", "rel_C", "rel_W")):
    h = t6.rows[r].height / 914400
    eqimg(s, name, 0.65 + 1.75 + 0.1, y, center_h=h); y += h

# ================= backup 12: models in a table =================
s = S[13]; clear(s)
set_text(s, 2, "Backup: model families")
legend(s, fitted=True)
src = next(sh for sh in S[11].shapes if sh.has_table)          # slide 10 table style
el = copy.deepcopy(src._element); s.shapes._spTree.append(el)
tf = next(sh for sh in s.shapes if sh._element is el); tbl = tf.table
MODELS = [("Model", "Form", "What it captures"),
          ("P1", "P1", "linear in load"), ("P2", "P2", "adds curvature"),
          ("P3", "P3", "piecewise (kink at 10% load); reference"),
          ("C1", "C1", "constant efficiency; no free cooling"), ("C2", "C2", "wet-bulb efficiency; free cooling"),
          ("C3", "EnergyPlus chiller curves + tower model", "staging, part load, fans; reference"),
          ("W1", "W1", "heat only (USGS fit)"), ("W2", "W2", "+ weather intercept"), ("W3", "W3", "weather × heat"),
          ("W0", "Braun ε-NTU cooling-tower evaporation", "tower physics; reference")]
while len(tbl.rows) < len(MODELS): tbl._tbl.append(copy.deepcopy(tbl._tbl.tr_lst[-1]))
for c, w in zip(tbl.columns, (1.0, 7.15, 3.85)): c.width = Inches(w)
tf.left, tf.top = Inches(0.65), Inches(1.40)
RH = 0.43
for r, row in enumerate(MODELS):
    tbl.rows[r].height = Inches(RH)
    for c, txt in enumerate(row):
        cell = tbl.cell(r, c).text_frame
        for extra in cell.paragraphs[1:]: extra._p.getparent().remove(extra._p)
        runs = cell.paragraphs[0].runs
        for x in runs[1:]: x._r.getparent().remove(x._r)
        is_eq = c == 1 and r > 0 and (EQ / f"{txt}.png").exists()
        (runs[0] if runs else cell.paragraphs[0].add_run()).text = "" if is_eq else txt
        for run in cell.paragraphs[0].runs: run.font.size = Pt(15 if r else 16); run.font.name = "Arial"
        tbl.cell(r, c).vertical_anchor = MSO_ANCHOR.MIDDLE
        tbl.cell(r, c).margin_top = tbl.cell(r, c).margin_bottom = Inches(0.02)
for r, row in enumerate(MODELS):
    if r and (EQ / f"{row[1]}.png").exists(): eqimg(s, row[1], 0.65 + 1.0 + 0.1, 1.40 + RH * r, center_h=RH)
yb = 1.40 + RH * len(MODELS) + 0.18
eqimg(s, "balances", 0.75, yb)
tbox(s, 4.6, yb + 0.04, 8.0, 0.3, "heat carried by water; tower makeup = evaporation + blowdown (drift not modeled)", 13, color=GRAY)
set_text(s, 3, "Pₕ(u) = Pₕᵐᵃˣ p(u). P fits: SPECpower, GPU benchmark; W fits: USGS. P4 (activity data) and W4 (pilot tower) are outside the 36. Project Summary, App. A.")

# ================= backup 13: model as simulated =================
s = S[14]; clear(s)
legend(s, fitted=True)
rule(s, 1.38, strong=True)
table_rows(s, [("Objective", "Ψ = σ ΣV", ["objective_sim_s"]), ("Workload", "", ["workload_s"]), ("Capacity", "", ["capacity_s"]),
               ("Physics", "", ["physics_s"]), ("Water cap", "R3/R8 only", ["watercap_s"]), ("Domains", "", ["domains_s"]),
               ("Regret", "feasible plans", ["regret_s"])], 1.38, pad=0.07)
tbox(s, 0.65, 6.66, 12.0, 0.3, "T = 24 hourly steps, Δt = 1 h; work in fleet-load-hours (CPU) and pool-hours (GPU); power and heat in kW; water in m³; cᴱ in $/kWh; cᵂ, σ in $/m³.", 12, color=GRAY)

# ================= backup 14: planned extensions =================
s = S[15]; clear(s)
legend(s)
rule(s, 1.38, strong=True)
table_rows(s, [("Restart cost", "each pause costs δ h", ["ext_r1", "ext_r2"]),
               ("Carry-over", "no midnight cut-off", ["ext_c1", "ext_c2",
                ("text", "Keep the first T hours; unfinished work carries to the next day with its original deadline (earliest deadline first).", 13)])],
           1.38, pad=0.14)
tbox(s, 0.65, 4.95, 12.0, 0.7, "Why it matters: the results shown finish everything by t = T and treat pauses as free, so late-arriving batch "
     "gets a shorter window and training flexibility is optimistic.", 16)

# ================= figures: Arial, larger text =================
def pic_id(sl): return next(sh for sh in sl.shapes if sh.shape_type == 13).shape_id
replace_picture(S[9], pic_id(S[9]), FIG / "p2_headroom.png")
replace_picture(S[17], pic_id(S[17]), FIG / "combos.png")
replace_picture(S[19], pic_id(S[19]), FIG / "water_margins.png")
replace_picture(S[20], pic_id(S[20]), FIG / "weather.png", fit="height")
replace_picture(S[21], pic_id(S[21]), FIG / "response_curves.png")

# backup "which conclusions depend on model detail?": one font size in the table
tq = next(sh for sh in S[18].shapes if getattr(sh, "has_table", False) and sh.has_table).table
for ri, row in enumerate(tq.rows):
    for c in row.cells:
        for para in c.text_frame.paragraphs:
            for rr in para.runs: rr.font.size = Pt(16 if ri == 0 else 15)

# slide 11: a little air between the takeaway and the table
t11 = next(sh for sh in S[12].shapes if getattr(sh, "has_table", False) and sh.has_table); t11.top = t11.top + Inches(0.12)
for sid in (7, 8): shp(S[12], sid).top = shp(S[12], sid).top + Inches(0.18)

# slide 4: name the model behind each part (links to slide 6)
for sid, t in ((9, "IT equipment (P)"), (12, "Cooling system (C, W)")): set_text(S[4], sid, t)
tf4 = S[4].notes_slide.notes_text_frame
tf4.text = tf4.text + " Model mapping: IT equipment → P (load to IT power); cooling system → C (heat to cooling power and rejected heat) and W (rejected heat to water). Details of the simulated facility: backup."
# slide 10: same name as in the objective
set_text(S[11], 5, "Scarcity penalty σ raised from $0 to $50/m³ (plus tariffs); workload fixed.")

# new backup: the simulated facility (after "model families")
fac = duplicate(S[13]); clear(fac)
set_text(fac, 2, "Backup: the simulated facility")
set_text(fac, 3, "cooling_sim.py (Nov 27). Hypothetical ~2 MW site; values are modeling assumptions, not a real facility.")
srcT = next(sh for sh in S[11].shapes if sh.has_table)
el = copy.deepcopy(srcT._element); fac.shapes._spTree.append(el)
ft = next(sh for sh in fac.shapes if sh._element is el); tb = ft.table
FAC = [("Part", "In the model", "Key values"),
       ("Electricity supply", "Grid → transformers → UPS → PDU; fixed site load", "Losses: PDU 2%, UPS 3%, transformers 1.5%; fixed load 30 kW; power limit 2,550 kW"),
       ("IT equipment", "CPU servers (web + batch); GPU inference pool; GPU training pool; network and storage", "CPU: 900 Intel, 900 AMD, 150 Ampere; inference: 2,048 GPUs; training: 1,536 GPUs; IT peak 2,013 kW"),
       ("Cooling: heat removal", "Hall fans; chilled-water loop; chillers (4 per plant, ≥ 25% part load)", "Chilled water 12 °C supply, 6 K rise; capacity 1.2 × peak heat"),
       ("Cooling: heat rejection", "Wet plant: tower + plate-HX free cooling. Dry plant: air-cooled chillers + dry free-cooling coil", "50/50 wet/dry (tower-only runs: all wet); condenser water 18–32 °C; cycles of concentration 4")]
while len(tb.rows) > len(FAC): tb._tbl.remove(tb._tbl.tr_lst[-1])
for c, w in zip(tb.columns, (2.35, 4.85, 4.8)): c.width = Inches(w)
ft.left, ft.top = Inches(0.65), Inches(1.45)
for r, row in enumerate(FAC):
    for c, txt in enumerate(row):
        cell = tb.cell(r, c).text_frame
        for extra in cell.paragraphs[1:]: extra._p.getparent().remove(extra._p)
        runs = cell.paragraphs[0].runs
        for x in runs[1:]: x._r.getparent().remove(x._r)
        (runs[0] if runs else cell.paragraphs[0].add_run()).text = txt
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(18 if r == 0 else 16); run.font.bold = (r == 0 or c == 0)
fac.notes_slide.notes_text_frame.text = ("Backup only. IT → P models; cooling → C models (chillers, free cooling, fans, pumps); heat rejection → W models "
    "(tower evaporation). GPU node power = 1.5 × GPU power (host CPUs, memory, NICs, fans); network and storage add 7% of IT power.")

# ================= slide 6 (question) + zoom-ins 6a-6c =================
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn as _qn
from lxml import etree as _et2
BLUE, GREEN, INK, MID = RGBColor(0x1F, 0x5F, 0xA8), RGBColor(0x2E, 0x7D, 0x32), RGBColor(0x1E, 0x1E, 0x1E), RGBColor(0x6D, 0x6D, 0x6D)

def ctext(sl, cx, y, w, txt, size=12, color=GRAY, bold=False):
    tb = tbox(sl, cx - w / 2, y, w, 0.3, txt, size, bold=bold, color=color)
    for para in tb.text_frame.paragraphs: para.alignment = PP_ALIGN.CENTER
    return tb

ZTINT = None   # (fill, line) for model/process boxes on the current zoom slide
def node(sl, kind, cx, cy, w, h, eq=None, caption=None, cap_below=True):
    shape = MSO_SHAPE.OVAL if kind in ("input", "decision", "output") else MSO_SHAPE.ROUNDED_RECTANGLE
    sh = sl.shapes.add_shape(shape, Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor(0xF7, 0xF7, 0xF7) if kind == "model" else RGBColor(0xFF, 0xFF, 0xFF)
    sh.line.color.rgb = {"input": BLUE, "decision": GREEN, "output": INK, "computed": INK, "model": INK}[kind]
    if ZTINT and kind in ("model", "computed"):
        if kind == "model": sh.fill.fore_color.rgb = RGBColor.from_string(ZTINT[0])
        sh.line.color.rgb = RGBColor.from_string(ZTINT[1])
    sh.line.width = Pt(1.75); sh.shadow.inherit = False
    if sh.has_text_frame: sh.text_frame.text = ""
    if eq:
        w_, h_ = (v * SCALE for v in Image.open(EQ / f"{eq}.png").size)
        eqimg(sl, eq, cx - w_ / 2, cy - h_ / 2)
    if caption:
        ctext(sl, cx, (cy + h / 2 + 0.05) if cap_below else (cy - h / 2 - 0.32), max(w + 0.8, 2.0), caption)
    return sh

def model_box(sl, x, y, w, h, title, eq):
    node(sl, "model", x + w / 2, y + h / 2, w, h)
    ctext(sl, x + w / 2, y + 0.12, w - 0.2, title, 15, color=INK, bold=True)
    w_, h_ = (v * SCALE for v in Image.open(EQ / f"{eq}.png").size)
    eqimg(sl, eq, x + (w - w_) / 2, y + h / 2 - 0.05)

def arrow(sl, pts):
    for (x1, y1), (x2, y2), last in zip(pts[:-1], pts[1:], [False] * (len(pts) - 2) + [True]):
        c = sl.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = MID; c.line.width = Pt(1.5)
        if last:
            ln = c.line._get_or_add_ln(); te = _et2.SubElement(ln, _qn("a:tailEnd")); te.set("type", "triangle")

STRIP = ["Workload", "Scheduler", "IT equipment", "Cooling", "Heat rejection & water"]
def strip(sl, active):
    x, w, g = 0.65, 2.25, 0.18
    for i, lab in enumerate(STRIP):
        sh = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.12), Inches(w), Inches(0.38))
        on = i in active
        sh.fill.solid(); sh.fill.fore_color.rgb = INK if on else RGBColor(0xEE, 0xEE, 0xEE)
        sh.line.fill.background(); sh.shadow.inherit = False
        tf = sh.text_frame; tf.text = lab
        for side in ("margin_top", "margin_bottom"): setattr(tf, side, 0)
        r0 = tf.paragraphs[0].runs[0]; r0.font.size = Pt(13); r0.font.name = "Arial"; r0.font.bold = on
        r0.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if on else RGBColor(0x8A, 0x8A, 0x8A)
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        if i < len(STRIP) - 1: arrow(sl, [(x + w + 0.02, 1.31), (x + w + g - 0.02, 1.31)])
        x += w + g

def bottom(sl, simple, data):
    rule(sl, 5.55, strong=True)
    tbox(sl, 0.65, 5.68, 2.3, 0.3, "Simpler → detailed", 15, bold=True); tbox(sl, 2.95, 5.68, 9.7, 0.3, simple, 15)
    tbox(sl, 0.65, 6.08, 2.3, 0.3, "Data", 15, bold=True); tbox(sl, 2.95, 6.08, 9.7, 0.3, data, 15)
    rule(sl, 6.48)

def model_table(sl, header, rows, widths, y0=5.22, size=13, row_h=0.27):
    """Compact booktabs table: what changes between model levels (replaces the 'Simpler -> detailed' row)."""
    t = sl.shapes.add_table(1 + len(rows), len(header), Inches(0.65), Inches(y0), Inches(sum(widths)), Inches(row_h * (1 + len(rows)))).table
    for c, w in enumerate(widths): t.columns[c].width = Inches(w)
    for r_, row in enumerate([header] + rows):
        t.rows[r_].height = Inches(row_h)
        for c, txt in enumerate(row):
            cell = t.cell(r_, c); cell.text = ""; tf = cell.text_frame; tf.word_wrap = True
            rr = tf.paragraphs[0].add_run(); rr.text = txt; rr.font.size = Pt(size); rr.font.name = "Arial"
            rr.font.bold = (r_ == 0 or c == 0); rr.font.color.rgb = DARK
            cell.margin_left = cell.margin_right = Inches(0.06); cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return t   # booktabs applied by the global pass below

def zoom_slide(title, footer, notes, fitted=False):
    z = duplicate(S[6]); clear(z); set_text(z, 2, title); set_text(z, 3, footer)
    legend(z, fitted=fitted, y=6.6); z.notes_slide.notes_text_frame.text = notes
    return z

# slide 6: the question only (its table moves into the zoom-ins)
s6 = S[6]; clear(s6)
tbox(s6, 0.65, 1.55, 12.0, 0.5, "Which details must a model keep to get the decision right?", 24, bold=True)
tb6 = s6.shapes.add_textbox(Inches(0.9), Inches(2.4), Inches(11.6), Inches(2.0)); tf6 = tb6.text_frame; tf6.word_wrap = True
for k, (h, t) in enumerate([("Totals", "does it predict daily electricity and water?"),
                            ("Responses", "does it change correctly when load, weather or prices change?"),
                            ("Decisions", "do its plans stay feasible and cheap under the detailed reference?")]):
    para = tf6.paragraphs[0] if k == 0 else tf6.add_paragraph(); para.space_after = Pt(12)
    pPr = para._p.get_or_add_pPr(); pPr.set("marL", str(int(Inches(0.35)))); pPr.set("indent", str(-int(Inches(0.35))))
    bu = _et2.SubElement(pPr, _qn("a:buChar")); bu.set("char", "•")
    for txt_, b_ in ((h + ": ", True), (t, False)):
        rr = para.add_run(); rr.text = txt_; rr.font.size = Pt(22); rr.font.bold = b_; rr.font.name = "Arial"; rr.font.color.rgb = DARK
lv = s6.shapes.add_table(4, 2, Inches(0.65), Inches(4.35), Inches(12.0), Inches(1.16)).table
lv.columns[0].width, lv.columns[1].width = Inches(2.3), Inches(9.7)
for r_, (a_, b_) in enumerate([("Layer", "Levels of detail: simpler → reference (most detailed)"),
                               ("IT power", "P1 linear · P2 quadratic · P3 piecewise (reference)"),
                               ("Cooling", "C1 constant efficiency · C2 weather-dependent + free cooling · C3 equipment curves (reference)"),
                               ("Water", "W1 heat only · W2 + weather · W3 heat × weather · W0 tower physics (reference)")]):
    lv.rows[r_].height = Inches(0.29)
    for c_, txt_ in enumerate((a_, b_)):
        cell = lv.cell(r_, c_); cell.text = ""; rr = cell.text_frame.paragraphs[0].add_run(); rr.text = txt_
        rr.font.size = Pt(15); rr.font.name = "Arial"; rr.font.bold = (r_ == 0 or c_ == 0); rr.font.color.rgb = DARK
        cell.margin_top = cell.margin_bottom = Inches(0.03); cell.vertical_anchor = MSO_ANCHOR.MIDDLE
tbox(s6, 0.65, 5.7, 12.0, 0.6, "3 × 3 × 4 = 36 combinations, each judged against the reference P3–W0–C3 (simulated). The results focus on "
     "decisions; prediction errors (totals) are in backup 16.", 15, color=GRAY)
s6.notes_slide.notes_text_frame.text = ("20 s — SPOKEN SCRIPT\nHow much of this detail does a model need? We judge each model on its totals, its response to changing load, weather or prices, "
    "and whether its plans stay feasible and cheap. Let us zoom into each transformation.\n\nREFERENCE / Q&A ONLY (not spoken):\nP1–P3 × C1–C3 × W0–W3 = 36. "
    "P4 and W4 are outside the 36. The reference is simulated, not measured.")

def shape_legend(sl):
    tbox(sl, 0.65, 6.62, 7.0, 0.3, "Ovals: quantities (color = role)   ·   Boxes: models and processes", 13, color=GRAY)

def text_in(sl, cx, y, w, txt, size=12, color=GRAY):
    return ctext(sl, cx, y, w, txt, size, color=color)

# 6a: workload -> pool utilization -> pool power -> IT power -> heat; three steps (workload, scheduler, IT equipment)
Z1_SCRIPT = {1: "Three hardware pools. Batch and training jobs are flexible; web and inference jobs must run when they arrive.",
             2: "The scheduler sets the hourly batch work and switches training on or off.",
             3: "Each pool's power is its devices times a fitted curve; together they give IT power, which becomes heat."}
Z1_REF = ("P_h(u) = P^max_h p_h(u) for CPUs; GPUs × 1.5 for host CPUs, memory, NICs, fans. Training: full power when on, idle power when off. "
          "Training never runs on the inference GPUs (separate pools). Fixed factors in every model (footer): network and storage +7% of IT power; "
          "heat = IT power + about 5% power-distribution losses (PDU 2%, UPS 3%).")
def fade(sl, x0, y0, x1, y1):
    """Semi-transparent white cover: shows the steps not yet discussed as a faint preview."""
    sh = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x0), Inches(y0), Inches(x1 - x0), Inches(y1 - y0))
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF); sh.line.fill.background(); sh.shadow.inherit = False
    _et2.SubElement(sh._element.find(".//" + _qn("a:srgbClr")), _qn("a:alpha")).set("val", "80000")
def fade_in(sl):
    tr = _et2.Element(_qn("p:transition")); tr.set("spd", "med"); _et2.SubElement(tr, _qn("p:fade"))
    sl._element.insert(list(sl._element).index(sl._element.find(_qn("p:clrMapOvr"))) + 1, tr)
def make_z1(stage):
    global ZTINT; ZTINT = ("F7F3EC", "6E5F45")
    z1 = zoom_slide("Scheduling sets the load; IT power becomes heat",
                    "Data: SPECpower (CPU servers), GPU power benchmark. Every model adds fixed factors: +7% network and storage; heat +5% "
                    "power-distribution losses. Project Summary §2.",
                    f"7 s — SPOKEN SCRIPT\n{Z1_SCRIPT.get(stage, '')}\n\nREFERENCE / Q&A ONLY (not spoken):\n{Z1_REF}", fitted=True)
    strip(z1, [min(stage, 3) - 1]); shape_legend(z1)
    RY = {"CPU": 2.3, "tr": 3.4, "inf": 4.5}
    for lab, y in (("CPU", RY["CPU"]), ("Training GPU", RY["tr"]), ("Inference GPU", RY["inf"])):
        tbox(z1, 0.25, y - 0.52, 1.7, 0.25, lab, 12, bold=True, color=INK)
    node(z1, "input", 1.15, RY["CPU"], 0.95, 0.5, "n_lamB"); node(z1, "input", 1.15, RY["tr"], 0.95, 0.5, "n_lamG")
    text_in(z1, 1.15, RY["CPU"] + 0.27, 1.6, "batch arrives", 11); text_in(z1, 1.15, RY["tr"] + 0.27, 1.6, "training queued", 11)
    node(z1, "computed", 2.85, 2.85, 1.5, 1.75); ctext(z1, 2.85, 1.66, 1.5, "Scheduler", 14, color=INK, bold=True)
    text_in(z1, 2.85, 3.76, 1.8, "flexible jobs", 11)
    node(z1, "decision", 2.85, RY["CPU"], 1.05, 0.48, "n_x"); node(z1, "decision", 2.85, RY["tr"], 1.25, 0.48, "n_xG")
    arrow(z1, [(1.63, RY["CPU"]), (2.08, RY["CPU"])]); arrow(z1, [(1.63, RY["tr"]), (2.08, RY["tr"])])
    plus = z1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(4.0), Inches(RY["CPU"] - 0.17), Inches(0.34), Inches(0.34))
    plus.fill.solid(); plus.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF); plus.line.color.rgb = MID; plus.shadow.inherit = False
    plus.text_frame.text = "+"; plus.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(plus.text_frame, side, 0)
    plus.text_frame.paragraphs[0].runs[0].font.size = Pt(14); plus.text_frame.paragraphs[0].runs[0].font.color.rgb = INK
    node(z1, "input", 4.17, 1.78, 0.9, 0.42, "n_uweb"); text_in(z1, 5.35, 1.66, 1.7, "web: inflexible jobs", 11)
    arrow(z1, [(4.17, 2.0), (4.17, RY["CPU"] - 0.18)]); arrow(z1, [(3.6, RY["CPU"]), (3.99, RY["CPU"])])
    node(z1, "output", 5.15, RY["CPU"], 0.9, 0.5, "n_uCPU"); arrow(z1, [(4.35, RY["CPU"]), (4.69, RY["CPU"])])
    node(z1, "output", 5.15, RY["tr"], 0.9, 0.5, "n_utr"); arrow(z1, [(3.48, RY["tr"]), (4.69, RY["tr"])])
    node(z1, "input", 4.17, RY["inf"], 0.9, 0.5, "n_uinf"); text_in(z1, 4.17, RY["inf"] + 0.27, 1.9, "inference: inflexible jobs", 11)
    for key, eqn, dev in (("CPU", "n_PCPU", "Intel · AMD · Ampere servers"), ("tr", "n_Ptr", "A100 · MI210"), ("inf", "n_Pinf", "L4 · L40 · 4070 · GPU06")):
        y = RY[key]; node(z1, "model", 7.45, y, 3.15, 0.82, eqn); text_in(z1, 7.45, y + 0.43, 3.0, dev, 11)
    arrow(z1, [(5.61, RY["CPU"]), (5.86, RY["CPU"])]); arrow(z1, [(5.61, RY["tr"]), (5.86, RY["tr"])]); arrow(z1, [(4.63, RY["inf"]), (5.86, RY["inf"])])
    node(z1, "output", 10.85, 3.1, 1.15, 0.55, "n_PIT")
    w_, h_ = (v * SCALE for v in Image.open(EQ / "n_PIT4.png").size); eqimg(z1, "n_PIT4", 11.0 - w_ * 0.6, 1.95)
    for key in ("CPU", "tr", "inf"): arrow(z1, [(9.04, RY[key]), (10.26, 3.1)])
    arrow(z1, [(10.85, 3.39), (10.85, 3.92)])
    node(z1, "output", 10.85, 4.25, 1.7, 0.6, "n_QIT3"); text_in(z1, 10.85, 4.58, 3.0, "nearly all IT electricity becomes heat", 11)
    tbox(z1, 0.25, 4.88, 2.9, 0.28, "Nₕ: devices of type h; u: utilization", 11, color=GRAY)
    model_table(z1, ["Level", "Per-device power curve Pₕ(u)  (model-specific)"],
                [["P1", "linear in utilization u"], ["P2", "quadratic in u"],
                 ["P3 (reference)", "piecewise: own slope below 10% load, quadratic above"],
                 ["P4 (not in the 36)", "adds measured GPU activity"]], [2.2, 9.83], y0=5.22, row_h=0.25)
    if stage == 1:
        fade(z1, 1.85, 1.55, 3.65, 3.9); fade(z1, 3.65, 2.03, 5.72, 3.9); fade(z1, 5.72, 1.87, 12.7, 5.22); fade(z1, 6.3, 1.55, 12.7, 1.87)
    elif stage == 2:
        fade(z1, 5.72, 1.87, 12.7, 5.22); fade(z1, 6.3, 1.55, 12.7, 1.87)
    elif stage == 3:
        fade(z1, 9.1, 1.55, 12.75, 5.22)                        # IT power and heat come next
    if stage < 5: fade(z1, 0.6, 5.2, 12.75, 6.5)              # model levels come last
    if stage > 1: fade_in(z1)
    return z1
z1s = [make_z1(k) for k in (1, 2, 3, 4, 5)]

# 6b: IT heat -> data hall -> wet / dry plants -> heat rejection; three steps
Z2_SCRIPT = {1: "IT heat goes to the data-hall air handlers; their fans and chilled-water pumps add a little heat.",
             2: "The plant splits that heat between wet and dry sides. Each free-cools when the weather allows; otherwise chillers run, "
                "and their efficiency depends on temperature and load.",
             3: "The wet side rejects heat through the cooling tower, which uses water; the dry side rejects it to the air. All this equipment adds to facility power."}
Z2_REF = ("In every C level: hall fans, chilled-water pumps, wet/dry split, both chillers, condenser pump, tower fan. Purple = what changes with the "
          "C level (table). COP: C1 rated constant (6.1 wet, 2.9 air-cooled); C2 Carnot-scaled from the condensing temperature (wet: wet-bulb + 4 K "
          "approach + range; dry: dry-bulb + 12 K); C3 EnergyPlus curves of condenser temperature and part-load ratio (PLR), least-power staging of "
          "4 chillers, temperature-dependent capacity. T^cd = water from the tower to the chiller. Free cooling: none in C1; plate heat exchanger from C2 "
          "(z_t on/off; full below 6.5 °C wet-bulb, none above 12.5 °C in C2); dry coil in C3 only, automatic. Tower fan: ∝ Q^rej in C1/C2, cubic "
          "in airflow in C3; approach a_t chosen only in C3 (4 K otherwise). Q^rej = wet-plant heat + wet chiller power + condenser pump work. "
          "Q^air = dry-plant heat + dry chiller power (+ dry-coil fans): leaves as warm air, no water, so it has no downstream model. "
          "C3 adds a 32 °C condenser-water limit. P^other = PDU, UPS and transformer losses + fixed site load.")
def box_lines(sl, x, y, title, lines, eq_after=None, lab_w=1.25):
    tbox(sl, x, y, 3.0, 0.3, title, 14, bold=True, color=INK)
    if eq_after: eqimg(sl, eq_after, x + 1.25, y - 0.02)
    for k, ln in enumerate(lines):
        if isinstance(ln, tuple):
            lab, eqn, note = ln; yy = y + 0.42 + 0.42 * k; lw = lab_w if lab != "Chiller" else 0.75
            tbox(sl, x, yy + 0.04, lw, 0.3, lab, 13, color=INK)
            xx = x + lw
            if eqn: eqimg(sl, eqn, xx, yy); xx += Image.open(EQ / f"{eqn}.png").size[0] * SCALE * 1.2 + 0.1
            if note: tbox(sl, xx, yy + 0.06, 2.5, 0.3, note, 11, color=GRAY)
        else:
            tbox(sl, x, y + 0.36 + 0.27 * k, 2.6, 0.3, ln, 12, color=GRAY)
def make_z2(stage):
    global ZTINT; ZTINT = ("EEF3FA", "3E5878")
    z2 = zoom_slide("Cooling uses electricity to move heat outdoors",
                    "Data: EnergyPlus chiller curves (manufacturer, ASHRAE 90.1); AHRI rated COPs; Braun tower model. Other power: electrical losses + fixed site load.",
                    f"{(6, 10, 8, 6, 6)[stage - 1]} s — SPOKEN SCRIPT\n{Z2_SCRIPT.get(stage, '')}\n\nREFERENCE / Q&A ONLY (not spoken):\n{Z2_REF}", fitted=True)
    strip(z2, [3]); shape_legend(z2)
    Y1, Y2, YM = 2.46, 4.1, 3.28
    def plant3(y_top, title, rows, h=1.36):
        node(z2, "model", 7.25, y_top + h / 2, 5.0, h); tbox(z2, 4.85, y_top - 0.25, 3.0, 0.25, title, 14, bold=True, color=INK)
        for k_, (lab, eqn, note) in enumerate(rows):
            yy = y_top + 0.08 + 0.41 * k_
            tbox(z2, 4.88, yy + 0.04, 1.15, 0.3, lab, 13, color=INK); eqimg(z2, eqn, 6.05, yy)
            if note: tbox(z2, 6.05 + Image.open(EQ / f"{eqn}.png").size[0] * SCALE * 1.2 + 0.1, yy + 0.06, 2.0, 0.3, note, 11, color=GRAY)
    node(z2, "output", 0.75, YM, 0.85, 0.55, "n_QITv"); arrow(z2, [(1.18, YM), (1.38, YM)])
    node(z2, "model", 2.65, YM, 2.5, 1.6); box_lines(z2, 1.52, YM - 0.73, "Data hall", ["air-handler (CRAH) fans", "chilled-water pumps"])
    w_ = Image.open(EQ / "n_Qcool3.png").size[0] * SCALE; eqimg(z2, "n_Qcool3", 2.65 - w_ * 0.6, YM + 0.28)
    arrow(z2, [(3.92, YM), (4.08, YM)]); node(z2, "decision", 4.4, YM, 0.62, 0.42, "n_s")
    arrow(z2, [(4.4, YM - 0.21), (4.4, Y1), (4.73, Y1)]); arrow(z2, [(4.4, YM + 0.21), (4.4, Y2), (4.73, Y2)])
    plant3(Y1 - 0.68, "Wet plant", [("Free cooling", "c_fc3", None), ("Chiller load", "c_ldw", None), ("Chiller", "c_chw3", None)])
    plant3(Y2 - 0.68, "Dry plant", [("Free cooling", "c_fcd", "dry coil, C3 only"), ("Chiller load", "c_ldd", None), ("Chiller", "c_chd3", None)])
    eqimg(z2, "n_omdef", 0.6, 4.2); tbox(z2, 2.55, 4.26, 1.6, 0.28, "outdoor weather", 11, color=GRAY)
    arrow(z2, [(9.77, Y1), (9.9, Y1)]); arrow(z2, [(9.77, Y2), (9.9, Y2)])
    node(z2, "model", 10.73, Y1, 1.63, 1.36); box_lines(z2, 9.98, Y1 - 0.6, "Cooling tower", ["", "condenser pump", "sets chiller COP"])
    tbox(z2, 9.98, Y1 - 0.23, 1.1, 0.3, "fan: approach", 12, color=GRAY); eqimg(z2, "n_a", 11.05, Y1 - 0.29)
    node(z2, "model", 10.73, Y2, 1.63, 1.36); box_lines(z2, 9.98, Y2 - 0.6, "Air condenser", ["fans (in COP)", "no water"])
    arrow(z2, [(11.56, Y1), (11.7, Y1)]); node(z2, "output", 12.2, Y1, 0.95, 0.55, "n_Qrej"); text_in(z2, 12.2, Y1 + 0.3, 1.2, "→ water (6c)", 11)
    arrow(z2, [(11.56, Y2), (11.7, Y2)]); node(z2, "output", 12.2, Y2, 0.95, 0.55, "n_Qair"); text_in(z2, 12.2, Y2 + 0.3, 1.2, "no water", 11)
    eqimg(z2, "n_Pcool2", 0.75, 4.92); eqimg(z2, "n_Pfac", 6.2, 4.92)
    tbox(z2, 0.75, 5.28, 12.0, 0.26, "hall: air-handler fans + chilled-water pumps · ch: chillers · pump: condenser · fan: tower and dry coil · other: losses, site load", 11, color=GRAY)
    model_table(z2, ["Level", "Chiller COPₘ depends on", "Free cooling", "Tower fan"],
                [["C1", "constant (rated 6.1 wet, 2.9 dry)", "none", "∝ rejected heat"],
                 ["C2", "condensing temperature: wet-bulb (wet), dry-bulb (dry)", "heat exchanger, low wet-bulb", "∝ rejected heat"],
                 ["C3 (reference)", "+ part load, staging; Tᶜᵈ from the tower model", "+ dry coil, low dry-bulb", "cubic in airflow"]],
                [1.55, 5.0, 3.1, 2.38], y0=5.5, row_h=0.25)
    if stage == 1:
        fade(z2, 4.0, 1.52, 12.75, 4.85); fade(z2, 0.55, 4.2, 4.0, 4.85)
    elif stage == 2:
        fade(z2, 9.85, 1.52, 12.75, 4.85)
    if stage <= 3: fade(z2, 0.6, 4.85, 12.75, 5.5)              # power totals in step 4
    if stage <= 4: fade(z2, 0.6, 5.5, 12.75, 6.55)              # model levels in step 5
    if stage > 1: fade_in(z2)
    return z2
z2s = [make_z2(k) for k in (1, 2, 3, 4, 5)]

# 6c: rejected heat -> evaporation -> makeup and blowdown -> upstream water; three steps
Z3_SCRIPT = {1: "The tower rejects heat mainly by evaporation, so water use follows rejected heat, the weather and the fan.",
             2: "To keep minerals in check, some water is drained, so withdrawal is a third higher than consumption.",
             3: "Electricity adds water upstream, at power plants."}
Z3_REF = ("Purple W_m = what changes with the W level (table). All-latent scale: 3600 / 2450 ≈ 1.47 L per kWh of heat; W1 slope ≈ 1.13 L/kWh. "
          "W1–W3 fitted on USGS tower power plants (monthly, modeled estimates); W0 = Braun tower model, the reference. Drift not modeled, so "
          "consumption = evaporation. COC = 4: withdrawal = 4/3 × consumption; discharge = 1/3. NY grid average factors: e^up = 0.24 L/kWh consumed, "
          "36.6 L/kWh withdrawn (Summary §4.7). Upstream water is reported, not in the as-run objective; it is one option for Ψ.")
def make_z3(stage):
    global ZTINT; ZTINT = ("ECF6F2", "336B5C")
    z3 = zoom_slide("Rejected heat and weather set water use",
                    "Data: USGS power-plant water estimates (W1–W3); Braun tower model (W0); Almería pilot tower (checks). Upstream: NY grid average factors.",
                    f"{(8, 6, 4, 6)[stage - 1]} s — SPOKEN SCRIPT\n{Z3_SCRIPT.get(stage, '')}\n\nREFERENCE / Q&A ONLY (not spoken):\n{Z3_REF}", fitted=True)
    strip(z3, [4]); shape_legend(z3)
    node(z3, "output", 1.0, 2.45, 1.05, 0.55, "n_Qrej"); text_in(z3, 1.0, 2.75, 1.8, "heat to the tower", 11)
    node(z3, "input", 1.0, 3.5, 0.8, 0.5, "n_omega"); text_in(z3, 1.0, 3.77, 2.0, "weather (wet-, dry-bulb)", 11)
    node(z3, "decision", 4.35, 1.8, 0.7, 0.4, "n_a"); text_in(z3, 5.45, 1.68, 1.5, "fan approach", 11); arrow(z3, [(4.35, 2.0), (4.35, 2.13)])
    model_box(z3, 2.3, 2.15, 4.1, 1.65, "Cooling tower: evaporation", "rel_W3")
    text_in(z3, 4.35, 3.4, 3.9, "all heat as vapor would be ≈ 1.5 L per kWh", 11)
    arrow(z3, [(1.53, 2.5), (2.28, 2.65)]); arrow(z3, [(1.41, 3.42), (2.28, 3.3)])
    node(z3, "output", 7.25, 2.97, 1.1, 0.55, "n_Vcon"); text_in(z3, 7.25, 3.28, 1.5, "evaporated = consumed", 11)
    arrow(z3, [(6.42, 2.97), (6.69, 2.97)]); arrow(z3, [(7.81, 2.97), (8.13, 2.97)])
    node(z3, "model", 10.4, 3.07, 4.5, 2.0); tbox(z3, 8.3, 2.13, 4.3, 0.3, "Makeup and blowdown (COC = 4)", 14, bold=True, color=INK); ctext(z3, 10.4, 3.83, 4.2, "COC is set by makeup-water quality", 10, color=GRAY)
    tbox(z3, 8.3, 2.62, 1.2, 0.3, "withdrawn", 12, color=GRAY); eqimg(z3, "n_Vwd", 9.5, 2.5)
    tbox(z3, 8.3, 3.17, 1.2, 0.3, "discharged", 12, color=GRAY); eqimg(z3, "n_Vdis", 9.5, 3.05)
    text_in(z3, 10.4, 3.63, 4.2, "evaporate 1 m³ → withdraw 1.33, discharge 0.33 m³", 11)
    node(z3, "output", 1.0, 4.55, 1.05, 0.55, "n_Pfacv"); text_in(z3, 1.0, 4.85, 1.8, "facility electricity", 11)
    node(z3, "model", 5.6, 4.55, 6.6, 0.78); eqimg(z3, "n_Vup3", 2.4, 4.28); tbox(z3, 2.35, 3.88, 3.0, 0.25, "Power plants (scope 2)", 12, bold=True, color=INK)
    tbox(z3, 5.05, 4.27, 3.75, 0.5, "eₖ: water per kWh from source k (gas, nuclear, hydro, …); gₖₜ: its share of the grid. As run: NY average, 0.24 L/kWh consumed, 36.6 L/kWh withdrawn", 11, color=INK)
    arrow(z3, [(1.53, 4.55), (2.28, 4.55)]); arrow(z3, [(8.92, 4.55), (9.25, 4.55)])
    node(z3, "output", 9.85, 4.55, 1.1, 0.55, "n_Vup"); text_in(z3, 11.45, 4.43, 2.2, "reported; not in the as-run objective", 11)
    model_table(z3, ["Level", "Evaporation Wₘ depends on  (model-specific)"],
                [["W1", "rejected heat only (≈ 1.1 L per kWh)"], ["W2", "rejected heat + weather (wet-, dry-bulb), additive"],
                 ["W3", "rejected heat × weather: litres per kWh vary with wet- and dry-bulb"],
                 ["W0 (reference)", "tower physics: heat, weather, tower load, fan approach (W4, not in the 36: pilot-tower fit, same inputs)"]], [2.2, 9.83], y0=5.14, row_h=0.26)
    if stage == 1: fade(z3, 7.95, 1.55, 12.75, 4.1)
    if stage <= 2: fade(z3, 0.6, 4.02, 2.3, 5.12); fade(z3, 2.3, 3.86, 8.1, 5.12); fade(z3, 8.1, 4.1, 12.75, 5.12)             # upstream in step 3
    if stage <= 3: fade(z3, 0.6, 5.12, 12.75, 6.52)             # model levels in step 4
    if stage > 1: fade_in(z3)
    return z3
z3s = [make_z3(k) for k in (1, 2, 3, 4)]
ZTINT = None
zooms = [*z1s, *z2s, *z3s]

# slides 3-5: tighter scripts (the zoom-ins now carry the detail)
def respeak(sl, header, text):
    t = sl.notes_slide.notes_text_frame.text
    ref = t.split("REFERENCE / Q&A ONLY (not spoken):", 1)
    sl.notes_slide.notes_text_frame.text = f"{header} — SPOKEN SCRIPT\n{text}\n\nREFERENCE / Q&A ONLY (not spoken):" + (ref[1] if len(ref) > 1 else "")
respeak(S[3], "35 s", "Water demand is substantial. US data centers consumed an estimated 66 billion liters on-site in 2023, and about 800 billion more "
        "in electricity generation, often in other places. Local demand varies widely: in Virginia most buildings used no more water than a large "
        "office, but one received 243 million gallons. So we need facility-specific models, not a single footprint.")
respeak(S[4], "30 s", "Workloads drive IT electricity, and almost all of it becomes heat. Removing heat takes cooling equipment, which uses electricity, "
        "and a wet tower also needs water. Dry cooling saves water but can use more electricity. Electricity generation consumes water elsewhere. "
        "The next slides zoom into each step.")
respeak(S[5], "35 s", "Operators have telemetry from their own facilities. From outside, IT power comes from device benchmarks, cooling from equipment "
        "curves and test points, and water from monthly or annual sources with different boundaries. Building on work by Lei, Masanet, Ren and others, "
        "we ask how these incomplete sources can support reliable operating decisions.")

# slide 7: shorter script (symbols already introduced)
spk = ("45 s — SPOKEN SCRIPT\nEvery model solves the same problem: minimize electricity and water bills plus a water penalty, over the "
       "decisions we just saw. [click] Work must meet its deadlines within CPU, power and cooling capacity. [click] The physics block is the "
       "three zoom-ins: only it, and which cooling options exist, change between models. A water cap is a separate experiment. Then the "
       "detailed reference re-scores every plan.\n\n")
t7 = b1.notes_slide.notes_text_frame.text; b1.notes_slide.notes_text_frame.text = spk + "REFERENCE / Q&A ONLY (not spoken):" + t7.split("REFERENCE / Q&A ONLY (not spoken):", 1)[1]

# ================= tables: one academic style (header band; dark top/header/bottom rules; light row rules) =================
from lxml import etree as _et
_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
def _ln(tag, color=None, w=0):
    el = _et.SubElement(_et.Element("x"), f"{{{_A}}}{tag}")
    if color is None:
        el.set("w", "0"); _et.SubElement(el, f"{{{_A}}}noFill")
    else:
        el.set("w", str(w)); el.set("cap", "flat"); el.set("cmpd", "sng"); el.set("algn", "ctr")
        sf = _et.SubElement(el, f"{{{_A}}}solidFill"); _et.SubElement(sf, f"{{{_A}}}srgbClr").set("val", color)
        _et.SubElement(el, f"{{{_A}}}prstDash").set("val", "solid")
    return el
def booktabs(tbl):
    n = len(tbl.rows); DK, LT = ("404040", 15875), ("D0D0D0", 6350)
    for r in range(n):
        top = DK if r <= 1 else LT
        bot = DK if r in (0, n - 1) else LT
        for c in range(len(tbl.columns)):
            tcPr = tbl.cell(r, c)._tc.get_or_add_tcPr()
            for ch in list(tcPr):
                if ch.tag.split("}")[1] in ("lnL", "lnR", "lnT", "lnB", "solidFill", "noFill", "gradFill"): tcPr.remove(ch)
            fill = _et.Element(f"{{{_A}}}solidFill") if r == 0 else _et.Element(f"{{{_A}}}noFill")
            if r == 0: _et.SubElement(fill, f"{{{_A}}}srgbClr").set("val", "F2F2F2")
            for i, el in enumerate([_ln("lnL"), _ln("lnR"), _ln("lnT", *top), _ln("lnB", *bot), fill]): tcPr.insert(i, el)
for sl in p.slides:
    for sh in sl.shapes:
        if getattr(sh, "has_table", False) and sh.has_table: booktabs(sh.table)

# ================= all text Arial (safety) =================
for sl in p.slides:
    for sh in sl.shapes:
        frames = [sh.text_frame] if sh.has_text_frame else []
        if getattr(sh, "has_table", False) and sh.has_table: frames += [c.text_frame for r in sh.table.rows for c in r.cells]
        for tf in frames:
            for para in tf.paragraphs:
                for r in para.runs: r.font.name = "Arial"

# ================= slide 5b: related work, inside vs outside =================
s5 = S[5]
lit = duplicate(s5); clear(lit)
set_text(lit, 2, "Related work: inside and outside the facility")
set_text(lit, 3, "PUE, WUE: facility energy, site water per unit of IT energy. Elsworth et al.: preprint. Full references: backup 26.")
LIT = [("Inside\n(operators)", [("Radovanović et al. 2023 (Google)", "carbon-aware shifting of flexible compute", "1–2% lower power in the most carbon-intensive hours (fleet experiment)"),
                                ("Lazic et al. 2018 (Google)", "learned cooling control on a live floor", "safe control after a few hours of exploration; better than existing PID control"),
                                ("Elsworth et al. 2025 (Google)", "measured energy and water per AI prompt", "median text prompt: 0.24 Wh and 0.26 mL of water")]),
       ("Outside\n(public data, models)", [("Lei & Masanet 2022", "PUE and WUE by climate and cooling type", "both lower in cooler climates; WUE varies far more across cooling types"),
                                          ("Siddik et al. 2021", "U.S. footprint and water stress", "one-fifth of direct water footprint in moderately to highly stressed watersheds"),
                                          ("Li et al. 2025", "water footprint of AI", "training GPT-3: ~5.4 million L, of which 700,000 L on-site"),
                                          ("Islam et al. 2018", "water-aware load balancing across sites", "25% water saving with acceptable delay")])]
nrows = 1 + sum(len(g[1]) for g in LIT)
tshape = lit.shapes.add_table(nrows, 4, Inches(0.65), Inches(1.4), Inches(12.0), Inches(0.42 * nrows))
tbl = tshape.table
for c, w in enumerate((1.75, 2.75, 3.1, 4.4)): tbl.columns[c].width = Inches(w)
def cell_text(cell, txt, size=13, bold=False, color=DARK):
    cell.text = ""; tf = cell.text_frame; tf.word_wrap = True
    for k, line in enumerate(txt.split("\n")):
        para = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); rr = para.add_run(); rr.text = line
        rr.font.size = Pt(size); rr.font.bold = bold; rr.font.name = "Arial"; rr.font.color.rgb = color
    cell.margin_left = cell.margin_right = Inches(0.08); cell.margin_top = cell.margin_bottom = Inches(0.04); cell.vertical_anchor = MSO_ANCHOR.MIDDLE
for c, h in enumerate(("", "Study", "What it tackles", "What it finds")): cell_text(tbl.cell(0, c), h, 14, True)
r0 = 1
for grp_, rows in LIT:
    for k, (a, b, c) in enumerate(rows):
        cell_text(tbl.cell(r0 + k, 1), a); cell_text(tbl.cell(r0 + k, 2), b); cell_text(tbl.cell(r0 + k, 3), c)
    tbl.cell(r0, 0).merge(tbl.cell(r0 + len(rows) - 1, 0)); cell_text(tbl.cell(r0, 0), grp_, 14, True)
    r0 += len(rows)
for r in range(nrows): tbl.rows[r].height = Inches(0.42)
booktabs(tbl)
lit.notes_slide.notes_text_frame.text = ("25 s — SPOKEN SCRIPT\nOperators like Google can test real controllers and measure energy and water per "
    "workload. Outside studies estimate footprints across climates, cooling types and grids, and propose water-aware scheduling. Building "
    "on both, we ask how much model detail operating decisions and water limits need.\n\nREFERENCE / Q&A ONLY (not spoken):\nAll numbers checked against the papers' "
    "abstracts or text. Radovanović: IEEE TPWRS 38(2), Sec. V. Lazic: NeurIPS 31 abstract (size of gain not quoted). Elsworth: arXiv 2508.15734 "
    "(preprint). Lei & Masanet: RCR 182, 106323 (qualitative conclusion). Siddik: ERL 16, 064017. Li et al.: CACM 68(7) (also 4.2–6.6 billion m³ "
    "global AI withdrawal in 2027). Islam et al.: IEEE TCC 6(3), 734–746. Microsoft's Nature 2025 cooling LCA (Alissa et al.) left out: use of facility "
    "telemetry not confirmed. Lei et al. 2025 (RCR 219): workload water use varies >10,000-fold.")

# ================= backup: references for slide 5b =================
refsrc = p.slides[len(p.slides) - 0 - 1] if False else None
REF_LAST = [sl for sl in p.slides if any(sh.has_text_frame and sh.text_frame.text.startswith("References: related research") for sh in sl.shapes)][0]
ref2 = duplicate(REF_LAST); clear(ref2)
set_text(ref2, 2, "References: inside and outside literature")
set_text(ref2, 3, "Links are clickable in PowerPoint. Inside = operator authors with their own facility data.")
REFS2 = [("Radovanović et al. (2023). Carbon-Aware Computing for Datacenters. IEEE Trans. Power Systems 38(2), 1270–1280.", "https://doi.org/10.1109/TPWRS.2022.3173250"),
         ("Lazic et al. (2018). Data center cooling using model-predictive control. NeurIPS 31, 3818–3827.", "https://research.google/pubs/data-center-cooling-using-model-predictive-control/"),
         ("Elsworth et al. (2025). Measuring the environmental impact of delivering AI at Google Scale. arXiv 2508.15734 (preprint).", "https://arxiv.org/abs/2508.15734"),
         ("Lei & Masanet (2022). Climate- and technology-specific PUE and WUE estimations for U.S. data centers. Resour. Conserv. Recycl. 182, 106323.", "https://doi.org/10.1016/j.resconrec.2022.106323"),
         ("Siddik, Shehabi & Marston (2021). The environmental footprint of data centers in the United States. Environ. Res. Lett. 16, 064017.", "https://doi.org/10.1088/1748-9326/abfba1"),
         ("Li, Yang, Islam & Ren (2025). Making AI Less “Thirsty”. Communications of the ACM 68(7), 54–61.", "https://doi.org/10.1145/3724499"),
         ("Islam et al. (2018). Exploiting spatio-temporal diversity for water saving in geo-distributed data centers. IEEE Trans. Cloud Comput. 6(3), 734–746.", "https://doi.org/10.1109/TCC.2016.2535201")]
for k, (txt, url) in enumerate(REFS2):
    tb = ref2.shapes.add_textbox(Inches(0.65), Inches(1.45 + 0.72 * k), Inches(12.0), Inches(0.65)); tf = tb.text_frame; tf.word_wrap = True
    rr = tf.paragraphs[0].add_run(); rr.text = txt; rr.font.size = Pt(15); rr.font.name = "Arial"; rr.font.color.rgb = DARK
    rr.hyperlink.address = url
ref2.notes_slide.notes_text_frame.text = "Backup only. References for slide 5b (related work)."

# ================= slide 7: fade rows not yet discussed =================
for k_, (sl, n, marks) in enumerate(zip(builds, STAGES, B7_MARKS)):
    if n < len(ROWS7): fade(sl, 0.6, marks[n - 1] + 0.01, 12.75, marks[-1] + 0.03)
    if k_ > 0: fade_in(sl)

# ================= objective tags on results slides =================
def obj_tag(sl, txt):
    tb = sl.shapes.add_textbox(Inches(5.68), Inches(0.98), Inches(7.0), Inches(0.3)); tf = tb.text_frame
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, side, 0)
    para = tf.paragraphs[0]; para.alignment = PP_ALIGN.RIGHT; rr = para.add_run(); rr.text = txt
    rr.font.size = Pt(13); rr.font.name = "Arial"; rr.font.color.rgb = GRAY
def by_title(start):
    hits = [sl for sl in p.slides if any(sh.has_text_frame and sh.text_frame.text.startswith(start) for sh in sl.shapes)]
    assert len(hits) == 1, (start, len(hits)); return hits[0]
obj_tag(by_title("Small power errors"), "Objective: cost + Ψ, with Ψ = σ ΣVᶜᵒⁿ, σ = $10/m³")
obj_tag(by_title("Water-model detail matters"), "Objective: priced = cost + σ ΣVᶜᵒⁿ (σ = $10/m³); capped = cost, s.t. ΣVᶜᵒⁿ ≤ cap")
obj_tag(by_title("Saving on-site water"), "Objective: cost + σ ΣVᶜᵒⁿ, σ swept $0–50/m³")

# ================= script trims (room for the related-work slide) =================
respeak(by_title("Data center infrastructure"), "30 s", "Data center infrastructure is expanding with AI and cloud computing. US data center electricity was an "
        "estimated 176 terawatt-hours in 2023, projected at 325 to 580 by 2028. India's capacity is also growing; Google has broken ground on a "
        "gigawatt-scale AI hub in Visakhapatnam. This raises questions about resources, infrastructure and siting.")
respeak(by_title("Outside researchers see"), "20 s", "Operators have telemetry from their own facilities. From outside, IT power comes from device "
        "benchmarks, cooling from equipment curves, and water from monthly or annual sources with different boundaries.")
respeak(by_title("Small power errors"), "40 s", "Here the water and cooling models are held fixed. The quadratic power model predicts CPU benchmark power "
        "better than the linear model, yet 51 of its 75 plans violate limits when evaluated with the detailed reference. In one example, its IT power "
        "error made the dry-cooling load about seven kilowatts higher than predicted, while the remaining capacity was less than two. An error in one "
        "layer breaks a limit in another. Average error alone is not enough: errors near binding limits decide feasibility.")
respeak(by_title("Water-model detail matters"), "45 s", "Water shows a related effect. On the same ten days, when water is only priced, the reference-feasible "
        "plans from simpler water models cost almost nothing extra, even though their daily water predictions are off by up to a third. When scarcity "
        "is instead a hard daily consumption budget, the same models break the cap in half or more of their returned plans. A model that is good "
        "enough for cost may not be good enough for a binding limit, and that matters wherever permits limit water.")
respeak(by_title("Saving on-site water"), "40 s", "The cooling choices themselves also involve trade-offs. In these fixed-workload, simulated operating "
        "scenarios, increasing the value of water shifts heat away from wet cooling. The responding cases save tower water but require additional "
        "electricity. With the assumed average New York grid water factors, total attributed water consumption falls while withdrawal rises. So "
        "on-site, upstream, withdrawal and consumption must be tracked separately.")
pass

# ================= slide 5: inside vs outside as the central difference =================
s5_ = by_title("Outside researchers see"); clear(s5_)
set_text(s5_, 3, "Inside vs outside: examples on the next slide. Data sources in backup.")
def simple_table(sl, rows, widths, y0, rh, size=14, label_size=15, head_h=0.4):
    t = sl.shapes.add_table(len(rows), len(widths), Inches(0.65), Inches(y0), Inches(sum(widths)), Inches(rh * len(rows))).table
    for c, w in enumerate(widths): t.columns[c].width = Inches(w)
    for r_, row in enumerate(rows):
        t.rows[r_].height = Inches(head_h if r_ == 0 else rh)
        for c, txt in enumerate(row):
            cell = t.cell(r_, c); cell.text = ""; tf = cell.text_frame; tf.word_wrap = True
            for k, line in enumerate(txt.split("\n")):
                para = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); rr = para.add_run(); rr.text = line
                rr.font.name = "Arial"; rr.font.color.rgb = DARK
                rr.font.bold = (r_ == 0 or c == 0) and k == 0; rr.font.size = Pt(label_size if (c == 0 and k == 0) else size)
            cell.margin_left = cell.margin_right = Inches(0.08); cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    booktabs(t); return t
simple_table(s5_, [["", "What they observe", "What they can do", "Limits"],
                   ["Inside\n(operators)", "telemetry, controls and workload histories of their own facilities",
                    "test controllers on live facilities; measure energy and water per workload", "data rarely public; results tied to one fleet"],
                   ["Outside\n(researchers; this project)", "public benchmarks, equipment curves, monthly or annual water estimates",
                    "compare climates, cooling types and grids; open and reproducible", "few joint measurements of power, cooling and water at one facility"]],
             [2.35, 3.35, 3.3, 3.03], 1.45, 0.78)
simple_table(s5_, [["Subsystem", "Outside data used here (role)"], ["IT power", "SPECpower load levels; GPU benchmark time series (fit P1–P3)"],
                   ["Cooling", "EnergyPlus equipment curves (C3); pilot-tower test points (checks)"],
                   ["Water", "USGS monthly power-plant estimates (fit W1–W3); annual facility reports (context)"]], [2.35, 9.68], 3.95, 0.36, size=15, head_h=0.36)
respeak(s5_, "20 s", "This is the central difference. Operators observe their own facilities and can test changes, but rarely share data. "
        "Outside researchers, like us, have only public pieces, so our models must choose which details to keep.")

# ================= reviewer fixes (results, outlook, backups) =================
def replace_in(sl, old, new):
    hit = 0
    for sh in sl.shapes:
        frames = [sh.text_frame] if sh.has_text_frame else []
        if getattr(sh, "has_table", False) and sh.has_table: frames += [c.text_frame for r_ in sh.table.rows for c in r_.cells]
        for tf in frames:
            for para in tf.paragraphs:
                full = "".join(r_.text for r_ in para.runs)
                if old in full and para.runs:
                    para.runs[0].text = full.replace(old, new)
                    for r_ in para.runs[1:]: r_.text = ""
                    hit += 1
    assert hit, (old[:50],); return hit
def notes_replace(sl, old, new):
    tf = sl.notes_slide.notes_text_frame; t = tf.text; assert old in t, old[:50]; tf.text = t.replace(old, new)
s8_, s9_, s10_, s11_ = by_title("Small power errors"), by_title("Water-model detail matters"), by_title("Saving on-site water"), by_title("From facility models")
for sh in s8_.shapes:
    if getattr(sh, "has_table", False) and sh.has_table:
        t = sh.table
        for r_ in range(len(t.rows)):
            if t.cell(r_, 0).text.startswith("P3"):
                c = t.cell(r_, len(t.columns) - 1); c.text_frame.paragraphs[0].runs[0].text = "reference (0 by definition)"
                for x in c.text_frame.paragraphs[0].runs[1:]: x.text = ""
replace_in(s8_, "¹ Held-out CPU benchmark; P3 is the reference.", "¹ Held-out CPU benchmark; WAPE = weighted absolute percentage error.")
replace_in(s8_, "75 scenarios across five dates", "75 scenarios (5 NYC weekdays × 5 price adders × 3 wet-capacity shares)")
replace_in(s9_, "Water-model detail matters when water is capped", "Water models good enough for pricing can still break a cap")
replace_in(s9_, "Priced water: ≤ 0.21% extra cost (feasible plans); water error up to 37%.", "Priced water: ≤ 0.21% extra cost on feasible plans; water errors up to 37%.")
replace_in(s9_, "Small cost regret does not guarantee compliance with a water cap.", "No simpler model reliably meets the cap, and more detail did not fix it.")
replace_in(s9_, "Same 10 days with a daily cap on on-site water use: plans that break the cap", "10 test days (5 synthetic, 5 NYC), daily cap on on-site water: plans that break it")
notes_replace(s9_, "On the same ten days,", "On ten test days, five synthetic and five from New York,")
replace_in(s10_, "two-plant synthetic days", "wet + dry plants, synthetic days")
replace_in(s10_, "Shoulder", "Shoulder (spring/fall)")
for sh in s10_.shapes:
    if getattr(sh, "has_table", False) and sh.has_table:
        for k_, r_ in enumerate(sh.table.rows):
            r_.height = Inches(0.37)
            for c in r_.cells:
                c.margin_top = c.margin_bottom = Inches(0.03)
                for para in c.text_frame.paragraphs:
                    for x in para.runs: x.font.size = Pt(16 if k_ == 0 else 18)
        sh.top = Inches(1.98)
    if sh.has_text_frame and sh.text_frame.text.startswith("Under assumed average NY"):
        sh.top = Inches(4.47); sh.height = Inches(0.75)
for sh in list(s10_.shapes):
    if sh.has_text_frame and sh.text_frame.text.startswith("Withdrawal: water taken"):
        sh._element.getparent().remove(sh._element)
simple_table(s10_, [["Per m³ of on-site consumption saved", "On-site tower", "Power plants (NY average)", "Net"],
                    ["Consumption", "−1 m³", "+0.014–0.018 m³", "≈ −0.98 m³"],
                    ["Withdrawal", "−1.33 m³", "+2.2–2.8 m³", "+0.8–1.5 m³"]], [4.1, 2.3, 3.2, 2.43], 5.32, 0.33, size=15, label_size=15, head_h=0.36)
tbox(s10_, 0.65, 6.4, 12.0, 0.3, "Extra electricity 59–76 kWh per m³ saved × NY averages (36.6 L/kWh withdrawn, 0.24 L/kWh consumed). Withdrawal: taken from a source; "
     "consumption: not returned.", 12, color=GRAY)
for sh in []:
        sh.text_frame.paragraphs[0].runs[0].text = ("Why: each m³ saved on-site adds 59–76 kWh; at NY averages (36.6 L/kWh withdrawn, 0.24 L/kWh consumed) that is "
            "+2.2–2.8 m³ withdrawn but only +0.01–0.02 m³ consumed at power plants. Withdrawal: taken from a source; consumption: not returned.")
        for x in sh.text_frame.paragraphs[0].runs[1:]: x.text = ""
for sh in s11_.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Predictive accuracy"):
        sh.text_frame.paragraphs[0].runs[0].text = "Model detail must match the decision and its resource limits: in our simulations, better predictive fit alone did not guarantee reliable plans."
        for x in sh.text_frame.paragraphs[0].runs[1:]: x.text = ""
        for x in sh.text_frame.paragraphs[1:]: x._p.getparent().remove(x._p)
replace_in(s11_, "uncertainty and indirect grid water", "uncertainty and upstream (power-plant) water")
replace_in(s11_, "coupled to electricity and groundwater networks", "coupled to power grids and aquifers")
notes_replace(s11_, "Predictive accuracy alone is insufficient.", "In our simulations, more accurate fits did not guarantee feasible plans.")
notes_replace(by_title("Water demand is both"), "most buildings used no more water", "most buildings received no more water")
b13 = by_title("Backup: optimization model as simulated")
notes_replace(b13, "V^con is liters during t", "V^con is m³ during t"); notes_replace(b13, "Vbar liters/day", "V̄ m³/day")
replace_in(by_title("Backup: planned extensions"), "each pause costs δ h", "each restart costs δ h")
for old, new in (("regional electricity and groundwater networks", "regional power grids and aquifers"), ("indirect water accounting", "upstream (power-plant) water accounting")):
    if old in s11_.notes_slide.notes_text_frame.text: notes_replace(s11_, old, new)
    try: replace_in(s11_, old, new)
    except AssertionError: pass
respeak(s11_, "40 s", "Model detail must match the decision and its resource limits: in our simulations, better fit alone did not guarantee "
        "reliable plans. These facility models are the demand-side foundation for groundwater planning. Next, we will validate against facility data, study water limits and uncertainty, and improve upstream water accounting. Then we "
        "will couple many facilities to power grids and aquifers, to inform siting, permits and water allocation that protect community and "
        "agricultural water in India.")
respeak(by_title("Sufficient model detail"), "20 s", "How much of this detail does a model need? Each layer has simpler and more detailed versions: 36 "
        "combinations, judged against the most detailed. We check totals, responses and, above all, decisions. Let us zoom in.")
b20 = by_title("Backup: weather affects")
replace_in(b20, "Peak timing also matters.", "Water responds ~3.5× more than energy (+14% vs +4% at +7 °C). Shifting the same weather by 3–6 h also adds water (+0.4% to +1.1%).")
replace_in(b20, "Reference: hypothetical ~2 MW site, tower-only, one synthetic day.", "Wet- and dry-bulb shifted by ±3 and ±7 °C; hypothetical ~2 MW site, tower-only, one synthetic day.")
# ================= closing slide: Thank you / Questions? (unnumbered) =================
ty = duplicate(s11_); clear(ty, keep=())
for txt_, y_, sz_, b_, col_ in (("Thank you", 2.35, 54, True, DARK), ("Questions?", 3.45, 36, False, DARK),
                                ("Nicolas Acevedo Villena · Saurabh Amin · Deepjyoti Deka", 5.0, 18, False, GRAY),
                                ("Protecting community groundwater security · J-WAFS", 5.45, 16, False, GRAY)):
    ctext(ty, 6.665, y_, 12.0, txt_, sz_, color=col_, bold=b_)
ty.notes_slide.notes_text_frame.text = "Closing slide (not numbered). Appendix follows."
replace_in(by_title("Sufficient model detail"), "Project Summary §2 and Appendix A", "Project Summary (§2, App. A)")
LABEL = {**{z._element: "6a" for z in z1s}, **{z._element: "6b" for z in z2s}, **{z._element: "6c" for z in z3s}, lit._element: "5b"}

# ================= key messages: one bold line (the point) + one plain line (why it matters) =================
def message(sl, y, point, why):
    rule(sl, y)
    tbox(sl, 0.65, y + 0.12, 12.0, 0.4, point, 20, bold=True)
    tbox(sl, 0.65, y + 0.58, 12.0, 0.6, why, 16, color=DARK)
message(s5_, 5.55, "An outside model cannot be checked against the facility it describes.",
        "So it has to choose which details to keep. We test whether those choices change the decisions.")
message(lit, 5.55, "We ask how much model detail good operating decisions need.",
        "Operators test real controls. Outside studies estimate footprints and propose water-aware scheduling. We build on both.")

# ================= new result: cooling-model errors (P3, W0 fixed; NYC sweep) =================
cool = duplicate(s8_); clear(cool)
set_text(cool, 2, "Cooling-model errors either waste money or break limits")
set_text(cool, 3, "75 scenarios: 5 NYC weekdays × 5 price levels × 3 wet-capacity shares; P3 and W0 fixed. Extra cost: maximum over feasible plans.")
simple_table(cool, [["Cooling model", "Error at the binding limit", "Failed plans (of 75)", "Extra cost"],
                    ["C1  constant efficiency", "over-predicts by 10–15%", "5: no plan found", "up to 12.8%"],
                    ["C2  weather + free cooling", "under-predicts facility power, up to 6%", "15: break the power limit", "up to 2.2%"],
                    ["C3  equipment curves", "reference", "0", "0"]], [3.3, 3.9, 2.85, 1.98], 1.55, 0.55, size=17, label_size=17, head_h=0.45)
message(cool, 4.15, "A pessimistic cooling model wastes money. An optimistic one breaks limits.",
        "C1 never uses free cooling, so its plans cost more. C2 thinks the air-cooled chillers are about 60% more efficient than they are in mild "
        "weather (COP 8.3 vs 5.2 at 10 °C), so its plans run too close to the power limit.")
obj_tag(cool, "Objective: cost + σ ΣVᶜᵒⁿ, σ = $10/m³")

# ================= 7b: how each plan is scored (four outcomes, then regret) =================
def make_score(stage):
    sc = duplicate(S[7]); clear(sc)
    set_text(sc, 2, "The reference model checks every plan")
    set_text(sc, 3, "Regret uses the reference's free-cooling and fan choices; keeping the model's own choices gives similar values (appendix 18).")
    def cell(x, y, w, h, fill, term, meaning):
        r_ = sc.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        r_.fill.solid(); r_.fill.fore_color.rgb = RGBColor.from_string(fill); r_.line.fill.background(); r_.shadow.inherit = False
        ctext(sc, x + w / 2, y + h / 2 - 0.36, w - 0.2, term, 18, color=DARK, bold=True)
        ctext(sc, x + w / 2, y + h / 2 + 0.06, w - 0.2, meaning, 15, color=GRAY)
    X0, CW, Y0, CH = 2.55, 2.3, 2.15, 1.35
    tbox(sc, 0.65, 1.45, 6.6, 0.35, "Four outcomes", 20, bold=True)
    ctext(sc, X0 + CW / 2, 1.85, CW, "Reference: feasible", 14, color=INK, bold=True)
    ctext(sc, X0 + CW * 1.5 + 0.05, 1.85, CW, "Reference: infeasible", 14, color=INK, bold=True)
    tbox(sc, 0.65, Y0 + CH / 2 - 0.2, 1.8, 0.5, "Model finds\na plan", 15, bold=True, color=INK)
    tbox(sc, 0.65, Y0 + CH * 1.5 - 0.15, 1.8, 0.5, "Model finds\nno plan", 15, bold=True, color=INK)
    cell(X0, Y0, CW, CH, "E3F2E7", "Feasible", "meets every limit")
    cell(X0 + CW + 0.05, Y0, CW, CH, "FBE3DE", "False feasibility", "breaks a limit")
    cell(X0, Y0 + CH + 0.05, CW, CH, "FFF1D2", "False infeasibility", "misses a plan")
    cell(X0 + CW + 0.05, Y0 + CH + 0.05, CW, CH, "EFEFEF", "True infeasibility", "no plan exists")
    # regret panel
    PX, PW, PY, PH = 7.75, 4.93, 1.45, 3.6
    pan = sc.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(PX), Inches(PY), Inches(PW), Inches(PH))
    pan.adjustments[0] = 0.06; pan.fill.solid(); pan.fill.fore_color.rgb = RGBColor(0xF7, 0xF7, 0xF7)
    pan.line.color.rgb = RGBColor(0xCC, 0xCC, 0xCC); pan.line.width = Pt(1); pan.shadow.inherit = False
    tbox(sc, PX + 0.3, PY + 0.2, PW - 0.6, 0.35, "Regret of a feasible plan", 20, bold=True)
    tbox(sc, PX + 0.3, PY + 0.62, PW - 0.6, 0.3, "how much more it costs, in percent", 15, color=GRAY)
    w_ = Image.open(EQ / "regret_s.png").size[0] * SCALE * 1.15
    eqimg(sc, "regret_s", PX + (PW - w_) / 2, PY + 1.2)
    for k_, (sym, txt_) in enumerate((("n_dm", "plan from model m"), ("n_dR", "best plan of the reference"), ("n_JR", "cost under the reference"))):
        y_ = PY + 2.2 + 0.42 * k_
        eqimg(sc, sym, PX + 0.5, y_ - 0.02); tbox(sc, PX + 1.45, y_ + 0.03, PW - 1.7, 0.3, txt_, 16, color=DARK)
    message(sc, 5.45, "A model fails when its plan breaks a limit or when it misses a plan.",
            "For the plans that work, regret measures the extra cost. The next slides show both for each model.")
    if stage == 1: fade(sc, PX - 0.05, PY - 0.05, 12.75, PY + PH + 0.05); fade(sc, 0.6, 5.4, 12.75, 6.75)
    else: fade_in(sc)
    return sc
scores = [make_score(1), make_score(2)]
LABEL.update({x._element: "7b" for x in scores})

# slide 3: chart replaces the two bars and the Virginia text
s3_ = by_title("Water demand is both")
for sh in list(s3_.shapes):
    keep = sh.shape_id in (2, 3, 4) or (sh.has_text_frame and sh.text_frame.text.startswith("A continuous 100 MW"))
    if not keep: sh._element.getparent().remove(sh._element)
    elif sh.has_text_frame and sh.text_frame.text.startswith("A continuous 100 MW"): sh.top = Inches(6.45)
pic = s3_.shapes.add_picture(str(HERE / "figs" / "water_where.png"), Inches(0.65), Inches(1.3), width=Inches(12.0))
message(s3_, 4.85, "Most of the water is used at power plants, and on-site use varies widely.", "So each facility needs its own model, not one average number.")

# slide 10: chart replaces the bars; same message format
for sh in list(s9_.shapes):
    t_ = sh.text_frame.text if sh.has_text_frame else ""
    if sh.shape_id not in (2, 3, 4) and not t_.startswith("Objective:"): sh._element.getparent().remove(sh._element)
s9_.shapes.add_picture(str(HERE / "figs" / "water_cap.png"), Inches(0.65), Inches(1.35), width=Inches(12.0))
message(s9_, 5.0, "No simpler water model reliably meets the cap, and more detail did not fix it.",
        "Even W3, with daily errors under 10%, breaks the cap in half of its plans. The plan uses the whole cap, so any error counts.")

# ================= order (build 3 right after build 2) and logical slide numbers =================
ids = p.slides._sldIdLst; items = list(ids)
els = [x._element for x in p.slides]
bids = [items[els.index(b._element)] for b in builds[2:]]
rest = [e for e in items if e not in bids]
i8 = rest.index(items[7])
order = rest[:i8 + 1] + bids + rest[i8 + 1:]
fid = items[els.index(fac._element)]; order.remove(fid); order.insert(order.index(items[14]) + 1, fid)
zids = [items[els.index(z._element)] for z in zooms]
for zid in zids: order.remove(zid)
i6 = order.index(items[5])
order = order[:i6 + 1] + zids + order[i6 + 1:]
lid = items[els.index(lit._element)]; order.remove(lid); order.insert(order.index(items[els.index(s5._element)]) + 1, lid)
for _sc in reversed(scores):
    _sid = items[els.index(_sc._element)]; order.remove(_sid); order.insert(order.index(items[els.index(builds[-1]._element)]) + 1, _sid)
cid = items[els.index(cool._element)]; order.remove(cid); order.insert(order.index(items[els.index(s8_._element)]) + 1, cid)
tyid = items[els.index(ty._element)]; order.remove(tyid); order.insert(order.index(items[els.index(s11_._element)]) + 1, tyid)
for e in items: ids.remove(e)
for e in order: ids.append(e)
num = 0
bset = {b._element for b in builds}
for sl in p.slides:
    zset = {z._element for z in zooms} | {lit._element, ty._element} | {x._element for x in scores}
    if sl._element in bset: num = 7
    elif sl._element in zset: pass
    else: num += 1
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().isdigit() and sh.left > Inches(12):
            sh.text_frame.paragraphs[0].runs[0].text = LABEL.get(sl._element, str(num))
# ================= final speaker notes (plain wording) =================
from notes_final import NOTES
_sl = list(p.slides); assert len(_sl) == len(NOTES), (len(_sl), len(NOTES))
for sl, (start, txt) in zip(_sl, NOTES):
    title = next((sh.text_frame.text for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text.strip()), "")
    assert title.replace("Backup:", "Appendix:").startswith(start), (start, title[:40])
    sl.notes_slide.notes_text_frame.text = txt
import re as _re
def _appx(t):
    t = t.replace("Backup: ", "Appendix: ").replace("in backup.", "in the appendix.").replace("Backup only.", "Appendix only.")
    t = _re.sub(r"\b[Bb]ackups? (?=\d)", lambda m: "Appendix " if m.group(0)[0] == "B" else "appendix ", t)
    return t.replace("Backup", "Appendix").replace("backup", "appendix")
for sl in p.slides:
    frames = []
    for sh in sl.shapes:
        if sh.has_text_frame: frames.append(sh.text_frame)
        if getattr(sh, "has_table", False) and sh.has_table: frames += [c.text_frame for r_ in sh.table.rows for c in r_.cells]
    for tf in frames:
        for para in tf.paragraphs:
            for r_ in para.runs:
                if "ackup" in r_.text: r_.text = _appx(r_.text)
    if sl.has_notes_slide:
        nt = sl.notes_slide.notes_text_frame
        if "ackup" in nt.text: nt.text = _appx(nt.text)
# ================= final wording pass (wording_final.py) =================
from wording_final import EDITS
def _frames(sl):
    for sh in sl.shapes:
        if sh.has_text_frame: yield sh.text_frame
        if getattr(sh, "has_table", False) and sh.has_table:
            for r_ in sh.table.rows:
                for c in r_.cells: yield c.text_frame
for old, new in EDITS:
    exact = old.startswith("="); old = old.lstrip("=") if exact else old; hit = 0
    for sl in p.slides:
        for tf in _frames(sl):
            for para in tf.paragraphs:
                full = "".join(r_.text for r_ in para.runs)
                if (full.strip() == old) if exact else (old in full):
                    run = next((r_ for r_ in para.runs if old in r_.text), None)
                    if run is not None: run.text = run.text.replace(old, new)
                    else:
                        para.runs[0].text = full.replace(old, new)
                        for r_ in para.runs[1:]: r_.text = ""
                    hit += 1
    assert hit, ("wording edit missed", old[:60])
out = HERE / "JWAFS_draft_v7.pptx"; p.save(out); print("saved", out.name, len(p.slides), "slides")
