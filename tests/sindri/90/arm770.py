"""Check canonical, authenticated 769 validation exports without exposing payloads."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

PINS = {
    'core.py': 'febc6b68a7a6dba1edaac0dd2809e6b9f916046e6f71785cb73b86733f3ee69e',
    'verify.py': 'e933547a1fbe51e591380816b0ba07897e42f508d63e6f71da4d42d5d64d0352',
}
ARMS = ['aligned','advance','delay','echo']
BRIDGE = [7610104,*range(7660101,7660105),*range(7690101,7690105)]


def expected(seed, arm):
    if seed==7610104 and arm!='advance':
        return {1768}, set()
    if seed==7660103:
        return {889}, set()
    if seed==7690101:
        return {1760}, ({1760} if arm in ('advance','echo') else set())
    return set(), set()


def tally(seed, arm, row):
    old = set(row['errors'])
    moved = row['selected']!=row['whole']
    new = old ^ ({row['test']} if moved else set())
    return Counter(pairs=1, before=int(not old), after=int(not new),
                   gains=int(bool(old) and not new), losses=int(not old and bool(new)),
                   added_bits=len(new-old), removed_bits=len(old-new),
                   residual_bits=len(new), nonclean=int(not row['clean']),
                   residual_clean=int(bool(new) and row['clean']),
                   mismatch=int(seed in BRIDGE and (old,new)!=expected(seed,arm)))


def score(source, root):
    jobs = {'smoke':7700100}
    jobs.update({f'bridge/{i}':s for i,s in enumerate(BRIDGE)})
    jobs.update({f'fresh/{i}':7700101+i for i in range(24)})
    paths = {p.parent.relative_to(root).as_posix() for p in root.rglob('result.json')}
    if paths!=jobs.keys():
        raise ValueError(f'missing {len(jobs.keys()-paths)}, unexpected {len(paths-jobs.keys())}')
    strata = {s:Counter() for s in ['bridge','fresh',*ARMS]}
    seen = set()
    with tempfile.TemporaryDirectory() as tmp:
        for file,pin in PINS.items():
            raw = (source/file).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=pin:
                raise ValueError(file)
            (Path(tmp)/file).write_bytes(raw)
        for task,seed in jobs.items():
            folder = root/task
            subprocess.run([sys.executable,'-IB',str(Path(tmp)/'verify.py'),'--task-id',task,
                            '--seed',str(seed),'--attempt-dir',str(folder),'--exit','0'],
                           check=True,timeout=60)
            doc = json.loads((folder/'result.json').read_text())
            if task=='smoke':
                continue
            group = task.split('/')[0]
            net = 0
            for arm in ARMS:
                row = doc['rows'][arm]
                if row['pcm'] in seen:
                    raise ValueError('repeated signal')
                seen.add(row['pcm'])
                c = tally(seed,arm,row)
                strata[group].update(c)
                if group=='fresh':
                    strata[arm].update(c)
                net += c['gains']-c['losses']
            strata[group].update(improved=int(net>0), harmed=int(net<0), tied=int(net==0))
    f = strata['fresh']
    n = f['improved']+f['harmed']
    low = min(f['improved'],f['harmed'])
    p = min(1,2*sum(math.comb(n,k) for k in range(low+1))/2**n)
    passed = f['gains']>0 and not any(strata[g][key] for g in ('bridge','fresh')
                                      for key in ('mismatch','added_bits','losses','nonclean'))
    return dict(strata=strata,seed_sign_p=p,paired_screen=passed)


if __name__=='__main__':
    print(json.dumps(score(*(Path(s).resolve() for s in sys.argv[1:])),sort_keys=True))
