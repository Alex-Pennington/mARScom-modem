# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnose 5138004 after fixing the clean gain, received timing and
rival. Positive signed contributions favor the rival. No decision use."""
from explain514 import pair, cached, trial, reference, search, digits, fit, original, grid, first, apply, np

def summarize(z,U,y,clean,truth,ref,expected):
    bits,_,scores=search(U,y)
    i=np.flatnonzero((bits==truth).all(1)).item()
    j=scores.argmax()
    assert (bits[j]!=truth).sum()==22
    d=digits(bits[[i,j]])
    a,b=U.reshape(40,4,-1)[np.arange(40),d].sum(axis=1)
    diff=b-a
    bins=(np.arange(z.count)+z.skip)//z.w
    total=np.vdot(y,y).real
    def group(x):return np.bincount(bins,weights=x,minlength=40)
    energy=group(abs(diff)**2)/total
    projection=group(2*((y-clean)*diff.conj()).real)/total
    mismatch=group(2*((clean-a)*diff.conj()).real)/total
    lead=projection+mismatch-energy
    assert abs(lead.sum()-(scores[j]-scores[i])/total)<1e-10
    assert abs((energy-mismatch).sum()/projection.sum()-expected)<1e-6
    power=group(abs(ref)**2)/group(np.ones(z.count))
    order=np.argsort(power)
    print('changed dibits',int((d[0]!=d[1]).sum()),'lowest gain bins',order[:10].tolist())
    print('energy, mismatch, noise, lead',np.round([energy.sum(),mismatch.sum(),projection.sum(),lead.sum()],8).tolist())
    for q,idx in enumerate(np.split(order,4)):
        print('quartile',q+1,'changed',int((d[0,idx]!=d[1,idx]).sum()),
              'energy share, signed noise share, lead',np.round([energy[idx].sum()/energy.sum(),
              projection[idx].sum()/projection.sum(),lead[idx].sum()],7).tolist())
    print('top signed noise bins (index, gain rank, fraction, rival advantage)',
          [(int(k),int(order.argsort()[k]+1),round(float(projection[k]/projection.sum()),5),
            round(float(lead[k]),6)) for k in np.argsort(-projection)[:5]])
    print('bins individually sufficient to reverse decision by removing only their noise',
          np.flatnonzero(projection>lead.sum()).tolist())
    return bits[j]

if __name__=='__main__':
    n=pair[1]
    z=cached(n)
    A,_,ref=trial(z,n)
    truth=reference(z.key[0],z)
    W=fit(original(grid(first))[:8])
    rivals=[]
    for name,F,expected in [('raw',lambda a:a,.9387705),('white',lambda a:apply(a,W),.9000797)]:
        print(name)
        rivals.append(summarize(z,F(A*ref),*F(z.y[[1,3]]),truth,ref,expected))
    print('rival Hamming distance',int((rivals[0]!=rivals[1]).sum()))
