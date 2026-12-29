"""Measure when the caller receives each passing record relative to finish()."""
from array import array
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from check683 import require


def test(root,prior,work,i):
    marked = i not in ('plain','fit')
    replay = isinstance(i,int)
    seed = 7970101+i if replay else 8470101
    data = Random(seed).randbytes(240)[:239] if replay else Random(seed).randbytes(270)
    if i=='fit':
        data = data[:269]
    (work/'input').write_bytes(data)
    env = dict(os.environ)
    env.pop('TEST_UNMARKED_847',None)
    if not marked:
        env['TEST_UNMARKED_847'] = '1'
    subprocess.run([root/'tx','--mode','300S','--lead','0.5','--tail','1.0','input','tx.wav'],
                   env=env,capture_output=True,cwd=work,check=True)
    with wave.open(str(work/'tx.wav'),'rb') as f:
        params = f.getparams()
        pcm = array('h',f.readframes(f.getnframes()))
    if replay:
        ref = json.loads((prior/'fresh'/str(i)/'result.json').read_text())['rows'][1]
        rnd = Random(seed+9000000)
        start = 24000+int((len(pcm)-72000)*.36)+181440
        for j,x in enumerate(pcm):
            v = round(x+rnd.gauss(0,900 if i==0 else 9000))
            pcm[j] = max(-32767,min(32767,v))*(1 if j<start else -1)
        require(sha256(pcm.tobytes()).hexdigest()==ref['pcm'],'fixture')
    with wave.open(str(work/'rx.wav'),'wb') as f:
        f.setparams(params)
        f.writeframes(pcm.tobytes())
    for k in ('whole','stream'):
        (work/f'out.{k}.bin').unlink(missing_ok=True)
    p = subprocess.run([root/'rx','--expect','input','--chunk','480','--dump','out','rx.wav'],
                       cwd=work,capture_output=True,text=True,timeout=60)
    require(p.returncode in (0,1),'native')
    h = dict(re.findall(r'(\w+)=(\S+)',' '.join(
        l for l in p.stdout.splitlines() if l.startswith(('file=','seq_w=')))))
    early = re.findall(r'^early=(\d+) pass=(\d) samples=(\d+) data=([a-f0-9]+)$',p.stdout,re.M)
    prefix = bytearray()
    for j,(index,flag,at,raw) in enumerate(early):
        require(int(index)==j and int(at)<=len(pcm),'visibility')
        prefix.extend(bytes.fromhex(raw))
        if replay:
            require(raw==ref['blocks'][j] and flag==ref['records'][j][6],'identity')
    require(h['blocks_same']=='1' and early,'blocks')
    for k in ('whole','stream'):
        out = (work/f'out.{k}.bin').read_bytes()
        ok = int(h[k+'_ok'])
        m = int(h['seq_'+k[0]])
        require(int(h[k+'_eom'])==m,'eom')
        if k=='stream':
            require(out.startswith(prefix),'prefix')
        if replay:
            require(out.hex()==ref['paths'][k] and str(ok)==ref['header'][k+'_ok']
                    and not m,'replay')
        else:
            # The encoder tail adds six bits on unmarked 300S,
            # then padding rounds to a 180-bit block boundary.
            n = len(data) if marked else ((8*len(data)+6+179)//180)*180//8
            require(out==data.ljust(n,b'\x00') and ok and m==marked,'control')
        print(i,k,ok,m,len(out))
    print(i,'samples',len(pcm),'before finish',len(early),len(prefix),'last',early[-1][:3])


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        for i in (0,13,'plain','fit','marked'):
            test(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),Path(tmp),i)
