"""Paired 269-byte unmarked inputs. No edits to the original interval replay."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave

from arm797 import PINS
from check683 import require
from check689 import decode, changes

SEEDS = ((8500101,900),(8500102,9000))
SHIFT = 181440


def load_core(root):
    require(sha256((root/'core.py').read_bytes()).hexdigest()==PINS['core.py'],'core')
    sys.path.insert(0,str(root))
    import core
    return core


def bits(data):
    return [x>>j&1 for x in data for j in range(8)]


def capture(root,caller,seed,sigma,labels=('full','step','dip'),shift=SHIFT,*,payload=None,marked=False):
    core = load_core(root)
    truth = Random(seed).randbytes(269) if payload is None else payload
    require(core.marker(bits(truth))==-1,'unintended EOM')
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'input').write_bytes(truth)
        subprocess.run([caller/'tx','--mode','300S','--lead','0.5','--tail','1.0','input','tx.wav'],
                       cwd=work,env={} if marked else {'TEST_UNMARKED_847':'1'},capture_output=True,check=True)
        with wave.open(str(work/'tx.wav'),'rb') as f:
            params = f.getparams()
            clean = f.readframes(f.getnframes())
        args = SimpleNamespace(seed=seed,sigma=sigma,shift=shift)
        for label,pcm in core.signals(clean,args):
            if label not in labels:
                continue
            with wave.open(str(work/'rx.wav'),'wb') as f:
                f.setparams(params)
                f.writeframes(pcm)
            for k in ('stream','whole'):
                (work/f'out.{k}.bin').unlink(missing_ok=True)
            proc = subprocess.run([root/'rx','--chunk','480','--expect','input','--dump','out','rx.wav'],
                                  cwd=work,capture_output=True,text=True,timeout=60)
            require(proc.returncode in (0,1) and 'fallback=1' not in proc.stdout,'rx')
            h = dict(re.findall(r'(\w+)=(\S+)',' '.join(l for l in proc.stdout.splitlines()
                                                    if l.startswith(('file=','cat_hash=')))))
            trace = proc.stderr.splitlines()
            vectors = [list(map(int,l.split()[2:])) for l in trace if l.startswith('T663 map ')]
            require(len(vectors)==12 and all(x[::2]==vectors[0][::2] for x in vectors),'map')
            records = [l.split()[1:] for l in trace if re.match(r'^T663 \d+ ',l)]
            raw = [l[4:] for l in proc.stdout.splitlines() if l.startswith('raw=')]
            paths = {k:(work/f'out.{k}.bin').read_bytes().hex() for k in ('whole','stream')}
            require(''.join(raw)==paths['stream'] and len(raw)==len(records),'bytes')
            yield dict(seed=seed,sigma=sigma,label=label,shift=shift,pcm=core.sha(pcm),h=h,
                       p=vectors[0][::2],soft=[x[1::2] for x in vectors],records=records,paths=paths)


def inspect(core,r):
    truth = bits(Random(r['seed']).randbytes(269))
    h,p,soft = r['h'],r['p'],r['soft']
    u = [x for s in soft for x in core.combine(list(zip(p,s,strict=True)))]
    native = decode(u)
    replay,actions,end = core.replay(soft,p)
    stream = bits(bytes.fromhex(r['paths']['stream']))
    require(core.decode(u,flush=True)==stream and native==stream[:2126],'native')
    failed = []
    for i,rec in enumerate(r['records']):
        span,low,q,floor = map(float,rec[11:])
        require(int(rec[0])==i and int(rec[6])==(span>=low and q>=floor),'record')
        if rec[6]=='0':
            failed.append(i)
    require(int(h['stream_ok'])==(not failed),'verdict')
    require(len(native)==len(replay)==2126 and end==core.marker(replay),'depth')
    edited = u
    if actions:
        (k,a,b,_,_,prior), = actions
        require(k==9 and not prior and native[:1616]==replay[:1616],'prior')
        edited = u[:9*360]+core.combine(core.window(soft[k],soft[k+1],p),a,b)+u[11*360:]
    require(decode(edited[:11*360])==replay[:1946] and decode(edited)==replay,'feeds')
    out = []
    for n in (1946,2126):
        old,new = [changes(v[:n],truth[:n]) for v in (native,replay)]
        out.append([len(old),len(new),len(new-old),core.marker(native[:n]),core.marker(replay[:n])])
    detail = []
    for k in ('stream','whole'):
        v = bits(bytes.fromhex(r['paths'][k]))
        detail.append([int(h[k+'_ok']),int(h['seq_'+k[0]]),len(v)//8,len(changes(v[:2152],truth))])
    print(r['seed'],r['label'],detail,failed,out,actions,'changed through 225',
          len(changes(native[:1800],replay[:1800])),flush=True)
    require(all(a[2:]==[0,-1,-1] for a in out) and end==-1,'integrity')
    require(all(x[1:3]==[0,270] for x in detail),'markers')
    if r['label']!='step':
        require(detail==[[1,0,270,0]]*2 and not actions,'control')
    changed = sorted(changes(native[:1800],replay[:1800]))
    if changed:
        print('changed at release',changed,'record 9',r['records'][9])
    return out,actions


if __name__=='__main__':
    root = Path(sys.argv[1]).resolve()
    core = load_core(root)
    if sys.argv[2]=='capture':
        for seed,sigma in SEEDS:
            for row in capture(root,Path(sys.argv[3]).resolve(),seed,sigma):
                print(json.dumps(row),flush=True)
    else:
        rows = [json.loads(l) for l in Path(sys.argv[2]).read_text().splitlines()]
        require(len({r['pcm'] for r in rows})==6,'inputs')
        for r,key in zip(rows,[(s,q,k) for s,q in SEEDS for k in ('full','step','dip')],strict=True):
            require((r['seed'],r['sigma'],r['label'])==key and r['shift']==SHIFT,'identity')
            inspect(core,r)
