# SPDX-License-Identifier: GPL-3.0-or-later
"""Private offline WID 0 delivered-block test. Reuse eligibility, replay and
parser invariants from compact539. Change only the word proposal callback.
"""
from hashlib import sha256
from unittest.mock import patch
from functools import lru_cache
import compact539 as stock
from consensus540 import score, read, estimate, BANDS


def propose(z,base,model):
    band,delay,freq = model()
    row = score(z,base,band,delay,freq)
    pick = row['pick']
    if pick < 0:
        return None,row['why']
    if pick == base[-1]:
        return pick,'preserved'
    lists = row['pools']
    if not all(any(pick in q for q in family) for family in (lists[:3],lists[3:])):
        return None,'support'
    quality = {w:stock.fit(z,stock.matrix(z,w)).max() for w in set(base)|{pick}}
    if any(quality[pick]<=quality[w]+1e-10 for w in base if w!=pick):
        return None,'native'
    return pick,'replace'


def trial(seed):
    p = stock.ROOT/str(seed)
    assert sha256((p/'audio').read_bytes()).hexdigest()==(p/'ready').read_text()

    @lru_cache(maxsize=1)
    def model():
        record = read(seed)
        b,_,delay,_,_ = estimate(record)[-1]
        return BANDS[b],delay,record.frequency

    def proposal(z,base):
        pick,reason = propose(z,base,model)
        print(seed,'proposal',reason,'lag',z.lag,flush=True)
        return pick,reason

    with patch.object(stock,'propose',proposal):
        result = stock.trial(seed)
    if not result[-1]:
        # The scoring helper returns no block counts for a length error.
        # Such edits cannot qualify as a safe gain.
        _,_,_,_,[original] = stock.json.loads((p/'receiver').read_text())
        assert original[3]==4*len((p/'reference').read_text())
    return result


if __name__=='__main__':
    repair = trial(5350501)
    assert repair[:5]==['W','E',53,0,[]] and not repair[-1]
    for s,reason in [(5390504,'confirmed'),(5351501,'no lag')]:
        result = trial(s)
        assert result==['E','E',0,0,[],reason,True]
