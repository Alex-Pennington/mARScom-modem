# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc transfer check on the two stress gains and paired nominal
locks. Replay stock from burst start. No editing or admission on a stop.
Keep the old fade and payload. Allow acquisition and neighbors to change.
"""
import capture530
import map529
from pathlib import Path
from unittest.mock import patch
from scan544 import root, json, sha256, np, stock
from transfer536 import passes
from consensus540 import reference


def check(s,i,noise,extra):
    p = root/str(s)
    t,order,_,digest,[_] = json.loads((p/'receiver').read_text())
    assert sha256((p/'audio').read_bytes()).hexdigest()==digest
    t[1] -= extra
    tmp = Path('acquisition544')/str(noise)
    tmp.mkdir(mode=0o700,parents=True,exist_ok=True)
    with patch.object(capture530,'root',tmp), patch.object(map529,'root',tmp):
        capture530.capture(t,order,s,noise)
        d = tmp/str(s)
        _,_,_,sha,[out] = json.loads((d/'receiver').read_text())
        assert sha==sha256((d/'audio').read_bytes()).hexdigest()
        ref = (d/'reference').read_text()
        assert ref==(p/'reference').read_text()
        rows = [passes(s,j,Path(tmp),'stock') for j in range(out[4])]
        disputes = [j for j,row in enumerate(rows) if len(set(row))>1]
        if not all(out[:3]) or out[3]!=4*len(out[-1]):
            gate = 'incomplete'
        elif disputes!=[i]:
            gate = 'other or no dispute'
        elif i<1 or (i+2)*40>out[3]:
            gate = 'boundary'
        elif not np.fromfile(d/f'stock.{i}',count=2)[1]:
            gate = 'zero lag'
        else:
            gate = 'eligible'
        # Inspect uncommitted weak candidates separately from the saved prefix.
        trace = d/f'stock.{i}'
        errors = None
        if trace.exists():
            meta = np.fromfile(trace,count=7)
            assert meta[0]==i
            candidates = passes(s,i,Path(tmp),'stock')
            errors = [int(w^reference(s,i)).bit_count() for w in candidates]
            print('target quality, alt, measured lag',meta[5],int(meta[6]),int(meta[1]))
            if not out[2] and out[4]==i:
                assert meta[5]<.25 and candidates[0]!=candidates[1]==candidates[2]
                assert len(out[-1])==10*i
                assert np.array_equal(stock.unpack(out[-1]),stock.unpack(ref)[:40*i])
                print('weak disagreement, validated committed prefix',40*i)
        status,counts = stock.outcome(out,ref,t[8])
        print(s,noise,t[1],out[:5],status,sum(counts) if counts else None,
              'disputes',disputes,'target',errors,gate,flush=True)


if __name__=='__main__':
    for s,i,first in [(5420505,1,5441001),(5420502,5,5441005)]:
        check(s,i,first,0)
        check(s,i,first+1,2)
