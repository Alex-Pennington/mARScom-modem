"""Replay captured packet order, bytes and private verdict through pinned finish_burst."""
import ast
import base64
import json
from pathlib import Path
import queue
import random
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import end653 as study
import cut637 as c


def frontend(src):
    assert subprocess.check_output(['git', '-C', src, 'rev-parse', 'HEAD'], text=True).strip() == c.PIN
    subprocess.run(['git', '-C', src, 'diff', '--exit-code', '--quiet', 'HEAD'], check=True)
    sys.path.insert(0, str(src/'conformance'))
    import stream_rx
    live = stream_rx._live('live_110a')
    path = src/'tools/live_110a.py'
    assert Path(live.__file__).resolve() == path
    fn, = [n for n in ast.walk(ast.parse(path.read_text())) if isinstance(n, ast.FunctionDef)
           and n.name == 'finish_burst']
    code = compile(ast.Module(body=[fn], type_ignores=[]), str(path), 'exec')

    def replay(m, verdict):
        b = live.Burst(1, 1200, 720, 0, 0)
        assert m['mode'] == live.mode_of(b.rate, b.bf)[0]
        data = bytes.fromhex(m['data'])
        i = 0
        for (size, order, _, _), ident in zip(m['chunks'], m['packets'], strict=True):
            assert not b.last_flag
            b.last_packet_id = bytes.fromhex(ident)
            b.chunks += 1
            b.data += data[i:i+size]
            i += size
            b.last_flag = order in (live.ORDER_FIRST_AND_LAST, live.ORDER_LAST)
        assert b.data == data and i == len(data) and b.last_flag == m['complete']

        def result(packet_id):
            assert packet_id == bytes.fromhex(m['packets'][-1])
            return verdict, m['quality'], None, None

        feed = queue.SimpleQueue()
        events = []
        with tempfile.TemporaryDirectory() as d:
            env = dict(vars(live), out=d, metadata=None, event=events.append, feed=feed,
                       modem=SimpleNamespace(result=result), check_burst=lambda *_: None)
            exec(code, env)
            env['finish_burst'](b, 0, 0)
            msg = feed.get_nowait()
            assert feed.empty() and base64.b64decode(msg['data_b64']) == data
            assert msg['modem_verdict'] == verdict and msg['waveform'] == '110A'
            assert events[0]['last_flag'] == b.last_flag
            return msg['complete']
    return replay


def check(src, out):
    assert __debug__
    replay = frontend(src)
    rows = list(map(json.loads, (out/'results.jsonl').read_text().splitlines()))
    seen = set()
    pairs = {}
    for r in rows:
        seed, arm = r['seed'], r['arm']
        assert (seed, arm) not in seen
        seen.add((seed, arm))
        truth = random.Random(seed).randbytes(360)
        if arm in ('short', 'legacy'):
            truth = truth[:180]
        if arm == 'silence':
            truth = b''
        d = out/f'{seed}-{arm}'
        pcm = c.wav_read(d/'input.wav')
        assert c.digest(pcm) == r['pcm'] and c.digest(truth) == r['payload']
        full = c.wav_read(out/f'{seed}.wav')
        if arm == 'cut':
            assert pcm == full[:2*study.CUT]+bytes(len(full)-2*study.CUT) and pcm != full
        elif arm == 'full':
            assert pcm == full
        elif arm in ('legacy', 'short'):
            assert pcm == c.wav_read(out/f'{seed}-{arm}.wav')
        t = r['trace']
        assert r['same'] and c.identity(t) == c.identity(r['ml'])
        assert not (t['drops'] or t['forced'] or t['fallback'])
        ms = t['messages']
        if arm == 'silence':
            assert not ms and not r['mf']['messages'] and not any(pcm)
        if not ms or not ms[0]['data']:
            assert arm in ('noise', 'silence')
            print(seed, arm, 'no delivery', t['ends'])
            continue
        m, = ms
        native, = [x for x in t['trace'] if x['tag']=='L637NATIVE']
        close, = [x for x in t['trace'] if x['tag']=='L637CLOSE']
        host, = [x for x in t['trace'] if x['tag']=='L637HOST']
        wire = [x for x in t['trace'] if x['tag']=='L637WIRE']
        assert all(x['id']==native['id'] for x in t['trace'])
        assert [(x['len'], x['ord']) for x in wire] == [tuple(x[:2]) for x in m['chunks']]
        assert close['last'] == m['complete'] and close['verdict']==(1 if m['accepted'] else 2)
        assert host['ok'] == native['ok'] and native['seq'] == m['eom']
        delivered = bytes.fromhex(m['data'])
        current = replay(m, m['verdict'])
        # Counterfactual verdict labels only. No change to the live socket or receiver.
        labels = [replay(m, v) for v in ('no-eom', 'quality-rejected', 'decode-failed')]
        assert all(x == current for x in labels)
        if arm != 'noise':
            f, = r['mf']['messages']
            assert delivered == bytes.fromhex(f['data']) == (truth[:180] if arm=='cut' else truth)
            assert m['accepted'] and current and not host['below'] and not host['cut']
            assert native['seq'] == f['complete'] == (arm in ('full','short'))
        if arm in ('cut', 'short'):
            pairs[seed, arm] = (delivered, [x[:2] for x in m['chunks']], m['verdict'], current)
        print(seed, arm, len(delivered), [x[:2] for x in m['chunks']], m['verdict'],
              native['seq'], native['detected'], current, sum((a^b).bit_count() for a,b in zip(delivered,truth)),
              'MF', c.score(r['mf'], truth))
    expected = {(s, a) for s in study.SEEDS for a in ('cut','short','full','legacy','noise')}
    assert seen == expected | {(study.SEEDS[-1],'silence')}
    for seed in study.SEEDS:
        assert pairs[seed, 'cut'] == pairs[seed, 'short']
    assert len({r['pcm'] for r in rows}) == len(rows)


if __name__ == '__main__':
    check(*(Path(x).resolve() for x in sys.argv[1:]))
