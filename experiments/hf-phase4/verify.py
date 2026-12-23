"""Controller verifier and independent scorer. No imports from the worker."""
from pathlib import Path
import re
import sys

LENGTH = {'4800S': 1800, '2400L': 1800, '150L': 112, '300L': 225}
PATHS = ('file', 'stream')
POLICIES = ('stock', 'guarded', 'guided')
MODES = set('AUTO UNKNOWN 75S 75L 150S 150L 300S 300L 600S 600L 1200S 1200L 2400S 2400L 4800S 4800L 600V 1200V 2400V 600H 1200H'.split())


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def payload(mode, seed):
    state = seed
    data = bytearray()
    for _ in range(LENGTH[mode]):
        state = (1664525 * state + 1013904223) % (1 << 32)
        data.append(state >> 24)
    data[-1] |= 1
    return bytes(data)


def assess(mode, profile, seed, directory):
    target = payload(mode, seed)
    p = Path(directory) / 'result.tsv'
    require(not p.is_symlink() and p.is_file() and p.stat().st_size <= 524288, 'file')
    raw = p.read_bytes()
    require(raw.endswith(b'\n') and raw.count(b'\n') == 7, 'incomplete output')
    header, *lines = raw.decode('ascii').splitlines()
    header, fingerprint = header.rsplit('\t',1)
    require(fingerprint.isdigit() and 0 <= int(fingerprint) < 2**64, 'capture')
    samples = 372960 if mode == '4800S' else 889440
    require(header == f'{mode}\t{profile}\t{seed}\t{samples}', 'identity')
    require(profile in ('clean','bad','awgn','fade','stress'), 'profile')
    rows, outcomes = {}, {}
    for line in lines:
        path, policy, detected, *numbers, encoded = line.split('\t')
        key = (path, policy)
        require(path in PATHS and policy in POLICIES and key not in rows and detected in MODES, 'row')
        require(all(re.fullmatch(r'-?\d{1,12}', x) for x in numbers), 'number')
        ok, end, blocks, first, lag, wall, cpu, rss, frames, reduced, retries, selected, peak, slow, flush = map(int, numbers)
        require(ok in (0,1) and end in (0,1) and 0 <= reduced <= frames <= 1000000, 'flags')
        require(0 < wall and 0 < cpu and 0 < rss and 0 <= lag <= wall, 'telemetry')
        require(0 <= blocks <= 1000 and (first == -1 or 0 < first <= samples), 'block range')
        require(policy != 'stock' or reduced == 0, 'stock modified')
        require(0 <= selected <= retries <= 1 and (not selected or reduced), 'retry')
        require(not retries or (policy == 'guarded' and path == 'file' and detected == '4800S'), 'scope')
        require(policy != 'guarded' or retries or not reduced, 'unexpected reduction')
        require(0 <= peak <= wall and 0 <= slow <= (samples+479)//480 and 0 <= flush <= lag, 'profile times')
        require(path != 'file' or not (peak or slow or flush), 'stream timings')
        require(re.fullmatch(r'(?:[0-9a-f]{2}){0,32768}', encoded), 'hex')
        data = bytes.fromhex(encoded)
        if path == 'file':
            require((blocks, first, lag) == (0, -1, 0), 'file telemetry')
        else:
            require((first > 0) == bool(data) and (blocks or not (data or ok or end)), 'stream')
        require(not ok or data, 'empty delivery')
        # Missing bytes count as eight errors. Excess bytes invalidate exactness.
        errors = longest = burst = 0
        for i, byte in enumerate(target):
            diff = byte ^ data[i] if i < len(data) else 255
            errors += diff.bit_count()
            for j in range(8):
                burst = burst+1 if diff & (1 << j) else 0
                longest = max(burst, longest)
        outcomes[key] = detected, ok, end, blocks, first, data
        exact = data == target and detected == mode and bool(end)
        rows[key] = dict(fingerprint=fingerprint, errors=errors, bits=8*len(target), longest=longest,
                         exact=int(exact), delivered=int(ok and exact),
                         false_delivery=int(ok and not exact), mode_error=int(detected != mode),
                         eom_error=1-end, extra=max(0,len(data)-len(target)),
                         blocks=blocks, first=first, backlog_us=lag, wall_us=wall,
                         cpu_us=cpu, rss_kib=rss, frames=frames, reduced=reduced,
                         retries=retries, selected=selected, peak_push_us=peak, slow_pushes=slow, flush_us=flush,
                         late=int(lag > (600000 if mode == '4800S' else 4800000)))
    require(len(rows) == 6, 'missing policy')
    for path in PATHS:
        baseline = outcomes[path,'stock']
        candidate = outcomes[path,'guarded']
        if not rows[path,'guarded']['selected']:
            require(candidate == baseline, 'stock fallback mismatch')
        else:
            require(candidate[:3] == baseline[:3] == ('4800S',1,1)
                    and len(candidate[-1]) == len(baseline[-1]), 'unsafe selection')
    if (mode,profile,seed) == ('2400L','clean',100):
        for path in PATHS:
            require(rows[path,'stock']['delivered'] == 1, 'stock smoke')
            for policy in POLICIES:
                require(rows[path,policy]['frames'] > 0, 'inactive smoke')
            require(rows[path,'guided']['reduced'] > 0, 'inactive control')
    return rows


if __name__ == '__main__':
    mode, profile, seed, directory, status = sys.argv[1:]
    try:
        require(status == '0', 'worker exit')
        assess(mode,profile,int(seed),directory)
    except (ValueError, OSError, KeyError) as error:
        sys.exit(str(error))
