"""C12800US first-block soft evidence. Scratch builds and synthetic inputs only."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from dip665 import META
from hold655 import pinned_sources
from shift656 import PIN, OBSERVE, replace_once
from survey654 import sha256, require

CASES = [('clean/C12800US/hold671',6710101), ('noise/C12800US/hold671',6710102)]
TRACE = r"""
    if (f0 == 0) {
      std::fprintf(stderr,"S671 %d",variant);
      for (auto v : llr) std::fprintf(stderr," %.9g",double(v));
      for (auto v : frames[0].y) std::fprintf(stderr," %.12g",double(std::norm(v)));
      std::fprintf(stderr,"\n");
    }
"""
COMPARE = """
    if tool=='appc_rx':
        burst, = [json.loads(s) for s in p.stdout.splitlines() if s.startswith(b'{"type":"burst"')]
        path = Path(burst['payload_file'])
        stock = path.read_bytes()
        path.unlink()
        q = subprocess.run([root/'observer',*args],input=feed,capture_output=True,timeout=180,check=True)
        assert p.stdout==q.stdout and path.read_bytes()==stock
        selected, = [s for s in q.stderr.decode().splitlines()
                     if s.startswith('S671 '+str(burst['variant'])+' ')]
        values = list(map(float,selected.split()[2:]))
        assert len(values)==1536+256 and all(math.isfinite(x) for x in values)
        soft['stream' if '--stream-48k' in args else 'whole'] = values
"""
DRIVER = """
fs,x = transmit(a.truth,False)
assert fs==48000 and len(a.truth)==240
source = channel(x,fs)
turn,mid,late = positions(a,len(x))
assert turn==18316 and turn+2400 < 22860
seen=set()
for label in ('full','short','low','95','85','65','30','00'):
    soft = {}
    data = a.truth[:120] if label=='short' else a.truth
    y = source[:]
    if label=='low':
        y = array.array('h',(clamp(v/4) for v in source))
    elif label.isdigit():
        floor = int(label)/100
        for i in range(2400):
            y[turn+i] = clamp(source[turn+i]*(floor+(1-floor)*abs(math.cos(math.pi*i/2400))))
        assert y[:turn]==source[:turn] and y[turn+2400:]==source[turn+2400:]
    base = fs,y
    row = capture(label,data)
    assert row['pcm'] not in seen and (label=='short' or row['pcm']==sha(y.tobytes()))
    seen.add(row['pcm'])
    events = {}
    for side in ('whole','stream'):
        e, = row[side]
        raw = bytes.fromhex(e.pop('hex'))
        assert e['n']==len(raw) and not e['compared']
        llr, power = soft[side][:1536],soft[side][1536:]
        assert sum(power)>0 and min(power)>=0 and max(map(abs,llr))<=50
        for j in range(min(e['bits'],1536)):
            assert (llr[j]<0)==bool(raw[j//8] & (1<<(j%8)))
        bad = [8*j+k for j,(u,v) in enumerate(zip(data,raw)) for k in range(8) if (u^v)>>k&1]
        weak = max(sum(abs(v)<1 for v in llr[6*j:6*(j+16)]) for j in range(241))
        energy = min(sum(power[j:j+16]) for j in range(241))*16/sum(power)
        events[side] = dict(e,exact=raw==data,digest=sha(raw),errors=len(bad),
            first=sum(j<1536 for j in bad),saturated=sum(j<1536 and abs(llr[j])==50 for j in bad),
            weak=weak,energy=energy,minimum=min(map(abs,llr)),at_limit=sum(abs(x)==50 for x in llr))
        if label in ('full','short','low'):
            assert raw==data and e['ok'] and e['clean']
    print(json.dumps(dict(seed=a.seed,label=label,pcm=row['pcm'],**events)),flush=True)
"""


def build(repo,job,root):
    raw = subprocess.check_output(['git','-C',repo,'archive',PIN,'third_party'])
    subprocess.run(['tar','-x','-C',root],input=raw,check=True)
    patch = (job/'observe.py').read_bytes()
    require(sha256(patch).hexdigest()==OBSERVE,'observer')
    subprocess.run([sys.executable,'-I','-'],input=patch,cwd=root/'third_party/m110-modem',check=True)
    src = root/'third_party/m110b-appc'
    anchor = '    out.bits.resize(llr.size());'
    observer = replace_once((src/'src/appc_rx.cpp').read_text(),anchor,TRACE+anchor)
    (src/'src/observer.cpp').write_text(observer)
    flags = ['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-I.','-Isrc','-D_USE_MATH_DEFINES']
    units = 'appc_tx dsp fec turbo chanest paramchan tables wav channel'.split()
    subprocess.run(flags+['-c']+['src/'+u+'.cpp' for u in units],cwd=src,check=True)
    for name in ('appc_rx','appc_tx','observer'):
        tool = 'appc_tx' if name=='appc_tx' else 'appc_rx'
        unit = 'observer' if name=='observer' else 'appc_rx'
        if name!='appc_tx':
            subprocess.run(flags+['-c','src/'+unit+'.cpp'],cwd=src,check=True)
        subprocess.run(flags+['tools/'+tool+'.cpp',unit+'.o']+[u+'.o' for u in units]+
                       ['-o',root/name],cwd=src,check=True)


def run(repo,job):
    require(__debug__ and sys.byteorder=='little','platform')
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        jobs = pinned_sources(job,root)
        path = root/'task.py'
        source,marker,_ = path.read_text().partition('# Per-task positive witness')
        require(marker,'driver')
        key = '    return p.stdout.decode()'
        source = replace_once(source,key,COMPARE+key)
        path.write_text(replace_once(source,"end=r['end_reason']",META)+DRIVER)
        build(repo,job,root)
        for task,seed in CASES:
            require(task not in jobs and seed not in jobs.values(),'collision')
            with (root/'common.py').open('a') as f:
                f.write(f'\njobs[{task!r}]={seed}\n')
            d = root/str(seed)
            d.mkdir()
            subprocess.run([sys.executable,'-IB',path,'--task-id',task,'--seed',str(seed),
                            '--work-dir',d,'--attempt-dir',d],cwd=root,timeout=300,check=True)


if __name__=='__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
