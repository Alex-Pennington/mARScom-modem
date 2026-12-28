"""Offline only. Score six local serial controls, never as Pi receipts."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from survey654 import SIDES, observe, parse, pinned, require, verified

TASKS = [f'{cell}/{i}' for cell in ('clean/1200S', 'fade/75L', 'marked/150L')
         for i in range(2)]


def spans(data, actual):
    """Maximal runs of complemented bytes in the overlap, half-open and zero based."""
    runs = []
    for i, (a, b) in enumerate(zip(data, actual)):
        if a ^ b == 255:
            if runs and runs[-1][1] == i:
                runs[-1][1] += 1
            else:
                runs.append([i, i + 1])
    return runs


def release(row, data):
    offset = 0
    blocks = []
    for i, block in enumerate(row['blocks']):
        actual = bytes.fromhex(block['hex'])
        end = offset + len(actual)
        expected = data[offset:end]
        blocks.append(dict(offset=offset, end=end, before_finish=i < row['early'],
                           passed=block['pass'] == '1', last=block['last'] == '1',
                           eom=block['eom'] == '1', wrong=actual != expected,
                           inverse=[[offset+a, offset+b] for a, b in spans(expected, actual)]))
        offset = end
    return blocks


def audit(job, files):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        jobs = pinned(job, tmp)
        found = {}
        for path in files:
            raw = path.read_bytes()
            task = parse(raw)['task']
            require(task in TASKS and task not in found, 'unexpected or duplicate task')
            r, truth = verified(tmp, task, jobs[task], raw)
            output = {}
            for arm, row in r['rows']:
                data = truth[arm]
                result = dict(blocks=release(row, data), fallback=row['fallback'],
                              paths_same=row['whole'][0]['hex'] == row['stream'][0]['hex'],
                              blocks_equal=row['blocks_equal'], expected=len(data))
                for side in SIDES:
                    obs = observe(row, data, arm, side, 'A')
                    e, = obs['events']
                    b = bytes.fromhex(row[side][0]['hex'])
                    result[side] = dict(e, flags=obs['flags'], inverse=spans(data, b),
                                        extra=max(0, len(b)-len(data)),
                                        extra_nonzero=sum(v != 0 for v in b[len(data):]))
                output[arm] = result
            require(set(output) == set(truth) and len(output) == 14, 'arm coverage')
            found[task] = output
        require(set(found) == set(TASKS), 'incomplete local set')
        return found


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    parser.add_argument('files', type=Path, nargs=6)
    args = parser.parse_args()
    print(json.dumps(audit(args.job, args.files), sort_keys=True))
