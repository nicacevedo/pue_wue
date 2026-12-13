"""Use the production evaluator for full explicit-command, hard-water-cap scheduling.
No alternate plant equations. Historical simulator defaults are retained.
Run with --root pointing at SPECpower_full_suite_bundle. This module is import-safe.
"""
from contextlib import contextmanager
from pathlib import Path
import os,sys
import numpy as np
from exact_budget import Actions,strict_bounds,optimize

@contextmanager
def production(root,flags=(),source=None):
    root=Path(root).resolve();path=root/'cooling_sim.py' if source is None else Path(source).resolve()
    src=path.read_text();marker='# Simulate and store results'
    if src.count(marker)!=1:raise ValueError('production model boundary changed')
    old_dir=Path.cwd();old_argv=sys.argv;old_path=sys.path[:];ns={'__name__':'cooling_sim','__file__':str(path)}
    try:
        os.chdir(root);sys.path.insert(0,str(root));sys.argv=[str(path),*flags]
        exec(compile(src[:src.index(marker)],str(path),'exec'),ns)
        yield ns
    finally:
        os.chdir(old_dir);sys.argv=old_argv;sys.path[:]=old_path


def prepare(ns,day,step=.005):
    if step<=0:raise ValueError('nonpositive grid')
    ns['DX']=step
    ns['LO'],ns['HI']=strict_bounds(*ns['JOBS']['CPU batch'],step)
    ns['LO_T'],ns['HI_T']=strict_bounds(*ns['JOBS']['GPU training'],1.)
    ns['S'],ns['H_TR']=ns['HI'][-1],ns['HI_T'][-1]
    return ns['use'](day)


def masks(ns,d,mode,combo,tdb,tol_T=.01,tol_V=1e-5):
    """Separate numerical constraints, convergence, requested HX and evidence flags.
    Command is permission, not guaranteed delivered HX heat. Legacy C3 curves flagged,
    not replaced; evidence mask is incomplete (no actual per-unit flow validation).
    """
    P=d['P_fac']; wet=d['Q_wet']>1e-6; actual=d['Q_wet']*d['f_hx']>1e-6
    mode_fail=wet & ((np.asarray(mode)>0)!=actual)
    converged=(d['conv_T']<=tol_T)&(d['conv_V_cw']<=tol_V)&(d['conv_V_chw']<=tol_V)
    finite=np.isfinite(P)&np.isfinite(d['V_cons'])&np.isfinite(d['cost'])
    basic=d['ok']&(P<=ns['P_DC_MAX']*(1-ns['pm']('P_fac'))+1e-7)&finite
    domain=np.zeros(P.shape,bool)
    if combo[2]==3:
        for branch,q,sink in [('tower','Qc_wet',np.maximum(d['T_cw'],ns['TW_MIN'])),('air','Qc_dry',np.asarray(tdb).reshape(-1,*[1]*(P.ndim-1)))]:
            c=ns['curve_set'](branch);xlo,xhi=c['x'];ylo,yhi=c['y'];domain|=(d[q]>1e-6)&((ns['CHWS']<xlo)|(ns['CHWS']>xhi)|(sink<ylo)|(sink>yhi))
    return basic,converged,mode_fail,domain


def catalogue(ns,combo,tdb,twb,strict_mode=False,require_convergence=True,cs=0.,modes=None):
    """Evaluate every permitted local command before optimizing. No mode chosen by price.
    C1 cannot use HX; the default legacy C3 dry economizer remains rule-based.
    Costs are tariff-only by default (water cap is on evaporation m3/day).
    """
    mc=combo[2]
    if modes is None:
        apps=ns['APP_OPTS'] if mc==3 else (4.,)
        modes=[0.] if mc==1 else [0.,*apps,*[-a for a in apps if a!=4.]]
    if mc==1 and any(m!=0 for m in modes):raise ValueError('C1 has no HX/approach command')
    parts=[];diag=[]
    for mode in modes:
        d=ns['flows'](ns['xg'],ns['gg'],ns['sg'],*combo,tdb,twb,cs,mode=mode)
        basic,converged,mode_fail,domain=masks(ns,d,mode,combo,tdb)
        basic=basic&~ns['over'];ok=basic&(converged if require_convergence else True)&(~mode_fail if strict_mode else True)
        t,k,g,s=np.indices(ok.shape);parts.append(Actions(t.ravel(),k.ravel(),g.ravel(),ns['SPLIT'][s].ravel(),np.full(ok.size,mode),d['cost'].ravel(),d['V_cons'].ravel(),ok.ravel()))
        diag.append(dict(mode=float(mode),candidates=ok.size,basic=int(basic.sum()),valid=int(ok.sum()),nonconverged=int((basic&~converged).sum()),failed_permission=int((basic&mode_fail).sum()),legacy_curve_outside=int((basic&domain).sum())))
    return Actions(*(np.concatenate([getattr(a,k) for a in parts]) for k in vars(parts[0]))),diag


def evaluate(ns,a,indices,combo,tdb,twb,cs=0.):
    """Fixed command evaluation: reuse requested signed approach, never re-select locally."""
    j=np.asarray(indices);t=a.t[j];assert np.array_equal(t,np.arange(len(t)))
    x=ns['BASE']+ns['DX']*a.k[j];g=a.g[j];s=a.s[j];mode=a.mode[j]
    d=ns['flows'](x,g,s,*combo,tdb,twb,cs,mode=mode)
    basic,converged,mode_fail,domain=masks(ns,d,mode,combo,tdb)
    return d,dict(cost=float(d['cost'].sum()),water=float(d['V_cons'].sum()),peak=float(d['P_fac'].max()),power_excess=float(np.maximum(d['P_fac']-ns['P_DC_MAX'],0).max()),invalid_hours=int((~basic).sum()),nonconverged_hours=int((~converged).sum()),failed_permission_hours=int(mode_fail.sum()),legacy_curve_outside_hours=int(domain.sum()),training_hours=int(g.sum()),batch_fleet_hours=float((ns['DX']*a.k[j]).sum()))


def solve_budget(ns,a,budget=None,time_limit=60.,gap=1e-7,prune=True):
    return optimize(a,ns['LO'],ns['HI'],ns['LO_T'],ns['HI_T'],budget,time_limit,gap,prune)
