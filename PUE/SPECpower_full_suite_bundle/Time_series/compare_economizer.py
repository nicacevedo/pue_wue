"""Score saved C3 tower-only schedules with the economizer disabled."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path.cwd()))
source=Path('cooling_sim.py').read_text().split('if "--sweep" in sys.argv:')[0]
for real in (False, True):
 sys.argv=['comparison','--tower-only']+(['--real'] if real else [])
 env={'__name__':'comparison'}
 exec(compile(source,'cooling_sim.py','exec'),env)
 inp=Path('Sim_figs/test/tower_only/cooling_sim_hourly.csv' if real else 'Sim_figs/tower_only/cooling_sim_hourly.csv')
 saved=pd.read_csv(inp); out=[]
 original=env['chain']
 def disabled(*args,**kwargs):
  kwargs['hx_on']=False
  return original(*args,**kwargs)
 # flows passes hx_on positionally: replace that positional argument.
 def disabled(*args,**kwargs):
  args=list(args); args[6]=False
  return original(*args,**kwargs)
 env['chain']=disabled
 for day,rows in saved[saved.combo=='P3-W0-C3'].groupby('day',sort=False):
  rows=rows.sort_values('hour').copy(); tdb,twb=env['use'](day)
  x=rows.x.to_numpy(); g=rows.train.to_numpy(); share=rows.tower_share.to_numpy()
  f=env['flows'](x,g,share,3,0,3,tdb,twb)
  for k,v in f.items(): rows[k]=v
  rows['combo']='P3-W0-C3 · chiller only (fixed schedule)'
  rows['E_cum']=np.cumsum(rows.P_fac)/1000; rows['Vcons_cum']=np.cumsum(rows.V_cons)
  rows['within_power_limit']=rows.P_fac <= env['P_DC_MAX']+1e-6
  out.append(rows)
 path=Path('Time_series')/('tower_chiller_only_nyc.csv' if real else 'tower_chiller_only_synthetic.csv')
 pd.concat(out).to_csv(path,index=False)
 print(path,'hours over limit:',sum((~r.within_power_limit).sum() for r in out))
