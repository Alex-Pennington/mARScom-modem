"""Trace supplied and playback claims on the locally reconstructed fresh/0 overrun."""
import base64
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from scipy.io import wavfile

from unmarked850 import load_core, require


def inputs(root, index=0, sigma=900):
    core = load_core(root)
    capture = json.loads((root/'fresh'/str(index)/'result.json').read_text())
    seed = capture['seed']
    truth = Random(seed).randbytes(240)[:239]
    require(seed == 7970101+index and sha256(truth).hexdigest() == capture['truth'], 'truth')
    a = SimpleNamespace(seed=seed, sigma=sigma, shift=181440)
    for (label, pcm), row in zip(core.signals(base64.b64decode(capture['clean']), a),
                                  capture['rows'], strict=True):
        require(row['label'] == label and sha256(pcm).hexdigest() == row['pcm'], 'signal')
        yield label, np.frombuffer(pcm, dtype='<i2'), row, truth


def direct(checker, x, claim):
    with TemporaryDirectory() as temp:
        work = Path(temp)
        wavfile.write(work/'input.wav', 48000, x)
        (work/'bytes').write_bytes(claim)
        cmd = [sys.executable, '-I', checker/'reencode_check.py', 'input.wav',
               '--tx', checker/'modem_tx_wav', '--rx', checker/'m110a_rx',
               '--bytes', 'bytes', '--work', work, '--require-rx-success']
        lines = subprocess.run(cmd, cwd=work, check=True, capture_output=True,
                               text=True, timeout=120).stdout.splitlines()
        headers = [l for l in lines if l.startswith('input.wav:')]
        require(len(headers) == 1 and '300S' in headers[0] and
                f'bytes={len(claim)} sha256 {sha256(claim).hexdigest()[:12]}' in headers[0], 'direct')
        rows = [l.strip() for l in lines if 'window check:' in l]
        print('direct rows', len(rows), 'tail lines', sum('tail check' in l for l in lines),
              'exceptions', [l for l in rows if 'verdict real' not in l], flush=True)


def run(root, checker):
    sys.path.insert(0, str(checker/'tools'))
    import content_check as cc
    for label, x, row, truth in inputs(root):
        if label == 'ramp':
            continue
        cache = {}
        for key in ('stream', 'whole'):
            claim = bytes.fromhex(row['paths'][key])
            eom = int(row['header'][key+'_eom'])
            require(row['header'][key+'_ok'] == '1' and eom == int(label != 'step'), 'verdict')
            errors = sum((x^y).bit_count() for x,y in zip(claim[:239],truth,strict=True))
            require((len(claim), errors) == ((270,58) if label == 'step' else (239,0)), 'bytes')
            rec = dict(mode='300S', eom=eom, offset_hz=0., start_s=None)
            result = cc.content_check({'bin-dir': str(checker), 'require-pass-reports': True},
                                      x, rec, claim, 0., len(x)/48000, sr=48000, cache=cache)
            code, failure, messages = next(iter(cache.values()))
            require(code == 0 and not failure and len(messages) == 1, 'playback')
            m = messages[0]
            match = len(claim) == m['bytes'] and sha256(claim).hexdigest()[:12] == m['sha']
            print(label, key, 'playback', m['bytes'], match, len(m['window']), m.get('tail'),
                  result['verdict'], result.get('why'), result.get('verified_bytes'),
                  cc.burst_result(True, result)[0], flush=True)
            if key == 'stream' or label == 'step':
                direct(checker, x, claim)
        if label == 'step':
            print('step supplied truth', flush=True)
            direct(checker, x, truth)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
