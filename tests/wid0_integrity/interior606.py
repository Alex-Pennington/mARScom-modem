# SPDX-License-Identifier: GPL-3.0-or-later
"""Second-word fade fixture. Only the blind interior check differs in the receiver."""
from pathlib import Path
import sys

import final605 as base
from order523 import change


def cases():
    for seed, mode, order in base.cases():
        yield [seed+100, 'half' if mode == 'dip15' else mode, order]


def delay(seed):
    return 0.5 if seed < 26123208 else 2


def fixture(s):
    return change(base.fixture(s), 'mode=="dip15" ? 15 : mode=="dip18" ? 18 : 0',
                  '(mode=="half" || mode=="dip18") ? 18 : 0')


def dip(s):
    return change(base.dip(s), 'int(y.size())-fs/5-2*length', 'int(y.size())-fs/5-3*length')


def receiver(s):
    s = change(base.receiver(s), 'votes+=(a[0]<b[0] && a[1]<b[1]);',
               'if(a[0]<b[0] && a[1]<b[1]) votes|=1<<(delta+1);')
    s = change(s, 'if(edit.at!=size_t((r.eom_bit-1)/40)*40) continue;',
               '''if(edits605.size()!=1 || changes!=1 || !edit.at ||
               edit.at>=size_t((r.eom_bit-1)/40)*40) continue;''')
    return change(s, 'edit.votes>=2', '(edit.votes&2) && (edit.votes&5)')


def decode(exe, case, directory):
    return base.collect(exe, case, directory, delay(case[0]))


def evaluate(row):
    return base.evaluate(row, interior=True)


def report(dest):
    return base.report(dest, cases, evaluate)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('interior606.py order523 new-private-output')
    source, out = map(Path, sys.argv[1:])
    base.build(source, out, (fixture, dip, receiver))
    base.trial(out/'probe', out/'results', cases, decode)
    report(out/'results')
