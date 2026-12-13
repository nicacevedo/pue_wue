"""Exact discrete hard-cap scheduling, independent of the physical evaluator.
Only claim an optimum to the reported MILP tolerance, never for a continuous plant.
Rows are fully evaluated actions (one per hour); no locally preselected water-price mode.
"""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

@dataclass
class Actions:
    t: np.ndarray
    k: np.ndarray
    g: np.ndarray
    s: np.ndarray
    mode: np.ndarray
    cost: np.ndarray
    water: np.ndarray
    valid: np.ndarray

    def subset(self, mask):
        return Actions(*(np.asarray(v)[mask] for v in vars(self).values()))


def strict_bounds(arrivals, delay, step, tol=1e-8):
    """For a grid, enforce real cumulative arrival and due-work constraints.
    Refuse non-grid-aligned total work; don't silently round the requirement.
    """
    a = np.asarray(arrivals, float)
    if a.ndim != 1 or len(a) == 0 or not np.isfinite(a).all() or (a < 0).any() or step <= 0:
        raise ValueError('invalid arrivals or step')
    if not 0 <= delay < len(a) or int(delay) != delay:
        raise ValueError('invalid delay')
    c = np.cumsum(a) / step
    if abs(c[-1] - round(c[-1])) > tol:
        raise ValueError('total work is not a multiple of the grid step')
    due = np.r_[np.zeros(delay), c[:len(c)-delay]]
    due[-1] = c[-1]
    return np.ceil(due-tol).astype(int), np.floor(c+tol).astype(int)


def pareto_indices(a):
    """Safe for cost minimization with an upper water cap, fixed workload.
    Not safe for distance projection, switching, mode locks or additional constraints.
    Keep one deterministic representative of exact duplicate (cost, water) pairs.
    """
    i = np.lexsort((np.arange(len(a.t)), a.cost, a.water, a.g, a.k, a.t))
    keep=[]; prev=None; best=np.inf
    for j in i:
        key=(a.t[j],a.k[j],a.g[j])
        if key != prev:
            prev=key; best=np.inf
        if a.cost[j] < best:
            keep.append(j); best=a.cost[j]
    return np.asarray(keep,int)


def optimize(a, lo, hi, lot, hit, budget=None, time_limit=60., gap=1e-7, prune=True):
    """One chosen action each hour, cumulative CPU/training bounds, upper water cap.
    Returns indices in the original catalogue, status, incumbent and bound.
    Nonconvergence/unsupported actions must be marked invalid by caller.
    """
    lo,hi,lot,hit=map(np.asarray,(lo,hi,lot,hit)); T=len(lo)
    if not T or any(len(v)!=T for v in (hi,lot,hit)) or np.any(lo>hi) or np.any(lot>hit):
        return dict(status='infeasible_bounds',selected=None)
    if budget is not None and (not np.isfinite(budget) or budget<0):
        raise ValueError('budget must be finite and nonnegative')
    if any(len(v)!=len(a.t) for v in vars(a).values()): raise ValueError('inconsistent catalogue')
    if np.any(a.t!=np.floor(a.t)) or np.any(a.k!=np.floor(a.k)) or np.any(a.k<0) or not np.isin(a.g,[0,1]).all() or np.any((a.t<0)|(a.t>=T)):
        raise ValueError('invalid action indices')
    eligible=np.flatnonzero(a.valid & np.isfinite(a.cost) & np.isfinite(a.water) & (a.water>=0))
    if prune: eligible=eligible[pareto_indices(a.subset(eligible))]
    b=a.subset(eligible); n=len(b.t)
    if set(b.t)!=set(range(T)):return dict(status='infeasible_hour',selected=None,n_actions=n)
    j=np.arange(n); rows=[b.t]; cols=[j]; vals=[np.ones(n)]
    for t in range(T):
        mask=b.t<=t; i=j[mask]; rows.extend([np.full(len(i),T+t),np.full(len(i),2*T+t)]);cols.extend([i,i]);vals.extend([b.k[mask],b.g[mask]])
    low=np.r_[np.ones(T),lo,lot]; high=np.r_[np.ones(T),hi,hit]
    if budget is not None:
        rows.append(np.full(n,3*T));cols.append(j);vals.append(b.water);low=np.r_[low,-np.inf];high=np.r_[high,budget]
    M=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(len(low),n)).tocsc()
    r=milp(b.cost,integrality=np.ones(n),bounds=Bounds(np.zeros(n),np.ones(n)),constraints=LinearConstraint(M,low,high),options={'time_limit':time_limit,'mip_rel_gap':gap})
    out=dict(status={0:'optimal',1:'limit',2:'infeasible',3:'unbounded',4:'solver_error'}.get(r.status,'unknown'),selected=None,n_actions=n,message=r.message,lower_bound=getattr(r,'mip_dual_bound',None),gap=getattr(r,'mip_gap',None))
    if r.x is None:return out
    z=np.flatnonzero(r.x>.5); z=z[np.argsort(b.t[z])]
    if len(z)!=T or not np.array_equal(b.t[z],np.arange(T)) or np.max(np.abs(r.x-np.rint(r.x)))>1e-5:
        raise RuntimeError('invalid integer incumbent')
    k=np.cumsum(b.k[z]); g=np.cumsum(b.g[z]); W=float(b.water[z].sum()); J=float(b.cost[z].sum())
    if np.any((k<lo)|(k>hi)|(g<lot)|(g>hit)) or (budget is not None and W>budget+1e-6):
        raise RuntimeError('incumbent violates workload or water cap')
    out.update(selected=eligible[z],cost=J,water=W)
    return out


def regret_interval(cost, reference_upper, reference_lower):
    """Percent regret against bounded positive reference optimum, feasible cost only."""
    if not (0<reference_lower<=reference_upper) or cost<0:raise ValueError('invalid bounds')
    return 100*(cost/reference_upper-1),100*(cost/reference_lower-1)
