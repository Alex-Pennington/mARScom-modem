"""Does exact local coded distance explain the 983 waveform ranking?"""
from collections import Counter
from pathlib import Path
import sys

from fixed983 import SIDES, patch
from metric916 import encode
from split979 import cases, read
from support929 import observe


def options(word, j):
    for mask in range(4):
        trial = word.copy()
        trial[j] ^= mask >> 1
        trial[j+1] ^= mask & 1
        yield trial


def distances(truth, word, j):
    target = list(encode(truth))
    base = list(encode(word))
    left, right = 2*j, 2*(j+8)
    for trial in options(word,j):
        coded = list(encode(trial))
        assert coded[:left] == base[:left] and coded[right:] == base[right:]
        yield sum(x != y for x,y in zip(target[left:right], coded[left:right]))


def rows(log, dirs):
    cache = {}
    for folder,key in cases(*dirs):
        truth,v = read(folder,key)
        cache[key] = truth,observe(v,1920)[0],v
    seen = set()
    for line in log.read_text().splitlines():
        key,*rest = line.split()
        if rest[0] == 'error':
            continue
        j, ref, a, b, *scores = map(int,rest)
        assert len(scores) == 4 and scores.count(0)==1 and min(scores)==0
        assert (a,b) in SIDES and (key,j,a,b) not in seen
        seen.add((key,j,a,b))
        truth,early,v = cache[key]
        assert ref == 2*(early[j]^truth[j])+(early[j+1]^truth[j+1])
        word = patch(early,truth,j,a,b)
        d = list(distances(truth,word,j))
        yield key,j,a,b,ref,scores,d,word,v
    assert len(seen)==44 and len({x[:2] for x in seen})==11


def run(log, dirs):
    counts = Counter()
    for key,j,a,b,ref,scores,d,_,_ in rows(log, dirs):
        pick = scores.index(0)
        winners = [i for i,x in enumerate(d) if x == min(d)]
        tag = 'outside' if pick not in winners else 'tie' if len(winners)>1 else 'unique'
        counts[a,b,tag] += 1
        if tag != 'unique':
            print(key,j,a,b,ref,pick,d,tag)
    print(sorted(counts.items()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]), list(map(Path,sys.argv[2:])))
