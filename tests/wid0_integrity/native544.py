# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow only on archived full interior words. Include all native
proposals. Check whether the native veto is sensitive to deletion of
a single 96-sample gain segment after reselecting the timing for each word.
No deletion enters a decoder decision. Read truth only after scoring.
"""
from scan544 import stock, root, json, eligibility, receiver, choose, shifted, times, proposals, copy, np, sha256
from nested544 import select, reference


def quality(z,w):
    assert z.step==96 and z.y.shape==(3,2496)
    x = stock.matrix(z,w).reshape(-1,z.step,2)
    q = np.linalg.qr(x,mode='reduced')[0]
    y = z.y.T.reshape(-1,z.step,3)
    power = (abs(y)**2).sum(1)
    projection = (abs(q.conj().transpose(0,2,1)@y)**2).sum(1)
    def totals(a):
        return np.vstack((a.sum(0),a.sum(0)-a))
    score = totals(projection)/totals(power)
    np.testing.assert_allclose(score[0],stock.fit(z,stock.matrix(z,w)),rtol=0,atol=1e-10)
    return score.max(1)


def shadow(s):
    p = root/str(s)
    _,_,_,sha,[original] = json.loads((p/'receiver').read_text())
    assert (p/'ready').read_text()==sha==sha256((p/'audio').read_bytes()).hexdigest()
    gate,i = eligibility(s,original)
    assert gate=='eligible'
    z,base,band,d,f = receiver(s,i)
    assert band==(450,2550) and z.lag
    hz = choose(s,i,band,d,f)
    assert hz is not None
    rot = np.exp(-2j*np.pi*hz*times(z)*1280/4800)
    models = [shifted(z,band,f,d,k-1) for k in range(3)]
    pools = proposals(z,models,rot,z.y,True)
    words = np.unique(np.concatenate(pools+[np.array(base)]))
    m = copy(models[1])
    m.y = z.y*rot
    pick,stage = select(m,pools,words,f+hz)
    if pick is None:
        print(s,i,stage)
        return
    gap = 1000*(quality(z,pick)-np.max([quality(z,w) for w in set(base) if w!=pick],axis=0))
    reason = 'preserve' if pick==base[-1] else ('native veto' if gap[0]<=1e-7 else 'would change')
    truth = reference(s,i)
    print(s,i,reason,'pass and pick errors',[int(w^truth).bit_count() for w in (*base,pick)],
          'native lead, deletion min/max',np.round([gap[0],min(gap[1:]),max(gap[1:])],5),
          'opposite signs',np.flatnonzero(gap[0]*gap[1:]<0),flush=True)


if __name__=='__main__':
    for seed in (5411503,5410501,5420502):
        shadow(seed)
