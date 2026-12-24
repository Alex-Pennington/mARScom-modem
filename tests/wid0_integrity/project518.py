# SPDX-License-Identifier: GPL-3.0-or-later
"""At fixed proposal training, split direct vs max-log projection gaps
by whether an unrelated dibit wins locally. Audit double deletions
from evaluation only. No post-selection tuning or new signals."""
from pair518 import np, capture, inputs, decide, read, evidence, trial, panel, repair

repeat = ((5182006,5181023,5186005,-1,6,6),6)


def audit(t,i):
    z,adj = capture(t,i)
    native = read(t,i)
    j,label,gaps = decide(inputs(z),adj,native)
    if j is None:
        return
    _,_,corr,used = native
    s,d = z.d[z.ini],z.d[j]
    bit,joint = evidence(corr,used,s,d)
    idx = np.arange(40)
    w = np.maximum(9-abs(idx[:,None]-idx),0).astype(float)
    np.fill_diagonal(w,0)
    w /= w.sum(1,keepdims=True)
    gain = w @ corr[idx,:,d]
    m = (corr*(gain.conj()*used)[:,:,None]).real.sum(1)
    best = m.argmax(1)
    assert np.allclose(joint,(m[idx,d]-m[idx,s])/np.ptp(m,axis=1).sum())
    sets = [(best==d)&(s!=d),(best==s)&(s!=d),(best!=s)&(best!=d)&(s!=d)]
    assert np.array_equal(np.sum(sets,axis=0),s!=d)
    groups = [[int(mask.sum()),round(float(bit[mask].sum()),6),
               round(float(joint[mask].sum()),6)] for mask in sets]
    left,right = np.triu_indices(40,1)
    remain = joint.sum()-joint[left]-joint[right]
    print(t[0],t[2],i,label,int(z.errors[z.ini]),int(z.errors[j]),
          np.round([bit.sum(),joint.sum()],6).tolist(),groups,
          'largest',int(joint.argmax()),round(float(joint.max()),6),
          'min adjacent / any / failures',round(float(remain[right==left+1].min()),6),
          round(float(remain.min()),6),int((remain<=0).sum()),flush=True)


if __name__=='__main__':
    for key,block in [trial[0],trial[1],repeat,trial[2],*panel,(repair,7)]:
        audit(key,block)
