"""150L polarity, length and gate diagnosis on generated stock waveforms."""
import argparse
import array
import json
from pathlib import Path
import random
import sys
import subprocess

import adverse629 as native


def require(condition, why):
    if not condition:
        raise RuntimeError(why)


def distance(x, y):
    return sum((a ^ b).bit_count() for a, b in zip(x, y))


def metrics(data, target):
    errors = distance(data, target)
    n = min(len(data), len(target))
    offsets = {}
    for lag in (-1, 0, 1):
        a, b = data[max(0, -lag):], target[max(0, lag):]
        offsets[str(lag)] = [distance(a, b), 8 * min(len(a), len(b))]
    return dict(length=len(data), errors=errors, complement_errors=8*n-errors,
                missing=max(0, len(target)-n), extra=len(data)-n, by_offset=offsets,
                inverted=bool(n and errors == 8*n), exact=data == target)


def run(out, tag, target, seed, level):
    work, clean, _ = native.generate(out, '150L', target, tag, 0, None)
    wav = work / 'test.wav'
    if level is not None:
        raw = wav.read_bytes()
        rng = random.Random(seed)
        sigma = 7000 * (8 / 10**(level/10))**0.5
        samples = array.array('h', raw[44:])
        noisy = array.array('h', (max(-32768, min(32767, round(x + rng.gauss(0, sigma))))
                                  for x in samples))
        wav.write_bytes(raw[:44] + noisy.tobytes())
    chunk = 480 if level is None else 1919
    plain = native.decode(out, work, target, chunk, False)
    trace = native.decode(out, work, target, chunk, True)
    require(all(trace[k] == v for k, v in plain.items()), tag + ' instrumentation')
    output = {}
    for path in ('whole', 'stream'):
        data = (work / f'rx.{path}.bin').read_bytes()
        output[path] = metrics(data, target)
        if level is None:
            require(data == target and plain['fields'][path+'_ok'] == '1', tag + ' clean')
    return dict(tag=tag, seed=seed, level=level, clean=clean,
                rendered=native.digest(wav.read_bytes()), output=output, trace=trace)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--source', type=Path, required=True)
    args.add_argument('--out', type=Path, required=True)
    a = args.parse_args()
    out = a.out.resolve()
    require(sys.byteorder == 'little' and __debug__, 'use little endian, assertions enabled')
    out.mkdir(parents=True, exist_ok=False)
    native.build(a.source.resolve(), out)
    panel(out)
    corrected(out)
    polarity(out)


def panel(out):
    original = (b'DE AAM402 STREAM 173 THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG 0123456789 '*4)[:200]
    with (out/'records.jsonl').open('x') as records:
        for j in range(3):
            payload = random.Random(6420100+j).randbytes(200) if j else original
            seed = 6421100+j if j else 173201
            require(native.scan(native.bits(payload)+native.MARK) == 1600, 'marker')
            hashes = set()
            for level in (-2, None, -1.75):
                tag = f'g{j}_{level}'
                result = run(out, tag, payload, seed, level)
                hashes.add(result['clean'])
                print(json.dumps(result), file=records, flush=True)
                print(tag, result['output']['whole'], result['trace']['fields']['sync_at'], flush=True)
                if any(r['inverted'] for r in result['output'].values()):
                    samples = array.array('h', (out/tag/'test.wav').read_bytes()[44:])
                    print(tag, 'negative rail count', samples.count(-32768), flush=True)
            require(len(hashes) == 1, 'transmit identity')


def corrected(out):
    target = (out/'g0_None/payload').read_bytes()
    seed = 173000 + 10 * (-2 + 20) + 7 * len('150L')
    require(seed == 173208, 'noise seed')
    with (out/'corrected.jsonl').open('x') as records:
        for level in (-2, -1.75):
            tag = f'target_{level}'
            result = run(out, tag, target, seed, level)
            require(result['clean'] == native.digest((out/'g0_None/clean.wav').read_bytes()),
                    'clean target')
            print(json.dumps(result), file=records, flush=True)
            samples = array.array('h', (out/tag/'test.wav').read_bytes()[44:])
            print(tag, result['output']['whole'], 'negative rail count', samples.count(-32768),
                  'rendered', result['rendered'], flush=True)


def polarity(out):
    # A clipped int16 minimum cannot be negated in int16. The native loader
    # accepts float samples as well. Each multiple of 2^-15 is exact in f32.
    with (out/'polarity.jsonl').open('x') as dst:
        for name in ('records', 'corrected'):
            for line in (out/(name+'.jsonl')).read_text().splitlines():
                record = json.loads(line)
                if not any(d['inverted'] for d in record['output'].values()):
                    continue
                work = out/record['tag']
                target = (work/'payload').read_bytes()
                samples = array.array('h', (work/'test.wav').read_bytes()[44:])
                negative = array.array('f', (-x/32768.0 for x in samples))
                require(negative.itemsize == 4 and all(-y*32768 == x for x, y in zip(samples, negative)),
                        'negative exactness')
                path = work/'negative.f32'
                path.write_bytes(negative.tobytes())
                paired = []
                for binary in ('rx', 'trace'):
                    prefix = str(work/('negative-'+binary))
                    result = subprocess.run([str(out/binary), '--chunk', '1919', '--expect',
                                             str(work/'payload'), '--dump', prefix, str(path)],
                                            capture_output=True, text=True, timeout=180)
                    require(result.returncode in (0, 1), 'sign control failed')
                    Path(prefix+'.log').write_text(result.stdout + result.stderr)
                    summary, = [l for l in result.stdout.splitlines() if l.startswith('file=')]
                    fields = [v for v in summary.split() if not v.startswith('cpu_')]
                    blocks = [l for l in result.stdout.splitlines() if l.startswith('  block ')]
                    data = [Path(prefix+'.'+side+'.bin').read_bytes() for side in ('whole','stream')]
                    paired.append((result.returncode, fields, blocks, data))
                require(paired[0] == paired[1], 'instrumented sign mismatch')
                r = dict(tag=record['tag'], negative=native.digest(path.read_bytes()),
                         paths=[metrics(d, target) for d in data],
                         identical=[d == (work/('rx.'+side+'.bin')).read_bytes()
                                    for side, d in zip(('whole', 'stream'), data)],
                         gates=[s for s in result.stderr.splitlines() if s.startswith('L629RESULT')])
                print(json.dumps(r), file=dst, flush=True)
                print(r['tag'], 'reversed', r['identical'], r['paths'][0], flush=True)


if __name__ == '__main__':
    main()
