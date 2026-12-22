"""Run with python3 -B test.py [--all] from this directory."""
from hashlib import sha256
import json
import math
from multiprocessing import Pool
from pathlib import Path
import sys
import tempfile
import trial
import verify


def run(case):
    task, seed, *params = case
    row = trial.simulate(seed,*params)
    assert row['dfe']-row['genie'] == row['propagated']-row['rescued']
    return task, [seed,sha256(trial.encode(row)).hexdigest()]


if __name__ == '__main__':
    cases = list(trial.cases())
    table = json.loads(Path('expected.json').read_bytes())
    assert len(cases) == len(table) == len(set(t[1] for t in cases)) == 512
    assert {t[0] for t in cases} == set(table)
    assert trial.weights(1,0,0) == [0,0,1,0,0]
    assert trial.weights(0,1,0) == [0,0,0,1,0]
    assert trial.weights(1,0,1)[2] == .5
    # Equal path power and Gaussian autocorrelation at a fixed normalized lag.
    for fd10 in [5,10,15,50]:
        lag = round(2000/(math.pi*(fd10/10)))
        power = corr = 0
        for i in range(128):
            g = trial.path(1000+i,fd10,lag+1)
            power += abs(g[0])**2
            corr += (g[0].conjugate()*g[lag]).real
        assert abs(power/128-.5) < .12
        assert abs(corr/power-math.exp(-.5)) < .15
    task, seed, *params = cases[0]
    with tempfile.TemporaryDirectory() as out:
        p = Path(out)/'result.json'
        assert not verify.valid(task,seed,out,'0')
        row = trial.simulate(seed,*params)
        p.write_bytes(trial.encode(row))
        assert verify.valid(task,seed,out,'0')
        assert not verify.valid(task,seed+1,out,'0')
        assert not verify.valid(task,seed,out,'1')
        assert not verify.valid(cases[1][0],seed,out,'0')
        row['dfe'] += 1
        p.write_bytes(trial.encode(row))
        assert not verify.valid(task,seed,out,'0')
    if '--all' in sys.argv:
        with Pool(4) as pool:
            for key, value in pool.imap_unordered(run, cases):
                assert table[key] == value, key
        print('512 of 512 reference digests matched')
    print('Controls passed')

