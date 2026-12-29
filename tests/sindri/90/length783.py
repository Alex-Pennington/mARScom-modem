"""Stock whole versus streaming, untouched 7277795, complete 300S captures."""
import hashlib
import random
import re
import subprocess
import sys
import tarfile
import tempfile
import wave
from pathlib import Path
from types import SimpleNamespace

from position781 import HASHES, PREFIX, WORK

LAND = '7277795f3b98a300d80f2be224141048cc38aed0'


def build(repo,cluster,root):
    data=subprocess.check_output(['git','-C',cluster,'show',WORK+':'+PREFIX+'core.py'])
    assert hashlib.sha256(data).hexdigest()==HASHES['core.py']
    (root/'core.py').write_bytes(data)
    with subprocess.Popen(['git','-C',repo,'archive',LAND,'third_party/m110-modem'],
                          stdout=subprocess.PIPE) as proc:
        with tarfile.open(mode='r|',fileobj=proc.stdout) as t:
            t.extractall(root,filter='data')
        assert proc.wait()==0
    src=root/'third_party/m110-modem'
    for name,unit in [('tx','tx/modem_tx_wav.cpp'),('rx','rx/stream_vs_whole.cpp')]:
        subprocess.run(['g++','-O2','-std=c++17','-ffp-contract=off','-pthread','-I.','-Isrc',
                        '-D_USE_MATH_DEFINES',f'api/modem_{name}.cpp','test/'+unit,
                        '-o',root/name],cwd=src,check=True)


def measure(root,seed,signals):
    a=SimpleNamespace(seed=seed,sigma=900,shift=187200)
    truth=random.Random(seed).randbytes(240)
    (root/'in').write_bytes(truth)
    subprocess.run([root/'tx','--mode','300S','--lead','0.5','--tail','1.0','in','tx.wav'],
                   check=True,cwd=root,capture_output=True)
    with wave.open(str(root/'tx.wav'),'rb') as f:
        assert f.getparams()[:4]==(1,2,48000,446640)
        clean=f.readframes(f.getnframes())
    for label,pcm in signals(clean,a):
        with wave.open(str(root/'rx.wav'),'wb') as f:
            f.setparams((1,2,48000,0,'NONE','NONE'))
            f.writeframes(pcm)
        for k in ('whole','stream'):
            (root/f'out.{k}.bin').unlink(missing_ok=True)
        p=subprocess.run([root/'rx','--chunk','480','--expect','in','--dump','out','rx.wav'],
                         cwd=root,capture_output=True,text=True,timeout=60)
        assert p.returncode in (0,1)
        line,=[s for s in p.stdout.splitlines() if s.startswith('file=')]
        h=dict(re.findall(r'(\w+)=(\S+)',line))
        assert h['mode']=='5' and h['blocks_same']=='1'
        paths=[]
        for k in ('whole','stream'):
            b=(root/f'out.{k}.bin').read_bytes()
            assert int(h[k+'_bytes'])==len(b) and int(h[k+'_exact'])==int(b==truth)
            errors=sum((x^y).bit_count() for x,y in zip(b,truth))
            ok,eom=int(h[k+'_ok']),int(h[k+'_eom'])
            if label in ('full','dip'):
                assert ok and eom and b==truth
            paths.extend([ok,eom,len(b),errors,h[k+'_bqmin']])
        print(seed,label,*paths,h['blocks'],h['blocks_pass'],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),root)
        sys.path.insert(0,tmp)
        from core import signals
        for seed in (7820102,7830101,7830102):
            measure(root,seed,signals)
