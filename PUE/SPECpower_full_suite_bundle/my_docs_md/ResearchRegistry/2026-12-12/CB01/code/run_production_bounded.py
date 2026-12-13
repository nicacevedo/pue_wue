"""Production-aligned baseline experiment: 3 original synthetic days, fixed 50/50 design,
30 kW site load, 0.005 work grid, original LB03 water limits, tariff-only cost.
Separate old equipment-domain limitations; no model recalibration in this experiment.
"""
from pathlib import Path
import argparse,json,time
import numpy as np,pandas as pd
from production_budget import production,prepare,catalogue,evaluate,solve_budget
from exact_budget import regret_interval
from bounded_budget import bounded_solve
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--limit',type=float,default=20);p.add_argument('--days',nargs='+',default=['hot-dry','hot-humid','mild']);p.add_argument('--grid',type=float,default=.005);args=p.parse_args();out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
models=[(1,1,1),(2,2,2),(3,3,3),(3,4,3),(3,0,3)];ref=models[-1];caps={'hot-dry':34.8283,'hot-humid':24.5892,'mild':15.3488};rows=[];diags=[];hourly=[];abl=[];logs=[]
label=lambda c:'P%d-W%d-C%d'%c
with production(args.root) as ns:
    for day in args.days:
        tdb,twb=prepare(ns,day,args.grid);B=caps[day];cats={};sols={}
        for c in models:
            a,diag=catalogue(ns,c,tdb,twb);cats[c]=a;diags.extend(dict(day=day,model=label(c),**d) for d in diag)
            # Independent no-budget DP: all explicit modes in action catalogue, same strict constraints.
            shape=(24,ns['xg'].shape[1],2);pc=np.full(shape,np.inf);idx=np.flatnonzero(a.valid);np.minimum.at(pc,(a.t[idx],a.k[idx],a.g[idx]),a.cost[idx]);kg=ns['plan'](pc)
            dp=None if kg is None else float(pc[ns['H'],*kg].sum())
            t=time.monotonic();r=bounded_solve(ns,a,None,args.limit);logs.append(dict(day=day,model=label(c),case='no_budget',dp_cost=dp,seconds=time.monotonic()-t,**{k:v for k,v in r.items() if k!='selected'}));
            if r['status']=='optimal_dp':assert dp is not None and abs(dp-r['cost'])<1e-5,(dp,r)
            if r['status']=='infeasible_dp':assert dp is None
            t=time.monotonic();r=bounded_solve(ns,a,B,args.limit);sols[c]=r;logs.append(dict(day=day,model=label(c),case='hard_budget',dp_cost=None,seconds=time.monotonic()-t,**{k:v for k,v in r.items() if k!='selected'}));print(day,label(c),r['status'],r.get('cost'),r.get('water'),r.get('gap'),flush=True)
        rr=sols[ref];upper=rr.get('cost');lower=rr.get('lower_bound')
        for c,r in sols.items():
            row=dict(day=day,model=label(c),water_cap=B,source_status=r['status'],source_gap=r.get('gap'),reference_status=rr['status'],reference_upper=upper,reference_lower=lower)
            if r['selected'] is None:rows.append(row);continue
            a=cats[c];j=r['selected'];d,o=evaluate(ns,a,j,c,tdb,twb);assert abs(o['cost']-r['cost'])<1e-5 and abs(o['water']-r['water'])<1e-7 and o['invalid_hours']==0 and o['nonconverged_hours']==0
            dr,e=evaluate(ns,a,j,ref,tdb,twb);row.update({f'pred_{k}':v for k,v in o.items()});row.update({f'ref_{k}':v for k,v in e.items()});row['ref_water_excess']=max(0,e['water']-B);row['ref_numerical_feasible']=e['invalid_hours']==0 and e['nonconverged_hours']==0 and e['water']<=B+1e-6
            if row['ref_numerical_feasible'] and lower is not None and upper is not None and lower>0:
                row['regret_low'],row['regret_high']=regret_interval(e['cost'],upper,min(lower,upper))
            rows.append(row)
            for h in ns['H']:hourly.append(dict(day=day,model=label(c),hour=int(h),batch=float(ns['DX']*a.k[j[h]]),training=int(a.g[j[h]]),wet_share=float(a.s[j[h]]),app_req=float(a.mode[j[h]]),pred_app_achieved=float(d['tower_app'][h]),ref_app_achieved=float(dr['tower_app'][h]),pred_power=float(d['P_fac'][h]),pred_water=float(d['V_cons'][h]),ref_power=float(dr['P_fac'][h]),ref_water=float(dr['V_cons'][h])))
        # Fixed-command clamp ablation, unchanged equipment & budgets; evaluate all reference actions, then re-optimize.
        ns['CHWS_CLAMP']=True
        ca,diag=catalogue(ns,ref,tdb,twb);diags.extend(dict(day=day,model='P3-W0-C3-clamp',**d) for d in diag)
        cr=bounded_solve(ns,ca,B,args.limit);logs.append(dict(day=day,model='P3-W0-C3-clamp',case='hard_budget',dp_cost=None,**{k:v for k,v in cr.items() if k!='selected'}));ar=dict(day=day,clamp_status=cr['status'],clamp_cost=cr.get('cost'),clamp_water=cr.get('water'),clamp_gap=cr.get('gap'),extrap_status=rr['status'],extrap_cost=upper,extrap_water=rr.get('water'))
        if rr['selected'] is not None:
            _,v=evaluate(ns,cats[ref],rr['selected'],ref,tdb,twb);ar.update({f'extrap_plan_on_clamp_{k}':x for k,x in v.items()})
        ns['CHWS_CLAMP']=False
        if cr['selected'] is not None:
            _,v=evaluate(ns,ca,cr['selected'],ref,tdb,twb);ar.update({f'clamp_plan_on_extrap_{k}':x for k,x in v.items()})
        abl.append(ar);print('clamp',ar,flush=True)
        for file,data in [('plans',rows),('actions',diags),('hourly',hourly),('solver',logs),('clamp',abl)]:pd.DataFrame(data).to_csv(out/(file+'.csv'),index=False)
        (out/'config.json').write_text(json.dumps(dict(grid=ns['DX'],P_FIX=ns['P_FIX'],P_DC_MAX=ns['P_DC_MAX'],CAP=ns['CAP'],CAPS=ns['CAPS'],CAP_REJ=ns['CAP_REJ'],P_IT_PEAK=float(ns['P_IT_PEAK']),water_budgets=caps,source_commit='e0565aff7de31adf7973e0565da9385ab3b729d2',tol_T=.01,tol_V=1e-5,tariffs_only=True),indent=2))
