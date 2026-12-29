"""Trace native quality flags for fresh/13 with no changes to selection."""
import json
from pathlib import Path
from random import Random
import subprocess
import sys

from noise774 import local


def observe(ns, pcm, bits=1920):
    events = []
    run = ns['run']

    def logged(tool, *args, **kwargs):
        proc = run(tool, *args, **kwargs)
        if tool == 'appc_rx':
            burst, = [json.loads(s) for s in proc.stdout.splitlines()
                      if s.startswith(b'{"type":"burst"')]
            events.append(tuple(burst[key] for key in
                                ('block_snr_db', 'block_erased', 'probe_sign_errors', 'probes')))
        return proc

    ns['run'] = logged
    try:
        obs = ns['observe'](pcm, bits)
    finally:
        ns['run'] = run
    assert len(events) == 2 and events[0] == events[1]
    return obs, events[0]


def run(bundle):
    with local(bundle) as (a, ns):
        a.seed = 7700114
        a.truth = Random(a.seed).randbytes(240)
        short = a.truth[:120]
        (control, _, ok, _), quality = observe(ns, ns['render'](short), 960)
        assert control == short and ok
        print('control', quality)
        source = ns['render'](a.truth)
        rows = {}
        for arm in ns['arms']:
            pcm = ns['channel'](source, arm)
            obs, quality = observe(ns, pcm)
            row = rows[arm] = ns['compare'](pcm, *obs)
            raw, soft, clean, variant = obs
            ranked = sorted(range(1920), key=lambda j: (abs(soft[j]), j))
            print(arm, quality, variant, clean, row['errors'], ranked[:3],
                  ranked.index(1252)+1, abs(soft[1252]), row['test'])
            assert not clean and row['errors'] == [1252]
            assert row['test'] == -1 and row['selected'] == row['whole']
        digest = ns['digest']
        doc = dict(task='fresh/13', seed=a.seed, short=digest(control),
                   source=digest(source), truth=digest(a.truth), rows=rows)
        Path('result.json').write_text(json.dumps(doc, allow_nan=False))
        subprocess.run([sys.executable, '-I', bundle/'verify.py', '--task-id', doc['task'],
                        '--seed', str(a.seed), '--attempt-dir', '.', '--exit', '0'],
                       check=True, timeout=90)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
