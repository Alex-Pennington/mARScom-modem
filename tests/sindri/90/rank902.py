"""Record native rank, frozen selection and lag flags for the new wrong bit."""
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from distance899 import build, instrument, local, observer
from paths886 import scale_channel

TARGET = 1079
CASE, CONTROL = 9010104, 9020101


def capture(ns, exe):
    observe = observer(ns, exe)
    compare = ns['compare']
    records = []

    def logged(pcm, raw, soft, clean, variant):
        row = compare(pcm, raw, soft, clean, variant)
        records.append((raw, soft, row))
        return row

    ns['compare'] = logged

    def read(a, pcm):
        obs, trace = observe(a, pcm)
        (raw, soft, row), = records
        records.clear()
        _, _, _, clean, bad, test, changed = obs
        assert clean or (test == -1 and not changed)
        after = bytearray(raw)
        if changed:
            assert clean and 0 <= test < 1920
            after[test//8] ^= 1 << (test%8)
        assert ns['digest'](after) == row['selected']
        errors = [j for j in range(1920) if (after[j//8]^a.truth[j//8]) & (1 << (j%8))]
        return raw, soft, trace, clean, bad, test, errors

    return read


def run(bundle, exe):
    with local(bundle) as (a, ns):
        read = capture(ns, exe)
        for a.seed in (CASE, CONTROL):
            a.truth = Random(a.seed).randbytes(240)
            x = ns['render'](a.truth)
            for sigma in (0, 855, 810):
                for arm in (ns['arms'] if sigma else ['intact']):
                    pcm = scale_channel(ns, sigma)(x, arm) if sigma else x
                    _, soft, trace, clean, bad, test, errors = read(a, pcm)
                    order = sorted(range(1920), key=lambda j: (abs(soft[j]), j))
                    pair = [trace[TARGET//6-k] for k in (22, 12)]
                    assert not any(f for _, f, _ in pair)
                    flags = ''.join(str(v) for _, _, v in pair)
                    print(a.seed, sigma, arm, clean, bad, flags, order.index(TARGET)+1,
                          abs(soft[TARGET]), test, errors, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument))
