from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
from lxml import etree as E
from copy import deepcopy
from pathlib import Path
orig=ZipFile('/mnt/data/JWAFS_enriched.odp'); new=ZipFile('/mnt/data/work/main.odp')
oldc=E.fromstring(orig.read('content.xml')); olds=E.fromstring(orig.read('styles.xml')); newc=E.fromstring(new.read('content.xml')); news=E.fromstring(new.read('styles.xml'))
ns=oldc.nsmap; O=ns['office']; D=ns['draw']; S=ns['style']; P=ns['presentation']; X=ns['text']; q=lambda n,k:'{'+n+'}'+k
# Prefix every declared style, layout, master, and font face from the generated main deck.
names=set()
for root in (newc,news):
 for el in root.iter():
  if el.tag.startswith('{'+S+'}') or el.tag in [q(D,'gradient'),q(D,'hatch'),q(D,'marker'),q(D,'stroke-dash'),q(D,'fill-image'),q(X,'list-style')]:
   for a in [q(S,'name'),q(D,'name'),q(X,'name')]:
    if el.get(a):names.add(el.get(a))
for root in (newc,news):
 for el in root.iter():
  for a,v in list(el.attrib.items()):
   key=E.QName(a).localname
   if v in names and (key in ['name','style-name','parent-style-name','next-style-name','master-page-name','page-layout-name','presentation-page-layout-name','list-style-name','font-name','font-name-asian','font-name-complex','data-style-name','text-style-name','fill-gradient-name','fill-hatch-name','fill-image-name','stroke-dash','marker-start','marker-end'] or key.endswith('-style-name')):
    el.set(a,'UPD_'+v)
# Copy style containers; do not introduce duplicate default-style declarations.
for target,source in [(oldc,newc),(olds,news)]:
 for tag in ['font-face-decls','styles','automatic-styles','master-styles']:
  src=source.find(q(O,tag))
  if src is None:continue
  dst=target.find(q(O,tag))
  if dst is None:
   dst=E.Element(q(O,tag));target.insert(0,dst)
  for child in src:
   if child.tag==q(S,'default-style'):continue
   dst.append(deepcopy(child))
# Main sequence + all of the original visible technical appendix, detailed models and legacy results.
op=oldc.find('.//'+q(O,'presentation')); np=newc.find('.//'+q(O,'presentation'))
oldpages=list(op.findall(q(D,'page')));newpages=list(np.findall(q(D,'page')))
assert len(oldpages)==80 and len(newpages)==30
# original detailed equations 21–31, 36–39; full technical appendix 46–80.
keep=[*range(20,31),*range(35,39),*range(45,80)]
for p in oldpages:op.remove(p)
# Preserve presentation declaration nodes, replace order, drop custom show definitions (references to omitted slides).
for e in list(op):
 if e.tag in [q(P,'settings'),q(P,'show')]:op.remove(e)
for p in newpages:op.append(deepcopy(p))
for i in keep:op.append(oldpages[i])
# All selected original pages were visible in supplied PDF. New page names are unique.
# Remove hidden flags from used draw:page styles if inherited settings left any; no need to edit other slide content.
for pg in op.findall(q(D,'page')):
 if pg.get(q(P,'visibility'))=='hidden':pg.set(q(P,'visibility'),'visible')
# Package existing media, original embedded equations, styles, etc. Preserve zip mimetype ordering.
out=Path('/mnt/data/final/JWAFS_modeling_updated.odp')
with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
 z.writestr('mimetype',orig.read('mimetype'),compress_type=ZIP_STORED)
 for n in orig.namelist():
  if n=='mimetype':continue
  if n=='content.xml':v=E.tostring(oldc,encoding='UTF-8',xml_declaration=True)
  elif n=='styles.xml':v=E.tostring(olds,encoding='UTF-8',xml_declaration=True)
  elif n=='Thumbnails/thumbnail.png':v=new.read(n)
  else:v=orig.read(n)
  z.writestr(n,v)
print('main',len(newpages),'appendix',len(keep),'total',len(op.findall(q(D,'page'))),out.stat().st_size)
