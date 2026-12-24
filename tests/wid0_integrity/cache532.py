# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace-free native reads with equality assertions and private resumable records."""
from hashlib import sha256
from unittest.mock import patch
import json
import numpy as np
from probe532 import dest
from trace529 import root
import check531

controls = (5311203,5310207,5310209,5311209,4806902,5270602,
            5302207,5310202,5311201,5311202)


def observe(seed):
    p = root/str(seed)
    digest = sha256((p/'audio').read_bytes()).hexdigest()
    assert digest==(p/'ready').read_text()
    tag = sha256((dest/'probe').read_bytes()).hexdigest()
    path = dest/f'{seed}.json'
    if not path.exists():
        with patch.object(check531,'dest',dest):
            g,words,scores,cost = check531.native(seed,3)
        assert g.shape==(4,4)
        raw = [digest,tag,g.tolist(),words,[[i,int(w),a.tolist()] for (i,w),a in scores.items()],cost]
        temp = path.with_suffix('.partial')
        with temp.open('x') as out:
            json.dump(raw,out,allow_nan=False)
        temp.rename(path)
    audio,binary,guards,words,rows,cost = json.loads(path.read_text())
    assert (digest,tag)==(audio,binary)
    return np.array(guards),{int(i):row for i,row in words.items()},{
        (i,w):np.array(a) for i,w,a in rows},cost


if __name__=='__main__':
    for seed in controls:
        g,words,scores,cost = observe(seed)
        print(seed,np.round(g[0],4),np.round(g[2:].min(axis=1),5),
              [(i,v[-1]!=v[1]) for i,v in words.items()],np.round(cost,3),flush=True)
