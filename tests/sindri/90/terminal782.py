"""Final-window diagnostic. Leave stock and the #95 replay unchanged."""
import array
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import position781

CASES={'penultimate':(7820101,900,172800),'terminal':(7820102,900,187200)}


def trial(core,row,truth):
    # Measure the skipped candidate at the same horizon only if no
    # preceding edit was committed. Never feed this back to the decoder.
    result=row['result']
    if any(a[4] and not a[5] for a in result['actions']):
        print('earlier edit')
        return
    raw=array.array('b',bytes.fromhex(row['soft']))
    p=row['positions']
    seq=[raw[i:i+720] for i in range(0,len(raw),720)]
    pairs=core.window(*seq[-2:],p)
    base=[x for s in seq for x in core.combine(list(zip(p,s)))]
    bits=core.decode(base)
    assert core.sha(bytes(bits))==result['native'] and core.marker(bits)==1920
    cost,hits=core.optima(pairs)
    lo,hi=min(hits,key=lambda z:(z[1]-z[0],z))
    test=core.decode(base[:-720]+core.combine(pairs,lo,hi))
    delta=core.changes(bits,test)
    ref=[(v>>j)&1 for v in truth for j in range(8)]
    def errors(b):
        return {k for k,v in enumerate(ref) if b[k]!=v}
    old,new=errors(bits),errors(test)
    assert len(old)==result['stock_bits']
    print('last',lo,hi,cost,len(hits),len(delta),sum(k<1800 for k in delta),
          len(new),len(new-old),core.marker(test),flush=True)


def excluded(core,evidence,seed):
    truth=core.random.Random(seed).randbytes(240)
    assert evidence['seed']==seed and evidence['truth']==core.sha(truth)
    assert [row['label'] for row in evidence['rows']]==['full','step','ramp','dip']
    for row in evidence['rows']:
        h,r=row['header'],row['result']
        errors=[]
        for key in ('whole','stream'):
            data=bytes.fromhex(row['paths'][key])
            assert len(data)==int(h[key+'_bytes'])>=len(truth)
            errors.append(sum((x^y).bit_count() for x,y in zip(data,truth)))
        assert errors[1]==r['stock_bits']
        print('excluded',row['label'],*(h[k] for k in (
            'blocks','blocks_bytes','blocks_same','stream_bytes','stream_ok',
            'seq_s','whole_bytes','whole_ok','seq_w')),errors,r['stock_end'],
            r['shadow_end'],r['shadow_bits'],r['actions'],flush=True)
        for record in row['records'][10:]:
            print('tail',*record[:7],record[-2])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        position781.build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),root,CASES)
        sys.path.insert(0,tmp)
        import core
        for case,params in CASES.items():
            try:
                d=next(position781.run(root,{case:params}))
            except subprocess.CalledProcessError as exc:
                # Retain the strict exclusion. Explain which paths failed
                # without accepting partial observations as gains.
                if 'verify.py' not in str(exc.cmd):
                    raise
                print(case,'coverage failure',flush=True)
                evidence=json.loads((root/case/'result.json').read_text())
                excluded(core,evidence,params[0])
                continue
            ref=core.random.Random(params[0]).randbytes(240)
            assert core.sha(ref)==d['truth']
            for row in d['rows']:
                print(case,row['label'],end=' ')
                trial(core,row,ref)
