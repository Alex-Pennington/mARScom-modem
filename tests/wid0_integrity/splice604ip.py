# SPDX-License-Identifier: GPL-3.0-or-later
"""One view switch after demapping. Only use paired paths from the original observer."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from interval604io import closed, depth, endpoints, gap, paired, signs


def masks():
    # Deinterleaved slot n reads transmitted bit 11*n mod 80.
    digit = (11*np.arange(80) % 80)//2
    early = digit < np.arange(1, 40)[:, None]
    return np.vstack((early, ~early))


def score_path(truth, delta, a, b, choices):
    """Prove losses with one strict rival. Check every survivor on the full trellis."""
    a, b = endpoints(a, b)
    if choices.shape[1:] != (80,) or choices.dtype != bool:
        raise ValueError('invalid masks')
    rows = np.where(choices, np.asarray(a, float), np.asarray(b, float))
    rival = (rows @ delta.T).argmax(axis=1)
    ref = signs([truth])[0]
    results = []
    for flags, k in zip(choices, rival, strict=True):
        values = [u if take else v for take, u, v in zip(flags, a, b)]
        if gap(delta[k], values) > 0:
            results.append('excluded')
            continue
        best, winner, ties = closed(values)
        value = gap(ref, values)
        if best < value or (winner == truth and best != value):
            raise ValueError('invalid maximum')
        if best > value:
            results.append('other')
        elif ties > 1:
            results.append('tied')
        elif truth == winner:
            results.append('unique')
        else:
            raise ValueError('inconsistent unique winner')
    return results


HITS = [(19, 21, 23), (19, 21, 24), (41, 24, 1), (41, 24, 2), (50, 5, 24)]


def validate(exe, results, truth, raw, full):
    if results.shape != (1536, 78):
        raise ValueError('incomplete path by cut matrix')
    hits = np.argwhere(results == 'unique')
    if (np.count_nonzero(results == 'excluded') != 119791 or
            np.count_nonzero(results == 'other') != 12 or
            any(k < 39 for i, k in hits) or
            [(i//24, i%24+1, k-38) for i, k in hits] != HITS):
        raise ValueError('different switch results')
    # Confirm using the separate suffix-bound trellis on original binary64 inputs.
    rows = masks()
    cases = [(truth, truth, np.where(rows[k], raw[i], full[i])) for i, k in hits]
    if depth.rank(exe, cases) != [(0, 1)]*len(hits):
        raise ValueError('unconfirmed winner')
    print('Unique compensated-prefix wins (state, rank, cut)', HITS)


def report(exe, seed, out, log):
    choices = masks()
    for word, truth, pool, delta, cwin, full, rwin, raw in paired(seed, out, log):
        if (seed, word) != (40126412, 8):
            i = next(i for i, (u, v) in enumerate(zip(rwin, cwin)) if u == v == truth)
            outcomes = []
            a, b = endpoints(raw[i], full[i])
            for row in choices[[19, 58]]:
                _, winner, ties = closed([u if take else v for take, u, v in zip(row, a, b)])
                outcomes.append(((truth ^ winner).bit_count(), ties))
            if outcomes != [(0, 1), (0, 1)]:
                raise ValueError('control changed')
            print('Controls', seed, word, outcomes)
            continue
        if rwin[41*24+23] != truth:
            raise ValueError('raw anchor drift')
        results = np.array([score_path(truth, delta, a, b, choices)
                            for a, b in zip(raw, full, strict=True)])
        validate(exe, results, truth, raw, full)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        depth.build(root/'trace')
        depth.compile_audit(root/'ranks')
        seen = {}
        for args in depth.ib.inputs():
            seed = int(args[0])
            if seed in depth.SEEDS:
                if seed in seen:
                    raise ValueError('duplicate input')
                out, log, seen[seed] = depth.ib.hy.paired(root/'trace', args, root/'wave')
                report(root/'ranks', seed, out, log)
        if set(seen) != set(depth.SEEDS) or len(set(seen.values())) != len(seen):
            raise ValueError('incomplete or repeated signals')
