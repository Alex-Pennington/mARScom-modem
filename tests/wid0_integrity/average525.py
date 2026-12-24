# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective score aggregation on cached synthetic candidate lists.
Average fold origins within width, then weight each width equally.
Diagnostic only. No receiver decisions or cluster requests."""
import numpy as np
from phase525 import root,read,widths,sweep
from audit525 import passes


def pool(z):
    words=np.unique(z.ranked[:,0].astype(np.int64))
    stats=np.concatenate([sweep(z,words[i:i+128]) for i in range(0,len(words),128)],axis=1)
    groups=np.split(stats,np.cumsum(widths)[:-1])
    mean=np.stack([g.mean(0) for g in groups]).mean(0)
    total=mean.sum(1)
    winner=total.argmax()
    initial=np.flatnonzero(words==z.initial).item()
    def where(candidates):
        idx=np.flatnonzero(candidates==z.truth)
        return idx.item()+1 if len(idx) else None
    winner_word=int(words[winner])
    refined=passes(z)[1].reshape(64,24)
    starts=refined[:,0]
    assert z.initial in starts
    pos=np.searchsorted(words,starts)
    np.testing.assert_array_equal(words[pos],starts)
    restricted=int(starts[total[pos].argmax()])
    # Receiver-only shadow proposal, before any comparison with the label.
    unique=np.sum(total==total[winner])==1
    accept=unique and restricted==winner_word and (mean[winner]>mean[initial]).all()
    print(z.seed,int(z.full[1]),'truth ranks',
          where(words[np.argsort(-total)]),where(starts[np.argsort(-total[pos])]),
          'refined / pooled / top per state errors',
          [(w^z.truth).bit_count() for w in (z.initial,winner_word,restricted)],
          'halves',(mean[winner]-mean[initial]).round(6).tolist(),
          'suggest change',int(accept),flush=True)
    return winner_word if accept else None


if __name__=='__main__':
    for p in sorted(root.glob('*.*.3')):
        pool(read(*map(int,p.name.split('.')[:2])))
