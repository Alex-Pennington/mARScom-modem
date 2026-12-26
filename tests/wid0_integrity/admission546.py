# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare bit marginal, best closed word and max-log digit reduction.
Diagnostic only. Compare with identity weighting in training and scoring.
"""
from unittest.mock import patch

from bitrisk546 import validate, pairs, scores, models, marginals, bits, np
from transfer546 import reference
from list514 import paths


def best(q):
    # Build separable digit scores. Max-log extraction must then
    # reproduce the two log-sum marginal log odds exactly.
    a,b,c,d = q.T
    ll = np.column_stack((np.logaddexp(a,b)-np.logaddexp(c,d),
                          np.logaddexp(a,c)-np.logaddexp(b,d)))
    additive = ll@np.array([[1,1,-1,-1],[1,-1,1,-1]])/2
    words,digits,total = paths(additive,width=2)
    check = (1-2*np.stack([digits//2,digits%2],axis=2))*ll
    np.testing.assert_allclose(check.sum((1,2)),total,rtol=1e-11,atol=1e-9)
    return words[total.argmax()]


def audit(p):
    result = []
    for z,y,f in models(p):
        q = scores(p,z,y,f,None)
        words,_,v = paths(q,width=2)
        row = [marginals(q)>.5,best(q),words[v.argmax()]]
        with patch('bitrisk546.whitening',lambda n,*args:np.eye(n)):
            row.append(best(scores(p,z,y,f,None)))
        # Paired comparison at identical training settings and frequency.
        split = []
        for side in (0,1):
            evidence = scores(p,z,y,f,side)
            split.extend([marginals(evidence)>.5,best(evidence)])
        result.append(row+split)
    truth = bits(reference(p.seed,p.block))
    errors = (np.array(result)!=truth).sum(2)
    print(p.seed,'errors full marginal / MAP / max-log / unweighted MAP, split marginal / MAP',
          errors.tolist(),flush=True)


if __name__=='__main__':
    validate()
    for p in pairs():
        audit(p)
