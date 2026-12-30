# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace the sole veto in 603bn. Compare only the available prefix."""
from fresh603bn import GROUPS,Path,sys,design,run,TemporaryDirectory,pack,score


def report(probe):
    order,source,_,group = GROUPS[0]
    seed,size = group[0]
    assert seed==30126302
    t = [seed,*design('aarch64')[source-4800000][1:]]
    with TemporaryDirectory() as d:
        wave = Path(d)/'wave'
        digest,base,_ = run(t,order,wave)
        actual,row,log = run(t,order,wave,exe=probe)
    assert digest==actual and base==row and score(row)=='MMM'
    _,truth,(a,b) = row
    assert len(truth)==2*size and a[5:8]==[1,1,0] and b[5:8]==[1,1,1]
    edit, = [l.split() for l in log if l.startswith('edit ')]
    assert float(edit[6])<=0
    print('position delay fit distance and prediction',*edit[1:])
    stages = []
    for k,arm in enumerate((a,b)):
        data = bytes.fromhex(arm[-1])
        ref = bytes.fromhex(truth)[:len(data)]
        wrong = sum((v^w).bit_count() for v,w in zip(data,ref,strict=True))
        print(k,'blocks bytes errors',arm[4],len(data),wrong)
        entered = [l.split()[2] for l in log if l.startswith(f'Entered {k} ')]
        assert entered==[edit[1]]
        blocks = [l.split() for l in log if l.startswith(f'Stage {k} ')]
        assert len(blocks)>=arm[4]
        stages.append(blocks)
        for j in range(len(data)//5):
            assert int(blocks[j][-1])==pack(arm[-1],j)
    x,y = [bytes.fromhex(arm[-1]) for arm in (a,b)]
    print('overlap bytes and differences',min(len(x),len(y)),
          sum((v^w).bit_count() for v,w in zip(x,y)))
    for j,(u,v) in enumerate(zip(*stages)):
        assert u[2]==v[2]
        if u[-5:]!=v[-5:] or u[2]==edit[1]:
            ref = pack(truth,j)
            values = [list(map(int,l[-5:])) for l in (u,v)]
            print('block',j,'veto',u[2]==edit[1],
                  'errors',[[ (w^ref).bit_count() for w in words] for words in values])
            if u[2]==edit[1]:
                assert u[-5:-1]==v[-5:-1] and v[-1]==v[-4]
                assert (int(u[-1])^int(v[-1])).bit_count()==int(edit[4])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
