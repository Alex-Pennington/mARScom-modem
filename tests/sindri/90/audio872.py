"""Compare playback with both native APIs on its own full 48 kHz audio dump."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

from end871 import inputs, require


def compare(data, truth, passed, marker):
    errors = sum((x^y).bit_count() for x, y in zip(data, truth))
    return (int(passed), int(marker), len(data), errors, data == truth)


def caller(rx, y, truth, outputs=None):
    with TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'input').write_bytes(truth)
        y.astype('<f4').tofile(p/'rx.f32')
        done = subprocess.run([rx, '--expect', 'input', '--chunk', '480', '--dump', 'out',
                               'rx.f32'], cwd=p, capture_output=True, text=True, timeout=90)
        require(done.returncode in (0,1), 'caller')
        h = dict(re.findall(r'(\w+)=(\S+)', ' '.join(l for l in done.stdout.splitlines()
                                                    if l.startswith(('file=', 'seq_w=')))))
        require(abs(float(h['input_s']) - len(y)/48000) < .00051 and h['blocks_same'] == '1', 'frames')
        paths = {}
        for key in ('stream', 'whole'):
            data = (p/f'out.{key}.bin').read_bytes()
            if outputs is not None:
                outputs[key] = data
            paths[key] = compare(data, truth, h[key+'_ok'], h['seq_'+key[0]])
        return paths


def playback(checker, x, sr=48000):
    import reencode_check as rc
    with TemporaryDirectory() as tmp:
        try:
            out, y = rc.decode(str(checker/'m110a_rx'), x.astype(float)/32768., sr,
                               0., tmp, dump=True, require_success=True)
        except subprocess.CalledProcessError as exc:
            # Keep failed playback distinct. Its audio can still be inspected.
            if exc.returncode != 1:
                raise
            out = exc.stdout
            y = np.fromfile(Path(tmp)/'rx48k.f32', '<f4').astype(float)
            require(all(kv['success'] == '0' for kv, _ in rc.messages(out)), 'exit mismatch')
            print('playback exit 1, no success credit', flush=True)
        (kv, data), = rc.messages(out)
        require(kv['mode'] == '300S' and len(y) and np.isfinite(y).all(), 'dump')
        return kv, data, y


def cases(root):
    for i, sigma in [(0,900), (13,9000)]:
        for label, x, row, truth in inputs(root, i, sigma):
            if label == 'step' or (not i and label in ('full','dip')):
                yield i, label, x, row, truth


def run(root, caller_root, checker):
    sys.path.insert(0, str(checker))
    for i, label, x, row, truth in cases(root):
        kv, data, y = playback(checker, x)
        print(i, label, 'samples', len(x), len(y), 'peak', round(max(abs(y)), 4),
              'playback', compare(data,truth,kv['success'],kv['eom']), flush=True)
        print('source', {k:compare(bytes.fromhex(row['paths'][k]), truth,
                                    row['header'][k+'_ok'], row['header'][k+'_eom'])
                         for k in ('stream','whole')})
        print('dump', caller(caller_root/'rx', y, truth), flush=True)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
