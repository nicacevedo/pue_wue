"""Native canonical excerpt + previously verified lookup tables.
Run after sibling cooling_gates/native_replay.py and extended_native.py.
"""
import os,sys,pathlib,json,time,numpy as np,pandas as pd
root=pathlib.Path(__file__).resolve().parent
prev=root.parent/'cooling_gates'; os.chdir(prev)
source=prev/'canonical_prefix.py'; raw=source.read_bytes();h=2166136261
for b in raw:h=((h^b)*16777619)&0xffffffff
assert h==585215259 and len(raw)==19914
R=pd.read_csv(root/'historical_inputs.csv') if (root/'historical_inputs.csv').exists() else None
reforder=[(p,w) for p in [1,2,3] for w in range(4)]+[(p,4) for p in [1,2,3]]
res=[]
for setup in ['synthetic_tower','historic_hybrid','historic_tower','synthetic_wet_full_boundary','synthetic_dry_full_boundary','historic_wet_full_boundary','historic_dry_full_boundary']:
 tower=setup.endswith('_tower');hist=setup.startswith('historic');sys.argv=[str(source)]+(['--tower-only'] if tower else [])
 if hist and R is None:continue
 ns={'__name__':'native_gate3','__file__':str(source)};exec(compile(raw,str(source),'exec'),ns)
 if hist:
  assert len(R)==120
  fit=lambda v,ref:ref.min()+np.ptp(ref)*(v-v.min())/np.ptp(v)
  R['web']=fit(R.cpu_util_bitbrains,ns['BASE']);R['inf']=fit(R.gpu_tokens_per_h,ns['Q_INF']);ns['DAYS']={f'2024-05-{13+i}':(g.T_db_C.values,g.T_wb_C.values,g.lbmp_USD_per_kWh.values+.06,g.web.values,g.inf.values) for i in range(5) for g in [R.iloc[24*i:24*(i+1)]]}
 if setup.endswith('full_boundary'):
  tf=1. if 'wet' in setup else 0.;ns['design'](tf);ns['SPLIT']=np.array([tf]);ns['sg']=ns['SPLIT'][None,None,None,:]
 for day in ns['DAYS']:
  db,wb=ns['use'](day)
  for p,w in (reforder if not setup.endswith('full_boundary') else [(3,0)]):
   start=time.perf_counter()
   with np.errstate(all='ignore'):
    G=ns['flows'](ns['xg'],ns['gg'],ns['sg'],p,w,3,db,wb);C=np.where(ns['over']|~G['ok']|(G['P_fac']>ns['P_DC_MAX']),np.inf,G['cost']);a=ns['plan'](C.min(3));valid=np.isfinite(C);row=dict(setup=setup,day=day,p=p,w=w,candidates=int(C.size),feasible_actions=int(valid.sum()),feasible=a is not None)
    if a is not None:
     k,g=a;s=C.argmin(3)[ns['H'],k,g];idx=(ns['H'],k,g,s);get=lambda key:np.broadcast_to(G[key],C.shape);mx=lambda x:float(np.max(np.abs(np.broadcast_to(x,C.shape)[valid])))
     row.update(cost=float(C[idx].sum()),energy_MWh=float(get('P_fac')[idx].sum()/1000),IT_MWh=float(get('P_IT')[idx].sum()/1000),water_m3=float(get('V_cons')[idx].sum()),PUE=float(get('P_fac')[idx].sum()/get('P_IT')[idx].sum()),WUE=float(1000*get('V_cons')[idx].sum()/get('P_IT')[idx].sum()),max_heat_resid=mx(G['Q_plant']-G['Q_wet']-G['Q_dry']),max_water_resid=mx(G['V_wd']-G['V_cons']-G['V_dis']),max_power_resid=mx(G['P_fac']-G['P_IT']-G['P_cool']-G['P_other']),wet_below_freeze=int(((get('Q_rej')[idx]>1e-6)&(get('T_cw')[idx]<0)).sum()),dry_below_native_range=int(((get('Qc_dry')[idx]>1e-6)&(db<12.7)).sum()),train_hours=int(g.sum()),cpu_steps=int(k.sum()),maxT_resid=float(np.max(get('conv_T')[idx])))
    row['seconds']=time.perf_counter()-start;res.append(row);(root/'native_history_results.json').write_text(json.dumps(res,indent=2)+'\n')
  print(setup,day,len(res),flush=True)
