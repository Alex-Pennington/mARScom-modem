"""Reconcile PCM identity, observations, causal votes and bit-level contrasts."""
import json
from pathlib import Path
import subprocess
import sys

from persist647 import NAMES, SEEDS, require
from score646 import runs
from votes646 import digest


def inspect(out, r):
    name = r['name']
    d = out / str(r['seed']) / {'clean': 'normal', 'legacy': 'unmarked'}.get(name, name)
    audio, = d.glob('audio.*')
    require(digest(audio.read_bytes()) == r['pcm'], 'audio mismatch')
    require(r['same'], 'different stream records')
    require((d/'plain.stream.bin').read_bytes() == (d/'plain.whole.bin').read_bytes(),
            'different final bytes')
    for k in ('ok', 'seq', 'length', 'errors', 'exact', 'padded'):
        require(r['whole'][k] == r['stream'][k], 'different verdicts')
    msg = r['stream']
    if name in ('clean', 'negative'):
        require(msg['ok'] and msg['seq'] and msg['exact'], 'clean control')
    if r['fallback']:
        require('stream' not in r['signs'] and not any(b[2] for b in r['blocks']),
                'partial stream before fallback')
        return dict(seed=r['seed'], name=name, fallback=True, flag=None, votes=None,
                    pre_errors=[], pre_extra=[], lead=None, **msg)
    z = subprocess.check_output([out/'weights', d], text=True).split()
    votes, off, native, other = z[:4]
    require(len(z)==14 and len(votes)==8 and votes[0]==off and off in '04', 'vote format')
    require(votes[:4] == ''.join(pair[0] for pair in r['signs']['stream'][1]), 'sign replay')
    require(r['signs']['stream'][0]>=11520, 'incomplete observed block')
    early = [b for b in r['blocks'] if b[2] and b[1]]
    lead = round(early[0][0]-r['signs']['by'],3) if early else None
    require(lead is None or lead>=0, 'late evidence')
    return dict(seed=r['seed'], name=name, fallback=False, votes=votes,
                flag=votes[4:]==('4' if off=='0' else '0')*4,
                opposed=[[a,min(285,b)] for a,b in runs(out/'probes', d/'eq.stream') if a<286], lead=lead,
                snr=[float(native), float(other)], selected=list(map(int,z[4:9])),
                alternate=list(map(int,z[9:])), pre_errors=[b[5] for b in early],
                pre_extra=[b[6] for b in early], **msg)


if __name__ == '__main__':
    out, log = (Path(s).resolve() for s in sys.argv[1:])
    rows = list(map(json.loads, log.read_text().splitlines()))
    keys = {(s,n) for s in SEEDS for n in NAMES}
    require(len(keys)==len(rows)==len({r['pcm'] for r in rows})==24, 'missing or duplicate')
    require(keys=={(r['seed'],r['name']) for r in rows}, 'inventory')
    for row in rows:
        print(json.dumps(inspect(out,row)))
