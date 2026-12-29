"""Isolate zero padding after conversion, keeping the entire active I/Q identical."""
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave


def sources(root, d, seed=8080114):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
    (d/'in').write_bytes(a.truth)
    subprocess.run([root/'tx', '--mode', '150S', '--lead', '0.5', '--tail', '1.0',
                    'in', 'tx.wav'], cwd=d, check=True, capture_output=True, timeout=60)
    with wave.open(str(d/'tx.wav'), 'rb') as f:
        assert (f.getnchannels(), f.getframerate(), f.getsampwidth()) == (1,48000,2)
        clean = f.readframes(f.getnframes())
    for kind, pcm in core.signals(clean, a):
        if kind == 'pure':
            continue
        print(kind, core.sha(pcm), flush=True)
        with wave.open(str(d/'input.wav'), 'wb') as f:
            f.setparams((1,2,48000,0,'NONE','NONE'))
            f.writeframes(pcm)
        modem.to_iq(str(d/'input.wav'), str(d/'base.cf32'))
        yield kind, a.truth, (d/'base.cf32').read_bytes()


def decode(rx, d, iq, truth, **kwargs):
    (d/'sample.cf32').write_bytes(iq)
    p = subprocess.run([rx, '--format', 'cf32', '--rate', '96000', '--offset',
                        '10000', '--dial', '0', 'sample.cf32'], cwd=d, timeout=90,
                       capture_output=True, text=True, **kwargs)
    msg, = (s for s in p.stdout.splitlines() if s.startswith('msg='))
    fields = dict(item.split('=', 1) for item in msg.split() if '=' in item)
    raw, = (bytes.fromhex(s[6:]) for s in p.stdout.splitlines() if s.startswith('  hex='))
    errors = [j for j in range(1920) if (raw[j//8]^truth[j//8]) & (128 >> (j%8))]
    assert p.returncode == 0 and fields['success'] == fields['eom'] == '1'
    assert fields['mode'] == '150S' and len(raw) == len(truth) == 240
    return fields, raw, errors, p.stderr


def run(root, d):
    silence = bytes(3*96000*8)
    for kind, truth, iq in sources(root, d):
        for tail in (0, 1):
            pair = []
            for lead in (0, 1):
                f, raw, bad, _ = decode(root/'rx', d, silence*lead+iq+silence*tail, truth)
                window = tuple(round(float(f[key])*1000)-3000*lead for key in ('start_s','end_s'))
                print(kind, lead, tail, window, f['snr_db'], f['quality_db'],
                      f['block_quality_min_db'], bad, flush=True)
                pair.append((window,raw))
            assert pair[0] == pair[1]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp))
