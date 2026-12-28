"""Verify that the audio step reproduces the early sign decision on fresh cases."""
import array
import json
import os
from pathlib import Path
import subprocess
import sys

from inversion642 import require
from stage643 import instrument
from sign643 import boundary, projections, read, distance
from adverse629 import MARK, bits, scan
from step645 import SEEDS


def trace(base, tools, out):
    out.mkdir(exist_ok=False)
    for seed in SEEDS[2:]:
        prior = base/str(seed)
        d = out/str(seed)
        d.mkdir()
        env = dict(os.environ,SINDRI_630_STAGE=str(d/'v'))
        subprocess.run([str(tools/'tx'),'--mode','150L','--lead','0.5','--tail','1.0',
                        str(prior/'payload'),str(d/'tx.wav')],env=env,check=True,capture_output=True)
        require((d/'tx.wav').read_bytes()==(prior/'clean.wav').read_bytes(), 'TX')
        with (d/'log').open('w') as log:
            subprocess.run([str(tools/'rx'),'--dump',str(d/'v'),str(prior/'step.wav')],
                           env=env,stdout=log,stderr=log,check=True,timeout=180)
        require((d/'v.whole.bin').read_bytes()==(prior/'step-480.whole.bin').read_bytes(), 'RX')
        lines = (d/'log').read_text().splitlines()
        votes = next(x.split()[1:] for x in lines if x.startswith('VOTES '))
        native = int(next(x.split()[1] for x in lines if x.startswith('OFFSET ')))
        require(native==4*(int(votes[1])>int(votes[0])), 'vote')
        a = dict(seed=seed, native=native, votes=votes,
                 eq=projections(read(d/'v.eq'),read(d/'v.tx')))
        truth = (prior/'payload').read_bytes()
        for i in (0,1):
            ref = bytes(x^255 for x in truth) if i else truth
            v = array.array('b',(d/f'v.soft{i}').read_bytes())
            data = (d/f'v.bytes{4*i}').read_bytes()
            require(len(data)>=204 and len(v)>=3264, 'trace length')
            metric = boundary(v,ref)
            mask = data[0]^ref[0]
            require(mask in metric['best'] and data[1:200]==ref[1:], 'prefix minimum')
            a[str(4*i)] = dict(errors=distance(data,truth), mask=mask, metric=metric,
                               first=scan(bits(data)), marker_errors=sum(x!=y for x,y in
                               zip(bits(data[200:204]),MARK)))
        require((d/'v.native').read_bytes()==(d/('v.bytes'+str(a['native']))).read_bytes(),
                'native replay')
        print(json.dumps(a), flush=True)


if __name__=='__main__':
    src, base, tools, out = (Path(x).resolve() for x in sys.argv[1:])
    if not tools.exists():
        tools.mkdir()
        instrument(src,tools)
    trace(base,tools,out)
