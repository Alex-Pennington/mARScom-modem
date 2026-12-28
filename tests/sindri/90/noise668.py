"""D11US/D12US matched noise diagnostic on the pinned survey receiver."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from hold655 import pinned_sources
from shift656 import build, replace_once
from survey654 import SIDES, parse, require

SEEDS = (6680201, 6680202)
MODES = ('D11US', 'D12US')
DRIVER = """
fs,x = transmit(a.truth,False)
assert fs == 8000 and len(a.truth)==240 and a.kind=='noise'
noisy = channel(x,fs)
assert x != noisy and len(x)==len(noisy)
for label in ('full','short','noise'):
    a.kind = 'noise' if label=='noise' else 'clean'
    base = fs,noisy if label=='noise' else x
    data = a.truth[:120] if label=='short' else a.truth
    row = capture(label,data)
    assert row['source']==row['pcm']
    if label!='short':
        assert row['pcm']==sha(base[1].tobytes())
    out = dict(seed=a.seed,mode=mode,label=label,pcm=row['pcm'])
    for side in ('whole','stream'):
        out[side] = []
        for e in row[side]:
            b = bytes.fromhex(e.pop('hex'))
            assert len(b)==e['n']
            delta = [x^y for x,y in zip(data,b)]
            bad = [i for i,d in enumerate(delta) if d]
            bit,blocks,agree,*_ = e.pop('trace').split()
            out[side].append(dict(e,bit=int(bit),blocks=int(blocks),agree=float(agree),
                  errors=sum(d.bit_count() for d in delta),span=[min(bad),max(bad)] if bad else [],
                  extra=max(0,len(b)-len(data)),missing=max(0,len(data)-len(b)),
                  exact=b==data,digest=sha(b)))
        if label!='noise':
            c, = out[side]
            assert c['ok'] and c['exact'] and c['bit']==8*len(data)
    print(json.dumps(out),flush=True)
"""


def run(repo, job):
    require(__debug__, 'enable assertions')
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        jobs = pinned_sources(job, root)
        build(repo, job, root)
        driver = root / 'task.py'
        source, marker, _ = driver.read_text().partition('# Per-task positive witness')
        require(marker and set(SEEDS).isdisjoint(jobs.values()), 'enrollment')
        key = "note=h.get('stream_note')"
        driver.write_text(replace_once(source, key, key+",trace=h['trace']") + DRIVER)
        for seed in SEEDS:
            for mode in MODES:
                task = f'noise/{mode}/noise668-{seed}'
                require(task not in jobs, 'task collision')
                with (root/'common.py').open('a') as f:
                    f.write(f'\njobs[{task!r}] = {seed}\n')
                scratch = root / f'{mode}-{seed}'
                scratch.mkdir()
                subprocess.run([sys.executable, '-IB', driver, '--seed', str(seed), '--task-id',
                                task, '--work-dir', scratch, '--attempt-dir', scratch],
                               cwd=root, timeout=400, check=True)


def check(lines):
    rows = [parse(line) for line in lines]
    keys = {(s,m,k) for s in SEEDS for m in MODES for k in ('full','short','noise')}
    require(len(rows)==len(keys)==len({r['pcm'] for r in rows}) and
            keys=={(r['seed'],r['mode'],r['label']) for r in rows}, 'inventory')
    for r in rows:
        for side in SIDES:
            events = r[side]
            if r['label']!='noise':
                c, = events
                require(c['ok'] and c['exact'] and c['bit']==(960 if r['label']=='short' else 1920),
                        'invalid control')
            else:
                print(r['seed'],r['mode'],side,[(e['sync'],e['eom'],e['bit'],e['n'],e['errors'],
                      e['span'],e['extra'],e['missing'],e['blocks'],e['agree']) for e in events])
        require(r['whole']==r['stream'], 'path divergence')


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--check':
        check(Path(sys.argv[2]).read_text().splitlines())
    else:
        run(*(Path(x).resolve() for x in sys.argv[1:]))
