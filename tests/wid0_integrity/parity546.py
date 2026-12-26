# SPDX-License-Identifier: GPL-3.0-or-later
"""Factor gain-training coverage and scoring coverage. The interval being
scored plus its guard is always excluded. Cross-fits can share other data.
Quantify observability of ideal noiseless digit subsets separately.
"""
from bitrisk546 import validate, pairs, scores, models, marginals, bits, digits, np
from transfer546 import reference


def rank(rows):
    # Binary rank of the restricted 40-bit encoder, one column per coded bit.
    a = rows.copy()
    r = 0
    for j,col in enumerate(a.T):
        options = np.flatnonzero(col[r:])
        if options.size:
            k = r+options[0]
            a[[r,k]] = a[[k,r]]
            mask = np.flatnonzero(a[r+1:,j])+r+1
            a[mask] ^= a[r]
            r += 1
    return r


def coverage(p):
    code = digits(np.eye(40,dtype=int))
    frame = (p.z.start+np.arange(len(p.segment)))//64
    rows = []
    for side in (0,1):
        counts = np.bincount(frame[p.segment%2==side],minlength=40)
        restricted = code[:,counts>0]
        rows.append(((counts>0).sum().item(),rank(np.hstack((restricted//2,restricted%2)))))
    return rows


def audit(p):
    observed = []
    for z,y,f in models(p):
        def q(train,test):
            return scores(p,z,y,f,train,test_side=test)
        def result(evidence):
            prob = marginals(evidence)
            lead = (bits(p.before)-bits(p.after))@(1-2*prob)
            return lead,prob>.5
        full = q(None,None)
        even = q(0,1)
        odd = q(1,0)
        values = [full,even,odd,q(None,1),q(None,0),q(0,None),q(1,None),even+odd]
        # 1/2, 1 and 2 test sensitivity to the approximate evidence scale.
        trials = [result(a) for a in values]
        for scale in (.5,2):
            trials.append(result(full*scale))
        observed.append(trials)
    truth = bits(reference(p.seed,p.block))
    delta = np.array([[v[0] for v in row] for row in observed])
    errors = np.array([[(v[1]!=truth).sum() for v in row] for row in observed])
    sign = np.sign(np.subtract(*p.errors()))
    print(p.seed,coverage(p),'center',np.round(delta[0],3),'worst signed',
          np.round((sign*delta).min(0),3),'hard errors center',errors[0],
          'full/combined worst errors',errors[:,[0,7]].max(0),flush=True)


if __name__=='__main__':
    validate()
    assert rank(np.eye(40,dtype=int))==40
    assert rank(np.ones((40,6),int))==1
    for p in pairs():
        audit(p)
