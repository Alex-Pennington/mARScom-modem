"""Exploratory four-window sensitivity check, on stored equalized blocks only."""
from pathlib import Path
import subprocess
import sys
from persist647 import SEEDS, require


def analyze(out, d):
    points = subprocess.check_output([out/'probes',d/'eq.stream'],text=True)
    values = {int(line.split()[-2]): float(line.split()[-1]) for line in points.splitlines()}
    require(set(values)==set(range(286)), 'probe coverage')
    for start in (0,32,64):
        # The first five frames choose the sign and are excluded from the independent count.
        flipped = {f for j in range(start,286,64) for f in range(j,j+5)} if start else set()
        require(len(flipped)==(20 if start else 0), 'extent')
        opposed = sum(((-1 if i in flipped else 1)*values[i])<0 for i in range(5,286))
        command = [out/'weights',d] + ([str(start)] if start else [])
        z = subprocess.check_output(command,text=True).split()
        require('?' not in z[0] and z[0][0]==z[1], 'ambiguous vote')
        sparse = z[0][4:]==('4' if z[1]=='0' else '0')*4
        yield start, z[0], int(z[4]), int(z[9]), int(sparse), opposed


if __name__=='__main__':
    out = Path(sys.argv[1]).resolve()
    for seed in SEEDS:
        for name in ('normal','early'):
            for result in analyze(out,out/str(seed)/name):
                print(seed,name,*result)
