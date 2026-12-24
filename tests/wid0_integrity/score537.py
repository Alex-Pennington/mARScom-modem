# SPDX-License-Identifier: GPL-3.0-or-later
"""Full-list scores on identical center observations at frozen template phases."""
from time import process_time
import numpy as np
from phase537 import CASES, WORK, targets, shifted, root
from refit536 import held, fixed, refits, quadratic, word, unpack, EPS


def evaluate(s,i,z,words,band,freq,d,offset):
    path = WORK/f'{s}_{i}_{int(8*offset)}.npz'
    if path.exists():
        record = np.load(path)
        np.testing.assert_array_equal(words,record['words'])
        assert record['d']==d and record['offset']==offset
        return record['scores'],float(record['cpu'])
    start = process_time()
    m = shifted(z,band,freq,d,offset)
    shared = fixed(m,words,held(m,4))[:,1]
    fitted = quadratic(m,words)[:,1]
    guarded = refits(m,words,4)[:,1]
    scores = np.column_stack([shared,fitted,guarded])
    assert np.isfinite(scores).all()
    cpu = process_time()-start
    tmp = path.with_suffix('.tmp.npz')
    np.savez(tmp,words=words,scores=scores,d=d,offset=offset,cpu=cpu)
    tmp.replace(path)
    return scores,cpu


def summarize(s,i,words,v):
    ref = unpack((root/str(s)/'reference').read_text())
    truth = word(ref[40*i:40*(i+1)])
    a = v[words==truth][0]
    best = words[v.argmax(0)]
    gap = a-v[words!=truth].max(0)
    print('errors',[int(w^truth).bit_count() for w in best],
          'ranks',1+(v>a+EPS).sum(0),'margin',np.round(1000*gap,3),flush=True)


if __name__=='__main__':
    for case in CASES:
        seed = case[0]
        for i,z,words,band,freq,d,offsets in targets(case):
            for offset in dict.fromkeys([0.,*offsets]):
                v,cpu = evaluate(seed,i,z,words,band,freq,d,offset)
                print(seed,i,len(words),offset,round(cpu,2),end=' ')
                summarize(seed,i,words,v)
