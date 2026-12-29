"""Audit playback's own claimed bytes at two sample rates on the missed-end case."""
from hashlib import sha256
from pathlib import Path
import sys

from audio872 import caller, playback
from end871 import inputs, require
from station866 import convert
from unmarked850 import bits, changes


def run(root, caller_root, checker):
    sys.path[:0] = [str(checker), str(checker/'tools')]
    import content_check as cc
    (_, original, row, truth), = (r for r in inputs(root) if r[0] == 'step')
    reference = None
    for sr, x in [(48000, original), convert(48000, original)]:
        kv, data, y = playback(checker, x, sr)
        require(kv['success'] == '1', 'failed playback')
        errs = changes(bits(truth), bits(data[:len(truth)]))
        print(sr, 'bytes', len(data), 'eom', kv['eom'], 'errors', len(errs),
              'range', (min(errs),max(errs)) if errs else None, flush=True)
        if reference is not None:
            print('same bytes across rates', reference == data)
        reference = data
        paths = {}
        print('dump', caller(caller_root/'rx', y, truth, paths))
        for k, other in paths.items():
            diff = changes(bits(truth), bits(other[:len(truth)]))
            print(k, 'equal playback', other == data, 'shared errors', len(errs & diff))
        cache = {}
        conf = {'bin-dir': str(checker), 'require-pass-reports': True}
        rec = dict(mode='300S', eom=int(kv['eom']), start_s=None, offset_hz=0.)
        v = cc.content_check(conf, x, rec, data, 0., len(x)/sr, cache=cache, sr=sr)
        code, failure, messages = next(iter(cache.values()))
        require(not code and not failure and len(messages) == 1, 'check failure')
        m = messages[0]
        require(m['sha'] == sha256(data).hexdigest()[:12] and m['bytes'] == len(data)
                and not m['garbled'] and m['success'], 'independent playback')
        print('self', v['verdict'], v.get('why'), v.get('verified_bytes'), 'rows', len(m['window']),
              'tail', m.get('tail'), 'exceptions', [i for i,t in m['window'].items() if t != 'real'],
              flush=True)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
