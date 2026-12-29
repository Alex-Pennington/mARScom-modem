"""Offline release substitution. Truth and later bits enter only for scoring."""
from collections import Counter
import sys

from check694 import marker
from check802 import read, require, replay, errors
from fresh803 import FRESH
from survivor802 import CASES


def shadow(passed,old,full):
    require(len(old)==776 and len(full)==810,'horizon')
    if not passed or old[:624]!=full[:624] or old[714:720]!=full[714:720]:
        return old
    return old[:624]+full[624:720]+old[720:]


def score(r):
    b = r['blocks'][7]
    d = b['snapshot']
    replay(d)
    old = d['emitted']
    new = shadow(b['passed'],old,d['full'])
    require(old[:624]==new[:624] and old[720:]==new[720:], 'scope')
    truth = d['truth']
    a,c = (set(errors(x,truth)) for x in (old,new))
    require(a==set(b['bits']) and all(624<=i<720 for i in a), 'error support')
    stream = r['stream']
    require(stream['n']==240 and stream['sequence']==1 and stream['eom'] and
            stream['overlap_bit_errors']==len(a),'native scope')
    moved = marker(old)!=marker(new)
    ok = stream['ok']
    print(r['seed'],r['task'].split('-')[-1],int(b['passed']),int(ok),
          len(a),len(c),len(c-a),int(moved),r['whole']['overlap_bit_errors'])
    return Counter(rows=1,old_exact=int(ok and not a),new_exact=int(ok and not c),
                   gains=int(ok and bool(a) and not c),losses=int(ok and not a and bool(c)),
                   new_bits=len(c-a),wrong_pass=int(b['passed'] and bool(c)),
                   marker=int(moved),reject=int(not ok))


def check(path,cases):
    rows = read(path)
    require(len(set(r['pcm'] for r in rows))==len(cases), 'coverage')
    counts = Counter()
    for r,(task,seed) in zip(rows,cases,strict=True):
        require((r['task'],r['seed'],r['label'])==(task,seed,'full'),'roster')
        counts.update(score(r))
    print(dict(counts))
    return counts


if __name__=='__main__':
    old = check(sys.argv[1],CASES)
    fresh = check(sys.argv[2],FRESH)
    if not fresh['gains'] or any(g[k] for g in (old,fresh)
                                 for k in ('losses','new_bits','wrong_pass','marker')):
        raise SystemExit('release screen failed')
