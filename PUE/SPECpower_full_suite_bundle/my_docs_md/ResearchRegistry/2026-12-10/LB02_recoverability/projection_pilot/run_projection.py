"""LB01 projection pilot; python run_projection.py /path/to/lit_benchmark. Numerical reference only."""
from pathlib import Path
import sys,time
import numpy as np,pandas as pd
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csr_matrix,vstack,kron,eye
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/lit_benchmark');OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'));import project_model as pm
weather=pd.read_csv(ROOT/'inputs/shared_weather.csv');old=pd.read_csv(ROOT/'results/hard_cap_MILP.csv')
models=['C1-W1','C2-W2','C3-W3','C3-W4','C3-W0']; rows=[];hourly=[];checks=[];solves=[];domains=[]
def solve(cost,valid,E,cap,dist=None,maxdist=None):
 n,k=cost.shape;valid=valid&np.isfinite(cost)&np.isfinite(E);C=np.where(valid,cost,0);W=np.where(valid,E,0)
 A=[kron(eye(n),np.ones((1,k))),csr_matrix(W.reshape(1,-1))];lo=[*np.ones(n),-np.inf];hi=[*np.ones(n),cap]
 if maxdist is not None:A.append(csr_matrix(dist.reshape(1,-1)));lo.append(-np.inf);hi.append(maxdist+1e-7)
 start=time.perf_counter();r=milp(C.ravel(),integrality=np.ones(n*k),bounds=Bounds(np.zeros(n*k),valid.ravel().astype(float)),constraints=LinearConstraint(vstack(A).tocsr(),lo,hi),options={'time_limit':5,'mip_rel_gap':1e-7});solves.append(dict(status=r.status,gap=getattr(r,'mip_gap',np.nan),seconds=time.perf_counter()-start))
 if r.x is None:return None
 j=np.argmax(r.x.reshape(n,k),axis=1);i=np.arange(n);assert valid[i,j].all() and W[i,j].sum()<=cap+1e-4 and (maxdist is None or dist[i,j].sum()<=maxdist+1e-5)
 return j

def candidates(g,m,k):
 a=np.array([(s,hx) for s in np.linspace(0,1,21) for hx in ([0] if m==1 else [0,1])]);v=pm.plant(g.db.values[:,None],g.wb.values[:,None],1000.,a[None,:,0],m,k,a[None,:,1].astype(bool),4.)
 v['acts']=a;v['cost']=v['P']*g.price.values[:,None]+3.5*v['E']/1000;return v

def run(g,cap,vs,plans,src,tgt,hx_weight=1,kind='L1',frontier=False):
 n=len(g);i=np.arange(n);v=vs[tgt];a=vs[src]['acts'][plans[src]];b=v['acts'];lookup={tuple(x):j for j,x in enumerate(b)};j0=np.array([lookup.get(tuple(x),-1) for x in a]);mapped=(j0>=0).all();safe=np.maximum(j0,0)
 rawcost=v['cost'][i,safe].sum() if mapped else np.nan;rawwater=v['E'][i,safe].sum()/1000 if mapped else np.nan;rawok=bool(mapped and v['ok'][i,safe].all() and rawwater<=cap/1000+1e-8)
 sd=np.abs(np.rint(b[None,:,0]*20)-np.rint(a[:,None,0]*20));hd=(b[None,:,1]!=a[:,None,1]).astype(int);D=sd+hx_weight*hd if kind=='L1' else (sd+hd>0).astype(int)
 opt=plans[tgt];cstar=v['cost'][i,opt].sum();dopt=D[i,opt].sum()
 if rawok:j=safe;mind=0
 else:
  j=solve(D,v['ok'],v['E'],cap)
  if j is None:return
  mind=D[i,j].sum();j=solve(v['cost'],v['ok'],v['E'],cap,D,mind)
 if j is None:return
 def rec(j,policy):
  x=b[j];c=v['cost'][i,j].sum();w=v['E'][i,j].sum()/1000
  return dict(case=g.case.iloc[0],source=src,target=tgt,kind=kind,hx_weight=hx_weight,policy=policy,cap_m3=cap/1000,raw_mapped=mapped,raw_feasible=rawok,raw_ref_m3=rawwater,raw_ref_cost=rawcost,raw_excess_m3=max(0,rawwater-cap/1000) if mapped else np.nan,ref_opt_cost=cstar,cost=c,water_m3=w,energy_MWh=v['P'][i,j].sum()/1000,regret_pct=100*(c/cstar-1),repair_delta_dollars=c-rawcost,distance=D[i,j].sum(),mean_abs_share_change=np.abs(x[:,0]-a[:,0]).mean(),hours_changed=int(np.any(x!=a,axis=1).sum()),hx_switches=int((x[:,1]!=a[:,1]).sum()),domain_flag_hours=int(v['domain'][i,j].sum()),min_distance=mind,original_pred_cost=vs[src]['cost'][i,plans[src]].sum())
 rows.extend([rec(j,'nearest'),rec(opt,'reopt')])
 if kind=='L1' and hx_weight==1 and tgt=='C3-W0':
  for t in i:hourly.append(dict(case=g.case.iloc[0],source=src,hour=t,original_s=a[t,0],original_hx=a[t,1],repaired_s=b[j[t],0],repaired_hx=b[j[t],1],optimal_s=b[opt[t],0],optimal_hx=b[opt[t],1],raw_water_L=v['E'][t,safe[t]] if mapped else np.nan,repaired_water_L=v['E'][t,j[t]],raw_cost=v['cost'][t,safe[t]] if mapped else np.nan,repaired_cost=v['cost'][t,j[t]],optimal_cost=v['cost'][t,opt[t]],domain=v['domain'][t,j[t]]))
 if frontier:
  for budget in sorted(set([mind,mind+1,mind+3,mind+6,max(mind,dopt)])):
   k=solve(v['cost'],v['ok'],v['E'],cap,D,budget)
   if k is not None:rows.append({**rec(k,'budgeted'),'budget':budget})
for case,g in weather.groupby('case',sort=False):
 g=g.reset_index(drop=True);o=old[old.case==case]
 if o.empty:continue
 cap=o.cap_m3.iloc[0]*1000;print(case,flush=True);vs={s:candidates(g,int(s[1]),int(s[-1])) for s in models};plans={s:solve(v['cost'],v['ok'],v['E'],cap) for s,v in vs.items()};assert all(j is not None for j in plans.values());i=np.arange(len(g))
 for s in models:
  j=plans[s];v=vs[s];r=o[o.model==s].iloc[0];c=v['cost'][i,j].sum();checks.append(dict(case=case,model=s,old_cost=r.cost,new_cost=c,abs_delta=abs(c-r.cost),old_pred_m3=r.pred_m3,new_pred_m3=v['E'][i,j].sum()/1000));assert abs(c-r.cost)<.02,(case,s,c,r.cost)
 for src in models:run(g,cap,vs,plans,src,'C3-W0',frontier=case=='hot-dry' and src in models[:-1])
 if case=='hot-dry':
  for tgt in models[:-1]:
   for src in models:run(g,cap,vs,plans,src,tgt)
  for src in models[:-1]:
   for w in [0,4]:run(g,cap,vs,plans,src,'C3-W0',hx_weight=w)
   run(g,cap,vs,plans,src,'C3-W0',kind='Hamming')
 ref=vs['C3-W0'];valid=ref['ok']&~ref['domain'];domains.append(dict(case=case,empty_hours=int((~valid.any(1)).sum())));print(domains[-1],flush=True)
 for name,data in [('projection_results',rows),('hourly_repairs',hourly),('baseline_reproduction',checks),('solver_log',solves),('domain_screen',domains)]:pd.DataFrame(data).to_csv(OUT/(name+'.csv'),index=False)
