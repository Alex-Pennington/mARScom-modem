# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribute each direct-only gate decision after zero527, using private captures."""
import numpy as np
from zero527 import audit525, work, read, passes, projected_list, profile
from audit525 import bits, count


def examine(seed, index):
    z = read(seed, index)
    first, second = passes(z)
    extra, _ = projected_list(z)
    words = np.union1d(first, second)
    score = profile(z, words, z.y[1:2])[0]
    winner = int(words[score.argmax()])
    enlarged = np.union1d(words, extra)
    extended = profile(z, enlarged, z.y[1:2])[0]
    alt = int(enlarged[extended.argmax()])
    def member(w):
        return tuple(int(w in p) for p in (first, second, extra[::24]))
    ranks = [count(bits(z.truth), soft) for soft in z.soft]
    ref_score = profile(z, np.array([z.truth]), z.y[1:2])[0, 0]
    print(seed, index, 'errors stock, winner, enlarged',
          [(w ^ z.truth).bit_count() for w in (z.initial, winner, alt)],
          'winner membership', member(winner), 'truth membership', member(z.truth),
          'truth state ranks', ranks, 'truth if inserted', 1+int((score > ref_score+1e-10).sum()),
          1+int((extended > ref_score+1e-10).sum()), flush=True)


if __name__ == '__main__':
    audit525.root = work
    for trace in sorted(work.glob('*.*.3')):
        examine(*map(int, trace.name.split('.')[:2]))
