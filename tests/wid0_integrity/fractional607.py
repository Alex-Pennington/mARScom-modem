# SPDX-License-Identifier: GPL-3.0-or-later
"""Cycle 2. Profile over fractional timing for each neighboring word."""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory

import flank607 as fixed
from final605 import checked
from order523 import change


def cases():
    for seed, mode, order in fixed.cases():
        yield [seed+100, mode, order]


def fixture(s):
    s = change(fixed.fixture(s), 'inline bool arm607;', '''inline bool arm607;
inline int profile607[2][5], flank_index607;''')
    s = change(s, 'arm607=*arm==\'1\';', '''arm607=*arm=='1';
        flank_index607=0;''')
    s = change(
        s, 'left607,right607,search607,proposed607,applied607);',
        '''left607,right607,search607,proposed607,applied607);
        if(flank_index607>2) return 6;
        for(int j=0;j<flank_index607;++j){
            for(int value:profile607[j]) std::fprintf(stderr," %d",value);
        }
        std::fputc(10,stderr);''')
    return change(s, r'%d\n",*arm,requested607', r'%d",*arm,requested607')


PROFILE = '''
    // Minimize each normalized loss over the same timing grid.
    double best=0.02;
    int lag=0, peak_lag=0, offset1=0, offset2=0;
    double peak=-1e10, nominal=0;
    for (int d : {-7,-6,-5,-4,4,5,6,7}) {
        double one=1e10, two=1e10, center=0;
        int tick1=0,tick2=0;
        for(int tick=-4; tick<=4; ++tick) {
            double a=0, b=0;
            if (!loss607(in,w.block,w.timing+0.5*tick,d,code,w.bits,inc,a,b))
                return 0;
            if (!tick) center=a-b;
            if(a<one) { one=a; tick1=tick; }
            if(b<two) { two=b; tick2=tick; }
        }
        double gain=one-two;
        if (gain>peak) {
            peak=gain; peak_lag=d; nominal=center;
            offset1=tick1; offset2=tick2;
        }
        if (gain>best) { lag=d; best=gain; }
        else if (gain==best) lag=0;
    }
    if(flank_index607>=2) std::abort();
    int* obs=profile607[flank_index607++];
    obs[0]=peak_lag;
    obs[1]=offset1;
    obs[2]=offset2;
    obs[3]=int(std::lround(1e6*nominal));
    obs[4]=int(std::lround(1e6*peak));
    return lag;
'''


def receiver(s):
    s = fixed.receiver(s)
    start = s.index('inline double gain607(')
    end = s.index('inline int lag607(', start)
    fn = s[start:end]
    fn = change(fn, 'double gain607(', 'bool loss607(')
    fn = change(fn, 'int increment) {', 'int increment, double& e1, double& e2) {')
    checked(fn.count('return -1;') == 3, 'fit guards')
    fn = change(fn.replace('return -1;', 'return false;'),
                'return total>0 ? (one-two)/total : -1;', '''
    if(!(total>0)) return false;
    e1=one/total;
    e2=two/total;
    return std::isfinite(e1) && std::isfinite(e2);''')
    return (s[:start]+fn+s[end:s.index('    double best=0.02;', end)]
            + PROFILE + s[s.index('}', s.index('    return lag;', end)):])


def build(source, out):
    fixed.baseline.build(source, out, (fixture, fixed.dip, receiver))


def decode(exe, case, directory):
    row = fixed.baseline.collect(exe, case, directory, delay=0.5 if case[0]<26123408 else 2)
    flags = row[3][1][2]
    checked(len(flags) == (17 if flags[1] else 7), 'missing profile')
    if len(flags) == 17:
        print('profiles', case[:2], flags[7:12], flags[12:], flush=True)
        del flags[7:]
    return row


def compare(a, b):
    checked(a[:3] == b[:3] and a[3][0][0][:8] == b[3][0][0][:8]
            and a[3][0][1:] == b[3][0][1:], 'stock mismatch')
    pair, counts = fixed.evaluate(b)
    observed = a[3][1][2]
    checked(all(observed[2:4]), 'anchor not exposed on both sides')
    if a[0][1] == 'singleDip':
        return pair == 'WW' and counts['searches'] == 0
    if pair[0] == 'E':
        return bool(counts['exposed_exact'])
    return pair == 'WE' or (pair == 'WW' and not counts['wrong_change'])


def anchors(exe, prior, out):
    checks = []
    out.mkdir(mode=0o700)
    for i, case in enumerate(fixed.cases()):
        a = json.loads((prior/f'{i:02d}.json').read_text())
        checked(case == a[0], 'receipt order')
        fixed.evaluate(a)
        if not all(a[3][1][2][2:4]):
            continue
        with TemporaryDirectory(dir=out) as tmp:
            b = decode(exe, case, Path(tmp))
            (out/f'{i:02d}.json').write_text(json.dumps(b))
        ok = compare(a, b)
        print(case[:2], a[3][1][2], b[3][1][2], ok)
        checks.append((case[0], case[1], ok))
    checked([(n, m) for n, m, _ in checks] == [(26123301, 'half'), (26123304, 'singleDip'),
                                             (26123307, 'half')], 'anchor selection')
    return all(ok for _, _, ok in checks)


def run(exe, prior, dest):
    if not anchors(exe, prior, dest/'anchors'):
        print('stop at anchors')
        return
    fixed.baseline.trial(exe, dest/'results', cases, decode)
    fixed.report(dest/'results', cases)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('fractional607.py order523 fixed/results new-private-output')
    source, prior, out = map(Path, sys.argv[1:])
    build(source, out)
    run(out/'probe', prior, out)
