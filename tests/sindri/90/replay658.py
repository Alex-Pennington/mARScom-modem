"""Four selected local diagnostics. Never include these in Pi denominators."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from hold655 import pinned_sources
from survey654 import SIDES, observe, require, verified
from terminal657 import release, spans

PHASE = ['full','step-full','ramp-full','dip-full']
CASES = {
    'clean/300L/1': ['full','short','legacy','none-mid','none-late'],
    'noise/150S/2': PHASE,
    'clean/300S/0': PHASE,
    'clean/C12800US/0': ['full','step-full','dip-full'],
}


def run(job, bundle):
    with TemporaryDirectory() as folder:
        base = Path(folder).resolve()
        jobs = pinned_sources(job, base)
        for task, labels in CASES.items():
            seed = jobs[task]
            scratch = base / str(seed)
            scratch.mkdir()
            for name in ('common.py','task.py','verify.py'):
                (scratch/name).write_bytes((base/name).read_bytes())
            with (scratch/'common.py').open('a') as f:
                f.write('\nall_arms = arms\ndef arms(a):\n')
                f.write(f'    return ((k,d) for k,d in all_arms(a) if k in {labels!r})\n')
            subprocess.run([sys.executable,'-IB',scratch/'task.py','--task-id',task,
                            '--seed',str(seed),'--attempt-dir',scratch,'--work-dir',scratch],
                           cwd=bundle.resolve(), check=True, timeout=600)
            record, truth = verified(scratch, task, seed, (scratch/'result.json').read_bytes())
            require(set(truth) == set(labels), 'coverage')
            family = 'C' if '/C' in task else 'A'
            for label, row in record['rows']:
                data = truth[label]
                result = {side: observe(row,data,label,side,family) for side in SIDES}
                if family == 'A':
                    result.update(blocks=release(row,data), early=row['early'],
                                  fallback=row['fallback'], equal=row['blocks_equal'])
                    for side in SIDES:
                        b = bytes.fromhex(row[side][0]['hex'])
                        result[side]['inverse'] = spans(data,b)
                        result[side]['extra_nonzero'] = sum(x != 0 for x in b[len(data):])
                print(json.dumps(dict(task=task, seed=seed, label=label, **result)), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    parser.add_argument('bundle', type=Path)
    args = parser.parse_args()
    run(args.job,args.bundle)
