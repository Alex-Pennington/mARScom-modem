"""Independent stock harness on the pinned comparison revision, no observer."""
from pathlib import Path
import subprocess
import sys

from native651 import SEEDS, require


def compare(src,root,out):
    out.mkdir()
    exe=out/'reference'
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src'),
                    src/'api/modem_rx.cpp',src/'test/rx/stream_vs_whole.cpp','-o',exe],
                   check=True)
    for seed in SEEDS:
        for name in ('intact','step','cut','onebit'):
            d=root/str(seed)/name
            audio,=d.glob('audio.*')
            prefix=out/f'{seed}-{name}'
            p=subprocess.run([exe,'--chunk','480','--expect',d/'truth',
                              '--dump',prefix,audio],capture_output=True,text=True,
                             check=True,timeout=180)
            Path(str(prefix)+'.log').write_text(p.stdout+p.stderr)
            def fields(log):
                line,=[s for s in log.splitlines() if s.startswith('file=')]
                return dict(v.split('=',1) for v in line.split())
            a=fields((d/'plain.log').read_text())
            b=fields(p.stdout)
            print(seed,name,b['whole_ok'],b['whole_bytes'],b['whole_eom'],
                  b['stream_ok'],b['stream_bytes'],b['stream_eom'],flush=True)
            for k in ('whole_ok','stream_ok','whole_eom','stream_eom','blocks_same','blocks_pass'):
                require(a[k]==b[k],k)
            for side in ('whole','stream'):
                require(Path(str(prefix)+'.'+side+'.bin').read_bytes()==
                        (d/f'plain.{side}.bin').read_bytes(), 'byte disagreement')
            def events(log):
                return [[v for v in l.split() if v.startswith(('bytes=','pass=','last=','eom='))]
                        for l in log.splitlines() if l.startswith('  block ')]
            require(events(p.stdout)==events((d/'plain.log').read_text()),'record flags')


if __name__=='__main__':
    compare(*(Path(x).resolve() for x in sys.argv[1:]))
