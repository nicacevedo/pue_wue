"""Direct execution of exact canonical function copied from cooling_sim.py at d83a823, lines 427–442.
Run with Python + numpy. No simulator import side effects.
"""
import numpy as np, itertools, json
def plan(cost):                       # exact DP; state = (CPU batch done, training hours done); cost[t, k, g]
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
    if not np.isfinite(V[S, H_TR]): return None             # infeasible: deadlines vs load/power/cooling caps
    ks, gs, i, j = [], [], S, H_TR
    for arg in reversed(args):
        k, g = divmod(arg[i, j], 2); ks.append(k); gs.append(g); i -= k; j -= g
    return np.array(ks[::-1]), np.array(gs[::-1])

rng=np.random.default_rng(20261210)
N=5
seq=np.array(list(itertools.product(itertools.product(range(3),range(2)),repeat=N)))
k,g=seq[:,:,0],seq[:,:,1]; ss,hh=k.cumsum(1),g.cumsum(1)
feasible=0; mismatches=0; maxgap=0
for i in range(1000):
    S,H_TR=int(rng.integers(0,7)),int(rng.integers(0,6))
    HI=np.bincount(rng.integers(0,N,S),minlength=N).cumsum(); HI_T=np.bincount(rng.integers(0,N,H_TR),minlength=N).cumsum()
    def lower(h,d):
        r=np.r_[np.zeros(d,int),h[:-d]];r[-1]=h[-1];return r
    LO=lower(HI,int(rng.integers(1,4))); LO_T=lower(HI_T,int(rng.integers(1,4)))
    cost=rng.integers(-5,25,(N,3,2)).astype(float);cost[rng.random(cost.shape)<.2]=np.inf
    mask=((ss>=LO)&(ss<=HI)&(hh>=LO_T)&(hh<=HI_T)).all(1)&(ss[:,-1]==S)&(hh[:,-1]==H_TR)
    obj=cost[np.arange(N),k,g].sum(1); opt=np.min(obj[mask],initial=np.inf)
    got=plan(cost)
    if np.isfinite(opt):
        feasible+=1
        if got is None: mismatches+=1;continue
        a,b=got; v=cost[np.arange(N),a,b].sum();maxgap=max(maxgap,abs(v-opt));mismatches+=int(v!=opt or not ((a.cumsum()>=LO)&(a.cumsum()<=HI)&(b.cumsum()>=LO_T)&(b.cumsum()<=HI_T)).all() or a.sum()!=S or b.sum()!=H_TR)
    else:mismatches+=int(got is not None)
print(json.dumps(dict(cases=1000,feasible=feasible,infeasible=1000-feasible,mismatches=mismatches,maxgap=maxgap,numpy=np.__version__)))
