"""Audit actual selected reference chiller states against the two new catalog temperature/PLR maps.
Same legacy available capacity and stages for conditional power comparison; not native equipment sizing or flow certification.
"""
import sys,numpy as np,pandas as pd
from pathlib import Path
from scipy.interpolate import RegularGridInterpolator
R=Path(__file__).parent;root=Path(sys.argv[1]);sys.path.insert(0,str(root/'src'));import project_model as pm
src=(root/'src/extra_checks.py').read_text();exec(src[src.index('CPU='):src.index('power=[];IT={}')]);peak=pd.read_csv(R/'joint_config.csv').peak_it_kW.iloc[0];weather=pd.read_csv(root/'inputs/shared_weather.csv');a=pd.read_csv(R/'joint_hourly.csv').query("policy=='joint'");ev=pd.read_csv(R/'event_hourly.csv').query("policy=='joint'");a=a.merge(ev,on=['case','model','policy','hour'],validate='one_to_one');z=pd.read_csv(R/'zhang_table5.csv');zpl=pd.read_csv(R/'zhang_table4.csv');zg=z.pivot(index='CHWS_C',columns='ECWT_C',values='COP');zi=RegularGridInterpolator((zg.index.to_numpy(),zg.columns.to_numpy()),zg.values,bounds_error=False,fill_value=np.nan);rows=[]
for (case,model),g in a.groupby(['case','model'],sort=False):
 g=g.sort_values('hour');w=weather[weather.case==case].sort_values('hour');db=w.db.to_numpy();wb=w.wb.to_numpy();x=xweb+g.batch.to_numpy();tr=g.training_x.to_numpy();s=g.share.to_numpy();hx=g.hx.to_numpy().astype(bool);P=1.07*(sum(n*p*f(x,3,c) for n,p,*c in CPU.values())+1.5*sum(n*p*f(inf,3,c) for n,p,_,*c in GPU_INF.values())+1.5*sum(n*np.where(tr,p*f(1.,3,c),idle) for n,p,idle,*c in GPU_TR.values()));v=pm.plant(db,wb,P,s,3,0,hx,4.,peak=peak,capshare=(.5,.5));
 for k,ncol,sink,lo,hi,ph in [('w','wet_active_units',np.maximum(v['Tcw'],18),18,32,v['phi_w']),('d','dry_active_units',db,29.44,48.89,v['phi_d'])]:
  c=pm.CURVES[k];n=g[ncol].to_numpy();q=v['Qload']*(s if k=='w' else 1-s)*(1-ph);cap=v['cap_w'] if k=='w' else v['cap_d'];a0=cap/4*pm.biq(c['cap'],12,np.clip(sink,*c['y']))/pm.biq(c['cap'],12,c['rating'][1]);r=np.divide(q,n*a0,out=np.zeros_like(q),where=n>0);active=n>0;tcok=active&(sink>=lo-1e-8)&(sink<=hi+1e-8);plok=tcok&(r>=.15-1e-9)&(r<=1+1e-9)
  if k=='w':cop=zi(np.column_stack([np.full(24,12),sink]));pn=n*a0/cop*np.interp(r,zpl.PLR,zpl.full_power_fraction)
  else:cop=2.9/np.clip(pm.biq([.9587729048,-.0221628666,.0015913506,-.0166246578,.0007154719,-.0007694163],12,sink),.7578,1.6363);pn=q/cop
  pn=np.where(plok,pn,np.nan);old=v['Pch_w'] if k=='w' else v['Pch_d'];
  for t in range(24):rows.append(dict(case=case,model=model,hour=t,branch=k,active=bool(active[t]),CHWS_C=12,sink_C=sink[t],n_units=int(n[t]),load_kW=q[t],available_capacity_per_unit_legacy_kW=a0[t],PLR_legacy=r[t],new_temp_domain=bool(tcok[t]),new_temp_PLR_domain=bool(plok[t]),legacy_chiller_kW=old[t],matched_capacity_catalog_kW=pn[t],flow_validated=False))
d=pd.DataFrame(rows);d.to_csv(R/'domain_demand.csv',index=False);m=[]
for (case,branch),v in d.groupby(['case','branch']):
 v=v[v.active];a=v[v.new_temp_PLR_domain];m.append(dict(case=case,branch=branch,active_branch_hours=len(v),temperature_supported_hours=int(v.new_temp_domain.sum()),temperature_and_PLR_supported_hours=len(a),conditional_chiller_power_WAPE_pct=100*(a.matched_capacity_catalog_kW-a.legacy_chiller_kW).abs().sum()/a.legacy_chiller_kW.sum() if len(a) else np.nan,min_sink_C=v.sink_C.min(),max_sink_C=v.sink_C.max(),min_PLR=v.PLR_legacy.min(),max_PLR=v.PLR_legacy.max()))
pd.DataFrame(m).to_csv(R/'domain_demand_summary.csv',index=False);print(pd.DataFrame(m).to_string(index=False))
