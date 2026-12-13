"""Certified hard-cap MILP with exact DP bounds and safe Lagrangian pruning.
The water-price search supplies feasible incumbents and lower bounds only.
The constrained MILP still optimizes over all actions that can improve the incumbent.
"""
import numpy as np
from dataclasses import replace
from exact_budget import optimize


def dp_catalogue(ns,a,objective):
    objective=np.asarray(objective);T=len(ns['LO']);K=int(a.k.max())+1;shape=(T,K,2)
    c=np.full(shape,np.inf);idx=np.flatnonzero(a.valid&np.isfinite(objective)&np.isfinite(a.water)&(a.water>=0));key=(a.t[idx],a.k[idx],a.g[idx])
    np.minimum.at(c,key,objective[idx]);best=idx[objective[idx]==c[key]]
    arg=np.full(shape,len(a.t),int);np.minimum.at(arg,(a.t[best],a.k[best],a.g[best]),best)
    kg=ns['plan'](c)
    if kg is None:return None,c
    j=arg[np.arange(T),*kg];assert (j<len(a.t)).all() and a.valid[j].all()
    return j,c


def forced_bounds(ns,c):
    """Min penalized total cost excluding local cost, conditional on each (t,k,g).
    Exact DP on the same finite grid and workload windows. Infinity means no such schedule.
    """
    T,K,G=c.shape;S=ns['S'];H=ns['H_TR'];shape=(S+1,H+1);F=[np.full(shape,np.inf)];F[0][0,0]=0.;B=[None]*(T+1);B[T]=np.full(shape,np.inf);B[T][-1,-1]=0.
    def screen(V,t):
        if t<0:
            V[1:]=np.inf;V[:,1:]=np.inf;return
        V[:ns['LO'][t]]=np.inf;V[ns['HI'][t]+1:]=np.inf;V[:,:ns['LO_T'][t]]=np.inf;V[:,ns['HI_T'][t]+1:]=np.inf
    for t in range(T):
        V=np.full(shape,np.inf)
        for k in range(min(K,S+1)):
            for g in range(min(G,H+1)):
                if np.isfinite(c[t,k,g]):np.minimum(V[k:,g:],F[t][:S+1-k,:H+1-g]+c[t,k,g],out=V[k:,g:])
        screen(V,t);F.append(V)
    for t in range(T-1,-1,-1):
        V=np.full(shape,np.inf)
        for k in range(min(K,S+1)):
            for g in range(min(G,H+1)):
                if np.isfinite(c[t,k,g]):np.minimum(V[:S+1-k,:H+1-g],B[t+1][k:,g:]+c[t,k,g],out=V[:S+1-k,:H+1-g])
        screen(V,t-1);B[t]=V
    assert np.isclose(F[T][-1,-1],B[0][0,0],rtol=1e-10,atol=1e-8)
    M=np.full_like(c,np.inf)
    for t in range(T):
        for k in range(min(K,S+1)):
            for g in range(min(G,H+1)):
                if np.isfinite(c[t,k,g]):M[t,k,g]=np.min(F[t][:S+1-k,:H+1-g]+B[t+1][k:,g:])
    return M,float(F[T][-1,-1])


def bounded_solve(ns,a,budget,time_limit=30.,gap=1e-7,n_search=10):
    """Solve with DP proof, DP feasible incumbent, dual bound and exact MILP.
    Never claim optimum if a limit is hit unless bounds independently certify it.
    """
    if budget is not None and (not np.isfinite(budget) or budget<0):raise ValueError('invalid budget')
    j0,c0=dp_catalogue(ns,a,a.cost)
    if j0 is None:return dict(status='infeasible_dp',selected=None,n_actions=int(a.valid.sum()))
    tol=1e-8
    J=lambda j:float(a.cost[j].sum());W=lambda j:float(a.water[j].sum())
    if budget is None or W(j0)<=budget+tol:return dict(status='optimal_dp',selected=j0,cost=J(j0),water=W(j0),lower_bound=J(j0),gap=0.,n_actions=int(a.valid.sum()))
    jw,_=dp_catalogue(ns,a,a.water)
    if W(jw)>budget+tol:return dict(status='infeasible_water_dp',selected=None,min_water=W(jw),n_actions=int(a.valid.sum()))
    ub=J(jw);best=jw;lb=J(j0);bestmu=0.;bestc=c0
    def inspect(mu):
        nonlocal ub,best,lb,bestmu,bestc
        obj=a.cost+mu*a.water;j,c=dp_catalogue(ns,a,obj);assert j is not None
        dual=J(j)+mu*(W(j)-budget)
        if dual>lb:lb=dual;bestmu=mu;bestc=c
        if W(j)<=budget+tol and J(j)<ub:ub=J(j);best=j
        return W(j)<=budget+tol
    lo=0.;hi=max(1.,(ub-lb)/max(W(j0)-budget,1e-8))
    for _ in range(20):
        if inspect(hi):break
        lo=hi;hi*=2
    for _ in range(n_search):
        mid=(lo+hi)/2
        if inspect(mid):hi=mid
        else:lo=mid
    # A feasible plan with J <= ub has sum(c + mu*W)-mu*budget <= ub.
    # Remove only forced-action lower bounds strictly above ub, with a numerical safety allowance.
    M,dual_dp=forced_bounds(ns,bestc);assert abs(dual_dp-bestmu*budget-lb)<1e-6*max(1,abs(lb))
    f=M[a.t,a.k,a.g]+a.cost+bestmu*a.water-bestmu*budget
    safe_tol=1e-7*max(1.,abs(ub));valid=a.valid&(f<=ub+safe_tol);assert valid[best].all()
    n_before=int(a.valid.sum());n_after=int(valid.sum())
    r=optimize(replace(a,valid=valid),ns['LO'],ns['HI'],ns['LO_T'],ns['HI_T'],budget,time_limit,gap)
    if r['selected'] is not None and r['cost']<ub:ub=r['cost'];best=r['selected']
    if r['status']=='infeasible':raise RuntimeError('pruned MILP excludes known feasible incumbent')
    if r.get('lower_bound') is not None and np.isfinite(r['lower_bound']):lb=max(lb,r['lower_bound'])
    # Bound on the unpruned optimum remains valid: all deleted schedules cost > original feasible UB.
    if lb>ub+safe_tol:raise RuntimeError('lower bound above incumbent')
    lb=min(lb,ub);relative=(ub-lb)/max(abs(ub),1e-12)
    return dict(status='optimal_bound' if relative<=gap else 'bounded_incumbent',selected=best,cost=ub,water=W(best),lower_bound=lb,gap=relative,milp_status=r['status'],n_before=n_before,n_after=n_after,n_actions=r.get('n_actions'),mu_bound=bestmu,dp_feasible=True)
