"""Compare playback block counts with known, exact unmarked transmit spans."""
import hashlib
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

from scipy.io import wavfile


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def measure(tx, checker, mode, seed, blocks, marked=False, data=None):
    import content_check as cc
    import reencode_check as rc
    bits = int(mode[:-1])*6//10
    span, rem = divmod(blocks*bits, 8)
    require(mode.endswith('S') and (rem == 0 or (marked and data is not None)), 'whole-byte span')
    if data is None:
        data = Random(seed).randbytes(span-1)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'input').write_bytes(data)
        subprocess.run([tx, '--mode', mode, '--lead', '0.5', '--tail', '1.0', 'input', 'tx.wav'],
                       env={} if marked else {'TEST_UNMARKED_847': '1'}, cwd=work,
                       capture_output=True, check=True)
        sr, x = wavfile.read(work/'tx.wav')
        require(sr == 48000 and x.dtype.name == 'int16', 'wave')
        samples = len(x) - 72000
        print(seed, mode, 'intended', len(data), 'signal samples', samples, flush=True)
        decoded, _ = rc.decode(str(checker/'m110a_rx'), x.astype(float)/32768., sr, 0.,
                               tmp, require_success=True)
        (kv, payload), = rc.messages(decoded)
        expected = data if marked else data.ljust(span, b'\0')
        print('received', len(payload), 'success', kv['success'], 'eom', kv['eom'],
              'exact', payload == expected, flush=True)
        require(kv['mode'] == mode and kv['success'] == '1' and int(kv['eom']) == int(marked)
                and payload == expected, 'control drift')
        conf = {'bin-dir': str(checker), 'require-pass-reports': True}
        cache = {}
        rec = dict(mode=mode, start_s=None, offset_hz=0., eom=int(marked))
        result = cc.content_check(conf, x, rec, payload, 0., len(x)/sr, sr=sr,
                                  cache=cache, work_dir=tmp)
        code, failure, messages = next(iter(cache.values()))
        print('playback', code, failure, 'messages', len(messages), flush=True)
        require(not failure and code == 0, 'process')
        m, = messages
        require(m['sha'] == hashlib.sha256(payload).hexdigest()[:12] and
                m['bytes'] == len(payload) and m['mode'] == mode, 'playback fingerprint')
        print('rows', len(m['blocks']), 'windows', len(m['window']), 'garbled', m['garbled'],
              'tail', m.get('tail'), 'last', m['blocks'][-2:],
              'exceptions', [(i,v) for i,v in m['window'].items() if v != 'real'])
        print('decision', result['verdict'], result.get('why'),
              'checked', result.get('checked_bytes'), 'verified', result.get('verified_bytes'),
              'burst', cc.burst_result(True, result)[0], flush=True)
        return m, result


def setup():
    tx, checker = (Path(x).resolve() for x in sys.argv[1:])
    sys.path[:0] = [str(checker/'tools'), str(checker)]
    return tx, checker


if __name__ == '__main__':
    tx, checker = setup()
    for seed, mode in enumerate(('300S', '600S'), 8690101):
        measure(tx, checker, mode, seed, 44)
