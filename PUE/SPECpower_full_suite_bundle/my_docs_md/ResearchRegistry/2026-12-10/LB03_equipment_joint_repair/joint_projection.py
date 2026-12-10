"""Coarse joint workload, cooling and water projection. Full hindsight; no costs for switching."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix,kron,eye,vstack
R=Path(__file__).parent; ROOT=Path(sys.argv[1]);sys.path.insert(0,str(ROOT/'src'));import project_model as pm
src=(ROOT/'src/extra_checks.py').read_text();exec(src[src.index('CPU='):src.index('power=[];IT={}')])
step=.1;cum=np.rint(np.cumsum(arrivals)/step).astype(int);lo=np.r_[np.zeros(12),cum[:12]];lo[-1]=cum[-1];hi=cum
A=np.array([(b,g,s,z) for b in range(6) for g in (0,1) for s in range(11) for z in (0,1)],int);B,G,S,Z=A.T;k=len(A);i=np.arange(24)
def it(m,x,g,inf):
 return 1.07*(sum(n*p*f(x,m,c) for n,p,*c in CPU.values())+1.5*sum(n*p*f(inf,m,c) for n,p,_,*c in GPU_INF.values())+1.5*sum(n*np.where(g,p*f(1.,m,c),idle) for n,p,idle,*c in GPU_TR.values()))
peak=float(it(3,1,1,inf.max()));print('peak',peak,'actions',k,flush=True)
base=vstack([kron(eye(24),np.ones((1,k))),kron(csr_matrix(np.tril(np.ones((24,24)))),csr_matrix(B.reshape(1,-1))),csr_matrix(np.tile(G,24).reshape(1,-1))]).tocsr();bl=np.r_[np.ones(24),lo,20];bu=np.r_[np.ones(24),hi,20]
models={'P1-C1-W1':(1,1,1),'P2-C2-W2':(2,2,2),'P3-C3-W3':(3,3,3),'P3-C3-W4':(3,3,4),'P3-C3-W0':(3,3,0)};logs=[];records=[];hourly=[];configs=[]
def solve(v,obj,cap,label,D=None,lim=None):
 ok=v['valid'];M=base;l=bl.copy();u=bu.copy()
 if cap is not None:M=vstack([M,csr_matrix(np.where(ok,v['E'],0).reshape(1,-1))]);l=np.r_[l,-np.inf];u=np.r_[u,cap]
 if lim is not None:M=vstack([M,csr_matrix(D.reshape(1,-1))]);l=np.r_[l,-np.inf];u=np.r_[u,lim+1e-7]
 t=time.perf_counter();r=milp(np.where(ok,obj,0).ravel(),integrality=np.ones(24*k),bounds=Bounds(np.zeros(24*k),ok.ravel().astype(float)),constraints=LinearConstraint(M.tocsr(),l,u),options={'time_limit':5,'mip_rel_gap':1e-6});logs.append(dict(case=case,label=label,status=r.status,gap=getattr(r,'mip_gap',None),seconds=time.perf_counter()-t));print(label,r.status,getattr(r,'mip_gap',None),flush=True)
 if r.x is None:return None
 j=r.x.reshape(24,k).argmax(1);a=A[j];assert ok[i,j].all() and (np.cumsum(a[:,0])>=lo).all() and (np.cumsum(a[:,0])<=hi).all() and a[:,1].sum()==20
 if cap is not None:assert v['E'][i,j].sum()<=cap+1e-4
 if lim is not None:assert D[i,j].sum()<=lim+1e-6
 return j

def counts(j,v):
 b,g,s,z=A[j].T;prev=np.r_[1,g[:-1]];w=v['phi_w'][i,j];d=v['phi_d'][i,j];sw=lambda a:int(np.count_nonzero(np.diff(a.astype(int))))
 return dict(interruptions=int(((prev==1)&(g==0)).sum()),restarts=int(((prev==0)&(g==1)).sum()),paused_hours=int((g==0).sum()),wet_share_changes=sw(s),hx_permission_changes=sw(z),wet_econ_transitions=sw(w>1e-6),dry_econ_transitions=sw(d>1e-6),wet_mechanical_transitions=sw((s>0)&(w<1-1e-6)),dry_mechanical_transitions=sw((s<10)&(d<1-1e-6)))
for case,df in pd.read_csv(ROOT/'inputs/shared_weather.csv').groupby('case',sort=False):
 if case not in ['hot-dry','hot-humid','mild']:continue
 print(case,flush=True);db=df.db.values[:,None];wb=df.wb.values[:,None];price=df.price.values[:,None];vs={}
 for m,(p,c,w) in models.items():
  P=it(p,xweb[:,None]+step*B[None,:],G[None,:],inf[:,None]);v=pm.plant(db,wb,P,S[None,:]/10,c,w,Z[None,:].astype(bool),4.,peak=peak,capshare=(.5,.5));v['valid']=v['ok']&(v['P']<=2550)&(xweb[:,None]+step*B[None,:]<=.8+1e-9)&((Z[None,:]==0)|(c>=2));v['cost']=v['P']*price+3.5*v['E']/1000;vs[m]=v
 ref=vs['P3-C3-W0'];jmin=solve(ref,ref['E'],None,'minimum water');jcost=solve(ref,ref['cost'],None,'unconstrained cost')
 if jmin is None or jcost is None:continue
 wmin=ref['E'][i,jmin].sum();wcost=ref['E'][i,jcost].sum();cap=wmin+.35*(wcost-wmin);configs.append(dict(case=case,peak_it_kW=peak,min_m3=wmin/1000,unconstrained_m3=wcost/1000,cap_m3=cap/1000))
 opts={m:solve(v,v['cost'],cap,m+' optimum') for m,v in vs.items()};opt=opts['P3-C3-W0']
 if opt is None:continue
 cstar=ref['cost'][i,opt].sum()
 for m,j in opts.items():
  if j is None:records.append(dict(case=case,model=m,policy='original',outcome='source no solution'));continue
  rawE=ref['E'][i,j].sum();rawC=ref['cost'][i,j].sum();rawok=ref['valid'][i,j].all() and rawE<=cap+1e-5;D=np.abs(A[None,:,:]-A[j,None,:]).sum(2);pol={'original':j,'reference_optimum':opt}
  for label,lock in [('cooling_only',True),('joint',False)]:
   r={**ref,'valid':ref['valid'].copy()};
   if lock:r['valid']&=(B[None,:]==B[j,None])&(G[None,:]==G[j,None])
   if rawok:rep=j
   else:
    n=solve(r,D,cap,m+' '+label+' distance');rep=None if n is None else solve(r,ref['cost'],cap,m+' '+label+' cost',D,D[i,n].sum())
   if rep is not None:pol[label]=rep
   else:records.append(dict(case=case,model=m,policy=label,outcome='no repair solved',raw_excess_m3=max(0,rawE-cap)/1000,raw_invalid_hours=int((~ref['valid'][i,j]).sum())))
  for label,jj in pol.items():
   cost=ref['cost'][i,jj].sum();water=ref['E'][i,jj].sum();ok=ref['valid'][i,jj].all() and water<=cap+1e-5
   records.append(dict(case=case,model=m,policy=label,outcome='feasible' if ok else 'infeasible',cap_m3=cap/1000,water_m3=water/1000,energy_MWh=ref['P'][i,jj].sum()/1000,peak_kW=ref['P'][i,jj].max(),cost=cost,regret_pct=100*(cost/cstar-1) if ok else np.nan,delta_cost=cost-rawC,distance=D[i,jj].sum(),hours_changed=int((jj!=j).sum()),batch_changed_hours=int((B[jj]!=B[j]).sum()),training_changed_hours=int((G[jj]!=G[j]).sum()),raw_excess_m3=max(0,rawE-cap)/1000,raw_invalid_hours=int((~ref['valid'][i,j]).sum()),domain_flags=int(ref['domain'][i,jj].sum()),batch_units=int(B[jj].sum()),training_hours=int(G[jj].sum()),**counts(jj,ref)))
   for t in i:hourly.append(dict(case=case,model=m,policy=label,hour=t,batch=B[jj[t]]*step,training=G[jj[t]],share=S[jj[t]]/10,hx=Z[jj[t]],P=ref['P'][t,jj[t]],E=ref['E'][t,jj[t]]))
 for name,x in [('joint_results',records),('joint_hourly',hourly),('joint_solver_log',logs),('joint_config',configs)]:pd.DataFrame(x).to_csv(R/(name+'.csv'),index=False)
