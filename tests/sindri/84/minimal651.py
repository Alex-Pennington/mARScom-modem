"""Independent main-only follow-up. Four inverse marker bytes, no forced fill."""
import array
from pathlib import Path
import random
import subprocess
import sys

from native651 import MARK, TURN, bits, scan, require
from inversion642 import distance


def run(src,rx,out):
    out.mkdir()
    tx=out/'tx'
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(src),'-I'+str(src/'src'),
                    src/'api/modem_tx.cpp',src/'test/tx/modem_tx_wav.cpp','-o',tx],check=True)
    for seed,at in ((6510201,100),(6510202,178)):
        payload=bytearray(random.Random(seed).randbytes(300))
        payload[at:at+4]=bytes.fromhex('2d595ab2')
        for arm in ('intact','step','onebit'):
            data=payload.copy()
            if arm=='onebit':
                data[at]^=1
            require(scan(bits(data)+MARK)==2400 and
                    scan(bits(bytes(b^255 for b in data)))==(-1 if arm=='onebit' else 8*at),
                    'marker control')
            path=out/f'{seed}-{arm}'
            path.write_bytes(data)
            wav=path.with_suffix('.wav')
            if arm=='step':
                original=(out/f'{seed}-intact.wav').read_bytes()
            else:
                subprocess.run([tx,'--mode','150L','--lead','0.5','--tail','1.0',path,wav],
                               check=True,capture_output=True)
                original=wav.read_bytes()
            if arm!='intact':
                x=array.array('h',original[44:])
                require(original[36:40]==b'data' and min(x)>-32768, 'PCM')
                wav.write_bytes(original[:44]+(x[:TURN]+array.array('h',(-a for a in x[TURN:]))).tobytes())
            p=subprocess.run([rx,'--chunk','480','--expect',path,'--dump',path,wav],
                             check=True,capture_output=True,text=True,timeout=180)
            path.with_suffix('.log').write_text(p.stdout+p.stderr)
            line,=[l for l in p.stdout.splitlines() if l.startswith('file=')]
            f=dict(v.split('=',1) for v in line.split())
            a=path.with_suffix('.whole.bin').read_bytes()
            require(a==path.with_suffix('.stream.bin').read_bytes(), 'paths')
            expected={'intact':(300,0,'1'),'step':(at,8*at-1,'1'),
                      'onebit':(360,2399,'0')}[arm]
            require((len(a),distance(data,a),f['whole_eom'])==expected, 'outcome')
            require(f['whole_ok']==f['stream_ok']==f['blocks_pass']=='1' and
                    f['whole_eom']==f['stream_eom'] and float(f['sync_at'])>0, 'flags')
            print(seed,at,arm,len(a),distance(data,a),f['whole_ok'],f['whole_eom'],
                  f['stream_ok'],f['stream_eom'],f['blocks_pass'],f['sync_at'],
                  f['ended_early'],flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
