# SPDX-License-Identifier: GPL-3.0-or-later
"""Use 'local' to check staged inputs, or two directories of TASK/result.json exports."""
from collections import Counter
import json
from pathlib import Path
import platform
from random import Random
import sys
import worker

SEEDS = range(4540001,4540025)
ARMS = ('f4','f2','guard')


def records(source, arch):
    rows = []
    for seed in SEEDS:
        task = 'seed-'+str(seed)
        if source == 'local':
            group = worker.batch(task, seed, platform.machine())
        else:
            group = json.loads((Path(source)/task/'result.json').read_text())
            if len(group)!=16 or any(x['arch']!=arch or x['seed']!=seed for x in group):
                raise ValueError(task)
            if [r['task'] for r in group] != [f'{m}-{c}-{seed}' for m in ('short','long') for c in range(8)]:
                raise ValueError('unexpected order or missing observation')
        for row in group:
            row.pop('arch')
            rows.append(row)
    return rows


def status(r, arm):
    return r['guard'] if arm=='guard' else r[arm]['status']


def counts(rows):
    return {a:dict(Counter(status(r,a) for r in rows)) for a in ARMS}


def paired(rows,a,b,endpoint):
    changes = Counter()
    gains = losses = 0
    for r in rows:
        delta = int(status(r,b)==endpoint)-int(status(r,a)==endpoint)
        changes[r['seed']] += delta
        gains += delta>0
        losses += delta<0
    rng = Random(4540998)
    values = [changes[k] for k in SEEDS]
    draws = sorted(sum(rng.choices(values,k=24)) for _ in range(10000))
    def pct(x):
        return round(100*x/len(rows),3)
    return dict(gains=gains,losses=losses,delta_pp=pct(gains-losses),
                interval_pp=[pct(draws[249]),pct(draws[9749])])


def summary(rows):
    cells = {}
    for r in rows:
        cells.setdefault(r['task'].rsplit('-',1)[0],[]).append(r)
    low = [r for key,group in cells.items() if not key.endswith('-7') for r in group]
    high = [r for key,group in cells.items() if key.endswith('-7') for r in group]
    comparisons = {a+'-to-'+b+'-'+endpoint:paired(low,a,b,endpoint)
                   for a,b in [('f4','f2'),('f4','guard'),('f2','guard')]
                   for endpoint in ['exact','wrong']}
    gates = dict(positive_lower=comparisons['f4-to-guard-exact']['interval_pp'][0]>0,
                 fewer_wrong=sum(r['guard']=='wrong' for r in rows)<sum(r['f2']['status']=='wrong' for r in rows),
                 cell_risk=all(sum(r['guard']=='wrong' for r in group)<=sum(r['f4']['status']=='wrong' for r in group)
                               for group in cells.values()),
                 control=all(not ((status(r,a)=='exact' and r['guard']!='exact') or
                                  (status(r,a)!='wrong' and r['guard']=='wrong'))
                             for r in high for a in ('f4','f2')))
    return dict(minus3=counts(low),plus8=counts(high),cells={k:counts(v) for k,v in cells.items()},
                acquisition_mismatches=sum(r['f4']['acquired']!=r['f2']['acquired'] for r in rows),
                paired_minus3=comparisons,screen_checks=gates,
                resource_check='inspect separate fleet receipts')


if __name__=='__main__':
    if sys.argv[1:]==['local']:
        rows = records('local',None)
    elif len(sys.argv)==3:
        rows = records(sys.argv[1],'aarch64')
        if rows!=records(sys.argv[2],'x86_64'):
            raise SystemExit('architecture disagreement')
    else:
        raise SystemExit('Expected local or ARM_DIR X86_DIR')
    print(json.dumps(summary(rows),sort_keys=True,indent=2))
