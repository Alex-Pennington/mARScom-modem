"""Generated 150L file and streaming integrity controls at one phase discontinuity."""
import array
import json
from pathlib import Path
import random
import subprocess
import sys

from adverse629 import MARK, bits, digest, patch, scan
from inversion642 import distance, require

STEP = 24000 + (11520+6)*20
SEEDS = (6440101,6440102,6450101,6450102)


def build(s, out):
    flags = ['g++','-std=c++17','-O2','-pthread','-I'+str(s),'-I'+str(s/'src')]
    h = (s/'test/rx/stream_vs_whole.cpp').read_text()
    a = '    // streaming'
    h = patch(h,a,'    fprintf(stderr,"BEGIN645\\n");\n'+a)
    a = '    return same ? 0 : 1;'
    h = patch(h,a,r'''
    for (const auto* r : {&w,&s})
        fprintf(stderr,"SEQ645 %d %d %d %d %.17g %.17g %.17g %.17g\n",r->eom_sequence,
            r->acq_multipath,r->acq_later_frame,r->countdown,r->quality_db,r->quality_threshold_db,
            r->block_quality_min_db,r->block_quality_threshold_db);
'''+a)
    (out/'test.cpp').write_text(h)
    subprocess.run(flags+[str(s/'api/modem_rx.cpp'),str(out/'test.cpp'),'-o',str(out/'rx')],check=True)
    subprocess.run(flags+[str(s/'api/modem_tx.cpp'),str(s/'test/tx/modem_tx_wav.cpp'),
                          '-o',str(out/'tx')],check=True)


def decode(out, d, path, n):
    prefix = d/(path.stem+'-'+str(n))
    r = subprocess.run([str(out/'rx'),'--chunk',str(n),'--expect',str(d/'payload'),
                        '--dump',str(prefix),str(path)],capture_output=True,text=True,timeout=180)
    require(r.returncode in (0,1), 'decode')
    Path(str(prefix)+'.log').write_text(r.stdout+r.stderr)
    summary, = [l for l in r.stdout.splitlines() if l.startswith('file=')]
    fields = dict(x.split('=',1) for x in summary.split())
    info = [l.split()[1:] for l in r.stderr.splitlines() if l.startswith('SEQ645 ')]
    require(len(info)==2 and r.stderr.count('BEGIN645')==1, 'trace')
    truth = (d/'payload').read_bytes()
    result = dict(seed=int(d.name), arm=path.stem, chunk=n, audio=digest(path.read_bytes()),
                  sync=float(fields['sync_at']), blocks=int(fields['blocks']),
                  blocks_same=int(fields['blocks_same']), passed=int(fields['blocks_pass']),
                  file_decode_after_start='[RX DEBUG] Mode:' in r.stderr.split('BEGIN645')[1])
    for side, trace in zip(('whole','stream'),info):
        msg = Path(str(prefix)+'.'+side+'.bin').read_bytes()
        ok = int(fields[side+'_ok'])
        require((msg==truth)==bool(int(fields[side+'_exact'])), 'truth agreement')
        if path.stem!='step':
            require(ok and msg==truth and trace[0]=='1', 'control')
        result[side]=dict(ok=ok, exact=msg==truth, detected=int(fields[side+'_eom']),
                          size=len(msg), errors=distance(msg,truth), digest=digest(msg),
                          sequence=int(trace[0]), acquisition=trace[1:4], quality=list(map(float,trace[4:])))
    return result


def panel(out):
    for seed in SEEDS:
        d = out/str(seed)
        d.mkdir()
        truth = random.Random(seed).randbytes(200)
        require(scan(bits(truth)+MARK)==1600,'EOM')
        (d/'payload').write_bytes(truth)
        subprocess.run([str(out/'tx'),'--mode','150L','--lead','0.5','--tail','1.0',
                        str(d/'payload'),str(d/'clean.wav')],check=True,capture_output=True)
        wav = (d/'clean.wav').read_bytes()
        require(wav[36:40]==b'data' and STEP==254520, 'PCM')
        x = array.array('h',wav[44:])
        require(len(x)>STEP and min(x)>-32768,'negation')
        for arm, start in [('clean',len(x)), ('negative',0), ('step',STEP)]:
            pcm = x[:start]+array.array('h',(-v for v in x[start:]))
            path = d/(arm+'.wav')
            if arm!='clean':
                path.write_bytes(wav[:44]+pcm.tobytes())
            for n in ((480,1919) if arm=='step' and seed>=6450101 else (480,)):
                print(json.dumps(decode(out,d,path,n)),flush=True)


if __name__=='__main__':
    require(sys.byteorder=='little' and __debug__, 'little endian and assertions')
    s, out = (Path(x).resolve() for x in sys.argv[1:])
    out.mkdir(parents=True,exist_ok=False)
    build(s,out)
    panel(out)
