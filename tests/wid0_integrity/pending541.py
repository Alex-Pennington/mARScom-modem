# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc stop analysis only. Keep the pending parser and observe the suffix.
Validate the stopped word only. Flag every dispute outside the edit.
"""
from pathlib import Path
from guarded541 import stock,propose,sha256
from mix535 import probe
from consensus540 import receiver,root,passes,np
from trace529 import unpack,marker
from gate530 import decode,outcome
import json


def inspect(s):
    p = root/str(s)
    t,_,_,digest,[original] = json.loads((p/'receiver').read_text())
    assert sha256((p/'audio').read_bytes()).hexdigest()==digest==(p/'ready').read_text()
    i = original[4]
    assert all(original[:2]) and not original[2] and original[3]==-1 and not original[6]
    assert len(original[-1])==10*i
    meta,base = stock.block(s,i)
    assert meta[5]<.25 and meta[1] and base[0]!=base[1]==base[2]
    prefix = []
    for j in range(i+1):
        if len(set(stock.block(s,j)[1]))==1:
            continue
        z,words,band,d,f = receiver(s,j)
        pick,reason = propose(z,words,lambda:(band,d,f))
        print(s,'B',j,reason,flush=True)
        if j<i:
            assert pick==words[2]
            prefix.append(j)
        else:
            assert pick is not None and pick!=words[2]
    out,why = probe(s,original,{i:pick})
    folder = Path('mix535')/str(i)
    for j in range(i+1):
        assert (p/f'stock.{j}').read_bytes()==(folder/str(s)/f'resume.{j}').read_bytes()
    suffix = []
    if out[2]:
        bits = []
        for j in range(out[4]):
            row = passes(s,j,folder,'resume')
            if j>i and len(set(row))!=1:
                suffix.append(j)
            bits.extend(decode(pick if j==i else row[2]))
        n = out[3]
        assert n==len(out[-1])*4 and n>=40*(i+1)
        np.testing.assert_array_equal(bits[:n],unpack(out[-1]))
        np.testing.assert_array_equal(bits[n:n+32],marker)
    ref = (p/'reference').read_text()
    status,errors = outcome(out,ref,t[8])
    print(s,'prior disputes',prefix,'suffix disputes',suffix,'reason',why,
          'EOM',out[2],'end',out[3],'committed',out[4],'outcome',status,'errors',errors,flush=True)


if __name__=='__main__':
    for s in (5410502,5410503,5410504):
        inspect(s)
