# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic post-hoc causal intervention with receiver-derived words.
Compare the minimax decision with and without requiring a shared win."""
from regret532 import decide,stop,bank,map529,patch,np,word,root,unpack
from joint532 import parser,os,run,json,outcome
from gate530 import decode,support
from neighbor530 import folds


def solve(seed,i,d=None):
    p=root/str(seed)
    if d is None:
        z=map529.grid(seed,'stock',i)
        key=stop/str(seed)
    else:
        with patch.object(map529,'root',bank):
            z=map529.grid(seed,f'lag{d}',i)
        key=bank/str(seed)/f'lag{d}'
    assert key.with_suffix('.ok').read_text()==(p/'ready').read_text()
    t=np.fromfile(p/f'stock.{i}',count=127)
    a,b,c=[word(r) for r in t[7:].astype(int).reshape(3,40)]
    base={a,b,c}
    native=key.with_name(key.name+f'.native.{i}')
    if native.exists():
        base.add(int(np.fromfile(native,count=4)[2]))
    ranked=np.fromfile(key.with_name(key.name+f'.wide.{i}')).reshape(-1,2)[1:10,0].astype(int)
    pick,ok,_,_,_,joint=decide(z,base,ranked)
    return c,pick,ok,int(joint.sum())


def replay(seed,choices):
    p=root/str(seed)
    t,order,noise,sha,[stock]=json.loads((p/'receiver').read_text())
    i=stock[4]
    assert all(stock[:2]) and not stock[2] and i in choices
    expected=unpack(stock[-1])
    assert len(expected)==i*40
    env=dict(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    for j,(old,pick,ok,wins) in choices.items():
        assert ok
        if j==i:
            env[f'WEAK532_{j}']='1'
        else:
            assert word(expected[j*40:j*40+40])==old
            expected[j*40:j*40+40]=decode(pick)
        env[f'PATCH530_{j}']=str(pick)
        env[f'VERIFY530_{j}']=str(old)
    with patch.dict(os.environ,**env):
        digest,(_,_,[out]),logs=run(t,order,p/'audio',True,parser/'probe')
    assert digest==sha and out[:2]==stock[:2]
    assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==sorted(choices)
    bits=unpack(out[-1])
    np.testing.assert_array_equal(bits[:40*i],expected)
    if out[4]>i:
        np.testing.assert_array_equal(bits[i*40:i*40+40],decode(choices[i][1]))
    return out


if __name__=='__main__':
    for s,ids,lag in [(5320602,[5,6],-10),(5320602,[5,6],-11),(5320606,[1],None),
                      (5310204,[3],None),(5310201,[1],None)]:
        opts={i:solve(s,i,lag) for i in ids}
        out=replay(s,opts)
        print(s,lag,'joint wins',[a[3] for a in opts.values()],'end',out[3],
              outcome(out,(root/str(s)/'reference').read_text(),'dual'),flush=True)
