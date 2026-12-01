"""Re-optimize tower-only schedules using a discrete HX fraction grid."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
sys.path.insert(0,str(Path.cwd()))
water_model=int(sys.argv[1]) if len(sys.argv)>1 else 0
source=Path('cooling_sim.py').read_text().split('if "--sweep" in sys.argv:')[0]
needle='free["tower"] = np.where(econ, hx(tw), 0.); Qc["tower"] = Qs["tower"] * (1 - free["tower"])'
assert needle in source
source=source.replace(needle,'free["tower"] = np.where(econ, hx(tw) * HX_FRACTION, 0.); Qc["tower"] = Qs["tower"] * (1 - free["tower"])')
rows=[]
for real,day in [(False,'mild'),(False,'cold'),(True,'2024-05-13')]:
 sys.argv=['opt','--tower-only']+(['--real'] if real else [])
 e={'__name__':'opt','HX_FRACTION':1.};exec(compile(source,'cooling_sim.py','exec'),e)
 tdb,twb=e['use'](day);xg,gg,sg=e['xg'],e['gg'],e['sg'];costs=[]
 for frac in [0,.25,.5,.75,1]:
  e['HX_FRACTION']=frac
  f=e['flows'](xg,gg,sg,3,water_model,3,tdb,twb,mode=np.full(24,0 if frac==0 else 4.))
  feasible=(~e['over']) & f['ok'] & (f['P_fac']<=e['P_DC_MAX']+1e-6) & (f['conv_T']<.05)
  costs.append(np.where(feasible,f['cost'],np.inf))
 for name,inds in [('on_off',[0,4]),('fractional',[0,1,2,3,4])]:
  stack=np.stack([costs[i] for i in inds]);best=stack.min(axis=0);kg=e['plan'](best.min(axis=3))
  if kg is None:rows.append(dict(day=day,scenario=name,feasible=False));continue
  k,g=kg;H=e['H']; chosen=stack[:,H,k,g,0].argmin(axis=0); selected=np.array([inds[i]/4 for i in chosen]);hourly=stack[chosen,H,k,g,0]
  endpoint=np.minimum(costs[0][H,k,g,0],costs[4][H,k,g,0]); strict=((selected>0)&(selected<1)&((endpoint-hourly)>1e-6)); rows.append(dict(day=day,scenario=name,feasible=True,cost=hourly.sum(),interior_hours=int(((selected>0)&(selected<1)).sum()),strict_interior_hours=int(strict.sum()),max_hourly_saving=float(np.max(endpoint-hourly)),fractions=','.join(map(str,selected))))
  print(day,name,'cost',round(hourly.sum(),4),'interior hours',rows[-1]['interior_hours'],'strict savings hours',rows[-1]['strict_interior_hours'],flush=True)
pd.DataFrame(rows).to_csv(f'analysis_plots/economizer_fraction_optimized_w{water_model}.csv',index=False)
