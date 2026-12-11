"""Stress test canonical nominal architecture against strict curve-domain exclusion.
This is an evidence-admissibility screen, NOT a physical assertion of infeasibility.
The current 12 C CHWS is outside both original mechanical temperature curve domains.
"""
import numpy as np, pandas as pd, pathlib,os,sys,json
root=pathlib.Path(__file__).resolve().parent;prev=root.parent/'cooling_gates';os.chdir(prev)
source=prev/'canonical_prefix.py';raw=source.read_bytes();sys.argv=[str(source)]
ns={'__name__':'domain_gate','__file__':str(source)};exec(compile(raw,str(source),'exec'),ns)
R=pd.read_csv(root/'historical_inputs.csv');fit=lambda v,ref:ref.min()+np.ptp(ref)*(v-v.min())/np.ptp(v);R['web']=fit(R.cpu_util_bitbrains,ns['BASE']);R['inf']=fit(R.gpu_tokens_per_h,ns['Q_INF']);ns['DAYS'].update({f'2024-05-{13+i}':(g.T_db_C.values,g.T_wb_C.values,g.lbmp_USD_per_kWh.values+.06,g.web.values,g.inf.values) for i in range(5) for g in [R.iloc[24*i:24*(i+1)]]})
res=[]
for day in ns['DAYS']:
 db,wb=ns['use'](day)
 G=ns['flows'](ns['xg'],ns['gg'],ns['sg'],3,0,3,db,wb);C=np.where(ns['over']|~G['ok']|(G['P_fac']>ns['P_DC_MAX']),np.inf,G['cost']);a=ns['plan'](C.min(3));get=lambda k:np.broadcast_to(G[k],C.shape);valid=np.isfinite(C);idx=(ns['H'],*a,C.argmin(3)[ns['H'],*a]);
 # Evaluate both canonical wet HX modes at fixed 4K approach; no local-mode pruning before imposing domain conditions.
 strict=np.full_like(C,np.inf);low=np.full_like(C,np.inf);full_wet_outside=0;full_dry_outside=0;count=0
 for mode in [0.,4.]:
  F=ns['flows'](ns['xg'],ns['gg'],ns['sg'],3,0,3,db,wb,mode=mode);V=np.where(ns['over']|~F['ok']|(F['P_fac']>ns['P_DC_MAX']),np.inf,F['cost']);ok=np.isfinite(V);wet=F['Qc_wet']>1e-6;dry=F['Qc_dry']>1e-6;count+=int(ok.sum());full_wet_outside+=int((ok&wet).sum());full_dry_outside+=int((ok&dry).sum());strict=np.minimum(strict,np.where(~wet&~dry,V,np.inf));low=np.minimum(low,np.where(~(dry&(db[:,None,None,None]<12.7)),V,np.inf))
 solve=lambda X:ns['plan'](X.min(3));r=solve(strict);l=solve(low);obj=lambda X,z:None if z is None else float(X[ns['H'],*z,X.argmin(3)[ns['H'],*z]].sum());
 res.append(dict(day=day,nominal_cost=float(C[idx].sum()),strict_native_CHWS_feasible=r is not None,strict_native_CHWS_cost=obj(strict,r),low_ambient_dry_exclusion_feasible=l is not None,low_ambient_dry_exclusion_cost=obj(low,l),finite_modes=count,wet_mechanical_modes_outside_CHWS=full_wet_outside,dry_mechanical_modes_outside_CHWS=full_dry_outside,strict_available_actions=int(np.isfinite(strict).sum()),nominal_selected_low_ambient_dry=int(((get('Qc_dry')[idx]>1e-6)&(db<12.7)).sum())))
 print(res[-1],flush=True)
(root/'domain_screen_results.json').write_text(json.dumps(res,indent=2)+'\n')
