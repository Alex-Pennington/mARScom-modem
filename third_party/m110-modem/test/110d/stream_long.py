"""m110d_rx --stream on transmissions longer than one segment (mARScom-modem#42), generated signals only.

  stream_long.py m110d_tx m110d_rx m110d_chan CASE

CASE multi   one WID 3 Long transmission of about 190 s, stream (default segment) and stream with
             --max-message 20 (four or more windows): bytes equal file mode and the payload, EOM found.
     walsh   the same for WID 0 Long, whose decoder carries its loop state between blocks.
     impaired WID 5 Long, about 100 s, through AWGN (15 dB) with a 40 Hz frequency offset and a 30 ppm
             sample-clock error: the carrier phase and the clock must carry across windows.
     pending WID 0 Long, 900 bytes, with the next-to-last interleaver block blanked so the decoder
             holds it back (WalshCarry::pending) at the end of a window: stream_end_s must be where
             the signal ends (the tail of the audio), not one block later (the tail is 1 s), at --max-message 36 to 38: the held block lands at the end of a window in one of them.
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


def blank(src, dst, t0, t1):
    with wave.open(str(src)) as w:
        params, raw = w.getparams(), bytearray(w.readframes(w.getnframes()))
    fs = params.framerate
    raw[2 * int(t0 * fs):2 * int(t1 * fs)] = bytes(len(raw[2 * int(t0 * fs):2 * int(t1 * fs)]))
    with wave.open(str(dst), 'wb') as w:
        w.setparams(params)
        w.writeframes(bytes(raw))
    return len(raw) / 2 / fs


def stream_end(rx, wav, *opts):
    with open(wav, 'rb') as feed:
        out = subprocess.check_output([rx, '--stream', *opts], stdin=feed)
    return [float(m[1]) for m in re.finditer(rb'(?m)^stream_end_s=([0-9.]+)', out)]


def stream(rx, wav, *opts):
    with open(wav, 'rb') as feed:
        out = subprocess.check_output([rx, '--stream', *opts], stdin=feed)
    return [text(r) for r in re.split(rb'(?m)^message=\d+\n', out)[1:]]


def whole(rx, wav):
    return text(subprocess.check_output([rx, str(wav)]))


def check(tx, rx, chan, case, work):
    if case == 'walsh':
        wid, size = 0, 420
    elif case == 'pending':
        wid, size = 0, 900
    elif case == 'impaired':
        wid, size = 5, 20000
    else:
        wid, size = 3, 14000
    payload, wav = make(tx, wid, size, 42000 + wid, work, 'a.wav')
    expect = [(payload, b'1', size)]
    if case == 'pending':
        # Table D-XI Long block: 7.68 s from 1.5 s in; blank block 11 of 13 (the last holds the EOM)
        length = blank(wav, work / 'p.wav', 1.5 + 7.68 * 11, 1.5 + 7.68 * 11 + 7.8)
        ends = [stream_end(rx, work / 'p.wav', '--max-message', str(m)) for m in (36, 37, 38, 120)]
        print(case, 'audio', length, 'stream_end_s', ends)
        if any(len(e) != 1 or abs(e[0] - (length - 1.0)) > 0.3 for e in ends):
            raise SystemExit('stream_end_s is not where the signal ends')
        return
    if case == 'impaired':
        subprocess.run([chan, '--preset', 'awgn', '--snr', '15', '--foff', '40', '--ppm', '30', '--seed', '7',
                        str(wav), str(work / 'i.wav')], check=True, stdout=subprocess.DEVNULL)
        wav = work / 'i.wav'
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
        check(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], Path(d))
