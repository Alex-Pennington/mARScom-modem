"""Local only. Keep the #90 sources, jobs, binaries and actual exports untouched."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from survey654 import SIDES, observe, pinned, require, sha256, verified

TASK_SHA = '7b3429997973ae30006d93962aa0234121db51b1f3dd6f2e1f6d8538a84ff81a'
BASE = ['full', 'short', 'none-mid', 'none-late']
# The verifier also needs each modified C cut’s uncut parent to check PCM provenance.
STUDY = [
    ('clean', '1200S', 6550001, BASE + ['legacy']),
    ('clean', 'C3200S', 6550101, BASE + ['step-late', 'ramp-late', 'dip-late',
                                           'step-full', 'ramp-full', 'dip-full']),
    ('fade', 'D12L', 6550201, BASE + ['step-full', 'ramp-full', 'dip-full']),
]


def run(job, bundle):
    bundle = bundle.resolve()
    with TemporaryDirectory() as folder:
        base = Path(folder)
        jobs = pinned_sources(job, base)
        for condition, mode, start, labels in STUDY:
            for seed in (start, start+1):
                task = f'{condition}/{mode}/hold655-{seed}'
                require(task not in jobs and seed not in jobs.values(), 'survey collision')
                require(len(set(labels)) == len(labels), 'duplicate arm')
                scratch = base / str(seed)
                scratch.mkdir()
                # Change only enrollment and arm selection in ephemeral copies.
                for name in ('common.py', 'verify.py', 'task.py'):
                    (scratch / name).write_bytes((base / name).read_bytes())
                with (scratch / 'common.py').open('a') as f:
                    f.write(f'\njobs[{task!r}] = {seed}\n')
                    f.write('all_arms = arms\ndef arms(a):\n')
                    f.write(f'    return ((k,d) for k,d in all_arms(a) if k in {labels!r})\n')
                args = ['--task-id', task, '--seed', str(seed), '--attempt-dir', str(scratch)]
                subprocess.run([sys.executable, '-IB', str(scratch / 'task.py'), *args,
                                '--work-dir', str(scratch)], cwd=bundle, check=True, timeout=900)
                raw = (scratch / 'result.json').read_bytes()
                r, truth = verified(scratch, task, seed, raw)
                require(set(truth) == set(labels), 'incomplete arms')
                family = mode[0] if mode[0] in 'CD' else 'A'
                for side in SIDES:
                    obs = {k: observe(v, truth[k], k, side, family) for k, v in r['rows']}
                    controls_ok = all('accepted_exact' in obs[k]['flags'] and
                                      'wrong' not in obs[k]['flags'] for k in ('full', 'short'))
                    print(json.dumps(dict(task=task, side=side, controls_ok=controls_ok,
                                          observations=obs)), flush=True)


def pinned_sources(job, base):
    # A clean unpacked bundle contains no job.yaml. The task and both helpers
    # are pinned here. Use the manifest alongside the bundle only for enrollment.
    jobs = pinned(job, base)
    raw = (job / 'task.py').read_bytes()
    require(sha256(raw).hexdigest() == TASK_SHA, 'unexpected driver')
    (base / 'task.py').write_bytes(raw)
    return jobs


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    parser.add_argument('bundle', type=Path)
    OPTIONS = parser.parse_args()
    run(OPTIONS.job, OPTIONS.bundle)
