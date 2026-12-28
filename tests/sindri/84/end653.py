"""I16. Controlled 1200S terminal evidence at the #31 study pin."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys

import numpy as np

import cut637 as c

SEEDS = (6530101, 6530102)
CUT = 24000 + 28800 + 180 * 8 * 40


def legacy(src, out):
    s = src/'third_party/m110-modem'
    tx = (s/'test/tx/modem_tx_wav.cpp').read_text()
    d = out/'legacy'
    d.mkdir()
    (d/'tx.cpp').write_text(c.patch(tx, '    cfg.mode = m->second;',
                                    '    cfg.mode = m->second; cfg.include_eom = false;'))
    subprocess.run(['g++', '-O2', '-pthread', '-std=c++17', '-I'+str(s), '-I'+str(s/'src'),
                    d/'tx.cpp', out/'modem_tx.o', '-o', d/'tx'], check=True)


def inputs(out, seed):
    data = random.Random(seed).randbytes(360)
    c.verify_message(data)
    c.verify_message(data[:180])
    full = c.tx(out, '1200S', data, out/f'{seed}.wav')
    cut = full[:2*CUT] + bytes(len(full)-2*CUT)
    assert cut != full
    yield 'cut', cut, data
    yield 'short', c.tx(out, '1200S', data[:180], out/f'{seed}-short.wav'), data[:180]
    yield 'legacy', c.tx(out/'legacy', '1200S', data[:180], out/f'{seed}-legacy.wav'), data[:180]
    yield 'full', full, data
    x = np.frombuffer(full, '<i2')
    noise = np.random.default_rng(seed+1000).normal(0, 7000*np.sqrt(8), len(x))
    yield 'noise', np.clip(np.rint(x+noise), -32768, 32767).astype('<i2').tobytes(), data
    if seed == SEEDS[-1]:
        yield 'silence', bytes(len(full)), b''


def run(src, out):
    assert __debug__ and sys.byteorder == 'little'
    assert subprocess.check_output(['git', '-C', src, 'rev-parse', 'HEAD'], text=True).strip() == c.PIN
    subprocess.run(['git','-C',src,'diff','--exit-code','HEAD','--quiet'], check=True)
    os.environ['OPENBLAS_NUM_THREADS'] = '1'
    sys.path.insert(0, str(src/'conformance'))
    import runner_lib as R
    import stream_rx as S
    L = S._live('live_110a')
    if not out.exists():
        out.mkdir()
        c.build(src, out)
    legacy(src, out)
    with (out/'results.jsonl').open('x') as f:
        for seed in SEEDS:
            for arm, pcm, data in inputs(out, seed):
                d = out/f'{seed}-{arm}'
                d.mkdir()
                wav = d/'input.wav'
                c.wav_write(wav, pcm)
                mf = c.mf(out, d, wav, R)
                trace = c.ml(out, d/'trace', pcm, S, L, 'trace')
                native = c.ml(out, d/'native', pcm, S, L, 'observed')
                same = c.identity(trace) == c.identity(native)
                row = dict(seed=seed, arm=arm, pcm=c.digest(pcm), payload=c.digest(data),
                           mf=mf, trace=trace, ml=native, same=same)
                print(json.dumps(row), file=f, flush=True)
                print(seed, arm, same, c.score(native, data), trace['ends'], flush=True)
                assert same


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
