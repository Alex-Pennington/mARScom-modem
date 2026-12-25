# SPDX-License-Identifier: GPL-3.0-or-later
"""Six fresh dual fades and two paired controls. Score the two rules
separately against identical stock captures. Select by envelope only.
Close each screen after one look, even when the target event is absent.
"""
from pathlib import Path
from resource import RUSAGE_CHILDREN, RUSAGE_SELF, getrusage
from time import monotonic, process_time
import json
import subprocess

from pilot541 import change, source, capture, np, root, sha256
import guarded541
import shortlist542

OUT = Path('paired542')


def cases():
    OUT.mkdir(mode=0o700, exist_ok=True)
    code = change(source.split('int main(){')[0], 'void emit(int seed,int order){',
                  'void emit(int seed,int order,double ratio){').replace('1.000020', 'ratio')
    code += '''
int main(){
    emit(5411137,1,1.000020);
    emit(5410149,1,1.000020);
    for(int j=5420001;j<=5420256;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
    exe = OUT/'envelopes'
    if not exe.exists():
        subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off',
                        '-Iagree526', '-x', 'c++', '-', '-o', exe], input=code,
                       text=True, check=True)
    anchors = {}
    options = []
    singles = []
    for line in subprocess.check_output([exe], text=True).splitlines():
        seed, size, *values = line.split()
        s = int(seed)
        env = np.array(values, float).reshape(-1, 2)
        pre = np.sqrt((env[:54]**2).mean(0))
        blocks = env[54:].reshape(-1, 40, 2)
        if s in (5411137, 5410149):
            anchors[s] = blocks[5 if s == 5411137 else 4]
            continue
        if s % 2:
            singles.append((min(pre[0], np.sqrt((blocks[:, :, 0]**2).mean(1)).min()), s))
        if pre.min() < .5:
            continue
        levels = np.sqrt((blocks**2).mean((1, 2)))
        for j in range(1, int(size)*8//40-1):
            if np.delete(levels, j).min() >= .5:
                options.append((s, j, blocks[j]))
    used = set()
    k = 0
    for anchor, delay, snr in [(5411137, 2, -3), (5410149, 1, -3), (5411137, 2, -5)]:
        for sign in (1, -1):
            loss, s, j = min((np.mean((v-anchors[anchor])**2), s, j)
                             for s, j, v in options if s not in used and 2*(s%2)-1 == sign)
            used.add(s)
            k += 1
            print('fade', s, j, round(float(loss), 6), flush=True)
            yield [s, snr, 75*sign, 20*sign, delay, 0, 450, 2550, 'dual', '0'], 1, 5420500+k, 5420600+k
    single = max(x for x in singles if x[1] not in used)[1]
    yield [single, -3, 75, 20, 2, 0, 450, 2550, 'single', '0'], 1, 5420507, 5420607
    yield [5420258, -3, -75, -20, 2, 0, 450, 2550, 'null', '0'], 1, 5420508, 5420258


def main():
    tasks = list(cases())
    assert len(tasks) == len(set(t[0] for t, *_ in tasks)) == 8
    wall, cpu = monotonic(), process_time()
    results = []
    for args in tasks:
        s = args[2]
        capture(*args)
        digest = sha256((root/str(s)/'audio').read_bytes()).hexdigest()
        path = OUT/str(s)
        if path.exists():
            key, rows = json.loads(path.read_text())
            assert key == digest
        else:
            rows = [method.trial(s) for method in (guarded541, shortlist542)]
            tmp = path.with_suffix('.tmp')
            tmp.write_text(json.dumps([digest, rows]))
            tmp.replace(path)
        assert all(rows[0][i] == rows[1][i] for i in (0, 2))
        results.append(rows)
    for name, rows in zip(('guarded', 'shortlist'), zip(*results)):
        gains = sum(row[:2] == ['W', 'E'] for row in rows[:6])
        safe = all(row[-1] or (row[:2] == ['W', 'E'] and not row[4]) for row in rows)
        controls = all(row[-1] for row in rows[-2:]) and rows[-1][:2] == ['M', 'M']
        print(name, 'gains', gains, 'safe', safe, 'controls', controls,
              'pass', gains > 0 and safe and controls)
    child = getrusage(RUSAGE_CHILDREN)
    print('elapsed, self and child CPU, peak self and child KiB',
          monotonic()-wall, process_time()-cpu, child.ru_utime+child.ru_stime,
          getrusage(RUSAGE_SELF).ru_maxrss, child.ru_maxrss)


if __name__ == '__main__':
    main()
