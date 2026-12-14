import sys, re
from pptx import Presentation
from pptx.oxml.ns import qn
from PIL import ImageFont
F="/home/nacevedo/.conda/envs/dc_externalities/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"
p=Presentation(sys.argv[1]); o=Presentation(sys.argv[2])
otext={}
for s in o.slides:
    for sh in s.shapes:
        if sh.has_text_frame: otext.setdefault(sh.text_frame.text,0); otext[sh.text_frame.text]+=1
print("slides",len(p.slides))
for k,s in enumerate(p.slides,1):
    if k<=34:
        t=[sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.name in ("Text 2","TextBox 1")]
        pg=[sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.left>11.5*914400 and sh.top>6.9*914400]
        nt=s.has_notes_slide and len(s.notes_slide.notes_text_frame.text)
        print(f"{k:2d} pg={pg} notes={nt} :: {(t[0] if t else '')[:70]!r}")
def lines_needed(txt, pt, wpt):
    f=ImageFont.truetype(F, max(int(round(pt)),1)); n=0
    for para in txt.split("\n"):
        words=para.split(" "); cur=""; n+=1
        for w in words:
            cand=(cur+" "+w).strip()
            if f.getlength(cand)<=wpt: cur=cand
            else: n+=1; cur=w
    return n
print("\n== overflow estimate (changed/new text only; DejaVu Sans is wider than Aptos -> conservative)")
bad=0
for k,s in enumerate(p.slides,1):
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        txt=sh.text_frame.text
        if not txt.strip() or txt in otext: continue
        if re.fullmatch(r"\d\d",txt.strip()): continue
        szs=[r.font.size.pt for para in sh.text_frame.paragraphs for r in para.runs if r.font.size]
        if not szs: continue
        pt=max(szs); bp=sh.text_frame._txBody.find(qn("a:bodyPr"))
        li=int(bp.get("lIns",91440)); ri=int(bp.get("rIns",91440)); ti=int(bp.get("tIns",45720)); bi=int(bp.get("bIns",45720))
        wpt=(sh.width-li-ri)/12700; hpt=(sh.height-ti-bi)/12700
        need=lines_needed(txt,pt,wpt); cap=hpt/(pt*1.2)
        auto=[c.tag.split('}')[1] for c in bp]
        flag="OVER" if need>cap+0.15 else "ok"
        if flag=="OVER": bad+=1
        if flag=="OVER" or "-v" in sys.argv: print(f"  s{k} '{sh.name}' pt={pt} lines~{need} cap~{cap:.1f} {flag} autofit={auto} :: {txt[:70]!r}")
print("overflow candidates:",bad)
