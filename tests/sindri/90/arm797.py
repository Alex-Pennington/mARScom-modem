"""Private 796 ARM64 export scoring after controller provenance checks."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

from arm695 import report,verify


PINS={'core.py':'6877495a474bdbcb5002afbcff9e599a72f82a42b4c4dae0ef9b1b6ca1f6bdc6',
      'verify.py':'22840e0d3b9c87eab09afdf7d71f855835ca16a117d39cefa98d0ee52549c4c4'}
REPS=(7950201,7950202,7960201,7960202)
FAIL=('new_original','new_stock','loss','wrong_pass','prior_changes',
      'moved','accepted_wrong','accepted_overrun','false_marker')


def score(d):
    c=Counter(seeds=1)
    for row in d['rows']:
        r,h=row['result'],row['header']
        old,new=r['original'],r['candidate']
        ok=int(h['stream_ok'])
        over=int(h['stream_bytes'])!=239
        eligible=ok and not over and r['stock']['end']==1912
        a=eligible and not old['errors'] and old['end']==1912
        b=eligible and not new['errors'] and new['end']==1912
        t=r['terminal']
        c.update(arms=1,accepted=ok,rejected=1-ok,overrun=int(over),
                 accepted_overrun=ok*int(over),accepted_wrong=ok-int(b),
                 original_exact=int(a),candidate_exact=int(b),
                 gain=int(b and not a),loss=int(a and not b),
                 stock_bits=r['stock']['errors'],original_bits=old['errors'],
                 candidate_bits=new['errors'],new_original=r['new_original'],
                 new_stock=new['new_stock'],moved=int(old['end']!=new['end']),
                 false_marker=int(new['end'] not in (-1,1912)),
                 prior_changes=r['prior_changes'],
                 prior_vetoes=sum(x[5]>0 for x in r['actions'])+int(bool(t and t[4])),
                 trials=int(t is not None),applied=t[-1] if t else 0,
                 wrong_pass=sum(int(row['records'][i][6]) for i in new['bad']),
                 file_ok=int(h['whole_ok']),file_wrong=int(h['whole_ok'])*(1-int(h['whole_exact'])),
                 file_cpu=float(h['cpu_whole']),stream_cpu=float(h['cpu_stream']),
                 analysis_cpu=row['analysis_cpu'])
    c['improved_seeds']=int(c['gain']>c['loss'])
    c['worse_seeds']=int(c['gain']<c['loss'])
    return c


def main(source,root):
    for name,pin in PINS.items():
        if hashlib.sha256((source/name).read_bytes()).hexdigest()!=pin:
            raise ValueError('unexpected source')
    expected={'smoke':7960000,**{f'rep/{i}':v for i,v in enumerate(REPS)},
              **{f'fresh/{i}':7970101+i for i in range(24)}}
    if {p.parent.relative_to(root).as_posix() for p in root.rglob('result.json')}!=set(expected):
        raise ValueError('need all 29 canonical results')
    counts={'rep':Counter(),'fresh':Counter()}
    peak=Counter()
    for task,seed in expected.items():
        d=verify(source,root/task,task,seed)
        if task=='smoke':
            continue
        group=task.split('/')[0]
        counts[group].update(score(d))
        peak[group]=max(peak[group],d['peak_kib'])
    print(json.dumps({k:report(v,peak[k]) for k,v in counts.items()},indent=2))
    if not counts['fresh']['gain'] or any(v[f] for v in counts.values() for f in FAIL):
        raise SystemExit('terminal screen failed')


if __name__=='__main__':
    main(*(Path(v).resolve() for v in sys.argv[1:]))
