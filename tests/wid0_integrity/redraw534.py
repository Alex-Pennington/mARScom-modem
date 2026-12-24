# SPDX-License-Identifier: GPL-3.0-or-later
"""One new additive noise stream on each of three archived gains, a
previously withheld dual and a single. Fixed payload, gain history, clock,
frequency and passband. A null uses its own fresh noise seed. Exposed
channels test sensitivity only. Do not add draws based on these outcomes.
"""
from contextlib import chdir
from pathlib import Path
import json
from weak534 import ROOT, capture, trial, block
from template533 import chips

SEEDS = (5334201, 5310201, 5331204, 5330304, 5311209)


def prepare():
    folder = Path('redraw534')
    folder.mkdir(mode=0o700, exist_ok=True)
    for name in ['rescue528', 'probe530', 'oracle532', 'suffix532']:
        target = folder/name
        target.mkdir(mode=0o700, exist_ok=True)
        exe = Path(name, 'probe').resolve(strict=True)
        link = target/'probe'
        if not link.exists():
            link.symlink_to(exe)
        assert link.resolve() == exe
    (folder/ROOT).mkdir(mode=0o700, exist_ok=True)
    return folder


def main():
    chips()  # Load the waveform table before changing the working directory.
    folder = prepare()
    for noise, seed in enumerate(SEEDS, 5340701):
        path = (ROOT/str(seed)).resolve()
        t, order, old_noise, digest, [original] = json.loads((path/'receiver').read_text())
        assert old_noise != noise and not original[2] and t[8] != 'null'
        i = original[4]
        before = block(seed, i)[0]
        with chdir(folder):
            capture(t, order, seed, noise)
            p = ROOT/str(seed)
            _, _, _, sha, [stock] = json.loads((p/'receiver').read_text())
            assert sha != digest and (p/'reference').read_bytes() == (path/'reference').read_bytes()
            print(seed, 'new noise', noise, 'index', i, 'old lag/quality', before[[1,5]],
                  'new', block(seed,i)[0][[1,5]] if (p/f'stock.{i}').exists() else None, flush=True)
            trial(seed)
    with chdir(folder):
        capture([5340706,-3,75,20,1,0,450,2550,'null','0'],1,5340706,5340706)
        trial(5340706)


if __name__ == '__main__':
    main()
