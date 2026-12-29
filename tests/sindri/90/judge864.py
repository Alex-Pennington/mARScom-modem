"""Compare direct re-encoding evidence on identical unmarked 300S audio."""
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave

from unmarked850 import load_core, require

SEED = 8570102


def judge(checker,work,claim):
    (work/'claim').write_bytes(claim)
    p = subprocess.run([sys.executable,'-I',checker/'reencode_check.py','rx.wav',
                        '--rx',checker/'m110a_rx','--tx',checker/'modem_tx_wav',
                        '--bytes','claim','--work',work],cwd=work,capture_output=True,
                       text=True,check=True,timeout=90,
                       env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
    header = [l for l in p.stdout.splitlines() if l.startswith('rx.wav:')]
    require(len(header)==1 and '300S' in header[0] and 'bytes=270' in header[0]
            and sha256(claim).hexdigest()[:12] in header[0],'claim')
    rows = [l.strip() for l in p.stdout.splitlines() if 'window check:' in l]
    require(len(rows)==12,'coverage')
    print(re.sub('sha256 [a-f0-9]+','',header[0]))
    print(next(l.strip() for l in p.stdout.splitlines() if l.startswith('  block 11:')))
    print(rows[10])
    print('other exceptions',[i+1 for i,l in enumerate(rows) if i!=10 and 'verdict real' not in l],flush=True)


def run(root,caller,checker,path):
    core = load_core(root)
    rows = [r for r in map(json.loads,path.read_text().splitlines()) if r['seed']==SEED]
    truth = Random(SEED).randbytes(269)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'input').write_bytes(truth)
        subprocess.run([caller/'tx','--mode','300S','--lead','0.5','--tail','1.0','input','tx.wav'],
                       cwd=work,env={'TEST_UNMARKED_847':'1'},capture_output=True,check=True)
        with wave.open(str(work/'tx.wav'),'rb') as f:
            params = f.getparams()
            clean = f.readframes(f.getnframes())
        signals = dict(core.signals(clean,SimpleNamespace(seed=SEED,sigma=9000,shift=180960)))
        for label,r in zip(('full','step','dip'),rows,strict=True):
            pcm = signals[label]
            require(label==r['label'] and sha256(pcm).hexdigest()==r['pcm'],'PCM')
            with wave.open(str(work/'rx.wav'),'wb') as f:
                f.setparams(params)
                f.writeframes(pcm)
            stream = bytes.fromhex(r['paths']['stream'])
            n = sum((x^y).bit_count() for x,y in zip(stream,truth+b'\0',strict=True))
            require(n==(67 if label=='step' else 0),'errors')
            for name,claim in [('stream',stream),('truth',truth+b'\0')]:
                if not n and name=='truth':
                    continue
                print(label,name,n,flush=True)
                judge(checker,work,claim)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
