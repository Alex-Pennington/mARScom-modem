"""Ordinary payloads. Pair nested subsets of two single-bit error events."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from votes646 import bits, scan, MARK, STEP, require, score


def table(*args):
    return {k:v for k,*v in (list(map(int,s.split())) for s in
                             subprocess.check_output(args,text=True).splitlines())}


def run(tools,reader,out):
    out.mkdir()
    (out/'trace').symlink_to(tools/'trace')
    mapping = table(reader)
    require(set(mapping)=={2,102} and len(set(mapping[2]+mapping[102]))==80,'coordinates')
    for seed in (7030101,7030102):
        root = out/str(seed)
        root.mkdir()
        truth = random.Random(seed).randbytes(300)
        require(scan(bits(truth)+MARK)==2400 and scan(bits(bytes(x^255 for x in truth)))==-1,'marker')
        (root/'payload').write_bytes(truth)
        subprocess.run([tools/'stock/tx','--mode','150L','--lead','0.5','--tail','1.0',
                        root/'payload',root/'src.wav'],capture_output=True,check=True)
        wav = (root/'src.wav').read_bytes()
        for target,n in [(2,0)]+[(t,n) for t in (2,102) for n in (4,5,6)]:
            x = np.frombuffer(wav[44:],dtype='<i2').copy()
            require(x.min()>-32768,'range')
            for i in mapping[target][:4*n]:
                center = STEP+20*i
                x[center-10:center+10] *= -1
            arm = f'b{target}-{n}'
            r = score(out,tools/'stock',seed,arm,wav[:44]+x.tobytes(),truth)
            d = root/arm
            m = table(reader,d)[target]
            print(seed,target,n,*[r[k][j] for k in ('whole','stream') for j in
                 ('ok','seq','length','errors')],r['blocks'][0][5],*m,flush=True)


if __name__=='__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
