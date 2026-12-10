"""Direct test of the canonical Python plan() function with exhaustive small problems.
Run from repo root: python independent_reference_audit/phase4/test_canonical_dp.py
Requires numpy. AST extracts only plan to avoid module-level simulator execution.
The JS recurrence was executed in the audit; this Python direct test is supplied for follow-up.
"""
import ast
import itertools
import pathlib
import numpy as np
p = pathlib.Path("PUE/SPECpower_full_suite_bundle/cooling_sim.py")
tree = ast.parse(p.read_text())
fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "plan")
code = compile(ast.Module(body=[fn], type_ignores=[]), str(p), "exec")
rng = np.random.default_rng(20261210)
count = 0
for scenario in range(160):
    N = 5
    S, H_TR = int(rng.integers(0,7)), int(rng.integers(0,6))
    a = np.bincount(rng.integers(0,N,S), minlength=N)
    b = np.bincount(rng.integers(0,N,H_TR), minlength=N)
    HI, HI_T = a.cumsum(), b.cumsum()
    def lower(h, d):
        r = np.r_[np.zeros(d,int), h[:-d]]
        r[-1] = h[-1]
        return r
    LO, LO_T = lower(HI,int(rng.integers(1,4))), lower(HI_T,int(rng.integers(1,4)))
    cost = rng.integers(-5,25,(N,3,2)).astype(float)
    cost[rng.random(cost.shape)<.2] = np.inf
    env = dict(np=np,itertools=itertools,S=S,H_TR=H_TR,LO=LO,HI=HI,LO_T=LO_T,HI_T=HI_T)
    exec(code, env)
    got=env["plan"](cost)
    opt=np.inf
    for a in itertools.product(itertools.product(range(3),range(2)),repeat=N):
        k,g=np.array(a).T
        s,h=k.cumsum(),g.cumsum()
        if (s[-1]==S and h[-1]==H_TR and np.all((LO<=s)&(s<=HI)&(LO_T<=h)&(h<=HI_T))):
            opt=min(opt,cost[np.arange(N),k,g].sum())
    if np.isfinite(opt):
        assert got is not None
        k,g=got
        s,h=k.cumsum(),g.cumsum()
        assert s[-1]==S and h[-1]==H_TR and np.all((LO<=s)&(s<=HI)&(LO_T<=h)&(h<=HI_T))
        assert cost[np.arange(N),k,g].sum()==opt
    else:
        assert got is None
    count+=1
print(f"{count} direct canonical plan() oracle checks passed")
