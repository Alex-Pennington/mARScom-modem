# SPDX-License-Identifier: GPL-3.0-or-later
"""Test whether word-specific guarded predictions explain neighbor vetoes.
Falsification on exposed data, including destructive and beneficial edits.
"""
from contextlib import chdir
from template533 import chips
from override534 import (ROOT, EPS, block, json, np, read, evaluate, map529, shape,
                         project, BANDS, quadratic, replay, word, unpack, outcome)
from complete534 import guarded


def choose(seed, index):
    p = ROOT/str(seed)
    t, _, _, _, [stock] = json.loads((p/'receiver').read_text())
    meta, passes = block(seed, index)
    assert stock[2] and stock[6] == 1 and (index+1)*40 <= stock[3] and passes[1] != passes[2]
    assert all(len(set(block(seed, j)[1])) == 1 for j in [index-1, index+1])
    rec = read(seed)
    fit = evaluate(rec)['blind']
    grid = map529.grid(seed, 'stock', index)
    assert rec.delay == grid.lag == meta[1] != 0
    bands = {row[1] for row in fit['choices']}
    if len(bands) != 1 or 0 in bands:
        return stock, None
    z = shape(grid, BANDS[bands.pop()], rec.frequency, rec.delay)
    banks = [np.fromfile(p/f'bank.{name}.{index}').reshape(-1, 2)[:, 0].astype(int)
             for name in ('native', 'wide')]
    pools = [project(m, j)[0] for m in (grid, z) for j in range(3)]
    words = np.unique(np.concatenate(pools+banks+[np.array(passes)]))
    whole = quadratic(z, words)
    held = guarded(z, words)
    scores = np.hstack([whole, held])
    picks = words[scores.argmax(0)]
    accepted = (len(set(picks)) == 1 and scores.max(0).min() > 0
                and np.diff(np.sort(scores, axis=0)[-2:], axis=0).min() > EPS)
    out = stock
    if accepted and picks[0] != passes[2]:
        out = replay(seed, stock, {index:(passes[2], int(picks[0]))})
    return out, (words, scores, picks, accepted)


def check(seed, index):
    p = ROOT/str(seed)
    t, _, _, _, [stock] = json.loads((p/'receiver').read_text())
    out, detail = choose(seed, index)
    if detail is None:
        print(seed, 'filter veto', flush=True)
        return
    words, scores, picks, accepted = detail
    ref = (p/'reference').read_text()
    truth = word(unpack(ref)[index*40:(index+1)*40])
    pos = np.flatnonzero(words == truth)
    ranks = 1+(scores > scores[pos.item()]+EPS).sum(0) if len(pos) else None
    print(seed, len(words), 'ranks', ranks, 'errors', [int(w^truth).bit_count() for w in picks],
          'agreed', accepted, outcome(stock,ref,t[8])[0], outcome(out,ref,t[8])[0], out[3], flush=True)


if __name__ == '__main__':
    chips()
    for s, i in [(5301204,2),(4806902,2),(4710175,4),(5301202,6),(5291602,1),(5270602,1),(4700985,6)]:
        check(s,i)
    with chdir('redraw534'):
        check(5310201,1)
