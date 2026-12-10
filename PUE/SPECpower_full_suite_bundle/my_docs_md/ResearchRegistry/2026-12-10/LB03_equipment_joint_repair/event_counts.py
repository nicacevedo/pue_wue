"""Audit active unit count and hourly transitions, NOT equipment identity/startup telemetry.
Uses the numerical reference exactly as in the joint pilot; counts no costs.
"""
import sys,numpy as np,pandas as pd
from pathlib import Path
R=Path(__file__).parent;root=Path(sys.argv[1]);sys.path.insert(0,str(root/'src'));import project_model as pm
src=(root/'src/extra_checks.py').read_text();exec(src[src.index('CPU='):src.index('power=[];IT={}')]);peak=pd.read_csv(R/'joint_config.csv').peak_it_kW.iloc[0]
a=pd.read_csv(R/'joint_hourly.csv');weather=pd.read_csv(root/'inputs/shared_weather.csv');results=[];hourly=[]
def stage(q,kind,sink,capacity,Ts=12):
 c=pm.CURVES[kind];x=Ts;y=np.clip(sink,*c['y']);xa,ya=c['rating'];capi=capacity/4*pm.biq(c['cap'],x,y)/pm.biq(c['cap'],x,ya);eir=pm.biq(c['eir'],x,y)/(c['cop']*pm.biq(c['eir'],xa,ya)*pm.quad(c['plr'],1.));need=np.clip(np.ceil(q/capi-1e-9),1,4);p=[]
 for n in range(1,5):
  r=q/(n*capi);pn=n*capi*eir*pm.quad(c['plr'],np.maximum(r,c['lo']))*np.minimum(r/c['lo'],1.);p.append(np.where(n>=need,pn,np.inf))
 p=np.array(p);n=np.argmin(p,axis=0)+1;val=np.min(p,axis=0);return np.where(q>1e-8,n,0),np.where(q>1e-8,val,0)
for (case,model,policy),g in a.groupby(['case','model','policy'],sort=False):
 g=g.sort_values('hour');w=weather[weather.case==case].sort_values('hour');db=w.db.to_numpy();wb=w.wb.to_numpy();x=xweb+g.batch.to_numpy();tr=g.training.to_numpy();share=g.share.to_numpy();z=g.hx.to_numpy().astype(bool);P=1.07*(sum(n*p*f(x,3,c) for n,p,*c in CPU.values())+1.5*sum(n*p*f(inf,3,c) for n,p,_,*c in GPU_INF.values())+1.5*sum(n*np.where(tr,p*f(1.,3,c),idle) for n,p,idle,*c in GPU_TR.values()))
 v=pm.plant(db,wb,P,share,3,0,z,4.,peak=peak,capshare=(.5,.5));assert np.max(np.abs(v['P']-g.P))<.11 and np.max(np.abs(v['E']-g.E))<.11
 nw,pw=stage(v['Qload']*share*(1-v['phi_w']),'w',np.maximum(v['Tcw'],18),v['cap_w']);nd,pd_=stage(v['Qload']*(1-share)*(1-v['phi_d']),'d',db,v['cap_d']);err=float(max(np.max(np.abs(pw-v['Pch_w'])),np.max(np.abs(pd_-v['Pch_d']))));
 # Ignore numerically negligible refrigeration (<0.01 kW) in event counts, not in optimizer.
 nw=np.where(v['Qload']*share*(1-v['phi_w'])>0.01,nw,0);nd=np.where(v['Qload']*(1-share)*(1-v['phi_d'])>0.01,nd,0)
 on=np.r_[1,tr[:-1]];changes=np.column_stack([np.diff(share)!=0,np.diff(z)!=0,np.diff(nw)!=0,np.diff(nd)!=0,np.diff((share>0)&(v['phi_w']>1e-6))!=0,np.diff((share<1)&(v['phi_d']>1e-6))!=0]);dw=np.diff(nw);dd=np.diff(nd)
 results.append(dict(case=case,model=model,policy=policy,interruption_count=int(((on==1)&(tr==0)).sum()),restart_count=int(((on==0)&(tr==1)).sum()),paused_hours=int((tr==0).sum()),wet_share_change_periods=int(changes[:,0].sum()),hx_permission_change_periods=int(changes[:,1].sum()),wet_stage_change_periods=int(changes[:,2].sum()),dry_stage_change_periods=int(changes[:,3].sum()),wet_econ_change_periods=int(changes[:,4].sum()),dry_econ_change_periods=int(changes[:,5].sum()),any_cooling_change_periods=int(changes.any(1).sum()),min_unit_starts=int(np.maximum(dw,0).sum()+np.maximum(dd,0).sum()),min_unit_stops=int(np.maximum(-dw,0).sum()+np.maximum(-dd,0).sum()),stage_power_max_abs_error_kW=err))
 for t in range(24):hourly.append(dict(case=case,model=model,policy=policy,hour=t,wet_active_units=nw[t],dry_active_units=nd[t],wet_econ_share=v['phi_w'][t] if share[t]>0 else 0,dry_econ_share=v['phi_d'][t] if share[t]<1 else 0,wet_share=share[t],DB_C=db[t],ECWT_C=max(v['Tcw'][t],18),Zhang_wet_temperature_covered=bool(nw[t]==0 or 18<=max(v['Tcw'][t],18)<=32),Carrier_dry_temperature_covered=bool(nd[t]==0 or 29.44<=db[t]<=48.89),training=tr[t],hx_permission=int(z[t])))
pd.DataFrame(results).to_csv(R/'event_counts.csv',index=False);pd.DataFrame(hourly).to_csv(R/'event_hourly.csv',index=False);print(pd.DataFrame(results).query("policy=='joint'").to_string(index=False));print('max stage power disagreement',pd.DataFrame(results).stage_power_max_abs_error_kW.max())
