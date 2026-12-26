# SPDX-License-Identifier: GPL-3.0-or-later
"""Second conditional screen. Against the paired543 fallback, allow width
eight only at the two corrected centers on abstentions. One new draw
on each of four fixed locks, paired with its exact null. Require one
incremental correct, zero lost correct, wrong or null. Close even if
no draw reaches the extra lists. No parser or delivery claim.
"""
from paired543 import lock, proposals, np, copy, screen, decision, reference, CASES, process_time
from depth543 import project532, patch, paths


def compare(z, models, rot, y):
    pools = proposals(z,models,rot,y,True)
    native = copy(z)
    native.y = y
    old = decision(native,models[1],pools)
    if old is not None:
        return old,old,'union',0.
    m = copy(models[1])
    m.y = y*rot
    words = np.unique(np.concatenate(pools))
    a,why = screen(m,pools,words)
    if a is not None:
        return a,a,'smooth',0.
    t = process_time()
    native.y = m.y
    lists = pools[:-2]
    with patch.object(project532,'paths',lambda q,n: paths(q,8)):
        for bank,small in zip((native,m),pools[-2:]):
            wide = project532.project(bank,1)[0]
            np.testing.assert_array_equal(wide.reshape(64,8)[:,:2].ravel(),small)
            lists.append(wide)
    big = np.unique(np.concatenate(lists))
    assert np.isin(words,big).all()
    b,stage = screen(m,lists,big)
    return a,b,why+' to '+stage,process_time()-t


def main():
    results = []
    for seed,(s,i) in enumerate(CASES,5432001):
        [(j,z,_,models,rot,clean,y,_,_)] = lock(s,i,[seed])
        assert j==seed
        results.append((seed,s,i,compare(z,models,rot,y),compare(z,models,rot,y-clean)))
    counts = np.zeros(4,int)
    for seed,s,i,(a,b,stage,cpu),(c,d,ns,ncpu) in results:
        truth = reference(s,i)
        counts += [a!=truth and b==truth,a==truth and b!=truth,
                   b is not None and b!=truth,d is not None]
        print(seed,[None if v is None else int(v^truth).bit_count() for v in (a,b)],
              stage,[int(v is not None) for v in (c,d)],ns,round(cpu+ncpu,3))
    print('gains/losses/wrong/null',counts,'pass',counts[0]>0 and not counts[1:].any())


if __name__ == '__main__':
    main()
