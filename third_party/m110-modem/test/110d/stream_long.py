"""m110d_rx --stream on transmissions longer than one segment (mARScom-modem#42), generated signals only.

  stream_long.py m110d_tx m110d_rx CASE

CASE multi   one WID 3 Long transmission of about 110 s, stream (default segment) and stream with
             --max-message 20 (four or more windows): bytes equal file mode and the payload, EOM found.
     walsh   the same for WID 0 Long, whose decoder carries its loop state between blocks.
     pair    two transmissions back to back in one feed, each longer than the 20 s window: two
             records, each equal to its payload and to file mode.
Input is 8 kHz, as the stations feed it. The stream path must give file mode's bytes.
"""
import random
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path


def text(record):
    fields = dict(line.split(b'=', 1) for line in record.splitlines() if b'=' in line)
    data = re.sub(rb'\\x([0-9a-fA-F]{2})', lambda m: bytes([int(m[1], 16)]), fields[b'text'])
    return data, fields[b'eom'], int(fields[b'bytes'])


def make(tx, wid, size, seed, work, name):
    payload = random.Random(seed).randbytes(size)
    out = work / name
    subprocess.run([tx, '--wid', str(wid), '--interleaver', 'long', '--rate', '8000', '--lead', '1',
                    '--tail', '1', '-o', str(out)], input=payload, check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    return payload, out


def stream(rx, wav, *opts):
    with open(wav, 'rb') as feed:
        out = subprocess.check_output([rx, '--stream', *opts], stdin=feed)
    return [text(r) for r in re.split(rb'(?m)^message=\d+\n', out)[1:]]


def whole(rx, wav):
    return text(subprocess.check_output([rx, str(wav)]))


def check(tx, rx, case, work):
    if case == 'walsh':
        wid, size = 0, 420
    else:
        wid, size = 3, 14000
    payload, wav = make(tx, wid, size, 42000 + wid, work, 'a.wav')
    expect = [(payload, b'1', size)]
    files = [whole(rx, wav)]
    if case == 'pair':
        payload2, wav2 = make(tx, wid, size // 2, 42100 + wid, work, 'b.wav')
        files.append(whole(rx, wav2))
        expect.append((payload2, b'1', size // 2))
        with wave.open(str(wav)) as a, wave.open(str(wav2)) as b:
            params = a.getparams()
            audio = a.readframes(a.getnframes()) + bytes(2 * 8000 * 3) + b.readframes(b.getnframes())
        wav = work / 'pair.wav'
        with wave.open(str(wav), 'wb') as w:
            w.setparams(params)
            w.writeframes(audio)
    ok = True
    for opts in ([], ['--max-message', '20']):
        got = stream(rx, wav, *opts)
        print(case, opts, [(len(d), e, n) for d, e, n in got], 'file', [(len(d), e, n) for d, e, n in files])
        if got != expect or got != files:
            ok = False
    if not ok:
        raise SystemExit('stream record differs from the payload or from file mode')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        check(sys.argv[1], sys.argv[2], sys.argv[3], Path(d))
