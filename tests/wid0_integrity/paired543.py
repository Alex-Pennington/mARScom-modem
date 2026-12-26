# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-entry scorer screen. Same eight lists for both arms, no stock
candidates, parser, or actual edit. Keep union542 decisions; test an
additional scorer on abstentions. Also measure replacement separately.
Require >=1 additional exact word, no loss, wrong word or noise pick.
Two new innovations per lock plus matched nulls. Close after first look.
"""
from time import process_time
from freeze543 import lock, proposals, copy, np
from union542 import decision
from omit543 import statistics, omit, reference

CASES = [(5420505, 1), (5411503, 5), (5420502, 5), (5410501, 4)]
EPS = 1e-7


def screen(m, pools, words):
    v = statistics(m, words)
    leaders = v.sum(2).argmin(1)
    j = leaders[0]
    if not np.all(leaders == j):
        return None, 'split'
    w = int(words[j])
    if not all(any(w in p for p in pools[k::2]) for k in (0,1)):
        return None, 'support'
    # Common component must agree at nominal. Require both the word
    # and mixed fits to survive score deletion and full guarded refits.
    gap = np.delete(v[1:],j,axis=1)-v[1:,j:j+1]
    if np.min(gap.sum(2)-np.maximum(0,gap.max(2))) <= EPS:
        return None, 'score'
    a = omit(m, words, v)[1:]
    if np.min(np.delete(a,j,axis=1)-a[:,j:j+1]) <= EPS:
        return None, 'refit'
    return w, 'pick'


def pair(z, models, rot, y):
    pools = proposals(z, models, rot, y, True)
    words = np.unique(np.concatenate(pools))
    native = copy(z)
    native.y = y
    t = process_time()
    old = decision(native, models[1], pools)
    t1 = process_time()
    m = copy(models[1])
    m.y = y*rot
    new, stage = screen(m,pools,words)
    t2 = process_time()
    return (old,new,new if old is None else old),stage,words,np.array([t1-t,t2-t1])


def main():
    results = []
    for h,(s,i) in enumerate(CASES):
        first = 5431001+2*h
        for seed,z,_,models,rot,clean,y,_,_ in lock(s,i,[first,first+1]):
            results.append((seed,s,i,pair(z,models,rot,y),pair(z,models,rot,y-clean)))
    total = np.zeros((2,4),int)
    cost = np.zeros(2)
    for seed,s,i,(signal,stage,words,ts),(null,ns,_,tn) in results:
        truth = reference(s,i)
        print(seed,truth in words,[None if w is None else int(w^truth).bit_count()
                                   for w in signal],stage,[int(w is not None) for w in null],ns)
        for k,b in enumerate(signal[1:]):
            total[k] += [signal[0]!=truth and b==truth, signal[0]==truth and b!=truth,
                         b is not None and b!=truth, null[k+1] is not None]
        cost += ts+tn
    assert len(results) == 8
    print('CPU old / new with direct checks, excluding proposals',cost)
    for name,row in zip(('replace','fallback'),total):
        print(name,'gains/losses/wrong/null',row,'pass',row[0]>0 and not row[1:].any())


if __name__ == '__main__':
    main()
