"""I23 diagnostic only. Known synthetic envelope on quantized PCM before decoding."""
import json
from pathlib import Path
import sys

import soft671 as base
from hold732 import CASES, LABELS

DRIVER = """
def envelope(i, floor):
    return floor+(1-floor)*abs(math.cos(math.pi*i/2400))

def invert(observed, start, floor, cap):
    out = observed[:]
    for k in range(2400):
        scale = max(1/cap, envelope(k, floor))
        out[start+k] = clamp(observed[start+k]/scale)
    assert out[:start] == observed[:start] and out[start+2400:] == observed[start+2400:]
    return out

fs,x = transmit(a.truth, False)
source = channel(x, fs)
assert fs == 48000 and len(a.truth) == 240
turn,_,_ = positions(a, len(x))
assert turn == 18316
seen = set()
for label, floor, cap, shift in [('00',0,10,0), ('00',0,50,0), ('00',0,50,20), ('30',.30,50,0)]:
    observed = source[:]
    for i in range(2400):
        observed[turn+i] = clamp(source[turn+i]*envelope(i, floor))
    assert sha(observed.tobytes()) == pins[a.seed, label]
    if not floor:
        assert observed[turn+1200] == 0
    y = invert(observed, turn+shift, floor, cap)
    assert sha(y.tobytes()) not in seen and y != observed
    seen.add(sha(y.tobytes()))
    base = fs,y
    row = capture('adjusted', a.truth)
    assert row['pcm'] == sha(y.tobytes())
    assert row['whole'] == row['stream']
    events = []
    for e in row['whole']:
        payload = bytes.fromhex(e['hex'])
        assert e['n'] == len(payload)
        errors = sum((b^c).bit_count() for b,c in zip(payload, a.truth))
        events.append([e['detected'],e['ok'],e['eom'],e['end'],e['clean'],e['bits'],
                       len(payload),payload == a.truth,errors if len(payload)==len(a.truth) else None])
    print(a.seed, label, cap, shift, events, flush=True)
"""


def run(repo, job, path):
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    pins = {(r['seed'], r['label']): r['pcm'] for r in rows}
    assert len(rows) == len(set(pins.values())) == 36
    assert set(pins) == {(s, k) for _, s in CASES for k in LABELS}
    assert all(r['whole'] == r['stream'] and r['whole']['ok'] and
               not r['whole']['exact'] for r in rows if r['label'] in ('00', '30'))
    # Use the original native executable, without the optional soft-output pass.
    base.COMPARE = ''
    base.CASES = [(f'{kind}/C12800US/hold{seed}', seed) for kind, seed in CASES]
    base.DRIVER = 'pins = '+repr(pins)+'\n'+DRIVER
    base.run(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(v).resolve() for v in sys.argv[1:]))
