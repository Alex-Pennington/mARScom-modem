"""Compare best paths constrained at one bit using exactly the recorded soft inputs."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from check689 import EDGES, changes
from edge844 import observations, TARGET, require
from twins843 import build


def margins(u,j,b):
    # Half native branch cost, dropping a common constant per step.
    inf = 10**10
    paths = [[0]+[inf]*63]
    result = []
    for i,(a,c) in enumerate(zip(u[::2],u[1::2],strict=True)):
        if i==j:
            paths *= 2
        for k,prev in enumerate(paths):
            cost = [inf]*64
            for s,t,x,y,bit in EDGES:
                if i==j and bit!=b^k or prev[s]==inf:
                    continue
                v = prev[s]+x*a+y*c
                if v<cost[t]:
                    cost[t] = v
            paths[k] = cost
        if i in (j+34,j+35,len(u)//2-1):
            result.append(min(paths[1])-min(paths[0]))
    require(len(result)==3,'horizons')
    return result


def compare(exe,u,truth,errors,j):
    n = len(u)//2
    data = ''.join(' '.join(map(str,[d,n,*u]))+'\n' for d in (35,36,n+1))
    lines = subprocess.check_output([exe],input=data,text=True).splitlines()
    costs = margins(u,j,truth[j])
    out = []
    for line,gap in zip(lines,costs,strict=True):
        require(len(line)==n,'length')
        bad = changes(list(map(int,line[:len(truth)])),truth)
        require(not gap or (j in bad)==(gap<0),'cost vs native')
        out.append(bad)
    require(out[0]==errors,'reference')
    return costs,out


def run(path,soft):
    with TemporaryDirectory() as tmp:
        exe = build(Path(tmp))
        for r,arm,u,truth,bad in observations(path,soft):
            costs,sets = compare(exe,u,truth,bad,TARGET)
            print(r['seed'],r['arm'],arm,costs,
                  [(len(s),len(s-bad),TARGET in s) for s in sets])
            if r['arm']!='replacement':
                require(not any(sets),'controls')


if __name__=='__main__':
    run(*sys.argv[1:])
