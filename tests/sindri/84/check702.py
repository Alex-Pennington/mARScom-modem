"""Verify native bytes, predicted signs, paired cuts and the two support masks."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np


def mask(skip):
    state = 0
    ids = []
    for t in range(686):
        state = (state >> 1) | ((t!=skip)<<6)
        for j,g in enumerate((0x5b,0x79)):
            if (state & g).bit_count()%2==0:
                ids.append(2*t+j)
    return ids


def audit(meta,saved,fresh):
    a,b = mask(None),mask(2)
    c = meta.read_text().splitlines()
    assert list(map(int,c[0].split()))==a and len(set(a)^set(b))==10
    positions = [list(map(int,v.split())) for v in c[1:3]]
    assert len(set(sum(positions,[])))==48
    controls = {x.split()[0]:list(map(int,x.split()[1:7])) for x in c[3:]}
    assert len(controls)==24
    for s in (1,2):
        assert controls[f'648020{s}-0'][4:]==[0,0]
        assert controls[f'648030{s}-4'][1:]==[0,686,6,-640,-16]
        for n in range(5):
            k = f'702010{s}-{n}'
            u,v = controls[k],controls[k+'-neg']
            assert u[0]==0 and v[0]==4 and u[1:]==v[1:]
            assert u[4]==1920-960*n
            if n==3:
                assert u[1:3]==[0,686]
    twins = {}
    counts = Counter()
    for file,n in ((saved,112),(fresh,18)):
        rows = file.read_text().splitlines()
        assert len(rows)==n==len({r.split()[0] for r in rows})
        for line in rows:
            key,*fields,support = line.split()
            d = Path(key)
            off,err,alt,size,margin,hard,*copies = map(int,fields)
            assert len(copies)==24 and (margin<0)==(hard<0)
            ids = list(map(int,support.rstrip(',').split(',')))
            assert len(ids)==size
            lines = (d/'observe.log').read_text().splitlines()
            assert next(x.split()[3] for x in lines if x.startswith('SIGN646 stream ')).startswith(str(off)+'/')
            data = (d/'plain.stream.bin').read_bytes()
            assert data==(d/'observe.cat').read_bytes()==(d/'observe.stream.bin').read_bytes()
            truth = (d/'truth').read_bytes()
            assert len(data)>=86 and len(truth)==300
            diff = [i for i in range(len(data)*8) if (data[i//8]^truth[i//8])>>(i%8)&1]
            assert sum(i<686 for i in diff)==err
            assert any(' stream_ok=1 ' in x for x in lines)
            if d.name in ('full','cut'):
                with (d/'eq.stream').open('rb') as f:
                    block = f.read(11520*8)
                assert len(block)==11520*8
                assert twins.setdefault(d.parent,(block,fields,support))==(block,fields,support)
                if d.name=='cut':
                    continue
            assert [l.split()[1] for l in lines if l.startswith('SEQ645 ')][-1]=='1'
            if file==saved:
                assert min(err,alt)==0 and ids==(b if max(err,alt)==685 else a)
                assert (margin<0)==bool(err)
                mixed = sum(min(copies[i:i+4])<0<max(copies[i:i+4]) for i in range(0,24,4))
                counts['saved',off,err>0,mixed,sum(copies)<0] += 1
                continue
            arm,kind = d.name.split('-')
            assert arm in ('intact','probe','sustained') and off==(0 if arm=='intact' else 4)
            base = d.with_name(arm+'-clean')
            x = np.frombuffer((base/'audio.wav').read_bytes()[44:],dtype='<i2').copy()
            if kind!='clean':
                for j in positions[int(kind=='shift')]:
                    i = 254520+20*j
                    x[i-10:i+10] *= -1
            assert x.tobytes()==(d/'audio.wav').read_bytes()[44:]
            blocks = [l for l in lines if l.startswith('  block ')]
            assert 'at=15.040 ' in blocks[0] and all(' pass=1 ' in l for l in blocks)
            assert 'last=1 eom=1' in blocks[-1]
            assert int(next(l.split()[1] for l in lines if l.startswith('FINISH646 ')))>0
            if arm=='sustained':
                assert len(data)==100 and err>=680
            else:
                assert len(data)==300
                target = [102] if kind=='shift' else [2] if kind=='startup' and d.parent.name=='7020201' else []
                assert diff==target
            counts['fresh',arm,kind,err==0,alt==0,off==4 and margin<0] += 1
    assert len(twins)==14
    for key,count in sorted(counts.items()):
        print(*key,count)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
