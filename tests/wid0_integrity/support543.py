# SPDX-License-Identifier: GPL-3.0-or-later
"""Reconstruct both-family support and protect the original native metric.
The 5426002,5426024 sets already include both corrected lists. For the
three conflict542 traces add the missing rotated native center separately.
"""
from copy import copy
from decompose543 import load, CASES, np, reference
from freeze543 import receiver, proposals, shifted, project532, paths, patch
from smooth543 import statistics, closest
from audit525 import matrix, fit


def sets(z):
    native, base, band, d, f = receiver(z.s,z.i)
    models = [shifted(native,band,f,d,j-1) for j in range(3)]
    np.testing.assert_array_equal(models[1].bank,z.bank)
    y = z.y*z.rot.conj()
    pools = proposals(native, models, z.rot, y, True)
    original = np.max(abs(y-native.y))<1e-8
    words = np.unique(np.concatenate(pools+([np.array(base)] if original else [])))
    assert np.isin(z.words,words).all()
    return native, base, pools, words, original


def stable(v):
    j,l,k,gap = closest(v)
    return j, gap


def audit(seed):
    z = load(seed)
    native, base, pools, words, original = sets(z)
    truth = reference(z.s,z.i)
    print(seed,'extra',len(words)-len(z.words),'coverage',[int(truth in p) for p in pools])
    if original:
        quality = lambda w: fit(native,matrix(native,w)).max()
        print('native lead vs passes',np.round([1000*(quality(truth)-quality(w)) for w in base],4))
    for v in statistics(z,words):
        j, gap = stable(v)
        print('errors',int(words[j]^truth).bit_count(),'lead',round(float(gap),4),
              'support',[int(words[j] in p) for p in pools],flush=True)


if __name__ == '__main__':
    for _,_,seeds in CASES:
        for seed in seeds:
            audit(seed)
