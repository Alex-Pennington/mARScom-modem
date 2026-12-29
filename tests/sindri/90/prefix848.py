"""Check which original #95 replay decisions precede the record 10 release."""
from array import array
import hashlib
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

from arm797 import PINS
from check683 import require
from check689 import decode


def plain(root,caller):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        truth = Random(8470101).randbytes(270)[:269]
        (work/'input').write_bytes(truth)
        subprocess.run([caller/'tx','--mode','300S','--lead','0.5','--tail','1.0','input','tx.wav'],
                       cwd=work,env={'TEST_UNMARKED_847':'1'},capture_output=True,check=True)
        p = subprocess.run([root/'rx','--chunk','480','--expect','input','--dump','out','tx.wav'],
                           cwd=work,capture_output=True,text=True,timeout=60)
        require(p.returncode in (0,1) and 'fallback=1' not in p.stdout and
                (work/'out.stream.bin').read_bytes()==truth+b'\0','plain')
        maps = [list(map(int,l.split()[2:])) for l in p.stderr.splitlines() if l.startswith('T663 map ')]
        require(len(maps)==12 and all(v[::2]==maps[0][::2] for v in maps),'plain maps')
        return [m[1::2] for m in maps],maps[0][::2],truth


def run(root,caller):
    require(hashlib.sha256((root/'core.py').read_bytes()).hexdigest()==PINS['core.py'],'core')
    sys.path.insert(0,str(root))
    import core

    def audit(label,soft,p,truth,ref):
        # Run exactly the frozen replay with feed 12 replaced by a sentinel.
        # If feed 12 is read, the output cannot establish the earlier horizon.
        u = [v for s in soft for v in core.combine(list(zip(p,s,strict=True)))]
        native = decode(u)
        bits,actions,end = core.replay(soft,p)
        truthbits = [x>>j&1 for x in truth for j in range(8)]
        if ref:
            require(core.sha(bytes(bits))==ref['original']['hash'],'full replay')
        else:
            require(not actions and end==-1 and bits==native,'unmarked')
        if actions:
            require(len(actions)==1 and actions[0][0]==9 and actions[0][5]==0,'window')
            k,a,b,*_ = actions[0]
            edited = u[:9*360]+core.combine(core.window(soft[k],soft[k+1],p),a,b)+u[11*360:]
        else:
            edited = u
        deeper = decode(edited)
        require(deeper[:len(bits)]==bits and native[:1800]==bits[:1800],'prior records')
        def info(v):
            return core.marker(v),sum(x!=y for x,y in zip(v,truthbits))
        early = decode(edited[:11*360])
        require(len(early)==1946 and deeper[:1946]==early,'depth')
        if end>=0:
            class Sentinel:
                def __len__(self):
                    return 720
                def __getitem__(self,key):
                    if key==slice(None):
                        return self
                    raise ValueError('read feed 12')
                def __iter__(self):
                    raise ValueError('iterated feed 12')
            require(core.replay(soft[:11]+[Sentinel()],p)==(bits,actions,end),'future')
        if info(native)[0]<0 and ref:
            require(info(early)==info(deeper)==(1912,0),'overrun recovery')
        print(label,'native',info(native),'feed11',info(early),'feed12',info(deeper),
              'edits to records 0-9',len(core.changes(native[:1800],early[:1800])),flush=True)

    for i in (0,13):
        data = json.loads((root/'fresh'/str(i)/'result.json').read_text())
        for row in data['rows']:
            allsoft = array('b',bytes.fromhex(row['soft']))
            audit((i,row['label']),[list(allsoft[j:j+720]) for j in range(0,len(allsoft),720)],
                  row['positions'],Random(data['seed']).randbytes(240)[:239],row['result'])
    audit('unmarked',*plain(root,caller),None)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
