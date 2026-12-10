"""LB02: matched mechanical control grid, independent water closures. Usage: python run_literature_repairs.py /path/to/lit_benchmark [outdir]."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix, eye, kron, vstack
root=Path(sys.argv[1]); out=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parent; out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'src'))
import project_model as pm
import watersplit as ws
weather=pd.read_csv(root/'inputs/shared_weather.csv'); caps=pd.read_csv(root/'results/hard_cap_MILP.csv').groupby('case').cap_m3.first()
shares=np.linspace(0,1,21); nsol=[]; records=[]; hourly=[]
def closures(q,db,wb,tin,tout,flow_m3h):
    # QZ (2006) Eqs 8–10: percent circulating mass; An (2026) Eqs 6–8, eta=.85, rho=1 kg/L.
    rng=tin-tout; dep=db-wb; lift=tin-wb
    with np.errstate(divide='ignore',invalid='ignore'):
        den=7-np.maximum(dep,0)**1.1/lift
        eq8=-.02982+.1665*rng-.006334*lift+.009501*dep
        eq9=-.00849+.1544*rng
        eq10=rng/den
    hfg=2500.9-2.36*(tin+tout)/2
    ans={'QZ8':10*flow_m3h*eq8,'QZ9':10*flow_m3h*eq9,'QZ10':np.where((lift>0)&(den>0),10*flow_m3h*eq10,np.nan),'An85':.85*3600*q/hfg}
    return {k:np.where(q<=1e-8,0,np.where((v>=0)&(rng>0)&(dep>=0)&(lift>0),v,np.nan)) for k,v in ans.items()}
def optimize(v,cap,cost,dist=None,limit=None):
    P,E,valid=v['P'],v['E'],v['ok']; n,k=P.shape; valid=valid&np.isfinite(cost)&np.isfinite(E)&np.isfinite(P); W=np.where(valid,E,0)
    A=[kron(eye(n),np.ones((1,k))),csr_matrix(W.reshape(1,-1))]; lo=[*np.ones(n),-np.inf]; hi=[*np.ones(n),cap]
    if limit is not None:A.append(csr_matrix(dist.reshape(1,-1)));lo.append(-np.inf);hi.append(limit+1e-7)
    r=milp(np.where(valid,cost,0).ravel(),integrality=np.ones(n*k),bounds=Bounds(np.zeros(n*k),valid.ravel().astype(float)),constraints=LinearConstraint(vstack(A).tocsr(),lo,hi),options={'time_limit':10,'mip_rel_gap':1e-8})
    nsol.append((r.status,getattr(r,'mip_gap',None)))
    if r.status!=0:return None,r.status
    j=r.x.reshape(n,k).argmax(1); i=np.arange(n); assert valid[i,j].all() and W[i,j].sum()<=cap+1e-4
    if limit is not None:assert dist[i,j].sum()<=limit+1e-5
    return j,r.status
for case,g in weather.groupby('case',sort=False):
    if case not in caps.index:continue
    g=g.reset_index(drop=True); i=np.arange(len(g));cap=caps[case]*1000; db=g.db.values[:,None];wb=g.wb.values[:,None]
    b=pm.plant(db,wb,1000.,shares[None,:],3,0,False,4.,mech_only=True,boundary='watersplit'); w=closures(b['Qrej'],db,wb,b['Tcw']+b['rng'],b['Tcw'],b['mw']*3.6)
    vs={'C3-W0':b,'C3-QZ10':{**b,'E':w['QZ10']},'C3-An85':{**b,'E':w['An85']},'WS-m1':ws.hybrid(wb,shares[None,:],1000.,1),'WS-m2':ws.hybrid(wb,shares[None,:],1000.,2)}
    for v in vs.values():v['ok']=v['ok']&np.isfinite(v['E']);v['cost']=v['P']*g.price.values[:,None]+3.5*v['E']/1000
    opts={m:optimize(v,cap,v['cost']) for m,v in vs.items()}
    for src,(a,ss) in opts.items():
      for tgt,(opt,ts) in opts.items():
        v=vs[tgt];row=dict(case=case,source=src,target=tgt,cap_m3=cap/1000,source_status=ss,target_status=ts)
        if a is None or opt is None:
            records.append({**row,'outcome':'no source optimum' if a is None else 'no evaluator optimum'});continue
        raw=float(v['E'][i,a].sum()); rawcost=float(v['cost'][i,a].sum()); rawvalid=bool(v['ok'][i,a].all() and np.isfinite(raw) and np.isfinite(rawcost)); rawok=bool(rawvalid and raw<=cap+1e-5); D=np.abs(np.arange(len(shares))[None,:]-a[:,None]); optcost=float(v['cost'][i,opt].sum())
        if rawok:j=a;dist=0
        else:
            j,status=optimize(v,cap,D)
            if j is None:records.append({**row,'outcome':'repair not solved','repair_status':status});continue
            dist=int(D[i,j].sum());j,status=optimize(v,cap,v['cost'],D,dist)
            if j is None:records.append({**row,'outcome':'tie-break not solved','repair_status':status});continue
        c=float(v['cost'][i,j].sum());water=float(v['E'][i,j].sum());flags=v.get('domain',None)
        records.append({**row,'outcome':'unchanged' if rawok else 'repaired','raw_action_valid':rawvalid,'raw_water_m3':raw/1000,'raw_excess_m3':max(0,raw-cap)/1000 if np.isfinite(raw) else np.nan,'raw_cost':rawcost,'repaired_water_m3':water/1000,'repaired_cost':c,'optimum_cost':optcost,'regret_pct':100*(c/optcost-1),'repair_delta':c-rawcost,'steps':dist,'hours_changed':int((a!=j).sum()),'domain_flag_hours':int(flags[i,j].sum()) if flags is not None else None})
        for t in i:hourly.append(dict(case=case,source=src,target=tgt,hour=t,original_share=shares[a[t]],repaired_share=shares[j[t]],optimal_share=shares[opt[t]],repaired_E_L=v['E'][t,j[t]],repaired_P_kW=v['P'][t,j[t]]))
    print(case,{m:int(s) for m,(a,s) in opts.items()},flush=True)
pd.DataFrame(records).to_csv(out/'literature_projection.csv',index=False);pd.DataFrame(hourly).to_csv(out/'literature_hourly.csv',index=False);pd.DataFrame(nsol,columns=['status','gap']).to_csv(out/'solver_status.csv',index=False)
e=pd.read_csv(root/'results/solhycool_conditional_water.csv'); c=closures(e.qwet.values,e.db.values,e.wb.values,e.Twin.values,e.Twout.values,e.flow.values); c['QZ10_previous']=e.QZ10.values
m=[]
for k,p in c.items():
    obs=e.observed_loss.values; valid=np.isfinite(p);m.append(dict(model=k,n=int(valid.sum()),WAPE_pct=100*np.abs(p[valid]-obs[valid]).sum()/obs[valid].sum(),MAE_Lh=np.abs(p[valid]-obs[valid]).mean(),bias_Lh=(p[valid]-obs[valid]).mean()));e[k]=p
assert np.allclose(c['QZ10'],c['QZ10_previous'],rtol=1e-10)
e.to_csv(out/'measured_closures.csv',index=False);pd.DataFrame(m).to_csv(out/'measured_metrics.csv',index=False)
