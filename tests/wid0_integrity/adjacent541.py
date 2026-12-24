# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnose a newly exposed adjacent error while the prefix veto stays closed."""
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pending541 import Path,json,root,passes,stock,sha256,np,decode,outcome,unpack,marker
from guarded541 import propose
from consensus540 import receiver,grid,reference
from trace529 import run
from suffix532 import dest


def replay(s,previous,edits):
    p = root/str(s)
    t,order,noise,digest,[orig] = json.loads((p/'receiver').read_text())
    h,opts,before = json.loads((previous/str(s)/'validated').read_text())
    i = orig[4]
    assert not orig[2] and before[2] and list(edits)==[i,i+1]
    assert h==digest==sha256((p/'audio').read_bytes()).hexdigest()
    assert opts[str(i)][1]==edits[i]
    env = dict(PAYLOAD524=str(s),NOISE526=str(noise),SHIFT524='0')
    env[f'WEAK532_{i}'] = '1'
    for j,w in edits.items():
        old = passes(s,j,previous,'resume')[2]
        env[f'PATCH530_{j}'] = str(w)
        env[f'VERIFY530_{j}'] = str(old)
    with TemporaryDirectory(dir=dest) as tmp:
        folder = Path(tmp)/str(s)
        folder.mkdir()
        with patch.dict(os.environ,**env,TRACE529=str(folder/'resume')):
            sha,(_,_,[out]),logs = run(t,order,p/'audio',True,dest/'probe')
        assert digest==sha and before[:-1]==out[:-1] and out[3]>=40*(i+2)
        assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==list(edits)
        emitted = []
        for j in range(out[4]):
            name = f'resume.{j}'
            assert (previous/str(s)/name).read_bytes()==(folder/name).read_bytes()
            native = passes(s,j,previous,'resume')
            emitted.extend(decode(edits.get(j,native[2])))
        end = out[3]
        np.testing.assert_array_equal(emitted[:end],unpack(out[-1]))
        np.testing.assert_array_equal(emitted[end:end+32],marker)
        expected = unpack(before[-1])
        expected[40*(i+1):40*(i+2)] = decode(edits[i+1])
        np.testing.assert_array_equal(expected,unpack(out[-1]))
    return before,out


def main():
    s = 5410502
    folder = Path('mix535/3')
    _,_,band,d,f = receiver(s,3)
    edits = {}
    for j in (2,3,4):
        z = grid(s,j,folder,'resume')
        base = passes(s,j,folder,'resume')
        pick,reason = propose(z,base,lambda:(band,d,f))
        assert reason==('preserved' if j==2 else 'replace')
        if j!=2:
            edits[j] = pick
    before,out = replay(s,folder,edits)
    ref = (root/str(s)/'reference').read_text()
    print('B4 pass errors',[int(w^reference(s,4)).bit_count() for w in passes(s,4,folder,'resume')])
    for r in (before,out):
        print('natural endpoint',r[3],outcome(r,ref,'dual'))
    print('prior disagreement B2 remains a veto')


if __name__=='__main__':
    main()
