"""Aggregate one complete set of accepted records. Additional roots must match."""
import csv
import json
from pathlib import Path
from statistics import mean, stdev
import sys
import trial
import verify


def aggregate(roots):
    if not roots:
        raise ValueError('Supply one or more roots of winning receipts')
    groups = {}
    for task,seed,d,fd,db in trial.cases():
        baseline = None
        for root in roots:
            folder = Path(root)/task
            if not verify.valid(task,seed,folder,'0'):
                raise ValueError(f'Invalid or missing {task} under {root}')
            data = (folder/'result.json').read_bytes()
            if baseline is not None and data != baseline:
                raise ValueError(f'Disagreement on {task}')
            baseline = data
        groups.setdefault((d,fd,db),[]).append(json.loads(baseline))
    for (d,fd,db), rows in groups.items():
        bits = sum(r['bits'] for r in rows)
        out = dict(delay_ms=d/2,spread_hz=fd/10,esn0_db=db,bits=bits)
        for field in ('raw','zf','mmse','dfe','genie','propagated','rescued'):
            out[field+'_rate'] = sum(r[field] for r in rows)/bits
        out['max_consecutive_dfe_errors'] = max(r['longest'] for r in rows)
        for alg in ('zf','dfe'):
            delta = [(r[alg]-r['mmse'])/r['bits'] for r in rows]
            out[alg+'_minus_mmse'] = mean(delta)
            out[alg+'_halfwidth95'] = 2.365*stdev(delta)/len(delta)**.5
        yield out


if __name__ == '__main__':
    table = list(aggregate(sys.argv[1:]))
    writer = csv.DictWriter(sys.stdout,fieldnames=table[0].keys())
    writer.writeheader()
    writer.writerows(table)

