"""Measure correct and incorrect consensus on disjoint long playback cuts."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from agree922 import analyze
from stock920 import build, sources


def receive(exe,d,iq):
    (d/'paired.cf32').write_bytes(iq)
    p = subprocess.run([exe,'--format','cf32','--rate','96000','--offset','10000',
                        '--dial','0','paired.cf32'], cwd=d,capture_output=True,text=True,timeout=90)
    msg, = (s for s in p.stdout.splitlines() if s.startswith('msg='))
    fields = dict(item.split('=',1) for item in msg.split() if '=' in item)
    raw, = (bytes.fromhex(s[6:]) for s in p.stdout.splitlines() if s.startswith('  hex='))
    assert fields['mode']=='150S' and p.returncode == 1-int(fields['success'])
    return p.stdout,fields,raw,p.stderr


def run(root,d,cache=None):
    exe = build(root,d)
    for seed in (9240101,9240102):
        for kind, truth, iq in sources(root,d,seed):
            stock = receive(root/'rx',d,iq)
            output,f,raw,log = receive(exe,d,iq)
            assert stock[0]==output
            print(seed,kind,f['start_s'],f['end_s'],f['success'],f['eom'],len(raw),
                  f['block_quality_min_db'],flush=True)
            assert f['eom']=='1' and len(raw)==240
            events = [s.split() for s in log.splitlines() if s.startswith(('F920 ','S920 '))]
            assert [s[0] for s in events]==['F920','S920'] and int(events[0][2])==36959
            v = list(map(int,events[1][1:]))
            assert len(v)==4680
            if cache is not None:
                with (cache/f'{seed}-{kind}').open('xb') as fp:
                    fp.write(truth+bytes(x & 255 for x in v))
            bits = [(b>>j)&1 for b in truth for j in range(8)]
            bad,wait,late,_ = analyze(bits,v)
            assert bad == {i for i in range(1920) if (truth[i//8]^raw[i//8]) & (1<<(i%8))}
            print('bad',sorted(bad),'unanimous wrong',sorted(bad-wait.keys()),
                  'open',len(wait),'open correct',len(wait.keys()-bad),
                  'late wrong',sorted(late),'max',max(wait.values(),default=0),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),
            Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None)
