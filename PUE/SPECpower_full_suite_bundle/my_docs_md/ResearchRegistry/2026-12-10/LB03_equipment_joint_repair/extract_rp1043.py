from pathlib import Path
from zipfile import ZipFile
import sys
r=Path(__file__).parent/'raw'; paths=[('Benchmark Tests',f'{n}.xls') for n in ['normal','normal1','normal2']]+[('Reduced condenser water flow',f'fwc{i}.xls') for i in [10,20,30,40]]+[('Reduced evaporator water flow',f'fwe{i}.xls') for i in [10,20,30,40]]
with ZipFile(sys.argv[1]) as z:
 for d,f in paths:
  p=r/d/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(f'DC Modeling/Chiller Data/{d}/{f}'))
