"""Independent exhaustive and DP checks for the new solver, not plant validation."""
import itertools, json
import numpy as np
from exact_budget import Actions, strict_bounds, optimize, regret_interval
rng=np.random.default_rng(64)
checks=[]
# Deliberate duality gap: water-price scalarization cannot select the middle action.
a=Actions(np.zeros(3,int),np.zeros(3,int),np.zeros(3,int),np.arange(3),np.zeros(3),np.array([0.,6.,10.]),np.array([10.,6.,0.]),np.ones(3,bool))
r=optimize(a,[0],[0],[0],[0],6)
assert r['status']=='optimal' and r['cost']==6 and r['water']==6
checks.append({'test':'unsupported Pareto point','cost':r['cost'],'water':r['water'],'best_scalarized_feasible_cost':10})
# 48 tiny cases, exhaustive enumeration on full action list vs MILP, with and without pruning.
for case in range(48):
    T=4; rows=np.array(list(itertools.product(range(T),range(2),range(2),range(2))))
    t,k,g,s=rows.T;n=len(t);cost=rng.integers(1,20,n).astype(float);water=rng.integers(0,10,n).astype(float);valid=rng.random(n)>.12
    a=Actions(t,k,g,s,np.zeros(n),cost,water,valid)
    lo,hi=strict_bounds([.4,.8,.4,.4],2,1.)
    lot,hit=strict_bounds([2,0,0,0],3,1.)
    budget=[None,4.,9.,15.][case%4];best=np.inf
    for j in itertools.product(*(np.flatnonzero((t==h)&valid) for h in range(T))):
        j=np.asarray(j);K=np.cumsum(k[j]);G=np.cumsum(g[j])
        if np.any((K<lo)|(K>hi)|(G<lot)|(G>hit)) or (budget is not None and water[j].sum()>budget):continue
        best=min(best,cost[j].sum())
    for prune in (False,True):
        r=optimize(a,lo,hi,lot,hit,budget,prune=prune)
        assert (np.isinf(best) and r['selected'] is None and r['status'].startswith('infeasible')) or (r['status']=='optimal' and abs(r['cost']-best)<1e-7),(case,best,r)
    checks.append({'test':'exhaustive','case':case,'budget':budget,'expected':None if np.isinf(best) else best,'status':r['status']})
# 24-hour production-sized workload grid: independent DP over (done,training), no water cap.
T=24;arr=np.repeat(3.6/T,T);lo,hi=strict_bounds(arr,12,.005);lot,hit=strict_bounds(np.r_[20,np.zeros(23)],23,1.)
rows=np.array(list(itertools.product(range(T),range(101),range(2),range(3))));t,k,g,s=rows.T;n=len(t)
cost=(20+.1*k+2*g+rng.random(n))*((t%7)+1);water=rng.random(n);a=Actions(t,k,g,s,np.zeros(n),cost,water,np.ones(n,bool))
c=cost.reshape(T,101,2,3).min(axis=3);V=np.full((hi[-1]+1,hit[-1]+1),np.inf);V[0,0]=0
for h in range(T):
    U=np.full_like(V,np.inf)
    for kk,gg in itertools.product(range(101),range(2)):
        U[kk:,gg:]=np.minimum(U[kk:,gg:],V[:len(V)-kk,:V.shape[1]-gg]+c[h,kk,gg])
    U[:lo[h]]=np.inf;U[hi[h]+1:]=np.inf;U[:,:lot[h]]=np.inf;U[:,hit[h]+1:]=np.inf;V=U
r=optimize(a,lo,hi,lot,hit,time_limit=30)
assert r['status']=='optimal' and abs(r['cost']-V[-1,-1])<1e-5,(r,V[-1,-1])
checks.append({'test':'24h fine-grid independent DP','actions':n,'MILP_actions':r['n_actions'],'dp_cost':V[-1,-1],'milp_cost':r['cost'],'gap':r['gap']})
assert np.allclose(regret_interval(105,102,100),(100*(105/102-1),5))
try:strict_bounds([.3,.3],1,1.)
except ValueError:pass
else:raise AssertionError('non-grid-aligned total accepted')
print(json.dumps(checks,indent=2))
