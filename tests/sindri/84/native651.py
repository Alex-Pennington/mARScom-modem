"""Native marked 150L delivery, with exact PCM and single-bit controls."""
import array
import json
from pathlib import Path
import random
import subprocess
import sys

from votes646 import STEP, MARK, bits, scan, require, score, build

SEEDS=(6510101,6510102)
TURN=STEP+1100
CUT=STEP+864*800


def generate(root,stock,seed):
    base=bytearray(random.Random(seed).randbytes(300))
    base[178:182]=bytes.fromhex('2d595ab2')
    base[182:270]=bytes([255])*88
    for flip in (0,1):
        data=base.copy()
        data[178]^=flip
        require(scan(bits(data)+MARK)==2400, 'embedded marker')
        inv=''.join('1' if b=='0' else '0' for b in bits(data))
        require(scan(inv)==(-1 if flip else 1424), 'complement control')
        src=root/('payload'+str(flip))
        src.write_bytes(data)
        wav=src.with_suffix('.wav')
        subprocess.run([stock/'tx','--mode','150L','--lead','0.5','--tail','1.0',
                        src,wav],capture_output=True,check=True)
        original=wav.read_bytes()
        x=array.array('h',original[44:])
        require(original[36:40]==b'data' and min(x)>-32768 and len(x)>CUT, 'PCM')
        y=x[:TURN]+array.array('h',(-v for v in x[TURN:]))
        stepped=original[:44]+y.tobytes()
        if not flip:
            yield 'intact',original,data
            yield 'step',stepped,data
            yield 'cut',y[:CUT].tobytes(),data
        else:
            yield 'onebit',stepped,data


def panel(out,stock):
    for seed in SEEDS:
        root=out/str(seed)
        root.mkdir()
        for name,pcm,truth in generate(root,stock,seed):
            r=score(out,stock,seed,name,pcm,truth)
            log=(root/name/'observe.log').read_text().splitlines()
            lines=[dict(v.split('=',1) for v in l.split()[2:]) for l in log
                   if l.startswith('  block ')]
            require(len(lines)==len(r['blocks']), 'block count')
            r['events']=[[int(l['last']),int(l['eom'])] for l in lines]
            summary,=[l for l in log if l.startswith('file=')]
            fields=dict(t.split('=',1) for t in summary.split())
            for side in ('whole','stream'):
                r[side]['eom']=int(fields[side+'_eom'])
            print(json.dumps(r),flush=True)


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__, 'platform')
    src,out,stock=(Path(p).resolve() for p in sys.argv[1:])
    if not out.exists():
        out.mkdir()
        build(src,out,stock)
    panel(out,stock)
