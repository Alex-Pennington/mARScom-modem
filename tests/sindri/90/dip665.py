"""I23. Inspect stock C12800US reports without modifying the receiver."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from hold655 import pinned_sources
from shift656 import replace_once
from survey654 import require

CASES = [('clean/C12800US/0',7000430),('clean/C12800US/hold665',6650101),
         ('noise/C12800US/hold665',6650102)]
DRIVER = """
fs,x = transmit(a.truth,False)
assert fs==48000 and len(a.truth)==240 and mode=='C12800US'
base = fs,channel(x,fs)
turn,mid,late = positions(a,len(x))
data0 = 12000+287*20
probe = data0+256*20
# Nominal TX centers of the first and last mini-probe symbols are 600 samples apart.
probe_turn = probe+300-1200
seen = set()
for label,start in [('full',None),('short',None),('dip',turn),('probe',probe_turn)]:
    data = a.truth[:120] if label=='short' else a.truth
    positions = lambda a,n: (start if start is not None else turn,mid,late)
    row = capture(label if start is None else 'dip-full',data)
    assert row['pcm'] not in seen
    seen.add(row['pcm'])
    if label!='short':
        assert row['source']==sha(base[1].tobytes())
    events = {}
    for side in ('whole','stream'):
        e, = row[side]
        raw = bytes.fromhex(e.pop('hex'))
        assert len(raw)==e['n']
        bits = [8*j+k for j,(u,v) in enumerate(zip(data,raw)) for k in range(8) if (u^v)>>k&1]
        events[side] = dict(e,exact=raw==data,errors=len(bits),digest=sha(raw),
                            span=[min(bits),max(bits)] if bits else [],
                            by_frame=[sum(i//1536==b for i in bits) for b in range(len(e['snr']))])
    print(json.dumps(dict(seed=a.seed,task=a.task_id,label=label,pcm=row['pcm'],
                          start=start,frames=len(x),**events)),flush=True)
"""
META = """end=r['end_reason'],snr=r['block_snr_db'],erased=r['block_erased'],
                                      probes=r['probes'],sign_errors=r['probe_sign_errors'],
                                      bits=r['bits'],compared=r['reencode_compared']"""


def run(job,bundle):
    require(__debug__ and sys.byteorder=='little','platform')
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        jobs = pinned_sources(job,root)
        driver = root/'task.py'
        source,marker,_ = driver.read_text().partition('# Per-task positive witness')
        require(marker,'driver split')
        driver.write_text(replace_once(source,"end=r['end_reason']",META)+DRIVER)
        for task,seed in CASES:
            if 'hold' in task:
                require(task not in jobs and seed not in jobs.values(),'seed collision')
                with (root/'common.py').open('a') as f:
                    f.write(f'\njobs[{task!r}]={seed}\n')
            else:
                require(jobs[task]==seed,'diagnostic pin')
            d = root/str(seed)
            d.mkdir()
            subprocess.run([sys.executable,'-IB',driver,'--task-id',task,'--seed',str(seed),
                            '--work-dir',d,'--attempt-dir',d],cwd=bundle,timeout=300,check=True)


if __name__=='__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
