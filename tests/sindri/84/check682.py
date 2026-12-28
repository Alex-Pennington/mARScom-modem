"""Recompute edge ratios and paired decisions directly from local traces."""
from pathlib import Path
import sys

from votes646 import require


def audit(out, log, notch):
    rows = [x.split() for x in log.read_text().splitlines() if x.startswith('6820')]
    names = (['intact','sustained'] if notch else ['sustained','data','probe'])
    suffixes = (0,40,80) if notch else (0,3,6)
    seeds = (6820201,6820202) if notch else (6820101,6820102)
    keys = {(str(seed),name+str(i)) for seed in seeds for name in names for i in suffixes}
    count = 0
    for seed,name,ratio,*rest in rows:
        keys.remove((seed,name))
        d = out/seed/name
        msg = (d/'plain.stream.bin').read_bytes()
        truth = (d/'truth').read_bytes()
        lines = (d/'observe.log').read_text().splitlines()
        miss = name.startswith('sustained')
        require(len(truth)==300 and len(msg)==(100 if miss else 300)
                and (msg==truth[:len(msg)])!=miss,'truth')
        require(msg==(d/'observe.cat').read_bytes(),'stream drift')
        blocks = [x for x in lines if x.startswith('  block ')]
        before, = [int(x.split()[1]) for x in lines if x.startswith('FINISH646 ')]
        seq = [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]
        require(seq=='1' and blocks and all(' pass=1 ' in x for x in blocks)
                and any(' stream_ok=1 ' in x for x in lines),'release')
        if miss:
            require(len(blocks)==before==2 and ' bytes=90 ' in blocks[0]
                    and ' bytes=10 ' in blocks[1] and msg[:90]!=truth[:90],'early')
        outer = inner = 0.
        n = 0
        for line in lines:
            if not line.startswith('F679 '):
                continue
            parts = line.split()
            if not 40<=int(parts[1])<286:
                continue
            for j in range(20):
                first = 36+6*j
                x,y,u,v = map(float.fromhex,parts[first:first+4])
                err = (x-u)**2+(y-v)**2
                if 4<=j<16:
                    inner += err
                else:
                    outer += err
            n += 1
        score = outer*12/(inner*8)
        require(n==246 and abs(score-float(ratio))<.0000051,'edge ratio')
        if not notch:
            require(int(rest[0])==int(score>1.8247300106522277),'cutoff')
            count += int(not miss and int(rest[0])==0)
        elif miss:
            count += int(score>1.8247300106522277)
    require(not keys and count==(4 if notch else 8),'coverage or adverse count')
    print(len(rows),'streams checked, adverse',count)


if __name__=='__main__':
    a,b,c,d = map(Path,sys.argv[1:])
    audit(a,b,False)
    audit(c,d,True)
