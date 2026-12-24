# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Compare both clock-fit decisions on one locked burst."""
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import os
import json
import numpy as np
from clock537 import root, WORK, run, dest
from transfer536 import passes
from mix535 import decode, marker, outcome


def decisions(seed,i):
    rows = []
    for side in (0,1):
        data = np.load(WORK/f'drift_{seed}_{i}_{side}.npz')
        v = data['scores']
        rows.append(data['words'][v.argmax(0)])
        assert np.all(np.diff(np.sort(v,axis=0)[-2:],axis=0)>1e-10)
    np.testing.assert_array_equal(*rows)
    assert rows[0][1]==rows[0][2]
    return list(map(int,rows[0]))


def replay(seed,edits):
    p = root/str(seed)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    previous = Path('mix535/3')
    assert stock[4]==3 and not stock[2] and all(stock[:2])
    env = dict(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',WEAK532_3='1')
    for i,w in edits.items():
        old = passes(seed,i,previous,'resume')[2]
        env[f'PATCH530_{i}'] = str(w)
        env[f'VERIFY530_{i}'] = str(old)
    with TemporaryDirectory(dir=WORK) as directory:
        folder = Path(directory)/str(seed)
        folder.mkdir()
        with patch.dict(os.environ,**env,TRACE529=str(folder/'resume')):
            digest,(_,_,[out]),logs = run(t,order,p/'audio',True,dest/'probe')
        assert digest==sha and out[:2]==stock[:2]
        assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==sorted(edits)
        assert out[2] and out[3]>=40*(max(edits)+1)
        emitted = []
        for i in range(out[4]):
            name = f'resume.{i}'
            assert (previous/str(seed)/name).read_bytes()==(folder/name).read_bytes()
            base = passes(seed,i,Path(directory),'resume')
            assert i in edits or len(set(base))==1
            emitted.extend(decode(edits.get(i,base[2])))
        from trace529 import unpack
        end = out[3]
        np.testing.assert_array_equal(emitted[:end],unpack(out[-1]))
        np.testing.assert_array_equal(emitted[end:end+32],marker)
        label,errors = outcome(out,(p/'reference').read_text(),'dual')
        print(seed,label,end,'errors',[(k,n) for k,n in enumerate(errors) if n],flush=True)


if __name__=='__main__':
    seed = 5310204
    choices = {i:decisions(seed,i) for i in (3,4)}
    for method in (0,2):
        print(('shared','quadratic','guarded')[method],flush=True)
        replay(seed,{i:row[method] for i,row in choices.items()})
