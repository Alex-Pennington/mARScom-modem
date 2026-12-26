# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze a single conditional screen. Compare union542 plus paired543
to adding a weighted linear decision only after both abstain. Also
report standalone weighted decisions. Close after eight signal/null
pairs. Require an extra exact, no losses, wrong or null selections.
No stock passes, parser or new fade inference on these locked grids.
"""
from time import monotonic
from resource import getrusage, RUSAGE_SELF
from paired543 import lock, proposals, np, copy, screen, decision, reference, CASES, process_time
from nested544 import select, frequency


def compare(z,models,rot,f,y):
    pools = proposals(z,models,rot,y,True)
    words = np.unique(np.concatenate(pools))
    native = copy(z)
    native.y = y
    aligned = copy(models[1])
    aligned.y = y*rot
    start = process_time()
    prior = decision(native,models[1],pools)
    why = 'union'
    if prior is None:
        prior,why = screen(aligned,pools,words)
    split = process_time()
    pick,stage = select(aligned,pools,words,f)
    end = process_time()
    return ((prior,pick,pick if prior is None else prior),why,stage,words,
            np.array([split-start,end-split,(end-split) if prior is None else 0.]))


def main():
    results = []
    start = monotonic()
    for index,(s,i) in enumerate(CASES):
        first = 5441001+2*index
        for seed,z,_,models,rot,clean,y,_,_ in lock(s,i,[first,first+1]):
            f = frequency(s,i,rot)
            # Second draw at each lock has 2 dB extra additive noise power.
            noise = (y-clean)*10**((seed-first)/10)
            signal = compare(z,models,rot,f,clean+noise)
            null = compare(z,models,rot,f,noise)
            results.append((s,i,seed,signal,null))
            print('finished',seed,flush=True)
    assert len(results)==8
    counts = np.zeros((2,4),int)
    cpu = np.zeros(3)
    for s,i,seed,(choices,why,stage,words,tc),(null,nwhy,ns,_,tn) in results:
        truth = reference(s,i)
        print(seed,truth in words,[None if w is None else int(w^truth).bit_count() for w in choices],
              why,stage,[int(w is not None) for w in null],nwhy,ns)
        cpu += tc+tn
        for j,b in enumerate(choices[1:]):
            counts[j] += [choices[0]!=truth and b==truth,choices[0]==truth and b!=truth,
                          b is not None and b!=truth,null[j+1] is not None]
    print('CPU prior / standalone / incremental, excluding proposals',cpu)
    print('wall seconds, parent peak KiB',monotonic()-start,getrusage(RUSAGE_SELF).ru_maxrss)
    for name,row in zip(('standalone','fallback'),counts):
        print(name,'gains losses wrong null',row,'pass',row[0]>0 and not row[1:].any())


if __name__=='__main__':
    main()
