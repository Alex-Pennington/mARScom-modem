"""Scalar audit independent of the array projection and replay helpers."""
from pathlib import Path
import sys


def audit(root,log,noisy):
    labels = {x+y for x in ('intact','sustained') for y in ('Plain','0','10')}
    labels.update(('dataPlain','probePlain'))
    base = 6960201 if noisy else 6960101
    keys = {(str(seed),arm) for seed in (base,base+1) for arm in labels}
    adverse = []
    for line in log.read_text().splitlines():
        if not line.startswith('6960'):
            continue
        seed,arm,off,ok,seq,size,exact,first,score,q,pred = line.split()
        keys.remove((seed,arm))
        d = root/seed/arm
        msg = (d/'plain.stream.bin').read_bytes()
        truth = (d/'truth').read_bytes()
        wrong = arm.startswith('sustained')
        assert len(truth)==300 and msg==(d/'observe.cat').read_bytes()
        assert len(msg)==int(size)==(100 if wrong else 300)
        assert (msg==truth)==bool(int(exact))== (not wrong)
        assert (msg[:90]!=truth[:90])==wrong
        assert not wrong or all(a!=b for a,b in zip(msg,truth))
        trace = (d/'observe.log').read_text().splitlines()
        blocks = [x for x in trace if x.startswith('  block ')]
        assert blocks and all(' pass=1 ' in x for x in blocks)
        assert any(' stream_ok=1 ' in x for x in trace)
        assert [x.split()[1] for x in trace if x.startswith('SEQ645 ')][-1]==seq==ok==first=='1'
        assert [x.split()[3] for x in trace if x.startswith('SIGN646 stream ')]==[off]
        assert off==('0/4' if arm.startswith('intact') else '4/0')
        frames = [x.split() for x in trace if x.startswith('F679 ')]
        assert list(range(286))==[int(x[1]) for x in frames]
        def mean(j):
            total = 0j
            for row in frames[40:]:
                i = 36+6*j
                a,b,c,e = map(float.fromhex,row[i:i+4])
                total += complex(a*c+b*e,b*c-a*e)/(c*c+e*e)-1
            return total/246
        z = mean(0)
        x,y = mean(19).real-z.real,-z.imag
        assert abs(x-float(score))<=.00000051 and abs(y-float(q))<=.00000051
        split = x>.41454791460831636 and (not noisy or y>.01)
        assert split==bool(int(pred))
        if off=='4/0' and split==wrong:
            adverse.append((seed,arm))
    assert not keys and len(adverse)==(1 if noisy else 4)
    print('16 checked',adverse)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    a,b,c,d = map(Path,sys.argv[1:])
    audit(a,b,False)
    audit(c,d,True)
