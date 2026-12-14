import sys
from pptx import Presentation
from pptx.util import Emu
p=Presentation(sys.argv[1]); want=[int(x) for x in sys.argv[2].split(",")]
print("slide size",p.slide_width,p.slide_height)
for i,s in enumerate(p.slides,1):
    if i not in want: continue
    print(f"\n######## SLIDE {i} layout={s.slide_layout.name}")
    for sh in s.shapes:
        t=sh.text_frame.text.replace("\n"," | ")[:150] if sh.has_text_frame else ("TABLE" if sh.has_table else "")
        sz=""
        if sh.has_text_frame:
            szs={r.font.size.pt for para in sh.text_frame.paragraphs for r in para.runs if r.font.size}
            sz=",".join(str(x) for x in sorted(szs))
        print(f"  [{sh.shape_id}] {sh.shape_type} '{sh.name}' x={sh.left/914400:.2f} y={sh.top/914400:.2f} w={sh.width/914400:.2f} h={sh.height/914400:.2f} pt={sz} :: {t}")
        if sh.has_table:
            for r in sh.table.rows: print("     row:", " || ".join(c.text.replace("\n"," ")[:40] for c in r.cells))
    if s.has_notes_slide: print("  NOTES:", s.notes_slide.notes_text_frame.text[:200].replace("\n"," "))
