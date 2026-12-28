"""Audit the retained 652 panel. Keep stream releases distinct from file sign replay."""
import json
from pathlib import Path
import subprocess
import sys

from adverse629 import digest
from inversion642 import distance, require
from ramp652 import CUT, TURN, PAIRS

ARMS = ('intact', 'step', 'dip1', 'turn1', 'dip8', 'turn8', 'quarter1')


def check(root, log, reader, prefix):
    rows = [json.loads(s) for s in log.read_text().splitlines()]
    cases = {(r['seed'], r['arm'], r['name']): r for r in rows}
    require(len(rows) == len(cases) == len({r['pcm'] for r in rows}) == 28, 'coverage')
    for seed, offset in PAIRS:
        original = (root/f'{seed}.wav').read_bytes()[44:]
        data = (root/str(seed)).read_bytes()
        for arm in ARMS:
            pair = root/f'{seed}-{arm}'
            x = (pair/'full/audio.wav').read_bytes()[44:]
            require(len(x) == len(original) and x[:2*TURN] == original[:2*TURN], 'pre-turn')
            require((pair/'cut/audio.pcm').read_bytes() == x[:2*CUT], 'cut')
            if arm == 'intact':
                require(x == original, 'reference')
            for name in ('full','cut'):
                d = pair/name
                r = cases[seed, arm, name]
                audio, = d.glob('audio.*')
                require(digest(audio.read_bytes()) == r['pcm'] and
                        (d/'truth').read_bytes() == data and r['marker_byte'] == offset, 'binding')
                for side in ('whole', 'stream'):
                    b = (d/f'plain.{side}.bin').read_bytes()
                    require(b == (d/f'observe.{side}.bin').read_bytes(), 'observer')
                    s = r[side]
                    require((len(b), distance(b,data), b == data) ==
                            (s['length'], s['errors'], s['exact']), 'payload')
                require((d/'observe.cat').read_bytes() == b and r['same'], 'stream concatenation')
                require(not r['fallback'] and r['paths_equal'] and
                        r['whole'] == r['stream'], 'path disagreement')
                pos = 0
                for at, passed, early, lo, hi, errors, extra in r['blocks']:
                    require(lo == pos and lo <= hi <= len(b) and
                            errors == distance(b[lo:hi], data[lo:hi]) and
                            extra == max(0,hi-max(lo,len(data))), 'block alignment')
                    pos = hi
                require(pos == len(b) and len(r['events']) == len(r['blocks']), 'blocks')
                views = subprocess.check_output([reader,d], text=True).splitlines()
                native, alternate = [line.rsplit(' ',13)[1:] for line in views]
                line = subprocess.check_output([prefix,d], text=True).strip()
                n, errors, opposite, _, _, _, _, votes, reversed_votes, _, _ = line.rsplit(' ',11)[1:]
                require(int(n) == 686 and int(errors) <= 686 and int(opposite) <= 686, 'first block')
                require([a+'/'+b for a,b in zip(votes[:4],reversed_votes[:4])] ==
                        r['signs']['stream'][1], 'stream votes')
                wrong = [(v[0],v[2],v[5],v[6]) for v in r['blocks'] if v[1] and (v[5] or v[6])]
                # Reproduction assertions for this pin, not acceptance criteria for a fix.
                bad = arm in ('turn1','step')
                marked = bad or name == 'full'
                length = offset if bad else (300 if marked else 270)
                require(s['ok'] and s['seq'] == s['eom'] == marked and
                        s['length'] == length and not s['extra'] and
                        s['errors'] == (8*offset-1 if bad else 0), 'outcome changed')
                require(all(v[1] for v in r['blocks']) and
                        r['events'] == [[0,0]]*(len(r['blocks'])-1)+[[1,int(marked)]],
                        'passing LAST')
                require(r['signs']['by'] == 10.24 and r['blocks'][0][0] == 15.04 and
                        len(wrong) == (2 if bad else 0), 'release count')
                require(votes == ('40000000' if bad else
                                  '04000000' if arm == 'turn8' else '00000000') and
                        (int(errors), int(opposite)) == ((685,0) if bad else (0,685)),
                        'sign and prefix')
                if bad:
                    early = offset == 100 or name == 'full'
                    require(wrong[0][1:3] == (True,719) and wrong[1][1] == early,
                            'wrong block timing')
                    require(int(native[2]) == offset*8 and int(native[4]) == 70 + (offset == 178)
                            and int(alternate[2]) == (2400 if name == 'full' else -1)
                            and int(alternate[3]) == (0 if name == 'full' else -1), 'marker')
                print(seed,arm,name,s['ok'],s['length'],s['errors'],s['seq'],
                      native[0],native[2],native[4],alternate[2],alternate[3],
                      votes,errors,opposite,wrong)


if __name__ == '__main__':
    check(*(Path(p).resolve() for p in sys.argv[1:]))
