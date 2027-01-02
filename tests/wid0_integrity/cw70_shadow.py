# SPDX-License-Identifier: GPL-3.0-or-later
"""Score in shadow on verified CW70 inputs. Never modify the receiver decision."""
from collections import Counter
import json
import math
from pathlib import Path
import sys

import numpy as np

from cw01_stock import ROOT, check
from cw02 import digest
from cw62_audio import encode, scores, tables
from cw63_score import subtract
from cw66_recount import cost, outcome
import cw67
from cw67_audit import shadow
from cw67_hold import measure, transition
import cw70


def deletions(contributions):
    """None marks equal symbols. Drop four consecutive positions at a time."""
    check(len(contributions) == 40 and
          all(v is None or math.isfinite(v) for v in contributions), 'score domain')
    def halves(lo, hi):
        parts = [[contributions[j] for j in range(k, 40, 2)
                  if not lo <= j < hi and contributions[j] is not None] for k in (0, 1)]
        return tuple(math.fsum(v)/len(v) if v else 0. for v in parts)
    original = halves(0, 0)
    deleted = [halves(i, i+4) for i in range(37)]
    return original, tuple(min(pair[k] for pair in deleted) for k in (0, 1)), sum(
        min(pair) > 1e-12 for pair in deleted)


def sensitivity(row, wave, basis, pulse, margins):
    x, proposal = cw67.proposal(row)
    check(proposal is not None, 'missing proposal')
    origin = round(x.data)
    y, _ = subtract(wave, origin)
    _, energy = scores(y, origin, int.from_bytes(x.got[:5], 'big'), basis, pulse)
    a, b = [encode(int.from_bytes(data[5:10], 'big'), basis) for data in (x.got, proposal)]
    values = [float(energy[j, v]-energy[j, u]) if u != v else None
              for j, (u, v) in enumerate(zip(a, b, strict=True))]
    full, worst, kept = deletions(values)
    check(all(abs(s-t) < 1e-13 for s, t in zip(full, margins, strict=True)), 'margin drift')
    return worst, kept


def assess(folder, times, tag, rows, basis, pulse, verify):
    wave = np.fromfile(folder/'wave', dtype=np.float64)
    wave.flags.writeable = False
    h = digest(folder/'row.json')
    held, delta, ns = measure(times, rows[1], wave, basis, pulse, folder.name,
                              [tag, h], verify)
    record = json.loads((times/(folder.name+'.json')).read_text())
    check((held, ns) == shadow(rows[1][0], record, tag, h), 'decision receipt')
    if delta is not None:
        worst, kept = sensitivity(rows[1], wave, basis, pulse, delta)
        print('margins', folder.name, delta, 'minimum', worst, 'preserved', kept, flush=True)
    else:
        kept = 0
    return held, ns, kept


def saved(root, build, binary, times, verify):
    check(all(not p.is_relative_to(ROOT) for p in (root, build, binary, times))
          and not times.is_relative_to(root) and not root.is_relative_to(times), 'external')
    order = list(cw70.roster())[:25]
    names = {f'{n}-{m}' for n, m, _ in order}
    check({p.name for p in root.iterdir()} == names, 'stop boundary')
    tag = cw70.key(build)
    identity = tag+' '+digest(binary)+' '+digest(Path(__file__))
    basis, pulse = tables(binary)
    if not verify:
        times.mkdir(mode=0o700)
    totals, seen = Counter(), set()
    for n, m, arm in order:
        folder = root/f'{n}-{m}'
        stamp, seed, mode, first, h, rows = json.loads((folder/'row.json').read_text())
        check((stamp, seed, mode, first) == (tag, n, m, arm) and
              digest(folder/'wave') == h and h not in seen, 'identity')
        seen.add(h)
        held, ns, kept = assess(folder, times, identity, rows, basis, pulse, verify)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        state = outcome(rows, msg, m.rstrip('78'))
        trial, peak = cost(rows, False)
        totals.update(native=int(rows[0][0][1].split()[1]), trial=trial, score=ns,
                      robust=int(held and kept == 37))
        totals[transition(state, held)] += 1
        totals['peak'] = max(peak, totals['peak'])
        check(not held or state == 'WWWW', 'false hold')
    check({p.name for p in times.iterdir()} == {n+'.json' for n in names}, 'timing roster')
    print('partial', dict(totals))
    return 0 if (totals['EE'], totals['MM'], totals['WM'], totals['robust']) == (10, 14, 1, 1) else 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('score', 'verify'), 'usage')
    sys.exit(saved(*(Path(p).resolve() for p in sys.argv[2:]), verify=sys.argv[1] == 'verify'))
