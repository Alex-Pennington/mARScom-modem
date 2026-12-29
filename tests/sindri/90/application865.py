"""Compare application verdicts on matching and differing claims for 300S."""
import hashlib
import json
from pathlib import Path
import sys

from scipy.io import wavfile

import judge864
from unmarked850 import require


def run(root, caller, checker, path, convert=None):
    sys.path.insert(0, str(checker/'tools'))
    import content_check as cc
    records = iter(r for r in map(json.loads, path.read_text().splitlines())
                   if r['seed'] == judge864.SEED)
    conf = {'bin-dir': str(checker)}

    def compare(checker, work, claim):
        nonlocal pending
        if pending:
            pending = False  # 864's second step claim is truth, not another cut
            return
        r = next(records)
        pending = r['label'] == 'step'
        require(claim.hex() == r['paths']['stream'], 'stream')
        rate, x = wavfile.read(work/'rx.wav')
        require(rate == 48000 and hashlib.sha256(x.tobytes()).hexdigest() == r['pcm'], 'input')
        if convert is not None:
            rate, x = convert(rate, x)
        rec = {'mode': '300S', 'offset_hz': 0.0, 'start_s': None}
        cache = {}
        for key in ('stream', 'whole'):
            payload = bytes.fromhex(r['paths'][key])
            result = cc.content_check(conf, x, rec, payload, 0., len(x)/rate,
                                      sr=rate, cache=cache, work_dir=work)
            code, failed, msgs = next(iter(cache.values()))
            require(code == 0 and not failed and len(msgs) == 1, 'playback')
            m = msgs[0]
            require(len(m['sha']) == 12 and m['bytes'] == 270, 'fingerprint')
            match = hashlib.sha256(payload).hexdigest().startswith(m['sha'])
            print(r['label'], key, match, result.get('verdict'), result.get('why'),
                  result.get('checked_bytes'), result.get('verified_bytes'),
                  result.get('checked_blocks'), result.get('payload_blocks'),
                  cc.burst_result(True, result), flush=True)
    pending = False
    original = judge864.judge
    try:
        judge864.judge = compare
        judge864.run(root, caller, checker, path)
        require(next(records, None) is None and not pending, 'coverage')
    finally:
        judge864.judge = original


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
