"""Two possible originals, same capture length. Decode each distinct PCM once."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from hold655 import pinned_sources
from survey654 import require

SEEDS = (6620101,6620102)
EXPERIMENT = """
# Pinned transmitter, event parser and mode. No survey result or receipt.
assert a.mode=='1200S' and a.kind=='clean'
short = a.truth
long = short + random.Random(a.seed+100).randbytes(360)
waves = {}
for label,data in [('short',short),('long',long),('legacy',short)]:
    fs,x = transmit(data,label=='legacy')
    assert fs==48000
    waves[label] = x
end = len(waves['long'])
boundary = 24000 + 28800 + 360*8*40
assert len(short)==360 and end>boundary and min(map(len,waves.values()))>boundary
seen = {}
def decode(label,stop):
    x = waves[label][:stop]
    raw = x.tobytes()+bytes(2*(end-len(x)))
    if raw not in seen:
        with wave.open('rx.wav','wb') as w:
            w.setparams((1,2,fs,0,'NONE','NONE'))
            w.writeframes(raw)
        # Constant comparison fixture in every arm. Score both truths independently.
        Path('in').write_bytes(short)
        r = receive(raw)
        assert not r['fallback'] and r['blocks_equal'] and int(r['native']['frames'])==end
        seen[raw] = r
    return raw,seen[raw]

def metrics(r,data):
    out = []
    for side in ('whole','stream'):
        e, = r[side]
        b = bytes.fromhex(e['hex'])
        assert e['n']==len(b)
        out.append([len(b),int(e['ok']),e['sequence'],int(e['eom']),int(b==data),
                    int(b==short),sum((a^b).bit_count() for a,b in zip(b,data))])
    return out+[len(r['blocks']),r['early'],r['blocks'][-1]['last'] if r['blocks'] else None]

result = dict(seed=a.seed,frames=end)
for name in waves:
    raw,r = decode(name,end)
    result[name] = metrics(r,long if name=='long' else short)
for stop in (boundary,boundary-800):
    x,r = decode('short',stop)
    y,s = decode('long',stop)
    delta = [i for i in range(stop) if waves['short'][i]!=waves['long'][i]]
    assert (x==y)==(not delta)
    result[str(stop)] = dict(changed_samples=len(delta),first=delta[0] if delta else None,
                             same_event=r==s,short=metrics(r,short),long=metrics(s,long))
result['decodes'] = len(seen)
print(json.dumps(result))
"""


def run(job,bundle):
    require(__debug__ and sys.byteorder=='little','platform')
    with TemporaryDirectory() as folder:
        root = Path(folder)
        jobs = pinned_sources(job,root)
        source = (root/'task.py').read_text().split('# Per-task positive witness')[0]
        (root/'local.py').write_text(source+EXPERIMENT)
        for seed in SEEDS:
            task = f'clean/1200S/hold662-{seed}'
            require(task not in jobs and {seed,seed+100}.isdisjoint(jobs.values()),'collision')
            with (root/'common.py').open('a') as f:
                f.write(f'\njobs[{task!r}]={seed}\n')
            d = root/str(seed)
            d.mkdir()
            subprocess.run([sys.executable,'-IB',root/'local.py','--task-id',task,'--seed',str(seed),
                            '--work-dir',d,'--attempt-dir',d],cwd=bundle,check=True,timeout=360)


if __name__ == '__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
