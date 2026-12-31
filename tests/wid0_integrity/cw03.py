# SPDX-License-Identifier: GPL-3.0-or-later
"""CW03 standalone sweep test. Keep every receipt outside the repository."""
import json
import sys
from pathlib import Path

import cw02
from cw01_stock import ROOT, check
from cw02 import replace

BASES = (26125300, 26125400)
SOURCES = cw02.SOURCES + ('cw03.h', 'cw03.py', 'cw02.py', 'cw01_stock.py')


def source(s):
    s = replace(s, '#include "cw01.h"', '#include "cw03.h"')
    s = replace(s, 'cw01::subtract(audio, input)', 'cw03::subtract(audio, input)')
    s = s.replace('"nullcw"', '"nullsweep"').replace('"othercw"', '"othersweep"')
    s = replace(s, '501.37+283.71*(i%8)', '501.37+283.71*(i%8)+(seed/100 == 261254 ? 37. : 0.)')
    return replace(s, 'mode == "sweep" ? (i%2 ? -160. : 160.) : 0.',
                   'mode == "cw" ? 0. : (i%2 ? -1. : 1.)*(seed/100 == 261254 ? 95. : 160.)')


def roster(base):
    check(base in BASES, 'unreserved base')
    for i in range(16):
        modes = (('sweep', 'dual', 'cw') if i < 8 else ('clean',) if i < 10 else
                 ('null', 'nullsweep') if i < 14 else ('other', 'othersweep'))
        for mode in modes:
            reverse = (i + int(mode in ('dual', 'nullsweep', 'othersweep'))) % 2
            yield base+i, mode, '10' if reverse else '01'


def audit(rows, base):
    r = cw02.audit(rows, base, schedule=roster, target='sweep')
    if r['transitions']['dual_EE'] != 8:
        r['errors'].append([base, 'dual', 'ordinary twin not exact'])
    fits = []
    for seed, mode, order, _, lines in rows:
        fit, _, _, _, _, first, _ = cw02.parse(lines[1+order.index('1')], '1')
        if fit:
            span = (95000 if base == BASES[1] else 160000)*(-1 if seed%2 else 1)
            fits.append(abs(fit-span))
            if fit*span <= 0:
                r['errors'].append([seed, mode, 'wrong direction'])
            if mode == 'sweep' and first[5] and first[6] and first[7] != 8*len(bytes.fromhex(lines[0])):
                r['errors'].append([seed, mode, 'filtered EOM at wrong end'])
    r['max_span_error_mhz'] = max(fits, default=None)
    return r


def gate(results):
    return (tuple(r['base'] for r in results) == BASES and
            all(r['pairs'] == 38 and not r['errors'] and r['net'] > 0 for r in results) and
            any(r['repairs'] for r in results))


def pilot(out):
    check(not out.is_relative_to(ROOT), 'use an output directory outside Git')
    if not (out/'pin').exists():
        cw02.build(out, transform=source, sources=SOURCES)
    hashes, results = set(), []
    for base in BASES:
        cw02.collect(out, base, schedule=roster, sources=SOURCES)
        rows = [json.loads((out/f'{s}-{m}.json').read_text()) for s, m, _ in roster(base)]
        for row in rows:
            check(row[3] not in hashes, 'repeated audio')
            hashes.add(row[3])
        r = audit(rows, base)
        results.append(r)
        print(json.dumps(r, sort_keys=True), flush=True)
        if r['errors'] or r['net'] <= 0:
            break
    print('Preliminary gate:', 'PASS' if gate(results) else 'HOLD')


if __name__ == '__main__':
    pilot(Path(sys.argv[1]).resolve())
