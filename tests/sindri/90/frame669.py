"""D11US frame-local paired interventions. Scratch only, using 668 event scoring."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from hold655 import pinned_sources
from noise668 import DRIVER
from shift656 import build, replace_once
from survey654 import SIDES, parse, require

SEEDS = (6690201, 6690202)
ARMS = ('first','second','both')
SETUP = """
fs,x = transmit(a.truth,False)
assert fs==8000 and mode=='D11US' and len(a.truth)==240
# 4 TLC words, 3 superframes, 24-symbol pilot, 360-symbol data frames.
# Centers in the TX grid with the 8-symbol pulse tail on each side.
start = (32*(4+3*(9+4+5))+8+24)*fs/2400
assert start<6400<7360<start+1200 and 8640<len(x)
assert start+1280<7680<8640<start+2480
a.kind = 'clean'
rng = random.Random(9000000+a.seed)
z = [rng.gauss(0,1) for _ in range(960)]
level = int(a.task_id.split('_')[-1])
labels = ['first','second','both']
if level==900:
    labels = ['full','short']+labels
for label in labels:
    y = x[:]
    offsets = dict(first=[6400],second=[7680],both=[6400,7680]).get(label,[])
    for i in offsets:
        for j,v in enumerate(z):
            sample = x[i+j]+round(v*level)
            assert -32767<=sample<=32767
            y[i+j] = sample
    for i in offsets:
        assert [y[i+j]-x[i+j] for j in range(960)] == [round(v*level) for v in z]
    assert all(v==x[j] or any(0<=j-i<960 for i in offsets) for j,v in enumerate(y))
    base = fs,y
"""


def check(rows):
    seen = {}
    for r in rows:
        key = r['level'],r['seed'],r['label']
        require(key not in seen and r['mode']=='D11US', 'inventory')
        require(r['whole']==r['stream'], 'path difference')
        e, = r['whole']
        require(e['sync'] and e['checksum'] and e['detected']=='11', 'sync')
        if r['label'] in ('full','short'):
            require(e['exact'] and e['ok'] and e['bit']==8*e['n'] and
                    e['n']==(120 if r['label']=='short' else 240), 'control')
        seen[key] = e
        print(*key,e['bit'],e['blocks'],e['errors'],e['span'],e['extra'],e['missing'],e['agree'])
    expected = {(900,s,a) for s in SEEDS for a in ('full','short',*ARMS)}
    if all(seen[k]['exact'] and seen[k]['ok'] for k in expected):
        expected.update((1350,s,a) for s in SEEDS for a in ARMS)
    require(set(seen)==expected and len({r['pcm'] for r in rows})==len(rows), 'coverage')
    for seed, errors, span in zip(SEEDS, (27,37), ([56,62],[184,191]), strict=True):
        first, second, both = (seen[900,seed,a] for a in ARMS)
        require(all(e['ok'] and e['eom'] and e['bit']==1920 and e['n']==240
                    and e['blocks']==2 and not e['extra'] and not e['missing']
                    for e in (first,second,both)), 'native endpoint')
        require(abs(first['agree'] + second['agree'] - 1 - both['agree']) < 2e-9,
                'nonadditive agreement deficit')
        require(first['errors']==errors and first['span']==span and
                first['digest']==both['digest'] and second['exact'] and
                first['agree']>second['agree'], 'location contrast')
    for level in (900,1350):
        for s in SEEDS:
            if (level,s,'first') in seen:
                x,y = (seen[level,s,a] for a in ('first','both'))
                print(level,s,'first/both equal bytes',x['digest']==y['digest'])


def run(repo,job):
    require(__debug__, 'enable assertions')
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        jobs = pinned_sources(job,root)
        require(set(SEEDS).isdisjoint(jobs.values()), 'seed overlap')
        build(repo,job,root)
        path = root/'task.py'
        source,marker,_ = path.read_text().partition('# Per-task positive witness')
        require(marker and DRIVER.count('    data = a.truth')==1,'driver split')
        tail = DRIVER[DRIVER.index('    data = a.truth'):]
        tail = replace_once(tail,"if label!='noise':","if label in ('full','short'):")
        tail = replace_once(tail,'dict(seed=a.seed','dict(level=level,seed=a.seed')
        key = "note=h.get('stream_note')"
        path.write_text(replace_once(source,key,key+",trace=h['trace']")+SETUP+tail)
        for level in (900,1350):
            rows = []
            for s in SEEDS:
                task = f'noise/D11US/s{s}_{level}'
                require(task not in jobs,'task collision')
                scratch = root/f'{s}-{level}'
                scratch.mkdir()
                # One local invocation per seed, using the existing pinned setup parser.
                with (root/'common.py').open('a') as f:
                    f.write(f'\njobs[{task!r}] = {s}\n')
                out = subprocess.check_output([sys.executable,'-IB',path,'--seed',str(s),
                      '--task-id',task,'--work-dir',scratch,'--attempt-dir',scratch],
                      cwd=root,text=True,timeout=400)
                print(out,end='',flush=True)
                rows.extend(map(parse,out.splitlines()))
            if not all(len(r[side])==1 and r[side][0]['exact'] and r[side][0]['ok']
                       for r in rows for side in SIDES):
                break


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--check':
        check(list(map(parse,Path(sys.argv[2]).read_text().splitlines())))
    else:
        run(*(Path(x).resolve() for x in sys.argv[1:]))
