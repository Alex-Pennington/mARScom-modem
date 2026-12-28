"""Check held-out labels, contrast, and a synthetic join timing oracle."""
import math
import sys
import wave
from array import array
from pathlib import Path


def correlation(d,delta):
    with wave.open(str(d/'audio.wav'),'rb') as f:
        assert f.getnchannels()==1 and f.getframerate()==48000 and f.getsampwidth()==2
        x = array('h', f.readframes(f.getnframes()))
    # Generator coordinates only. No receiver is given this clock.
    idx = range(254520+40*800+delta,254520+286*800+delta,400)
    return sum(x[j-1]*x[j] for j in idx)/math.sqrt(
        sum(x[j-1]**2 for j in idx)*sum(x[j]**2 for j in idx))


def audit(root,log):
    keys = {(str(s),arm+delay) for s in (6970101,6970102)
            for arm in ('sustained','data','probe','intact') for delay in ('-5','+5')}
    groups = {0:[],1:[]}
    for line in log.read_text().splitlines()[1:]:
        seed,name,off,a,b,ok,seq,n,exact,score,keep = line.split()
        keys.remove((seed,name))
        d = root/seed/name
        truth = (d/'truth').read_bytes()
        msg = (d/'plain.stream.bin').read_bytes()
        wrong = name.startswith('sustained')
        assert msg==(d/'observe.cat').read_bytes() and len(truth)==300
        assert len(msg)==int(n)==(100 if wrong else 300)
        assert all((u!=v)==wrong for u,v in zip(msg,truth))
        assert int(exact)==int(not wrong) and ok==seq=='1'
        assert int(a)==686*wrong and int(b)==686*(not wrong)
        lines = (d/'observe.log').read_text().splitlines()
        assert [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]=='1'
        assert any(' stream_ok=1 ' in x for x in lines)
        blocks = [x for x in lines if x.startswith('  block ')]
        assert blocks and all(' pass=1 ' in x for x in blocks)
        assert next(x.split()[3][0] for x in lines if x.startswith('SIGN646 stream '))==off
        values = []
        for x in lines:
            if x.startswith('F679 ') and 40<=int(x.split()[1])<286:
                z = 0
                for j,w in enumerate((-1,2,-1)):
                    k = 36+6*j
                    u,v,r,s = map(float.fromhex,x.split()[k:k+4])
                    z += w*(u*r+v*s)/(r*r+s*s)
                values.append(z)
        actual = sum(values)/len(values)
        assert len(values)==246 and abs(actual-float(score))<5.1e-8
        assert int(keep)==(actual>.4964173831850071)
        if off=='4':
            groups[int(exact)].append((actual,int(keep),[correlation(d,i) for i in (-1,0,1)]))
    assert not keys
    for key,g in groups.items():
        assert len(g)==(8 if key else 4) and sum(t[1] for t in g)==len(g)//2
        print('exact',key,'kept',len(g)//2,'of',len(g))
        for i in range(3):
            v = [x[2][i] for x in g]
            print('lag',i-1,min(v),max(v))


if __name__=='__main__':
    if not __debug__ or sys.byteorder!='little':
        raise RuntimeError('need little endian and assertions')
    audit(*map(Path,sys.argv[1:]))
