"""Audit LB03 fixed model and workload. Usage: python audit.py EXTRACTED_LB03_CORE OUTPUT."""
import sys,time,numpy as np,pandas as pd
from pathlib import Path
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csr_matrix,kron,eye,vstack,hstack
R=Path(sys.argv[1]);O=Path(sys.argv[2]);O.mkdir(exist_ok=True,parents=True);sys.path.insert(0,str(R/'benchmark/src'));import project_model as pm
s=(R/'benchmark/src/extra_checks.py').read_text();exec(s[s.index('CPU='):s.index('power=[];IT={}')]);cum=np.cumsum(arrivals);lo=np.r_[np.zeros(12),cum[:12]];lo[-1]=cum[-1];L=np.ceil((lo-1e-8)/.1).astype(int);U=np.floor((cum+1e-8)/.1).astype(int)
A=np.array([(b,g,s,z) for b in range(6) for g in (0,1) for s in range(11) for z in (0,1)],int);B,G,S,Z=A.T;k=len(A);I=np.arange(24);N=24*k
H=kron(eye(24),np.ones((1,k))).tocsr();base=vstack([H,kron(csr_matrix(np.tril(np.ones((24,24)))),csr_matrix(B.reshape(1,-1))),csr_matrix(np.tile(G,24).reshape(1,-1))]).tocsr();bl=np.r_[np.ones(24),L,20];bu=np.r_[np.ones(24),U,20]
models={'P1-C1-W1':(1,1,1),'P2-C2-W2':(2,2,2),'P3-C3-W3':(3,3,3),'P3-C3-W4':(3,3,4),'P3-C3-W0':(3,3,0)}
def it(m,x,g):return 1.07*(sum(n*p*f(x,m,c) for n,p,*c in CPU.values())+1.5*sum(n*p*f(inf[:,None],m,c) for n,p,_,*c in GPU_INF.values())+1.5*sum(n*np.where(g,p*f(1.,m,c),idle) for n,p,idle,*c in GPU_TR.values()))
config=pd.read_csv(R/'joint_config.csv').set_index('case');weather=pd.read_csv(R/'benchmark/inputs/shared_weather.csv');hourly=pd.read_csv(R/'joint_hourly.csv');old=pd.read_csv(R/'joint_results.csv');audit=[];solves=[];domains=[];perhour=[]
def solve(v,ok,obj,watercap=None,peak_obj=False,label=''):
 M=base;l=bl.copy();u=bu.copy();obj=np.where(ok,obj,0).ravel();P=np.where(ok,v['P'],0);E=np.where(ok,v['E'],0)
 if watercap is not None:M=vstack([M,csr_matrix(E.reshape(1,-1))]);l=np.r_[l,-np.inf];u=np.r_[u,watercap]
 if peak_obj:
  M=hstack([M,csr_matrix((M.shape[0],1))]);M=vstack([M,hstack([H.multiply(P.ravel()),csr_matrix(-np.ones((24,1)))])]);l=np.r_[l,np.full(24,-np.inf)];u=np.r_[u,np.zeros(24)];obj=np.r_[np.zeros(N),1]
 ub=ok.ravel().astype(float);integ=np.ones(N)
 if peak_obj:ub=np.r_[ub,np.inf];integ=np.r_[integ,0]
 t=time.monotonic();r=milp(obj,integrality=integ,bounds=Bounds(np.zeros(len(ub)),ub),constraints=LinearConstraint(M.tocsr(),l,u),options={'time_limit':12,'mip_rel_gap':1e-6});rec=dict(case=case,label=label,status=r.status,gap=getattr(r,'mip_gap',None),seconds=time.monotonic()-t,objective=r.fun,peak_kW=np.nan,water_m3=np.nan,cost=np.nan)
 if r.x is not None:
  j=r.x[:N].reshape(24,k).argmax(1);assert ok[I,j].all() and np.all(np.cumsum(B[j])>=L) and np.all(np.cumsum(B[j])<=U) and bl[-1]<=G[j].sum()<=bu[-1]
  rec.update(peak_kW=v['P'][I,j].max(),water_m3=v['E'][I,j].sum()/1000,cost=v['cost'][I,j].sum(),training_hours=int(G[j].sum()));assert watercap is None or rec['water_m3']<=watercap/1000+1e-6
 solves.append(rec);print(case,label,rec['status'],rec['peak_kW'],rec['water_m3'],flush=True)
def stage_mask(v,kind,db):
 c=pm.CURVES[kind];sink=np.maximum(v['Tcw'],18) if kind=='w' else np.broadcast_to(db,v['P'].shape);a=v['cap_w'] if kind=='w' else v['cap_d'];share=S[None,:]/10 if kind=='w' else 1-S[None,:]/10;phi=v['phi_w'] if kind=='w' else v['phi_d'];q=v['Qload']*share*(1-phi);x=12;y=np.clip(sink,*c['y']);xa,ya=c['rating'];cap=a/4*pm.biq(c['cap'],x,y)/pm.biq(c['cap'],x,ya);eir=pm.biq(c['eir'],x,y)/(c['cop']*pm.biq(c['eir'],xa,ya)*pm.quad(c['plr'],1));need=np.clip(np.ceil(q/cap-1e-9),1,4);ps=[];rs=[]
 for n in range(1,5):
  r=q/(n*cap);rs.append(r);p=n*cap*eir*pm.quad(c['plr'],np.maximum(r,c['lo']))*np.minimum(r/c['lo'],1.);ps.append(np.where(n>=need,p,np.inf))
 n=np.argmin(ps,axis=0)+1;plr=q/(n*cap);active=q>.01;low,high=(18,32) if kind=='w' else (29.44,48.89);t=(sink>=low-1e-8)&(sink<=high+1e-8);p=(plr>=.15-1e-9)&(plr<=1+1e-9);r=np.array(rs);anyp=np.any((r>=.15-1e-9)&(r<=1+1e-9),axis=0)
 return ~active|t,~active|(t&p),~active|(t&anyp)
for case,conf in config.iterrows():
 w=weather[weather.case==case].sort_values('hour');db=w.db.values[:,None];wb=w.wb.values[:,None];price=w.price.values[:,None];peak=conf.peak_it_kW;cap=conf.cap_m3*1000;vs={}
 for m,(p,c,e) in models.items():
  v=pm.plant(db,wb,it(p,xweb[:,None]+.1*B[None,:],G[None,:]),S[None,:]/10,c,e,Z[None,:].astype(bool),4.,peak=peak,capshare=(.5,.5));v['basic']=v['ok']&(xweb[:,None]+.1*B[None,:]<=.8+1e-9)&((Z[None,:]==0)|(c>=2));v['valid']=v['basic']&(v['P']<=2550);v['cost']=v['P']*price+3.5*v['E']/1000;vs[m]=v
  solve(v,v['valid'],v['cost'],cap,label=m+' strict workload optimum')
 p=vs['P1-C1-W1'];solve(p,p['valid'],p['E'],label='P1 minimum water at 2550 kW');solve(p,p['basic'],p['P'],peak_obj=True,label='P1 minimum peak no water limit');solve(p,p['basic'],p['P'],cap,peak_obj=True,label='P1 minimum peak with water cap')
 ref=vs['P3-C3-W0'];masks=[stage_mask(ref,k,db) for k in ('w','d')]
 for j,label in enumerate(['new catalog temperature only','new catalog temperature+PLR legacy stage','new catalog temperature+PLR any stage proxy']):
  ok=ref['valid']&masks[0][j]&masks[1][j];n=ok.sum(1);domains.append(dict(case=case,screen=label,actions=int(ok.sum()),numerical_actions=int(ref['valid'].sum()),hours_without_action=int((n==0).sum()),min_actions=int(n.min())))
  for t,a in enumerate(n):perhour.append(dict(case=case,screen=label,hour=t,valid_actions=int(a),numerical_actions=int(ref['valid'][t].sum()),db=float(db[t,0]),wb=float(wb[t,0])))
  if n.min()>0:
   solve(ref,ok,ref['E'],label=label+' min water');solve(ref,ok,ref['cost'],cap,label=label+' cap feasibility')
   if j==0:
    # Coverage-only diagnostic, not a repair: relax completed training to quantify what the screen permits.
    bl[-1]=0;bu[-1]=24
    solve(ref,ok,-np.broadcast_to(G,ok.shape),label='domain screen max training with all CPU work');solve(ref,ok,-np.broadcast_to(G,ok.shape),cap,label='domain screen max training with all CPU work and water cap');bl[-1]=bu[-1]=20
 for (m,policy),g in hourly[hourly.case==case].groupby(['model','policy']):
  g=g.sort_values('hour');cmd=np.column_stack([np.rint(g.batch/.1),g.training,np.rint(g.share*10),g.hx]).astype(int);j=np.array([np.flatnonzero((A==u).all(1))[0] for u in cmd]);r=old[(old.case==case)&(old.model==m)&(old.policy==policy)].iloc[0];v=ref;ce=np.cumsum(g.batch);pv=vs[m];ok=v['valid'][I,j].all() and v['E'][I,j].sum()<=cap+1e-5
  audit.append(dict(case=case,model=m,policy=policy,early_max_fleet_h=max(0,float(np.max(ce-cum))),late_max_fleet_h=max(0,float(np.max(lo-ce))),work_total=float(g.batch.sum()),train_hours=int(g.training.sum()),ref_max_power_delta_kW=float(np.max(abs(v['P'][I,j]-g.P))),ref_max_water_delta_L=float(np.max(abs(v['E'][I,j]-g.E))),ref_cost_delta_USD=float(v['cost'][I,j].sum()-r.cost),ref_feasible=bool(ok),reported_feasible=r.outcome=='feasible',planner_feasible_if_original=bool(pv['valid'][I,j].all() and pv['E'][I,j].sum()<=cap+1e-5) if policy=='original' else None))
 for nm,rows in [('schedule_audit',audit),('strict_and_relaxation_solves',solves),('domain_screen',domains),('domain_hourly',perhour)]:pd.DataFrame(rows).to_csv(O/(nm+'.csv'),index=False)
