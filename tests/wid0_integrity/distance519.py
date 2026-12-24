# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic audit only. Compare payload distance with coded distances
and clean received energy at mismatched Walsh positions."""
import numpy as np
from clean519 import targets, get_clean, capture, read, inputs, decide, terms
from gate516 import unpack, fixture


def audit(t,i):
    z,adj = capture(t,i)
    native = read(t,i)
    j,_,_ = decide(inputs(z),adj,native)
    s,d = z.d[z.ini],z.d[j]
    y = get_clean(t,i)
    used = native[3]
    assert used.sum()==40 and used[:,7].all()
    truth = z.d[-1]
    idx = np.arange(40)
    assert np.array_equal(z.d[np.flatnonzero(z.errors[:-1]==0).item()],truth)
    reference = fixture(t[0])[10*i:10*i+10]
    assert unpack(truth)==reference
    payload = [int(unpack(word),16) ^ int(reference,16) for word in (s,d)]
    assert [x.bit_count() for x in payload]==[int(z.errors[z.ini]),int(z.errors[j])]
    print('fixed/broken payload bits',(payload[0]&~payload[1]).bit_count(),
          (payload[1]&~payload[0]).bit_count())
    energy = np.sum(abs(y[used])**2)
    ref = y[idx,7,truth]
    weight = abs(ref)**2
    print(t[2],i,'payload errors',int(z.errors[z.ini]),int(z.errors[j]))
    for word in (s,d):
        changed = word!=truth
        xor = np.bitwise_xor(word,truth)
        bits = int(((xor&1)+(xor>>1)).sum())
        # Predict each vector with the same clean reference-bin amplitude.
        fixed = np.sum(2*((ref-y[idx,7,word])*ref.conj()).real)/energy
        estimate = terms(y,used,word,truth)[-1,0].sum()
        print('coded bits, dibits, energy fraction, fixed and own losses',
              bits,int(changed.sum()),round(float(weight[changed].sum()/weight.sum()),7),
              round(float(fixed),7),round(float(estimate),7))
    corrected = (s!=truth)&(d==truth)
    broken = (s==truth)&(d!=truth)
    print('fixed/broken dibits',int(corrected.sum()),int(broken.sum()),
          'energy',np.round([weight[m].sum()/weight.sum() for m in (corrected,broken)],7).tolist(),
          flush=True)


if __name__=='__main__':
    for key,block in targets:
        audit(key,block)
