"""Check 657 summary. No modem runs. Paths and cut siblings are dependent."""
import json
from pathlib import Path
import sys

from survey654 import require
from terminal657 import TASKS, spans


def check(rows):
    require(set(rows) == set(TASKS), 'local inventory')
    require(spans(bytes(6), bytes([255,255,254,255,0,255,255])) ==
            [[0,2],[3,4],[5,6]], 'disjoint complement runs')
    differences = 0
    for task, arms in rows.items():
        family = task.split('/')[1]
        require(len(arms) == 14, 'missing arm')
        for label, row in arms.items():
            w, s = row['whole'], row['stream']
            require(row['blocks_equal'] and not row['fallback'], 'stream provenance')
            require(all(w[k] == s[k] for k in ('n','ok','sequence','eom')), 'path status')
            if not row['paths_same']:
                differences += 1
                require(family == '1200S' and not s['ok'] and
                        label.startswith(('ramp-', 'step-')), 'unexpected divergence')
        for label in ('full', 'short'):
            s = arms[label]['stream']
            require(s['ok'] and s['sequence'] and s['shape'] == 'exact', 'marked control')
        expected = {'1200S': (180,360,True), '75L': (44,89,False), '150L': (90,270,True)}
        mid, late, passed = expected[family]
        for key, n in [('none-mid',mid), ('none-late',late)]:
            row = arms[key]
            s, last = row['stream'], row['blocks'][-1]
            require(s['ok'] == last['passed'] == passed and last['last'] and
                    not last['before_finish'] and not s['eom'] and not s['sequence'] and
                    s['n'] == n and s['overlap_bit_errors'] == 0, 'unmodified cut')
        s = arms['legacy']['stream']
        require(s['extra'] == {'1200S':0,'150L':30,'75L':41}[family] and
                s['extra_nonzero'] == s['overlap_bit_errors'] == 0 and
                s['ok'] == passed and not s['sequence'] and s['eom'] == (family == '1200S'),
                'legacy result')
        if family != '150L':
            continue
        for suffix, n in [('full',178), ('late',178), ('mid',90)]:
            row = arms['step-'+suffix]
            s = row['stream']
            require(s['ok'] and s['inverse'] == [[0,n]] and s['n'] == n and
                    s['sequence'] == s['eom'] == (suffix != 'mid'), 'inversion')
            require(all(b['wrong'] and b['passed'] for b in row['blocks']) and
                    row['blocks'][0]['before_finish'] == (suffix != 'mid') and
                    row['blocks'][-1]['before_finish'] == (suffix == 'full'), 'release')
            for arm in ('ramp-', 'dip-'):
                y = arms[arm+suffix]['stream']
                require(y['ok'] and not y['overlap_bit_errors'] and
                        y['n'] == {'full':300,'late':270,'mid':90}[suffix], 'matched controls')
    require(differences == 9, 'path discrepancies')
    print('6 local records, 84 arms, 9 byte discrepancies, 0 fallbacks')


if __name__ == '__main__':
    check(json.loads(Path(sys.argv[1]).read_text()))
