# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply the frozen rule to remaining measured weak stops in the private archive.
Keep exposures separate. Count only complete, byte-aligned reference blocks.
"""
from collections import Counter
from weak534 import ROOT, EXPOSED, json, block, word, unpack, trial

ARCHIVE = (5300401, 5300402, 5300403, 5300404, 5302203, 5302205, 5310201,
           5311209, 5331202, 5331204)


def inventory():
    counts = Counter()
    candidates = []
    for path in sorted(ROOT.glob('*/receiver')):
        seed = int(path.parent.name)
        if seed > 5340506:
            continue
        t, _, _, _, rows = json.loads(path.read_text())
        if len(rows) != 1 or t[8] == 'null' or not all(rows[0][:2]):
            continue
        stock = rows[0]
        ref = unpack((path.parent/'reference').read_text())
        for i in range(min(stock[4], len(ref)//40, len(stock[-1])//10)):
            _, passes = block(seed, i)
            truth = word(ref[40*i:40*i+40])
            counts[stock[2], len(set(passes)), passes[2] != truth] += 1
        i = stock[4]
        if seed in EXPOSED or stock[2] or stock[6] or i < 1 or len(stock[-1]) != 10*i:
            continue
        if not (path.parent/f'stock.{i}').exists():
            continue
        h, w = block(seed, i)
        if h[1] and h[5] < .25 and w[0] != w[1] == w[2]:
            if all(len(set(block(seed, j)[1])) == 1 for j in range(i)):
                candidates.append(seed)
    print('EOM, distinct words, wrong', sorted(counts.items()), flush=True)
    print('other eligible', candidates, flush=True)


if __name__ == '__main__':
    inventory()
    for seed in ARCHIVE:
        trial(seed)
