"""Compute minimum reference water with a simultaneous hourly power cap, same hot-dry day."""
from pathlib import Path
import sys
import pandas as pd,numpy as np
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/lit_benchmark');OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'));import project_model as pm
w=pd.read_csv(ROOT/'inputs/shared_weather.csv');g=w[w.case=='hot-dry'];cap=pd.read_csv(ROOT/'results/hard_cap_MILP.csv').query("case=='hot-dry'").cap_m3.iloc[0]
rows=[]
for m,k in [(1,1),(2,2),(3,3),(3,4),(3,0)]:
 a=np.array([(s,h) for s in np.linspace(0,1,21) for h in ([0] if m==1 else [0,1])]);v=pm.plant(g.db.values[:,None],g.wb.values[:,None],1000.,a[None,:,0],m,k,a[None,:,1].astype(bool),4.)
 for p in [1350,1400,1450,1475,1500,1550,1600,1650]:
  valid=v['ok']&(v['P']<=p+1e-8);empty=(~valid.any(1)).sum();e=np.min(np.where(valid,v['E'],np.inf),axis=1).sum()/1000
  rows.append(dict(model=f'C{m}-W{k}',power_cap_kW=p,water_cap_m3=cap,min_water_m3=e,empty_hours=empty,feasible=bool(e<=cap+1e-8)))
d=pd.DataFrame(rows);d.to_csv(OUT/'power_cap_stress.csv',index=False);print(d.pivot(index='power_cap_kW',columns='model',values='min_water_m3').round(3).to_string());print(d.pivot(index='power_cap_kW',columns='model',values='feasible').to_string())
