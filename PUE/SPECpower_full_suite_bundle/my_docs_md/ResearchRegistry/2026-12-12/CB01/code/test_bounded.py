"""Test DP forced-action bounds against brute force and pruned MILP against enumeration."""
import itertools,json
from pathlib import Path
import numpy as np
from exact_budget import Actions,strict_bounds
from bounded_budget import bounded_solve,forced_bounds,dp_catalogue
from production_budget import production
rng=np.random.default_rng(721);out=[];root=Path(__import__('sys').argv[1]).resolve()
with production(root) as ns:
    for case in range(32):
        T=4;ns['LO'],ns['HI']=strict_bounds([.4,.8,.4,.4],2,1);ns['LO_T'],ns['HI_T']=strict_bounds([2,0,0,0],3,1);ns['S']=2;ns['H_TR']=2
        t,k,g,s=np.array(list(itertools.product(range(T),range(2),range(2),range(2)))).T;n=len(t);a=Actions(t,k,g,s,np.zeros(n),rng.integers(1,20,n).astype(float),rng.integers(0,10,n).astype(float),rng.random(n)>.12)
        B=[4.,9.,15.,23.][case%4];best=np.inf;penalty=a.cost+1.7*a.water;forced=np.full(n,np.inf);pen_min=np.inf
        for j in itertools.product(*(np.flatnonzero((t==h)&a.valid) for h in range(T))):
            j=np.asarray(j);K=np.cumsum(k[j]);G=np.cumsum(g[j]);lo,hi,lot,hit=[ns[x] for x in ['LO','HI','LO_T','HI_T']]
            if np.any((K<lo)|(K>hi)|(G<lot)|(G>hit)):continue
            val=penalty[j].sum();pen_min=min(pen_min,val);forced[j]=np.minimum(forced[j],val)
            if a.water[j].sum()<=B:best=min(best,a.cost[j].sum())
        j,c=dp_catalogue(ns,a,penalty)
        if j is not None:
            M,z=forced_bounds(ns,c);assert abs(z-pen_min)<1e-8;mask=a.valid
            assert np.allclose(M[t[mask],k[mask],g[mask]]+penalty[mask],forced[mask],atol=1e-8)
        r=bounded_solve(ns,a,B,time_limit=10,n_search=6)
        assert (np.isinf(best) and r['selected'] is None and r['status'].startswith('infeasible')) or (r['status'].startswith('optimal') and abs(r['cost']-best)<1e-6),(case,best,r)
        out.append(dict(case=case,budget=B,expected=None if np.isinf(best) else float(best),status=r['status'],before=r.get('n_before'),after=r.get('n_after')))
print(json.dumps(out,indent=2))
