"""Build JWAFS_draft_v4.pptx from the reviewer's math revision (math_revision/JWAFS_plain_math_revision.pptx).
Changes: slide 7 as a 4-step build of the optimization model (constraint families, color-coded symbols, project notation);
backup 13 = full model; backup 18 big numbers -> small table. Run after figs/make_eqs.py:  python build_v4.py"""
import copy
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

HERE = Path(__file__).resolve().parent
EQ = HERE / "figs/eq"
p = Presentation(HERE / "math_revision/JWAFS_plain_math_revision.pptx")
S = {i + 1: s for i, s in enumerate(p.slides)}
DARK, GRAY = RGBColor(0x1E, 0x1E, 0x1E), RGBColor(0x5F, 0x5F, 0x5F)


def shp(sl, sid):
    return next(sh for sh in sl.shapes if sh.shape_id == sid)


def tbox(sl, x, y, w, h, txt, size=18, bold=False, color=DARK):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, side, 0)
    r = tf.paragraphs[0].add_run(); r.text = txt
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = "Arial", Pt(size), bold, color
    return tb


def img(sl, name, x, y, h=None, w=None):
    path = EQ / f"{name}.png"; iw, ih = Image.open(path).size
    if w is None: w = h * iw / ih
    if h is None: h = w * ih / iw
    return sl.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


def clear(sl, keep=(2, 3, 4)):
    for sh in list(sl.shapes):
        if sh.shape_id not in keep: sh._element.getparent().remove(sh._element)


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


# ---------- optimization model rows (label, drawer) ----------
L, X = 0.65, 2.75                                     # label column, equation column
ROWS = {
    "Objective":  (1.62, lambda s: img(s, "objective", X, 1.42, h=0.88)),
    "Decisions":  (2.47, lambda s: img(s, "decisions", X, 2.45, h=0.30)),
    "Workload":   (3.05, lambda s: (img(s, "workload", X, 2.90, h=0.66),
                                    tbox(s, X, 3.60, 9.9, 0.3, "B = CPU batch (deadline 12 h); G = GPU training (20 h per day).", 13, color=GRAY))),
    "Capacity":   (4.10, lambda s: img(s, "capacity", X, 4.02, h=0.42)),
    "Physics":    (4.70, lambda s: (img(s, "physics", X, 4.62, h=0.42),
                                    tbox(s, L, 4.98, 2.0, 0.3, "model m = (P, C, W)", 13, color=GRAY))),
    "Water cap":  (5.42, lambda s: (img(s, "watercap", X, 5.22, h=0.58),
                                    tbox(s, X + 1.75, 5.42, 7.0, 0.35, "separate experiment (results slide 9)", 15, color=GRAY))),
    "Evaluation": (6.20, lambda s: tbox(s, X, 6.20, 9.9, 0.4, "Re-score each plan with the reference R = P3–W0–C3: limits met? extra cost?", 18)),
}
STAGES = [["Objective", "Decisions"], ["Workload"], ["Capacity"], ["Physics", "Water cap", "Evaluation"]]

base = S[7]
set_text(base, 2, "We optimize and evaluate the plans each model produces")
set_text(base, 3, "Project Summary §3; Update (Mini report). Hourly decisions; discretized optimization (dynamic program); reference is simulated.")
clear(base)
builds = [base] + [duplicate(base) for _ in STAGES[1:]]        # clean copies (title, footer, number only)
shown = []
for sl, stage in zip(builds, STAGES):
    shown += stage
    for name in shown:
        y, draw = ROWS[name]
        tbox(sl, L, y, 2.0, 0.35, name, 18, bold=True)
        draw(sl)
    img(sl, "legend", 9.15, 1.08, h=0.27)

SPOKEN = ("55 s — SPOKEN SCRIPT\n"
          "Every model solves the same hourly problem: minimize the day's electricity and water cost. "
          "The decisions, in green, are when batch work and GPU training run, the wet/dry split, free cooling and the tower approach. "
          "[click] Workload: work cannot run before it arrives and must finish by its deadline. "
          "[click] Capacity: CPU headroom, facility power, and wet, dry and tower capacity. "
          "[click] Physics: each model maps decisions and weather to power, heat and water; only this part changes between models. "
          "A daily water cap is a separate experiment. Then the detailed reference re-scores every plan.\n\n"
          "REFERENCE / Q&A ONLY (not spoken):\n"
          "Colors: decision green, hourly input blue, constant red, computed black. u^web = web CPU load (served on arrival). "
          "Δt = 1 h; P in kW, V^con in L/h, c^E in $/kWh, c_w in $/m³ (13.5 = intake + discharge + scarcity). "
          "Discrete grid; exact dynamic program over the schedule; cooling choices picked per hour. C3 adds chiller capacity and a 32 °C condenser limit. "
          "Regret = extra cost of a feasible plan vs the reference optimum. Full model: backup.")
builds[0].notes_slide.notes_text_frame.text = SPOKEN
for k, sl in enumerate(builds[1:], 2):
    sl.notes_slide.notes_text_frame.text = f"Build step {k} of 4 (same slide 7). Script on step 1."

# slide 6: 45 s -> 40 s to make room
tf = S[6].notes_slide.notes_text_frame; tf.text = tf.text.replace("45 s — SPOKEN SCRIPT", "40 s — SPOKEN SCRIPT", 1)

# ---------- backup 13: full model ----------
s = S[13]; clear(s)
set_text(s, 2, "Backup: full optimization model")
set_text(s, 3, "Project Summary §3; Update (Mini report). Model-specific choices Z_m, A_m; tower-only fixes s = 1; C3 adds chiller capacity and a 32 °C condenser limit.")
for name in ("Objective", "Decisions", "Workload", "Capacity", "Physics", "Water cap"):
    y, draw = ROWS[name]; tbox(s, L, y, 2.0, 0.35, name, 18, bold=True); draw(s)
tbox(s, L, 6.02, 2.0, 0.35, "Domains", 18, bold=True); img(s, "domains", X, 6.02, h=0.33)
tbox(s, L, 6.50, 2.0, 0.35, "Regret", 18, bold=True); img(s, "regret", X, 6.42, h=0.50)
img(s, "legend", 9.15, 1.08, h=0.27)
s.notes_slide.notes_text_frame.text = ("Backup only. Same model as slide 7 plus domains and regret. Water cap used only in the R3/R8 experiments "
                                       "(water price = tariffs; cap on daily on-site consumption). Regret computed on reference-feasible plans.")

# ---------- backup 18: big numbers -> small table ----------
s = S[18]
for sid in (7, 8, 9, 10): shp(s, sid)._element.getparent().remove(shp(s, sid)._element)
src = next(sh for sh in S[10].shapes if sh.has_table)
el = copy.deepcopy(src._element); s.shapes._spTree.append(el)
t = next(sh for sh in s.shapes if sh._element is el)
tbl = t.table
for tr in list(tbl._tbl.tr_lst)[3:]: tbl._tbl.remove(tr)
for c, w in zip(tbl.columns, (1.25, 1.35, 1.30)): c.width = Inches(w)
t.left, t.top = Inches(8.95), Inches(2.05)
for r, row in enumerate([["", "Electricity", "Water"], ["Baseline", "41.97 MWh", "47.75 m³"], ["+7 °C", "+4.0%", "+14.2%"]]):
    for c, txt in enumerate(row):
        tf = tbl.cell(r, c).text_frame
        for extra in tf.paragraphs[1:]: extra._p.getparent().remove(extra._p)
        runs = tf.paragraphs[0].runs
        for x in runs[1:]: x._r.getparent().remove(x._r)
        (runs[0] if runs else tf.paragraphs[0].add_run()).text = txt
shp(s, 11).top = Inches(4.2)

# ---------- coherence with the simulated setting ----------
# slide 7, last build step: state the setting; point to the extensions
tbox(builds[-1], X, 6.62, 9.9, 0.3, "As simulated: all work done by midnight; training pauses cost nothing. Planned extensions: backup 14.", 13, color=GRAY)
tf = builds[0].notes_slide.notes_text_frame
tf.text = tf.text + (" Setting as simulated: every job finishes by midnight (CPU batch deadline 12 h, GPU training 20 of 24 h, "
                     "pauses free). Planned extensions (restart time, at most R pauses, carry-over past midnight on a rolling horizon) "
                     "are in backup 14 and the mini report; they are not in these results.")
set_text(S[13], 2, "Backup: optimization model as simulated")

# new backup: planned extensions (copy of backup 13's frame)
ext = duplicate(S[13]); clear(ext)
set_text(ext, 2, "Backup: planned extensions of the model")
set_text(ext, 3, "Update (Mini report), corrected optimization problem. Not used in the results shown.")
img(ext, "legend", 9.15, 1.08, h=0.27)
tbox(ext, L, 1.55, 11.9, 0.4, "Restart cost: each training pause costs δ hours (checkpoint reload); at most R pauses per day.", 17, bold=True)
img(ext, "ext_restart", X, 2.0, h=0.62)
tbox(ext, X, 2.65, 9.9, 0.3, "A restart hour does only 1 − δ useful work, at full power.", 14, color=GRAY)
tbox(ext, L, 3.35, 11.9, 0.4, "Carry-over: work may finish after midnight, within its own deadline (no midnight cut-off).", 17, bold=True)
img(ext, "ext_carry", X, 3.85, h=0.66)
tbox(ext, X, 4.60, 9.9, 0.55, "Plan 24 h + the longest deadline (47 h), keep the first 24 h; unfinished work carries to the next day (earliest deadline first).", 14, color=GRAY)
tbox(ext, L, 5.45, 11.9, 0.9, "Why it matters: today's results assume free pauses and finish everything by midnight, so evening batch effectively has ~6 h, "
                              "not 12 h, and training flexibility is optimistic.", 17)
ext.notes_slide.notes_text_frame.text = ("Backup only. Base case for the extensions: δ = 0.25 h, R = 1 (assumed; to sweep). With hourly steps one pause then "
    "needs 21 hours on. Water cap is already used in the R3/R8 experiments. Implementation: DP state adds g_{t-1} and training work in steps of δ; "
    "47-hour horizon.")

# setup and limitations backup: state the simulated setting
s = S[20]
tf = shp(s, 6).text_frame; p4 = tf.paragraphs[3]
p4.runs[0].text = "• Deadlines (batch 12 h, training 20 of 24 h); all work done by midnight; power and cooling limits"
tf = shp(s, 8).text_frame
new_p = copy.deepcopy(tf.paragraphs[-1]._p); tf.paragraphs[-1]._p.addnext(new_p)
tf.paragraphs[-1].runs[0].text = "• Free training pauses; midnight cut-off (extensions: backup 14)"

set_text(S[10], 5, "Scarcity value in c_w raised from $0 to $50/m³ (on top of water tariffs); workload fixed.")
# ---------- order: builds replace slide 7; slide numbers (builds all show 7) ----------
ids = p.slides._sldIdLst
items = list(ids)
el = {id(sl): sid for sl, sid in zip(p.slides, items)}
bid = [items[[x._element for x in p.slides].index(sl._element)] for sl in builds[1:]]
eid = items[[x._element for x in p.slides].index(ext._element)]
rest = [e for e in items if e not in bid and e is not eid]
i13 = rest.index(items[12])                                   # backup 13 (as simulated)
order = rest[:7] + bid + rest[7:i13 + 1] + [eid] + rest[i13 + 1:]
for e in items: ids.remove(e)
for e in order: ids.append(e)
num = 0
for k, sl in enumerate(p.slides):
    num = 7 if sl in builds else num + 1
    if sl in builds and sl is not builds[0]: num = 7
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().isdigit() and sh.left > Inches(12):
            sh.text_frame.paragraphs[0].runs[0].text = str(num)
out = HERE / "JWAFS_draft_v4.pptx"; p.save(out); print("saved", out.name, len(p.slides), "slides")
