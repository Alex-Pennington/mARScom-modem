# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only adapter for the December 29 four-lane export. Private use only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from bridge726 import PINS, diagnose, frozen, require
import report

MANIFEST = '6c34bbf8563298bd101faec8581374383ae418ae47b0e7bd37cc303944478929'
EARLY = {
    'aarch64': ('1797931089092116697-a428b7824044',
                '28dbf35d4995040bec7edb7699eb03f64640e8cd4815b7d57bb34e70d6bb2e04'),
    'x86_64': ('1797933924071441297-f0e536f32359',
               '5290f2877aa8e1ee3afc73ff30649fab12d37ec802b895304b3d8b66a1fffbf3'),
}


def lanes():
    for arch, suffix in [('aarch64', 'arm64'), ('x86_64', 'x86_64')]:
        yield '39-'+suffix, PINS[arch], {task for task, _ in frozen.roster(arch)}
        yield '34-'+suffix, EARLY[arch], {'smoke'} | {'seed-'+str(i) for i in report.SEEDS}


def image(root, pin):
    """Never use paths from a manifest to open files or execute supplied code."""
    require(root.is_dir() and not root.is_symlink(), 'expected directory')
    file = root/'MANIFEST.sha256'
    require(file.is_file() and not file.is_symlink(), 'expected manifest')
    data = file.read_bytes()
    require(sha256(data).hexdigest() == pin, 'manifest pin')
    hashes = {}
    for line in data.decode().splitlines():
        m = re.fullmatch(r'([a-f0-9]{64}) [ *](?:\./)?(.+)', line)
        require(m and m[2] not in hashes, 'manifest syntax or duplicate')
        hashes[m[2]] = m[1]
    files = {}
    for path in root.rglob('*'):
        require(not path.is_symlink(), 'link')
        if path == file or path.is_dir():
            continue
        name = path.relative_to(root).as_posix()
        require(path.is_file() and name in hashes, 'unlisted or irregular file')
        data = path.read_bytes()
        require(sha256(data).hexdigest() == hashes.pop(name), 'file digest')
        files[name] = data
    require(not hashes, 'missing file')
    return files


def stage(files, spec, dest):
    counts = {}
    for lane, (request, digest), tasks in spec:
        prefix = lane+'/results/'
        require({p for p in files if p.startswith(prefix)} ==
                {prefix+t+'.json' for t in tasks}, 'roster')
        require(json.loads(files[lane+'/lineage.json']), 'empty lineage')
        lines = []
        for task in sorted(tasks):
            data = files[prefix+task+'.json']
            lines.append(task+' '+sha256(data).hexdigest())
            folder = dest/lane/task
            folder.mkdir(parents=True)
            (folder/'result.json').write_bytes(data)
        index = ('\n'.join(lines)+'\n').encode()
        require(index == files[lane+'/DIGEST-LINES.txt'], 'digest lines')
        require(sha256(index).hexdigest() == digest, 'export pin')
        counts[request] = len(lines)
    return counts


def early(dest):
    smoke, groups = [], []
    for arch, name in [('aarch64', '34-arm64'), ('x86_64', '34-x86_64')]:
        lane = dest/name
        row, = json.loads((lane/'smoke/result.json').read_bytes())
        require(row.pop('arch') == arch and row['task'] == 'smoke' and row['seed'] == 4540999
                and row['guard'] == 'exact' and all(row[k]['status'] == 'exact' and
                row[k]['end'] == 432 for k in ('f4', 'f2')), 'smoke')
        smoke.append(row)
        groups.append(report.records(lane, arch))
    require(smoke[0] == smoke[1] and groups[0] == groups[1] and len(groups[0]) == 384,
            'earlier study disagreement')
    return report.summary(groups[0])


def inspect(root, reviewed=False):
    with TemporaryDirectory(prefix='wid0-private-') as temp:
        dest = Path(temp)
        counts = stage(image(root, MANIFEST), lanes(), dest)
        result = dict(byte_checks=counts, lineage_reviewed_by_caller=reviewed)
        if reviewed:
            result['endpoint'] = diagnose(dest/'39-arm64', dest/'39-x86_64')
            result['earlier'] = early(dest)
        return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--lineage-reviewed', action='store_true',
                        help='only after independent review of every task and request')
    args = parser.parse_args()
    try:
        answer = inspect(args.root, args.lineage_reviewed)
    except Exception as exc:
        raise SystemExit('No report. Inspect private layout and evidence ('+
                         type(exc).__name__+').') from None
    print(json.dumps(answer, sort_keys=True, indent=2))
