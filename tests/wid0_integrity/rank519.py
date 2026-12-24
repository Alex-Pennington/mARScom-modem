# SPDX-License-Identifier: GPL-3.0-or-later
"""Rank every original candidate with a word-specific predictive fit.
Use the simulator reference only to audit scores after ranking."""
import numpy as np
from boundary519 import gain, partial, cases, capture, read, inputs, terms, reductions
from ridge518 import shift, rank, offsets
from own519 import weights


def native_scores(corr, used, candidates):
    active = used.any(axis=0)
    mask, obs = used[:,active], corr[:,active,:]
    power = np.sum(abs(obs[mask])**2)
    w = weights()[0]
    scores = []
    for start in range(0,len(candidates),128):
        words = candidates[start:start+128]
        per_word = obs[np.arange(40),:,words]
        fitted = w @ per_word
        net = 2*(per_word*fitted.conj()).real-abs(fitted)**2
        scores.extend((net*mask).sum((1,2))/power)
    return np.asarray(scores)


def place(scores, j):
    return 1+int((scores>scores[j]).sum())


def audit(t,i):
    z, adj = capture(t,i)
    v = inputs(z)
    _,_,corr,used = read(t,i)
    bank = shift(v)
    raw = [rank(v,bank(k),lambda x:x)[0] for k in offsets(v,adj,bank)[1:]]
    native = native_scores(corr,used,v.d[:-1])
    winners = [int(s.argmax()) for s in [*raw,native]]
    assert len(native)==v.N and np.isfinite(native).all()
    j = winners[0]
    best16 = [int(top[native[top].argmax()]) for top in
              (np.argsort(-s)[:16] for s in raw)]
    exact = np.flatnonzero(z.errors[:-1]==0)
    def ranks(index):
        return [place(s,index) for s in [*raw,native]]
    print(t[0],t[2],i,'N',v.N,'stock',int(z.errors[z.ini]),
          'raw/native errors',z.errors[winners].tolist(),
          'native within 16',z.errors[best16].tolist(),
          'raw leader ranks',ranks(j),'exact ranks',[ranks(y) for y in exact],flush=True)
    if len(exact)!=1 or j==exact[0]:
        return
    y = exact.item()
    assert np.array_equal(z.d[y],z.d[-1])
    rows = terms(corr,used,z.d[j],z.d[y],audit=True)[-1]
    gap,omit = reductions(rows)
    np.testing.assert_allclose(gap,native[y]-native[j],atol=1e-12,rtol=0)
    print('exact minus raw',np.round([s[y]-s[j] for s in raw]+[gap],7).tolist(),
          'minima',omit.min(1).round(7).tolist(),
          'maxima',omit.max(1).round(7).tolist(),
          'largest disadvantage',int(rows[0].argmin()),round(float(rows[0].min()),7),
          'largest advantage',int(rows[0].argmax()),round(float(rows[0].max()),7),flush=True)


if __name__=='__main__':
    for t,i in [partial,gain,*cases]:
        audit(t,i)
