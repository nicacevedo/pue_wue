#!/usr/bin/env python3
"""Single-change review sensitivity tests; not production-aligned reimplementation.
Usage: python replay_review_checks.py LB02.zip LB03.zip LB04.zip NEW_OUTPUT_DIR
The input ZIPs are committed in LB02/LB03/LB04 dated research directories.
"""
import hashlib, os, shutil, subprocess, sys, zipfile
from pathlib import Path

expected = [
    '8f9677f11d464e6e89b27c5059b8c1aaed27811ad3fbe30669e13663d9e9727a',
    '68f27604002bdb3c70e5cc68986a01fb0bf7329d075d63b167780b0f5d56c030',
    '767d8cb890af3639a0b9abc752754dd6d487061398fb8f2886b905b5a04ed444',
]
if len(sys.argv) != 5:
    raise SystemExit(__doc__)
root = Path(sys.argv[4]).resolve()
root.mkdir(parents=True, exist_ok=False)
for arg, sha, folder in zip(sys.argv[1:4], expected, ['lit', 'joint', 'audit']):
    p = Path(arg)
    assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, p
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        z.extractall(root / folder)

def replace_once(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new, 1)

cj, cl, cd = (root / n for n in ['corrected_joint', 'corrected_lit', 'corrected_domain'])
for p in (cj, cl, cd): p.mkdir()
shutil.copytree(root / 'joint/benchmark', cj / 'benchmark')
p = cj / 'benchmark/src/project_model.py'
p.write_text(replace_once(p.read_text(), 'extra=30*peak/1000', 'extra=30'))
s = (root / 'joint/joint_projection.py').read_text()
s = replace_once(s, 'wmin+.35*(wcost-wmin)', "float(pd.read_csv(R.parent/'joint/joint_config.csv').set_index('case').loc[case,'cap_m3'])*1000")
(cj / 'joint_projection.py').write_text(s)
s = (root / 'lit/LB02/run_literature_repairs.py').read_text()
s = replace_once(s, "for v in vs.values():v['ok']", "vs['WS-m1']['E']=vs['WS-m1']['E']*(2/3) # native makeup interpreted as evaporation plus blowdown\n    for v in vs.values():v['ok']")
(cl / 'run_literature_repairs.py').write_text(s)
s = (root / 'audit/audit.py').read_text()
s = replace_once(s, "  solve(v,v['valid'],v['cost'],cap,label=m+' strict workload optimum')", '  pass')
a = s.index(" p=vs['P1-C1-W1'];solve("); b = s.index(" ref=vs['P3-C3-W0']", a); s = s[:a] + s[b:]
a = s.index(' for (m,policy),g in hourly'); b = s.index(' for nm,rows', a); s = s[:a] + s[b:]
s = replace_once(s, '  v=pm.plant(', "  if m!='P3-C3-W0':continue\n  v=pm.plant(")
(cd / 'audit_domain_only.py').write_text(s)
for cwd, script, args in [(cj, 'joint_projection.py', [cj / 'benchmark']), (cl, 'run_literature_repairs.py', [root / 'lit/benchmark', cl]), (cd, 'audit_domain_only.py', [cj, cd])]:
    with (cwd / 'run.log').open('w') as f:
        subprocess.run([sys.executable, str(cwd / script), *map(str,args)], cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, 'OPENBLAS_NUM_THREADS':'1'}, check=True)
print('Finished. Inspect every solver status, incumbent feasibility and gap before interpreting results. Original joint 5 s solver limit retained; exact incumbent schedules can vary across hardware/versions.')
