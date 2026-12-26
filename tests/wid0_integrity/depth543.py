# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective only. Can deeper lists at both corrected centers rescue
5426002 with no change to the agreement and stability requirements?
Keep every uncorrected list. Never inject a reference into selection.
"""
from support543 import sets, load, patch, project532, paths, np, reference
from paired543 import screen
from freeze543 import copy
from smooth543 import statistics, closest


def audit():
    z = load(5426002)
    native, _, pools, words, _ = sets(z)
    corrected = copy(native)
    corrected.y = z.y
    extra = []
    with patch.object(project532,'paths',lambda q,n: paths(q,24)):
        for m,old in zip((corrected,z),pools[-2:]):
            all24 = project532.project(m,1)[0].reshape(64,24)
            np.testing.assert_array_equal(all24[:,:2].ravel(),old)
            extra.append(all24)
    rows = []
    for width in (8,24):
        lists = pools[:-2]+[a[:,:width].ravel() for a in extra]
        union = np.unique(np.concatenate(lists))
        assert np.isin(words,union).all()
        pick,stage = screen(z,lists,union)
        v = statistics(z,union)
        rows.append((width,union,pick,stage,v))
    truth = reference(z.s,z.i)
    print('within-state ranks (empty if >24)', [list(map(int,np.where(a==truth)[1]+1)) for a in extra])
    for width,union,pick,stage,v in rows:
        print(width,len(union),stage,None if pick is None else int(pick^truth).bit_count())
        for a in v:
            j,_,_,gap = closest(a)
            print('winner errors, deletion lead',int(union[j]^truth).bit_count(),round(float(gap),4))


if __name__ == '__main__':
    audit()
