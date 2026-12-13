"""Counterfactual power-only ablation on the production evaluator.
All other coefficients, equipment, prices, weather, limits, grids and controls fixed.
Endpoint equalization is a diagnostic, not calibration of binary training throughput.
"""
import argparse,copy,json
from pathlib import Path
import numpy as np,pandas as pd
from production_budget import production,prepare,catalogue,evaluate
from bounded_budget import dp_catalogue
CPU_ANCHOR={
'Intel':[[.20367534456355285,.7963246554364471],[.20367534456355285,.5016754257004057,.2946492297360415],[.20367534456355285,1.2550549910984552,.24204049479124307,.5592379148326948]],
'AMD':[[.20835443037974682,.7916455696202531],[.20835443037974682,1.0059222173784206,-.21427664775816763],[.20835443037974685,1.8490626363913552,.5826063714226736,.10172045888976723]],
'Ampere':[[.44604609929078015,.5539539007092199],[.44604609929078015,.5050161421917252,.04893775851749469],[.4460460992907802,.8207845372191624,.3780006816556305,.16256152283609393]]}
p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--out',required=True);args=p.parse_args();out=Path(args.out).resolve();out.mkdir(exist_ok=True,parents=True);rows=[];states=[]
with production(args.root) as ns:
    base=copy.deepcopy(ns['CPU']);tr=copy.deepcopy(ns['GPU_TR']);design=copy.deepcopy(ns['CAPS']);peak=ns['P_IT_PEAK'];cs=10.
    for variant in ['legacy','CPU_anchor','training_equal','CPU_anchor_training_equal']:
        ns['CPU']=copy.deepcopy(base);ns['GPU_TR']=copy.deepcopy(tr)
        if 'CPU_anchor' in variant:ns['CPU']={k:(*v[:2],*CPU_ANCHOR[k]) for k,v in base.items()}
        if 'training_equal' in variant:
            for k,v in tr.items():
                n,pw,idle,*c=v;c=copy.deepcopy(c);goal=ns['frac'](1.,3,c)
                for m in (1,2):c[m-1][0]+=goal-ns['frac'](1.,m,c)
                ns['GPU_TR'][k]=(n,pw,idle,*c)
        assert ns['CAPS']==design and ns['P_IT_PEAK']==peak
        for day in ['hot-dry','hot-humid','mild']:
            tdb,twb=prepare(ns,day);res={}
            for m in (1,2,3):
                a,_=catalogue(ns,(m,0,3),tdb,twb,cs=cs);j,_=dp_catalogue(ns,a,a.cost);res[m]=(a,j)
            ar,jr=res[3];Jstar=None if jr is None else float(ar.cost[jr].sum())
            for m,(a,j) in res.items():
                row=dict(variant=variant,day=day,p=m,source_plan=j is not None,reference_optimum=Jstar)
                if j is not None:
                    d,o=evaluate(ns,a,j,(m,0,3),tdb,twb,cs=cs);dr,r=evaluate(ns,a,j,(3,0,3),tdb,twb,cs=cs);row.update({f'pred_{k}':v for k,v in o.items()});row.update({f'ref_{k}':v for k,v in r.items()});row['feasible']=r['invalid_hours']==0 and r['nonconverged_hours']==0;row['regret_pct']=100*(r['cost']/Jstar-1) if row['feasible'] and Jstar is not None else None;row['peak_it_bias_kW']=float(np.max(dr['P_IT']-d['P_IT']));row['IT_energy_bias_pct']=100*(dr['P_IT'].sum()/d['P_IT'].sum()-1)
                    for t in ns['H']:states.append(dict(variant=variant,day=day,p=m,hour=int(t),P_IT_pred=float(d['P_IT'][t]),P_IT_ref=float(dr['P_IT'][t]),P_pred=float(d['P_fac'][t]),P_ref=float(dr['P_fac'][t]),batch=float(ns['DX']*a.k[j[t]]),training=int(a.g[j[t]]),share=float(a.s[j[t]]),mode=float(a.mode[j[t]])))
                rows.append(row)
            print(variant,day,[(m,j is not None) for m,(a,j) in res.items()],flush=True)
        pd.DataFrame(rows).to_csv(out/'power_ablation.csv',index=False);pd.DataFrame(states).to_csv(out/'power_ablation_hourly.csv',index=False)
