# SPDX-License-Identifier: GPL-3.0-or-later
"""Position of changed payload words among exact discordances in verified #39."""
from collections import Counter
from pathlib import Path
import json
import sys

from final605 import checked
from flat_receipts import image, MANIFEST
from pool_worker import design, score


def position(row):
    _, truth, (s, p) = row
    checked(s[3] == p[3] == 4*len(truth) and
            len(s[-1]) == len(p[-1]) == len(truth), 'unaligned')
    a, b = bytes.fromhex(s[-1]), bytes.fromhex(p[-1])
    indices = {i//5 for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y}
    checked(indices and len(a) > 5, 'missing difference or short input')
    if len(indices) > 1:
        return 'multiple'
    i, = indices
    if i == 0:
        return 'first'
    return 'last' if i == (len(a)-1)//5 else 'interior'


def study(root):
    files = image(root, MANIFEST)
    seen = set()
    for arch, lane in [('aarch64', 'arm64'), ('x86_64', 'x86_64')]:
        inputs = design(arch)
        c = Counter()
        for i in range(648):
            task = f'batch-{i:04d}'
            name, platform, batch = json.loads(files[f'39-{lane}/results/{task}.json'])
            checked((name, platform) == (task, arch) and len(batch) == 16, 'task mismatch')
            for k, row in enumerate(batch):
                t = row[0]
                checked(t == inputs[i*16+k] and t[8] == 'dual', 'case mismatch')
                if 4900000 <= t[0] < 4900016:
                    continue
                checked(t[0] not in seen, 'duplicate')
                seen.add(t[0])
                base, _, locked = score(row)
                if (base == 'E') != (locked == 'E'):
                    checked({base, locked} == {'E', 'W'}, 'changed endpoint')
                    c[base+locked, position(row)] += 1
        print(arch, c)
    checked(len(seen) == 20720, 'coverage')


if __name__ == '__main__':
    study(Path(sys.argv[1]))
