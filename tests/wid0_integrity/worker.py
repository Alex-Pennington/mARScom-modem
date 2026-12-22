# SPDX-License-Identifier: GPL-3.0-or-later
"""WID 0 tail-biting integrity test. Decode first, score separately."""
import hashlib
import json
import math
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MARK = format(0x4B65A5B2, '032b')
# Indexed by the next state. Its two predecessors differ in delay six,
# which inverts both emitted bits. A tie goes to the lower predecessor.
OUT = [((s & 0b1101101).bit_count() % 2) + 2*((s & 0b1001111).bit_count() % 2)
       for s in range(64)]


def decode(soft, wide):
    n = len(soft)//2
    if n not in (40, 144, 576) or len(soft) != 2*n or not all(map(math.isfinite,soft)):
        raise ValueError('invalid block')
    w = 2*n if wide else min(n,96)
    pm = [0.0]*64
    trace = []
    for t in range(-w,n+w):
        j = 2*(t%n)
        a,b = soft[j:j+2]
        first,second = (a,-a,a,-a),(b,b,-b,-b)
        back = bytearray(64)
        nxt = [0.0]*64
        for state,o in enumerate(OUT):
            low = state >> 1
            x = pm[low]+first[o]+second[o]
            y = pm[low+32]-first[o]-second[o]
            if y > x:
                back[state],nxt[state] = low+32,y
            else:
                back[state],nxt[state] = low,x
        peak = max(nxt)
        pm = [x-peak for x in nxt]
        trace.append(back)
    s = pm.index(max(pm))
    bits = []
    for row in reversed(trace):
        bits.append(str(s&1))
        s = row[s]
    return ''.join(reversed(bits))[w:w+n]


def receiver(blocks, test):
    bits = ''
    unstable = []
    for index,(line,native,final) in enumerate(blocks):
        soft = list(map(float.fromhex,line.split()))
        stock = decode(soft,False)
        if stock!=native or len(final)!=len(stock) or set(final)-set("01"):
            raise ValueError("first-pass parity or final block failure")
        if test and stock != decode(soft,True):
            unstable.append(index)
        bits += final[-6:]+final[:-6]
        if MARK in bits:
            break
    end = bits.find(MARK)
    return bits if end < 0 else bits[:end],end,unstable


def score(row):
    arms = []
    truth = ''.join(format(b,'08b') for b in bytes.fromhex(row['truth']))
    for arm in row['arms']:
        native = arm['native']
        bits,end,unstable = receiver(arm['blocks'],arm['factor']==2)
        eom = end >= 0
        if (eom != bool(native['eom']) or end != native['eom_bit'] or
            bits[:len(bits)//8*8] != ''.join(format(b,'08b') for b in bytes.fromhex(native['decoded']))):
            raise ValueError('native endpoint mismatch '+row['task'])
        status = 'missing' if not eom else 'exact' if native['id'] and bits==truth else 'wrong'
        arms.append(dict(status=status,acquired=native['acquired'],id=native['id'],
                         end=end,errors=sum(x!=y for x,y in zip(bits,truth)),
                         compared=min(len(bits),len(truth)),unstable=unstable))
    return dict(f4=arms[0],f2=arms[1],guard='veto' if arms[1]['unstable']
                and arms[1]['status']!='missing' else arms[1]['status'])


def result(task,seed,arch):
    if platform.machine()!=arch:
        raise ValueError('wrong worker architecture')
    raw = (ROOT/'inputs'/(task+'.json')).read_bytes()
    row = json.loads(raw)
    if row['task'] != task or row['seed'] != int(seed) or [a['factor'] for a in row['arms']] != [4,2]:
        raise ValueError('task mismatch')
    scored = score(row)
    if task=='smoke' and (any(scored[k]['end']!=432 or scored[k]['status']!='exact'
                             for k in ('f4','f2')) or scored['guard']!='exact'):
        raise ValueError('known-answer failure')
    return dict(task=task,seed=int(seed),arch=arch,input_sha256=hashlib.sha256(raw).hexdigest(),**scored)


def batch(task, seed, arch):
    if task == 'smoke' and int(seed) == 4540999:
        names = ['smoke']
    elif task == 'seed-'+str(seed) and 4540001 <= int(seed) <= 4540024:
        names = [f'{mode}-{cell}-{seed}' for mode in ('short','long') for cell in range(8)]
    else:
        raise ValueError('unknown seed group')
    return [result(name, seed, arch) for name in names]


if __name__=='__main__':
    task,seed,arch,dest = sys.argv[1:]
    answer = batch(task,seed,arch)
    (Path(dest)/'result.json').write_text(json.dumps(answer,sort_keys=True)+'\n')
