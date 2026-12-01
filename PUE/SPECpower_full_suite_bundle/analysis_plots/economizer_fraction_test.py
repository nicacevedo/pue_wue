"""Exploratory fixed-schedule test: fractional HX share, fixed tower target.
Assumes a bypass can achieve any fraction of the existing HX potential; no HX/valve model.
"""
from pathlib import Path
import sys
import numpy as np,pandas as pd
sys.path.insert(0,str(Path.cwd()));source=Path('cooling_sim.py').read_text().split('if "--sweep" in sys.argv:')[0]
needle='free["tower"] = np.where(econ, hx(tw), 0.); Qc["tower"] = Qs["tower"] * (1 - free["tower"])'
assert needle in source
source=source.replace(needle,'free["tower"] = np.where(econ, hx(tw) * HX_FRACTION, 0.); Qc["tower"] = Qs["tower"] * (1 - free["tower"])')
allrows=[]
for real in (False,True):
 sys.argv=['fraction','--tower-only']+(['--real'] if real else [])
 env={'__name__':'fraction','HX_FRACTION':1.};exec(compile(source,'cooling_sim.py','exec'),env)
 path='Sim_figs/test/tower_only/cooling_sim_hourly.csv' if real else 'Sim_figs/tower_only/cooling_sim_hourly.csv'
 data=pd.read_csv(path);data=data[data.combo=='P3-W0-C3']
 for day,df in data.groupby('day',sort=False):
  df=df.sort_values('hour');tdb,twb=env['use'](day);x=df.x.to_numpy();g=df.train.to_numpy();s=df.tower_share.to_numpy()
  opts=[]
  for frac in np.linspace(0,1,21):
   env['HX_FRACTION']=frac;mode=np.full(24,0. if frac==0 else 4.)
   f=env['flows'](x,g,s,3,0,3,tdb,twb,mode=mode)
   cost=np.where(f['ok'] & (f['P_fac']<=env['P_DC_MAX']+1e-6) & (f['conv_T']<.05),f['cost'],np.inf)
   opts.append((frac,f,cost))
  mat=np.stack([v[2] for v in opts]);idx=np.argmin(mat,axis=0);base=np.min(mat[[0,20]],axis=0)
  for t,k in enumerate(idx):
   frac,f,c=opts[k];allrows.append(dict(day=day,hour=t,fraction_of_potential=frac,phi=f['f_hx'][t],cost=f['cost'][t],baseline_cost=base[t],savings=base[t]-f['cost'][t],convergence=f['conv_T'][t]))
r=pd.DataFrame(allrows);r.to_csv('analysis_plots/economizer_fraction_results.csv',index=False)
print('Hours',len(r),'interior optimum with saving > 1e-6 USD',int(((r.fraction_of_potential>0)&(r.fraction_of_potential<1)&(r.savings>1e-6)).sum()))
print('Daily baseline and savings:');print(r.groupby('day')[['baseline_cost','savings']].sum().round(4).to_string())
print('Best interior hours:');print(r.sort_values('savings',ascending=False).head(8).round(4).to_string(index=False))
