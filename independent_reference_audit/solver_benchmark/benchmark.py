"""Matched discrete-action benchmark. Canonical DP, SciPy/HiGHS, optional Gurobi.
Synthetic action costs (not canonical cooling simulation outputs). Run with Python numpy scipy.
"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np, scipy, itertools, time, json, pathlib, ast, warnings, platform
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix
try:
 import gurobipy as gp
 env=gp.Env(empty=True);env.setParam('OutputFlag',0);env.start();gurobi='available'
except Exception as e:gp=None;gurobi=str(e)
# Canonical plan(), source blob c2dfb04b5bc52be1da418ed8eb09b2fea862093d.
def plan(cost):
    V = np.full((S + 1, H_TR + 1), np.inf); V[0, 0] = 0; args = []
    s, h = np.arange(S + 1), np.arange(H_TR + 1)
    for t, c in enumerate(cost):
        best, arg = np.full_like(V, np.inf), np.zeros(V.shape, int)
        for k, g in itertools.product(range(min(len(c), S + 1)), (0, 1)):
            v = np.full_like(V, np.inf); v[k:, g:] = V[:S + 1 - k, :H_TR + 1 - g] + c[k, g]
            arg = np.where(v < best, 2 * k + g, arg); best = np.minimum(best, v)
        best[(s < LO[t]) | (s > HI[t])] = np.inf
        best[:, (h < LO_T[t]) | (h > HI_T[t])] = np.inf
        V = best; args.append(arg)
    if not np.isfinite(V[S, H_TR]): return None
    ks, gs, i, j = [], [], S, H_TR
    for arg in reversed(args):
        k, g = divmod(arg[i, j], 2); ks.append(k); gs.append(g); i -= k; j -= g
    return np.array(ks[::-1]), np.array(gs[::-1])
path=pathlib.Path('PUE/SPECpower_full_suite_bundle/cooling_sim.py')
if path.exists():
 fn=next(x for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='plan');exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),globals())
def validate(c,ix,b,w=None,cap=None):
 lo,hi,lt,ht=b;ix=ix[np.argsort(ix[:,0])];assert np.array_equal(ix[:,0],np.arange(len(lo)));s=ix[:,1].cumsum();h=ix[:,2].cumsum();assert np.all((lo<=s)&(s<=hi)&(lt<=h)&(h<=ht));assert np.isfinite(c[tuple(ix.T)]).all()
 if w is not None:assert w[tuple(ix.T)].sum()<=cap+1e-6
 return float(c[tuple(ix.T)].sum())
def solve(c,b,method,w=None,cap=None,limit=3):
 global S,H_TR,LO,HI,LO_T,HI_T
 LO,HI,LO_T,HI_T=b;S,H_TR=int(HI[-1]),int(HI_T[-1]);T=len(LO);start=time.perf_counter()
 if method=='DP':
  a=plan(c);ix=None if a is None else np.c_[np.arange(T),*a];return dict(status='infeasible' if a is None else 'optimal',objective=None if a is None else validate(c,ix,b),seconds=time.perf_counter()-start,actions=None if ix is None else ix.tolist())
 idx=np.argwhere(np.isfinite(c));n=len(idx);r=[];col=[];v=[]
 for j,(t,k,g,*_) in enumerate(idx):
  r.append(t);col.append(j);v.append(1)
  for tau in range(t,T):
   if k:r.append(T+tau);col.append(j);v.append(k)
   if g:r.append(2*T+tau);col.append(j);v.append(g)
 l=np.r_[np.ones(T),LO,LO_T];u=np.r_[np.ones(T),HI,HI_T]
 if w is not None:r.extend([3*T]*n);col.extend(range(n));v.extend(w[tuple(idx.T)]);l=np.r_[l,-np.inf];u=np.r_[u,cap]
 A=coo_matrix((v,(r,col)),shape=(len(l),n)).tocsr();obj=c[tuple(idx.T)];build=time.perf_counter()-start
 if not n:return dict(status='infeasible',objective=None,seconds=build,nvars=0)
 if method=='HiGHS':
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',RuntimeWarning);res=milp(obj,integrality=np.ones(n),bounds=Bounds(0,1),constraints=LinearConstraint(A,l,u),options={'mip_rel_gap':0,'time_limit':limit,'threads':1,'random_seed':0})
  status={0:'optimal',1:'limit',2:'infeasible'}.get(res.status,str(res.status));x=res.x;bound=getattr(res,'mip_dual_bound',None);gap=getattr(res,'mip_gap',None)
 else:
  m=gp.Model(env=env);m.Params.Threads=1;m.Params.Seed=0;m.Params.MIPGap=0;m.Params.MIPGapAbs=0;m.Params.TimeLimit=limit;xv=m.addMVar(n,vtype=gp.GRB.BINARY);m.setObjective(obj@xv);eq=l==u;m.addMConstr(A[eq],xv,'=',l[eq]);low=~eq&np.isfinite(l);high=~eq&np.isfinite(u);m.addMConstr(A[low],xv,'>',l[low]);m.addMConstr(A[high],xv,'<',u[high]);m.optimize();status={2:'optimal',3:'infeasible',9:'limit'}.get(m.Status,str(m.Status));x=xv.X if m.SolCount else None;bound=m.ObjBound if m.SolCount else None;gap=m.MIPGap if m.SolCount else None;m.dispose()
 ix=None if x is None else idx[x>.5];return dict(status=status,objective=None if ix is None else validate(c,ix,b,w,cap),seconds=time.perf_counter()-start,build_s=build,nvars=n,dual_bound=bound,gap=gap,actions=None if ix is None else ix.tolist())
def grid(T,dx,seed,kind='normal'):
 # Same workload/grid scale as canonical (24h, DX=.005, 3.6 CPU fleet-load-hours, 20 GPU hours/day).
 # Repeat daily profile for longer horizons; integer cumulative arrival/deadline windows.
 rng=np.random.default_rng(seed);t=np.arange(T);hr=t%24;bump=lambda c,w:np.exp(-(np.minimum(abs(hr-c),24-abs(hr-c))/w)**2/2);base=.30+.08*bump(13,4)+.10*bump(10,1.5)+.10*bump(20,2);K=round((.8-base.min())/dx)+1
 arr=(bump(18,1.5)+bump(1,1.5));arr*=3.6*(T/24)/arr.sum();hi=np.round(np.cumsum(arr)/dx).astype(int);lo=np.r_[np.zeros(min(T,12),int),hi[:max(0,T-12)]];lo[-1]=hi[-1];H=round(T*20/24);ht=np.full(T,H);lt=np.zeros(T,int);lt[-1]=H
 # Synthetic facility-style nonlinear cost and cooling menu; fixed fleet, no scale decisions.
 k=np.arange(K)[None,:,None,None];g=np.arange(2)[None,None,:,None];s=np.linspace(0,1,11)[None,None,None,:];x=base[:,None,None,None]+dx*k
 P=700+650*x+240*x*x+550*g+40*np.sin(hr[:,None,None,None]/24*2*np.pi);Q=P*1.08;wet=s*Q;dry=(1-s)*Q;wb=10+7*np.sin(hr[:,None,None,None]/24*2*np.pi+seed);db=wb+7
 cooling=wet/(6-.06*(wb-10))+dry/(3.2-.05*(db-17))+.018*wet;fac=P+cooling+70;water=1.2*(wet+wet/(6-.06*(wb-10)))/1000
 price=np.array([.10]*6+[.12,.16,.16,.10]+[.05]*5+[.08,.14]+[.24]*4+[.18,.12,.12])[hr,None,None,None]
 cost=price*fac+13.5*water+.02*rng.random(fac.shape);ok=(x<=.8+1e-9)&(wet<=1100)&(dry<=1100)&(fac<=2550)
 if kind=='infeasible':ok=ok&(g==0)
 return np.where(ok,cost,np.inf),(lo,hi,lt,ht)
def main():
 out={'environment':dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,gurobi=gurobi),'cases':[]};cases=[]
 for seed in range(3):cases.append((f'daily-{seed}',*grid(24,.005,seed)))
 for dx in [.02,.01,.0025]:cases.append((f'dx-{dx}',*grid(24,dx,0)))
 for T in [48,72]:cases.append((f'horizon-{T}',*grid(T,.01,0)))
 cases.append(('infeasible',*grid(24,.005,0,'infeasible')))
 rng=np.random.default_rng(20261210)
 for i in range(10):
  c=rng.integers(-10,20,(6,5,2,3)).astype(float);c[rng.random(c.shape)<.3]=np.inf
  if i==0:c[np.isfinite(c)]=0
  s=int(rng.integers(2,13));h=int(rng.integers(0,7));lo=np.zeros(6,int);lo[-1]=s;hi=np.full(6,s);lt=np.zeros(6,int);lt[-1]=h;ht=np.full(6,h);cases.append((f'stress-{i}',c,(lo,hi,lt,ht)))
 for name,c,b in cases:
  red=c.min(3);row=dict(name=name,shape=list(c.shape),valid_actions=int(np.isfinite(c).sum()),S=int(b[1][-1]),H=int(b[3][-1]),runs={})
  for method in ['DP','HiGHS']+(['Gurobi'] if gp else []):
   vals=[solve(red,b,method) for _ in range(3 if name.startswith('stress') else 1)];mid=sorted(vals,key=lambda r:r['seconds'])[len(vals)//2];mid['repeat_seconds']=[r['seconds'] for r in vals];row['runs'][method]=mid
  if name in ['daily-0','dx-0.02'] or name.startswith('stress'):
   for method in ['HiGHS']+(['Gurobi'] if gp else []):row['runs'][method+'-full']=solve(c,b,method)
  out['cases'].append(row);print(name,[(k,v['status'],v['objective'],round(v['seconds'],3)) for k,v in row['runs'].items()],flush=True)
  pathlib.Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
 c=np.repeat(np.array([[[[1.,3.]]],[[[1.,3.]]]]),2,axis=2);w=np.broadcast_to([10.,0.],c.shape);b=tuple(np.zeros(2,int) for _ in range(4));out['water_cap']={'unconstrained_dp':solve(c.min(3),b,'DP'),'full_highs':solve(c,b,'HiGHS',w,10),'pruned_highs':solve(c[:,:,:,:1],b,'HiGHS',w[:,:,:,:1],10)};pathlib.Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
