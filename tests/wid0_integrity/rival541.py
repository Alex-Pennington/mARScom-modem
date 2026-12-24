# SPDX-License-Identifier: GPL-3.0-or-later
"""Why does a two-bit expansion win? Compare exact synthetic, native and
passband fits on the very same fixed pair, before any inference on rates.
"""
from consensus540 import receiver,score,root,np,reference
from phase537 import shifted
from evidence539 import observations
from audit525 import fit,matrix
from delivered538 import audit
from contrast539 import components


def compare(s,i):
    z,base,band,d,f = receiver(s,i)
    row = score(z,base,band,d,f)
    truth = reference(s,i)
    assert truth!=base[2]
    pair = (truth,base[2])
    print('case',s,i,'native delay',z.lag,'preamble',d,flush=True)
    audit(s,(i,))
    full,crop,clean = observations(s,i,z,pair)
    print('truth advantage per thousand full and grid',np.round(1000*np.array([full[1],crop[1]]),4))
    for family in ('native','lag','band','both'):
        model = z if family=='native' else shifted(z,band if family!='lag' else None,
                                                   f,d if family!='band' else z.lag,0)
        q = np.stack([fit(model,matrix(model,w)) for w in pair])
        terms = components(model,pair,clean,(z.y[1]-clean)[None,:],96)[:,0]
        terms *= 1000/np.vdot(z.y[1],z.y[1]).real
        np.testing.assert_allclose(terms.sum(),1000*(q[0,1]-q[1,1]),atol=1e-8,rtol=0)
        print(family,'timing gaps',np.round(1000*(q[0]-q[1]),4),'best gap',
              round(float(1000*(q[0].max()-q[1].max())),4),'center clean,cross,noise',np.round(terms,4))
    words = row['words']
    for v in row['loss']:
        k = v.sum(1).argmin()
        delta = v-v[k]
        stable = delta.sum(1)-np.maximum(0,delta.max(1))
        stable[k] = np.inf
        j = stable.argmin()
        a = np.flatnonzero(words==base[-1]).item()
        print('leader errors',int(words[k]^truth).bit_count(),'closest errors',int(words[j]^truth).bit_count(),
              'stable vs closest, final',np.round([stable[j],stable[a]],4),'interval',int(delta[j].argmax()))


if __name__=='__main__':
    for case in [(5411503,5),(5410501,4),(5411501,8)]:
        compare(*case)
