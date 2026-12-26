# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual only. Check the isolated B1 patch in the private replay
probe while enforcing the actual separated-disputes veto. Then measure
whether adding a missing label could suffice on the two old abstentions.
"""
from paired543 import screen
from support543 import sets, load, np, statistics, reference, fit, matrix
from freeze543 import root, json, copy
from compact539 import decide, block, replay, outcome, marker, unpack
from mix535 import decode


def isolate():
    z = load(5420605)
    s, i = z.s, z.i
    native, base, pools, words, original = sets(z)
    p = root/str(s)
    spec, order, seed, sha, [stock] = json.loads((p/'receiver').read_text())
    assert original and native.lag and z.sha.item()==sha and stock[5:8]==[2,1,0]
    assert decide(s,stock)==(stock,'separated')
    rows = [block(s,j)[1] for j in range(stock[4])]
    assert [j for j,r in enumerate(rows) if len(set(r))>1]==[1,10]
    assert [j for j,r in enumerate(rows) if r[1]!=r[2]]==[1]
    pick, why = screen(z,pools,words)
    assert why=='pick' and pick not in base
    quality = lambda w:fit(native,matrix(native,w)).max()
    assert all(quality(pick)>quality(w)+1e-10 for w in base)
    # In-memory attribution only. No eligibility change or receiver output.
    alt = replay(s,stock,{i:pick})
    assert stock[:-1]==alt[:-1]
    bits = np.concatenate([decode(pick if k==i else row[-1]) for k,row in enumerate(rows)])
    np.testing.assert_array_equal(bits[:stock[3]],unpack(alt[-1]))
    np.testing.assert_array_equal(bits[stock[3]:stock[3]+len(marker)],marker)
    ref = (p/'reference').read_text()
    for o in (stock,alt):
        label,errors = outcome(o,ref,spec[8])
        print(s,o[3],label,sum(errors),np.flatnonzero(errors),flush=True)


def ranks(seed):
    z = load(seed)
    truth = reference(z.s,z.i)
    words = np.unique(np.r_[z.words,truth])
    j = np.flatnonzero(words==truth).item()
    for kind,y in [('clean',z.clean),('noisy',z.y)]:
        m = copy(z)
        m.y = y
        v = statistics(m,words).sum(2)
        gap = np.delete(v,j,axis=1).min(1)-v[:,j]
        print(seed,kind,'extra',len(words)-len(z.words),'truth ranks',
              1+(v<v[:,j:j+1]-1e-7).sum(1),'leads',np.round(gap,4),flush=True)


if __name__ == '__main__':
    isolate()
    for seed in (5426002,5426024):
        ranks(seed)
