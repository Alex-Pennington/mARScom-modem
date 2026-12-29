"""Observe the bytes actually returned to the 300S block caller."""
from array import array
from hashlib import sha256
import json
import math
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from unmarked850 import SEEDS, SHIFT, capture, bits, changes, require

FRESH = ((8510101,900),(8510102,9000))


def observe(root,r):
    seed = r['seed']
    truth = Random(seed).randbytes(269)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'input').write_bytes(truth)
        subprocess.run([root/'tx','--mode','300S','--lead','0.5','--tail','1.0','input','tx.wav'],
                       cwd=work,env={'TEST_UNMARKED_847':'1'},capture_output=True,check=True)
        with wave.open(str(work/'tx.wav'),'rb') as f:
            params = f.getparams()
            pcm = array('h',f.readframes(f.getnframes()))
        rng = Random(seed+9000000)
        start = 24000+int((len(pcm)-72000)*.36)+r["shift"]
        for j,x in enumerate(pcm):
            v = round(x+rng.gauss(0,r['sigma']))
            v = max(-32767,min(32767,v))
            if r['label']=='step' and j>=start:
                v = -v
            if r['label']=='dip' and start<=j<start+2400:
                v = round(v*abs(math.cos(math.pi*(j-start)/2400)))
            pcm[j] = v
        require(sha256(pcm.tobytes()).hexdigest()==r['pcm'],'PCM')
        with wave.open(str(work/'rx.wav'),'wb') as f:
            f.setparams(params)
            f.writeframes(pcm.tobytes())
        proc = subprocess.run([root/'rx','--expect','input','--chunk','480','--dump','out','rx.wav'],
                              cwd=work,capture_output=True,text=True,timeout=60)
        require(proc.returncode in (0,1),'caller')
        h = dict(re.findall(r'(\w+)=(\S+)',' '.join(
            l for l in proc.stdout.splitlines() if l.startswith(('file=','seq_w=')))))
        for k in ('stream','whole'):
            require((work/f'out.{k}.bin').read_bytes().hex()==r['paths'][k] and
                    all(h[name]==r['h'][name] for name in (k+'_ok',k+'_eom','seq_'+k[0])),'result')
        rows = re.findall(r'^early=(\d+) pass=(\d) samples=(\d+) data=([a-f0-9]+)$',proc.stdout,re.M)
        out = bytes.fromhex(r['paths']['stream'])
        require(len(rows)==11 and len(out)==270 and h['seq_s']=='0','shape')
        events = []
        for j,(idx,flag,sample,raw) in enumerate(rows):
            a,b = 180*j//8,180*(j+1)//8
            rec = r['records'][j]
            require((int(idx),flag,raw)==(j,rec[6],out[a:b].hex()),'record')
            delta = sorted(i+8*a for i in changes(bits(truth[a:b]),bits(out[a:b])))
            if delta or j>=9:
                events.append((j,int(sample),int(flag),len(delta),delta[:1]))
        errors = changes(bits(truth),bits(out[:269]))
        if r['label'] in ('full','dip'):
            require(not errors and h['stream_ok']=='1','clean')
        print(seed,r['label'],events,'final',h['stream_ok'],len(errors),flush=True)
        return rows


if __name__=='__main__':
    root,caller,path = (Path(x).resolve() for x in sys.argv[1:])
    old = [json.loads(l) for l in path.read_text().splitlines()]
    for r in old:
        if r['label']=='step':
            observe(caller,r)
    for seed,sigma in FRESH:
        for r in capture(root,caller,seed,sigma,('full','step')):
            observe(caller,r)
