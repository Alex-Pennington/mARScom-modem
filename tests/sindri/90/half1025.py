"""Paired scratch 150S Playback screen. Only the codec input uses half feedback."""
from hashlib import sha256
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import wave
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np


def render(root,d,data,errors):
    bits = bytearray(data)
    for j in errors:
        bits[j//8] ^= 1<<(j%8)
    (d/'in').write_bytes(bits)
    subprocess.run([root/'tx','--mode','150S','--lead','0.5','--tail','1.0','in','out.wav'],
                   cwd=d,capture_output=True,check=True,timeout=60)
    with wave.open(str(d/'out.wav'),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,1,2)
        return f.readframes(f.getnframes())


def iq_bytes(modem, d, pcm):
    with wave.open(str(d/'x.wav'), 'wb') as f:
        f.setparams((1, 2, 48000, 0, 'NONE', 'NONE'))
        f.writeframes(pcm)
    modem.to_iq(str(d/'x.wav'), str(d/'x.cf32'))
    iq = (d/'x.cf32').read_bytes()
    assert len(iq) == 792240*2*8
    return iq


PINS = {'src/equalizer/dfe.h':'8e69e0d55776fee7b6250d7ba7ab60defbcb892a603c1f40ec1a9d29f2a95b27',
        'api/modem_rx.cpp':'22c212ea8fc36c5c2d98069f3961c6cc98ffec4c07ebf6c7d45b99793abdcf82',
        'src/equalizer/frame_dfe.h':'357dfe666153e19ff1381208bfde6b26c2d343eb89ee9b040391572138f55f99'}


def once(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)


def patch(d):
    for name,pin in PINS.items():
        assert sha256((d/name).read_bytes()).hexdigest()==pin
    h = d/'src/equalizer/dfe.h'
    s = once(h.read_text(),'namespace m110a {','namespace m110a {\ninline thread_local bool half1025=false;')
    s = once(s,'complex_t filter_output() const {','complex_t filter_output(complex_t* emit=nullptr) const {')
    key = '        return ff_out + fb_out;'
    s = once(s,key,'        if(emit) *emit = half1025 ? ff_out + 0.5f*fb_out : ff_out + fb_out;\n'+key)
    i = s.index('complex_t process_constrained(')
    j = s.index('return output;',i)
    h.write_text(s[:i]+once(s[i:j],'complex_t output = filter_output();',
                             'complex_t emit;\n        complex_t output = filter_output(&emit);')
                 +'return emit;'+s[j+len('return output;'):])
    f = d/'api/modem_rx.cpp'
    key = '            equalized_symbols = apply_dfe_equalization('
    f.write_text(once(f.read_text(),key,'''            struct Scope1025 {
                bool previous = m110a::half1025;
                ~Scope1025(){ m110a::half1025=previous; }
            } scope1025;
            m110a::half1025 = mode_id==ModeId::M150S;
'''+key))


def build(root,d):
    for sub in ('src','api','m110a_rx'):
        shutil.copytree(root/'third_party/m110-modem'/sub,d/sub)
    patch(d)
    exe = d/'trial'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc','-pthread',
                    '-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp','api/modem_rx.cpp',
                    'api/modem_tx.cpp','-o',exe],cwd=d,check=True,timeout=240)
    return exe


def decode(exe,d,truth):
    p = subprocess.run([exe,'--format','cf32','--rate','96000','--offset','10000',
                        '--dial','0','paired.cf32'],cwd=d,capture_output=True,text=True,timeout=90)
    lines = p.stdout.splitlines()
    msgs = [dict(t.split('=',1) for t in s.split() if '=' in t) for s in lines if s.startswith('msg=')]
    data = [bytes.fromhex(s[6:]) for s in lines if s.startswith('  hex=')]
    assert p.returncode==int(not any(m['success']=='1' for m in msgs))
    assert len(msgs)==len(data) and 'preamble(s) found' in p.stderr
    if not msgs:
        return (),b'','M',-1
    m, = msgs
    raw, = data
    fields = tuple(m[k] for k in ('mode','success','eom','start_s','end_s','bytes'))
    assert len(raw)==int(m['bytes'])
    ok = fields[:3]==('150S','1','1')
    label = ('E' if raw==truth else 'W') if ok else 'M'
    bad = sum((a^b).bit_count() for a,b in zip(raw,truth)) if len(raw)==len(truth) else -1
    return fields,raw,label,bad


def screen(root,d,exe):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE==96000 and modem.OFFSET==10000
    gains = []
    for seed,sigma in [(10030101,30000),(10030102,30000),(8080114,30000),
                       *zip(range(10250101,10250105),(28000,30000,32000,30000))]:
        a = SimpleNamespace(seed=seed,sigma=sigma,truth=Random(seed).randbytes(240))
        clean = render(root,d,a.truth,())
        sig = dict(core.signals(clean,a))
        fresh = seed>=10250101
        if fresh:
            x = np.frombuffer(sig['noise'],dtype='<i2').astype(float)
            rms = np.sqrt(np.mean(x[254400:283200]**2))
            z = np.random.default_rng(seed+13000000).normal(0,rms,len(x))
            sig['null'] = np.rint(z).clip(-32768,32767).astype('<i2').tobytes()
        arms = ('intact','pure','noise','null') if fresh else (('noise',) if seed==8080114 else ('intact','noise'))
        for arm in arms:
            iq = iq_bytes(modem,d,sig[arm])
            path = d/'paired.cf32'
            path.write_bytes(iq)
            old,new = [decode(rx,d,a.truth) for rx in (root/'rx',exe)]
            assert path.read_bytes()==iq
            print(seed,arm,sha256(iq).hexdigest()[:16],old[0],new[0],old[2:],new[2:],old[1]==new[1],flush=True)
            pair = old[2]+new[2]
            if arm=='null':
                valid = old[0]==new[0]==()
            else:
                valid = old[0]==new[0] and old[0][:3]==('150S','1','1') and (
                    pair=='WE' or old[1]==new[1])
                if arm!='noise' or seed==8080114:
                    valid &= pair=='EE'
                elif not fresh:
                    valid &= pair=='WE' and old[3]=={10030101:25,10030102:14}[seed]
                elif pair=='WE':
                    gains.append(seed)
            if not valid:
                raise RuntimeError(('STOP',seed,arm))
    print('fresh gains',gains,'preliminary',bool(gains))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        root = Path(sys.argv[1]).resolve()
        screen(root,d,build(root,d))
