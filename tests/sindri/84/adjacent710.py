"""Paired attribution of 709 rival costs. Intact comparisons are diagnostic only."""
from pathlib import Path
import sys
import numpy as np
from fit709 import code, indices, rotations, supports, costs


def values(d):
    x = np.fromfile(d/'eq.stream', dtype='<c8', count=11520)
    return x*np.tile(rotations(), 72)


def gap(z, sign):
    m = z.real.mean(axis=1)*sign
    def cost(v):
        return np.minimum.reduce([(v-c)**2 for c in (1., -.68, .16)])
    return (cost(-m)-cost(m)).sum()


def compare(d, intact, rival, ix, near):
    # Score first. Neither the mask nor the intact samples enter winner selection.
    data = (d/'plain.stream.bin').read_bytes()
    winner, best = costs(d/'eq.stream', data, supports())[-1]
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder='little')
    sign = (1-2*np.fromiter(code(bits[:686]), dtype=int))[supports()[rival]]
    actual = values(d)[ix]
    ref = values(intact)[ix]
    diff = abs(actual-ref)**2
    error = [np.sqrt(diff[g].mean()) for g in (near, ~near)]
    # Both hybrids keep the observed re-encoding. Do not rerun a decoder.
    full = gap(actual, sign)
    if winner == rival:
        assert abs(full-best) < 1e-10
    restore_near = gap(np.where(near, ref, actual), sign)
    restore_far = gap(np.where(near, actual, ref), sign)
    return winner, *error, full, restore_near, restore_far


def audit(roots):
    mapping = indices()[supports()]
    for root, study in zip(roots, (706, 707, 708), strict=True):
        for j, (bit, rival) in enumerate(((2, 635), (102, 185))):
            tx = root/str(study*10000+101+j)/'0'
            ix = mapping[rival]
            if study == 706:
                cases = [(6, f'{s}_{g}', '0_100') for s in (-3, 3) for g in (-125, -100, 0)]
            elif study == 707:
                cases = [(6, f'{g}_{db}', f'1_{db}') for db in (0, 24, 18) for g in (-1.25, 0)]
            else:
                cases = [(n, f'{n}_{g}', '0_1') for n in (7, 10) for g in (-1, 0)]
            for n, case, intact in cases:
                targets = mapping[bit, :n].ravel()
                distance = abs(ix[:, :, None]-targets).min(axis=2)
                assert distance.min() == 1
                near = distance == 1
                counts = (abs(mapping[..., None]-targets).min(axis=3) == 1).sum(axis=(1, 2))
                rank = 1+np.count_nonzero(counts > near.sum())
                winner, *metrics = compare(tx/case, tx/intact, rival, ix, near)
                print(study, bit, rival, case, near.sum(), rank, winner,
                      *[f'{v:.6f}' for v in metrics])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(map(Path, sys.argv[1:]))
