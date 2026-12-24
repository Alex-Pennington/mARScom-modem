# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate the shortlist on the frozen private observations without replaying panels.
Timings cover Python scoring of cached samples only. CPU includes linear algebra."""
from time import process_time, perf_counter
import resource
import hashlib
from collections import Counter
from gate530 import (np, root, json, read, word, unpack, grid, support, changed,
                     candidates, outcome, choose)


def check(seed):
    path = root/str(seed)
    digest,[stock],traces = read(seed)
    assert hashlib.sha256((path/'audio').read_bytes()).hexdigest()==digest
    assert (path/'ready').read_text()==digest
    t = json.loads((path/'receiver').read_text())[0]
    blocks = changed(seed,stock,traces)
    stats = Counter()
    if t[8]=='null':
        assert not stock[2]
        return Counter(null=1,null_acquired=stock[0],null_id=stock[1])
    stats.update(dict(signals=1,acquired=stock[0],wid=stock[1],delivery=stock[2],
                      calls=stock[5],changes=stock[6],eligible=len(blocks)))
    picks = []
    if blocks:
        start = process_time()
        allow = min(support(seed)[1])>0
        pre_cpu = process_time()-start
        for i in blocks:
            z = grid(seed,'stock',i)
            old,initial,wide,parents = candidates(seed,i,traces)
            native = np.fromfile(path/f'bank.native.{i}').reshape(-1,2)
            # Native top eight plus refined and native winner. Compare to
            # adding only the expanded winner, then all its top parents.
            small = native[2:10,0].astype(int)
            native_pick = choose(z,old,initial,old,small)
            reduced = choose(z,old,initial,wide,[])
            start,wall = process_time(),perf_counter()
            full = choose(z,old,initial,wide,parents)
            cost = np.array([pre_cpu,process_time()-start,perf_counter()-wall])
            picks.append((i,allow,[old,native_pick,wide,reduced,full],cost))
    ref = (path/'reference').read_text()
    status,errors = outcome(stock,ref,t[8])
    if errors:
        stats.update(dict(bits=stock[3],errors=sum(errors)))
    for i,allow,arms,cost in picks:
        truth = unpack(ref)[40*i:40*i+40]
        if len(truth)!=40:
            continue
        errors = [int(word(truth)^x).bit_count() for x in arms]
        print(seed,i,allow,errors,'ms',np.round(1000*cost,2),flush=True)
    return stats


if __name__=='__main__':
    totals = {}
    for path in sorted(root.glob('*/ready')):
        seed = int(path.parent.name)
        if seed>5302208:
            continue
        key = 'archive' if seed<5300000 else seed//100
        totals.setdefault(key,Counter()).update(check(seed))
    for key,counts in totals.items():
        print(key,counts)
    print('Peak process KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
