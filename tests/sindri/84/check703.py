"""Independent interleaver, BPSK sign and competing-path check. No decoder feedback."""
from pathlib import Path
import random
import sys
import numpy as np


def code(stream):
    reg = 0
    for bit in stream:
        reg = (reg>>1) | (int(bit)<<6)
        for g in (91,121):
            yield (reg & g).bit_count()%2


def indices():
    # Invert the helical read address for every repeated coded position.
    addr = np.arange(5760)
    row = (9*addr)%40
    col = addr//40
    pos = ((col-127*row)%144)*40+row
    assert len(set(pos))==5760
    return (40*(pos//20)+pos%20).reshape(720,4,2).transpose(0,2,1).reshape(1440,4)


def rotations():
    state = 0xbad
    angles = []
    for _ in range(160):
        for _ in range(8):
            state = ((state<<1)&4095) ^ (83 if state>>11 else 0)
        angles.append(state&7)
    return np.exp(-.25j*np.pi*np.array(angles))


def best(cost):
    # Minimum excess over the sent path for each error state. Require
    # remergence by bit 720. Count every minimizer, retain one witness.
    states = {0:(0,1,())}
    for t,(a,b) in enumerate(cost.reshape(-1,2)):
        nxt = {}
        for state,(v,n,path) in states.items():
            for flip in (0,1):
                reg = state+(flip<<6)
                w = v+a*((reg&91).bit_count()%2)+b*((reg&121).bit_count()%2)
                k = reg>>1
                if k not in nxt or w<nxt[k][0]:
                    nxt[k] = w,n,path+((t,) if flip else ())
                elif w==nxt[k][0]:
                    nxt[k] = w,n+nxt[k][1],nxt[k][2]
        states = nxt
    return states[0]


def evidence(d,side,v,ix):
    x = np.fromfile(d/('eq.'+side),dtype='<c8')
    z = x*rotations()[np.arange(len(x))%160]
    probes = z[:len(z)//40*40].reshape(-1,40)[:,20:]
    power = np.mean(np.abs(probes-1)**2)
    y = z[ix].real*(1-2*v[:,None])
    # Confirm saturation directly with margin for floating point differences.
    assert np.min(np.abs(y))*25.4/(power+1e-10)>127.01
    return np.sign(y).astype(int),y


def audit(root,report):
    ix = indices()
    seen = set()
    for line in report.read_text().splitlines():
        seed,t,n,*row = map(int,line.split())
        assert (seed,t,n) not in seen
        seen.add((seed,t,n))
        d = root/str(seed)/f'b{t}-{n}'
        truth = random.Random(seed).randbytes(300)
        assert truth==(d/'truth').read_bytes()
        bits = np.unpackbits(np.frombuffer(truth,dtype=np.uint8),bitorder='little')
        v = np.array(list(code(bits[:720])))
        support = np.flatnonzero(list(code(i==t for i in range(720))))
        assert len(support)==10
        x = np.frombuffer((d.parent/'src.wav').read_bytes()[44:],dtype='<i2').copy()
        for i in ix[support[:n]].flat:
            j = 254520+20*i
            x[j-10:j+10] *= -1
        assert x.tobytes()==(d/'audio.wav').read_bytes()[44:]
        lines = (d/'observe.log').read_text().splitlines()
        assert not any(x.startswith('FALLBACK646') for x in lines)
        assert [x.split()[1] for x in lines if x.startswith('SEQ645 ')]==['1','1']
        blocks = [x for x in lines if x.startswith('  block ')]
        assert len(blocks)==4 and all(' pass=1 ' in x for x in blocks)
        assert 'at=15.040 bytes=90 ' in blocks[0] and 'last=1 eom=1' in blocks[-1]
        assert int(next(x.split()[1] for x in lines if x.startswith('FINISH646 ')))>0
        assert len([l for l in lines if l.startswith('SIGN646 ') and l.split()[3]=='0/4'])==2
        for name in ('plain.log','observe.log'):
            header, = [l for l in (d/name).read_text().splitlines() if l.startswith('file=')]
            fields = dict(field.split('=',1) for field in header.split())
            assert fields['whole_bqmin']==fields['stream_bqmin']=='40.00'
            assert all(fields[k]=='1' for k in ('stream_ok','whole_ok','stream_eom','whole_eom','blocks_pass'))
        msg = (d/'observe.cat').read_bytes()
        assert len(msg)==300
        errors = tuple(np.flatnonzero(bits!=np.unpackbits(np.frombuffer(msg,dtype=np.uint8),bitorder='little')).tolist())
        assert all(i<720 for i in errors)
        assert row[:9]==[1,1,300,len(errors)]*2+[len(errors)]
        for side in ('stream','file'):
            tag = 'whole' if side=='file' else side
            assert (d/f'plain.{tag}.bin').read_bytes()==msg==(d/f'observe.{tag}.bin').read_bytes()
            signs,raw = evidence(d,side,v,ix)
            want = np.ones_like(signs)
            want[support[:n]] = -1
            assert np.array_equal(signs,want)
            w = signs[:,0]
            assert row[9:]==list(127*w[support])+[127*(10-2*n),508*(10-2*n)]
            soft = best(raw.sum(axis=1))
            assert soft[1]==1 and soft[2]==((t,) if n==6 else ())
            if side=='stream':
                hard = best(w)
                actual = np.flatnonzero(list(code(i in errors for i in range(720))))
                assert w[actual].sum()==hard[0]
                assert hard[:2]=={0:(0,1),4:(0,1),5:(0,3),6:(-2,1)}[n]
                if n==5:
                    for flips in ((),(t,),(t,t+3)):
                        mask = np.flatnonzero(list(code(i in flips for i in range(720))))
                        assert w[mask].sum()==0
                    assert bits[t+3] and errors==(t,t+3)
                else:
                    assert errors==((t,) if n==6 else ())
                print(seed,t,n,errors,int(hard[0]),hard[1],end=' ')
            print(side,round(soft[0],4),soft[2],end=' ')
        print(flush=True)
    assert seen=={(s,t,n) for s in (7030101,7030102) for t in (2,102)
                  for n in (0,4,5,6) if n or t==2}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
