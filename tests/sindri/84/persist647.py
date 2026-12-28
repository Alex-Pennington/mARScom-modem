"""Frozen PCM pairs for first-block 150L sign persistence."""
from array import array
import json
from pathlib import Path
import random
import sys

from votes646 import STEP, build, cases, require, score

SEEDS = (6470101, 6470102)
NAMES = ('clean', 'negative', 'legacy', 'cut', 'noise', 'early', 'earlyNoise',
         'return33', 'return151', 'return273', 'late', 'late33')


def paired(out, stock, seed):
    for name, wav, data in cases(out, stock, seed):
        if name == 'clean':
            header = wav[:44]
            x = array('h', wav[44:])
            truth = data
        if name in NAMES:
            yield name, wav, data
    for label, start, end in [('early', 1, None), ('return33', 1, 33),
                              ('return151', 1, 151), ('return273', 1, 273),
                              ('late', 6, None), ('late33', 6, 33)]:
        i = STEP + 800 * start + 300
        j = len(x) if end is None else STEP + 800 * end + 300
        y = x[:i] + array('h', (-a for a in x[i:j])) + x[j:]
        yield label, header + y.tobytes(), truth
        if label == 'early':
            rng = random.Random(seed + 1000)
            sigma = 7000 * (8 / 10**(-1.75 / 10))**0.5
            noisy = array('h', (max(-32768, min(32767, round(a + rng.gauss(0, sigma))))
                                for a in y))
            yield 'earlyNoise', header + noisy.tobytes(), truth


if __name__ == '__main__':
    require(sys.byteorder == 'little' and __debug__, 'little endian with assertions')
    src, out, stock = (Path(s).resolve() for s in sys.argv[1:])
    if not out.exists():
        out.mkdir()
        build(src, out, stock)
    for seed in SEEDS:
        for case in paired(out, stock, seed):
            print(json.dumps(score(out, stock, seed, *case)), flush=True)
