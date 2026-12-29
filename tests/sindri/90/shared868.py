"""Compare an identical wrong native claim with playback on the same cut."""
import hashlib
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave

from scipy.io import wavfile

from judge864 import judge
from unmarked850 import load_core, require


def run(root, caller, checker, prior, fresh):
    sys.path.insert(0, str(checker/'tools'))
    import content_check as cc
    seed = 8560102
    truth = Random(seed).randbytes(269)
    rows = [r for path in (fresh, prior) for r in map(json.loads, path.read_text().splitlines())
            if r['seed'] == seed and r['shift'] == 180960]
    core = load_core(root)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'input').write_bytes(truth)
        subprocess.run([caller/'tx', '--mode', '300S', '--lead', '0.5', '--tail', '1.0',
                        'input', 'tx.wav'], cwd=work, env={'TEST_UNMARKED_847': '1'},
                       capture_output=True, check=True)
        with wave.open(str(work/'tx.wav'), 'rb') as f:
            params = f.getparams()
            clean = f.readframes(f.getnframes())
        signals = dict(core.signals(clean, SimpleNamespace(seed=seed, sigma=9000, shift=180960)))
        for label, r in zip(('full', 'step', 'dip'), rows, strict=True):
            pcm = signals[label]
            require(label == r['label'] and hashlib.sha256(pcm).hexdigest() == r['pcm'], 'PCM')
            with wave.open(str(work/'rx.wav'), 'wb') as f:
                f.setparams(params)
                f.writeframes(pcm)
            payload = bytes.fromhex(r['paths']['stream'])
            require(payload.hex() == r['paths']['whole'], 'paired bytes')
            errors = sum((x ^ y).bit_count() for x, y in zip(payload, truth+b'\0', strict=True))
            require(errors == (38 if label == 'step' else 0), 'corruption')
            print(label, errors, flush=True)
            judge(checker, work, payload)
            sr, x = wavfile.read(work/'rx.wav')
            require(sr == 48000 and x.tobytes() == pcm, 'cut')
            rec = dict(mode='300S', start_s=None, offset_hz=0.)
            cache = {}
            result = cc.content_check({'bin-dir': str(checker)}, x, rec, payload, 0.,
                                      len(x)/sr, cache=cache, sr=sr, work_dir=work)
            code, failure, messages = next(iter(cache.values()))
            require(code == 0 and not failure and len(messages) == 1, 'playback')
            m = messages[0]
            match = m['bytes'] == len(payload) and m['sha'] == hashlib.sha256(payload).hexdigest()[:12]
            print('application', match, result['verdict'], result.get('why'),
                  result.get('verified_bytes'), cc.burst_result(True, result)[0], flush=True)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
