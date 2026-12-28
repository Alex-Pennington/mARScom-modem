"""Check the paired native verdicts and test the disjoint steps on a second revision."""
import array
import json
from pathlib import Path
import subprocess
import sys

from adverse629 import digest
from inversion642 import distance, require
from step645 import SEEDS, STEP


def check(base, records):
    index = {(r['seed'],r['arm'],r['chunk']): r for r in records}
    expected = {(s,a,480) for s in SEEDS for a in ('clean','negative','step')}
    expected.update((s,'step',1919) for s in SEEDS[2:])
    require(len(records)==len(index) and set(index)==expected, 'case inventory')
    for (s,a,n), r in index.items():
        d = base/str(s)
        pcm = (d/(a+'.wav')).read_bytes()
        x = array.array('h',(d/'clean.wav').read_bytes()[44:])
        y = array.array('h',pcm[44:])
        start = {'clean':len(x),'negative':0,'step':STEP}[a]
        require(len(y)==len(x) and x[:start]==y[:start] and
                all(x[i]+y[i]==0 for i in range(start,len(x))), 'phase pair')
        require(digest(pcm)==r['audio'] and not r['file_decode_after_start'] and r['sync']>0, 'path')
        require(r['whole']==r['stream'] and r['blocks_same'] and r['passed'], 'path comparison')
        require(r['stream']==index[s,a,480]['stream'], 'chunk comparison')
        msg = (d/f'{a}-{n}.whole.bin').read_bytes()
        require(msg==(d/f'{a}-{n}.stream.bin').read_bytes(), 'bytes')
        truth = (d/'payload').read_bytes()
        t = r['whole']
        require(t['ok'] and digest(msg)==t['digest'] and len(msg)==t['size'], 'native result')
        if a=='step':
            log = (d/f'{a}-{n}.log').read_text().splitlines()
            rows = [dict(x.split('=',1) for x in l.split()[2:]) for l in log
                    if l.startswith('  block ')]
            require(len(rows)==3 and [b['last'] for b in rows]==['0','0','1']
                    and all((b['pass'],b['eom'],b['bytes'])==('1','0','90') for b in rows),
                    'stream events')
            require(not t['sequence'] and not t['detected'] and len(msg)==270
                    and distance(msg,truth)==t["errors"]==(1599 if s==6450101 else 1600)
                    and msg[200:204]==bytes.fromhex("2d595ab2"), 'step signature')
        else:
            require(t['sequence'] and msg==truth, 'clean pair')
        print(s,a,n,len(msg),t['errors'],t['quality'][0],t['quality'][2],flush=True)


def compare(src, base, out):
    out.mkdir(exist_ok=False)
    rx = out/'reference'
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src'),
                    str(src/'api/modem_rx.cpp'),str(src/'test/rx/stream_vs_whole.cpp'),
                    '-o',str(rx)], check=True)
    for s in SEEDS[2:]:
        d = base/str(s)
        for a in ('clean','step'):
            prefix = out/f'{s}-{a}'
            r = subprocess.run([str(rx),'--chunk','480','--expect',str(d/'payload'),
                                '--dump',str(prefix),str(d/(a+'.wav'))],
                               capture_output=True,text=True,check=True,timeout=180)
            Path(str(prefix)+'.log').write_text(r.stdout+r.stderr)
            summary, = [l for l in r.stdout.splitlines() if l.startswith('file=')]
            fields = dict(x.split('=',1) for x in summary.split())
            print(s,a,summary,flush=True)
            for side in ('whole','stream'):
                msg = Path(str(prefix)+'.'+side+'.bin').read_bytes()
                require(msg==(d/f'{a}-480.{side}.bin').read_bytes(), 'revision bytes')
                require(fields[side+'_ok']=='1' and int(fields[side+'_eom'])==int(a=='clean'),
                        'revision verdict')


if __name__=='__main__':
    base, path, src, out = (Path(x).resolve() for x in sys.argv[1:])
    check(base,[json.loads(x) for x in path.read_text().splitlines()])
    compare(src,base,out)
