"""Targeted R3 and closest-feasible projection on production action table."""
from dataclasses import replace
from pathlib import Path
import argparse
import numpy as np,pandas as pd
from production_budget import production,prepare,catalogue,evaluate
from bounded_budget import bounded_solve
p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--out',required=True);a=p.parse_args();out=Path(a.out).resolve();rows=[]
with production(a.root) as ns:
    day='mild';tdb,twb=prepare(ns,day);ref=(3,0,3);cat,_=catalogue(ns,ref,tdb,twb)
    B=13.769745996441868
    r=bounded_solve(ns,cat,B,15);print('R3 mild',r['status'],r.get('cost'),r.get('water'),r.get('gap'),flush=True)
    d=dict(test='R3_mild',day=day,water_cap=B,old_lagrangian_cost=6019.818028784552,old_lagrangian_water=12.991432726397528,**{k:v for k,v in r.items() if k!='selected'})
    if r['selected'] is not None:
        f,ev=evaluate(ns,cat,r['selected'],ref,tdb,twb);d.update(ev);assert ev['invalid_hours']==0 and ev['nonconverged_hours']==0
        j=r['selected'];pd.DataFrame(dict(hour=ns['H'],batch=ns['DX']*cat.k[j],training=cat.g[j],share=cat.s[j],mode=cat.mode[j],power=f['P_fac'],water=f['V_cons'])).to_csv(out/'R3_mild_hourly.csv',index=False)
    rows.append(d);pd.DataFrame(rows).to_csv(out/'followup.csv',index=False)
    B=15.3488;s=pd.read_csv(out/'hourly.csv').query('day=="mild" and model=="P2-W2-C2"').sort_values('hour');assert len(s)==24
    k0=np.rint(s.batch.to_numpy()/ns['DX']).astype(int);g0=s.training.to_numpy();s0=s.wet_share.to_numpy();m0=s.app_req.to_numpy();t=cat.t
    D=np.abs(cat.k-k0[t])+20*np.abs(cat.g-g0[t])+20*np.rint(np.abs(cat.s-s0[t])/.1)+20*(cat.mode!=m0[t]);
    for case,lock in [('cooling_only',True),('joint',False)]:
        valid=cat.valid&((cat.k==k0[t])&(cat.g==g0[t]) if lock else True)
        r=bounded_solve(ns,replace(cat,cost=D,valid=valid),B,15)
        print(case,r['status'],r.get('cost'),r.get('lower_bound'),flush=True)
        d=dict(test=case,day=day,water_cap=B,**{k:v for k,v in r.items() if k!='selected'})
        d['distance_ticks']=d.pop('cost',None)
        if r['selected'] is not None:
            j=r['selected'];f,ev=evaluate(ns,cat,j,ref,tdb,twb);assert ev['invalid_hours']==0 and ev['nonconverged_hours']==0 and ev['water']<=B+1e-6
            d.update(ev);d['minimum_distance_certified']=np.ceil(r['lower_bound']-1e-6)>=r['cost']-1e-6;d['batch_changed_hours']=int(np.sum(cat.k[j]!=k0));d['training_changed_hours']=int(np.sum(cat.g[j]!=g0));d['regret_pct']=100*(ev['cost']/5978.220750079699-1);d['economic_tiebreak']=False
            pd.DataFrame(dict(hour=ns['H'],batch=ns['DX']*cat.k[j],training=cat.g[j],share=cat.s[j],mode=cat.mode[j],power=f['P_fac'],water=f['V_cons'])).to_csv(out/(case+'_hourly.csv'),index=False)
        rows.append(d);pd.DataFrame(rows).to_csv(out/'followup.csv',index=False)
