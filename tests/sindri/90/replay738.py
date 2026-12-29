"""Conditional native replay on 737 timing misses and preselected controls."""
from pathlib import Path
import sys

import noise737
from check737 import audit

HELPER = """
def repair(obs, c):
    out = obs[:]
    assert 1200 <= c <= len(out)-1200
    for j in range(-1200, 1200):
        if j:
            out[c+j] = clamp(obs[c+j]/math.sin(math.pi*abs(j)/2400))
    out[c] = clamp((out[c-1]+out[c+1])/2)
    return out

def decode(pcm):
    global base
    base = fs, pcm
    row = capture('adjusted', a.truth)
    assert row['pcm'] == sha(pcm.tobytes())
    assert row['whole'] == row['stream']
    event, = row['whole']
    payload = bytes.fromhex(event['hex'])
    assert event['bits'] == 1920 and event['n'] == len(payload) == len(a.truth)
    assert event['ok'] and event['eom'] and event['end'] == 'eom'
    assert event['detected'] == '12800US'
    errors = {8*j+k for j,(b,v) in enumerate(zip(payload,a.truth))
              for k in range(8) if (b^v) & (1<<k)}
    assert bool(errors) == (payload != a.truth)
    return errors, int(event['clean'])
"""

REPLAY = """
        key = (a.seed,label,rms)
        assert [center,coarse,before,after] == pins[key]
        if center is None:
            continue
        if not diagnosis and after == center and (a.seed,label) != (7370101,'early'):
            continue
        assert after is not None
        raw, c0 = decode(xobs)
        adjusted = repair(xobs, after)
        ideal = repair(xobs, center)
        actual, c1 = decode(adjusted)
        truth, c2 = (actual,c1) if after == center else decode(ideal)
        assert (adjusted == ideal) == (after == center)
        print(*key,after-center,len(raw),len(actual),len(truth),
              len(actual-raw),len(truth-raw),len(actual-truth),len(truth-actual),
              c0,c1,c2, flush=True)
"""


def run(repo, job, saved):
    audit(saved)
    pins = {}
    for row in saved.read_text().splitlines():
        fields = row.split()
        pins[int(fields[0]), fields[1], int(fields[2])] = [
            None if v == 'None' else int(v) for v in fields[3:7]]
    prefix, sep, _ = noise737.TRIAL.partition('        def offset(t):')
    assert sep
    noise737.old.DRIVER = 'pins='+repr(pins)+'\n'+HELPER+noise737.old.DRIVER
    noise737.TRIAL = prefix+REPLAY
    noise737.run(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s).resolve() for s in sys.argv[1:]))
