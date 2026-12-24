# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc only. Does repairing the newly exposed following block suffice?
For this block the competition is the three passes plus projected leaders.
Preserve the original EOM and every other payload bit in the paired replay."""
from suffix532 import inspect,solve,root,dest,parser,word,np,patch,json,os,outcome,unpack
from regret532 import decide,map529
from gate530 import decode
from trace529 import run


def trial(seed=5310204):
    p=root/str(seed)
    t,order,noise,sha,[stock]=json.loads((p/'receiver').read_text())
    i=stock[4]
    old,pick,ok,wins=choice=solve(seed,i)
    assert ok and wins>=2
    resumed,diffs=inspect(seed,{i:choice})
    assert resumed[2] and len(diffs)==1 and diffs[0][0]==i+1
    j=i+1
    assert resumed[3]>=40*(j+1)
    with patch.object(map529,'root',dest):
        z=map529.grid(seed,'resume',j)
    data=np.fromfile(dest/str(seed)/f'resume.{j}',count=127)
    seen=list(map(word,data[7:].astype(int).reshape(3,40)))
    assert data[5]>=.25 and z.lag
    w,ok,loss,gap,margins,joint=decide(z,seen,[])
    assert ok and joint.all()
    expected=unpack(resumed[-1])
    assert word(expected[40*j:40*j+40])==seen[-1]
    expected[40*j:40*j+40]=decode(w)
    env=dict(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    env.update({f'WEAK532_{i}':'1',f'PATCH530_{i}':str(pick),f'VERIFY530_{i}':str(old),
                f'PATCH530_{j}':str(w),f'VERIFY530_{j}':str(seen[-1])})
    with patch.dict(os.environ,**env):
        digest,(_,_,[out]),logs=run(t,order,p/'audio',True,parser/'probe')
    assert digest==sha and out[:5]==resumed[:5]
    assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==[i,j]
    np.testing.assert_array_equal(unpack(out[-1]),expected)
    ref=(p/'reference').read_text()
    truth=word(unpack(ref)[40*j:40*(j+1)])
    print(seed,'following block',j,'first,refined,stock,projected errors',
          [(v^truth).bit_count() for v in seen+[w]],'min margin',min(margins),
          'end',out[3],'before and after',outcome(resumed,ref,t[8]),outcome(out,ref,t[8]))


if __name__=='__main__':
    trial()
