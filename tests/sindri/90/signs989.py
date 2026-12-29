"""Separate hard sign balance from weighting on the two 988 patterns."""
from pathlib import Path
import sys

from support988 import PINS, encode, flip, metric, read, supports


def sites(truth, rival, v):
    return {j:2*(y-x)*z for j,(x,y,z) in enumerate(
            zip(encode(truth),encode(rival),v,strict=True)) if x != y}


def run(folder):
    masks = list(supports(folder))
    assert len(masks) == 2
    for seed in PINS:
        for i in range(3):
            truth, v = read(folder, f'{seed}-{i}')
            soft = v[:3840]
            hard = [(x>0)-(x<0) for x in soft]
            for name, mask in zip('AB',masks,strict=True):
                rival = flip(truth,mask)
                diff = sites(truth,rival,soft)
                good = [x for x in diff.values() if x>0]
                bad = [x for x in diff.values() if x<0]
                neutral = len(diff)-len(good)-len(bad)
                assert sum(diff.values()) == metric(rival,soft)-metric(truth,soft)
                vote = 2*(len(good)-len(bad))
                assert vote == metric(rival,hard)-metric(truth,hard)
                if seed == 9680101 and i == 0:
                    print(name, sorted(diff))
                print(seed,i,name,len(good),len(bad),neutral,sum(good),sum(bad),
                      sum(diff.values()),vote)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
