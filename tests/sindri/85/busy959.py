"""Paired buffered diagnostics. Run from the research repository root."""
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

PIN = '7277795f3b98a300d80f2be224141048cc38aed0'


def edit(src, anchor, replacement):
    if src.count(anchor) != 1:
        raise ValueError(anchor)
    return src.replace(anchor, replacement)


def build(root, transform=lambda s: s, instrument=lambda s: s):
    with subprocess.Popen(['git', 'archive', PIN, 'third_party/m110b-appc',
                           'third_party/m110-modem/src/channel'], stdout=subprocess.PIPE) as proc:
        with tarfile.open(mode='r|', fileobj=proc.stdout) as tree:
            tree.extractall(root, filter='data')
        if proc.wait():
            raise RuntimeError('fetch main for the pinned sources')
    src = root/'third_party/m110b-appc/src'
    driver = Path(__file__).with_name('paired.cpp').read_text()
    driver = edit(driver, 'trial < 12', 'trial < 4')
    driver = edit(driver, '{"ordinary", "earlier_block"}', '{"ordinary"}')
    driver = edit(driver, 'const auto cpu_start', r'''std::fprintf(stderr,"CASE %llu %d %zu\n",
        (unsigned long long)channel.seed, arm, join);
    const auto cpu_start''')
    (root/'fixture.cpp').write_text(transform(driver))
    rx = src/'appc_rx.cpp'
    s = instrument(rx.read_text())
    for anchor, line in [
        ('const bool inside_busy = dt.n < busy_until;',
         r'std::fprintf(stderr,"DET %ld %.9f %ld %d %d\n",origin+dt.n,dt.metric,origin+busy_until,int(dt.n<busy_until),int(last_clean));'),
        ('if (takeB) {', r'std::fprintf(stderr,"PASS %ld %ld %ld %d %s\n",origin+n0,eom_at,eomB,int(takeB),end_reason.c_str());'),
        ('emit(std::move(bu), index++);', r'std::fprintf(stderr,"EMIT %ld %ld %d %d\n",origin+n0,eom_at,int(bu.clean),int(bu.second_pass));'),
    ]:
        s = edit(s, anchor, line+'\n    '+anchor)
    anchor = 'busy_until = inside_busy ? std::max(busy_until, end) : end;'
    rx.write_text(edit(s, anchor, anchor+r'''
    std::fprintf(stderr,"END %ld\n",origin+busy_until);'''))
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-DCURRENT_RX',
                    '-pthread', '-I'+str(src), '-I'+str(root/'third_party/m110-modem/src'),
                    *sorted(src.glob('*.cpp')), root/'fixture.cpp', '-o', root/'pairs'], check=True)


def replay(root, seed, snr):
    run = subprocess.run([root/'pairs', str(snr), str(seed), '3200'], text=True,
                         capture_output=True, check=True, timeout=180)
    chunks = run.stderr.split('CASE ')
    rows = run.stdout.splitlines()
    assert not chunks[0] and len(rows) == 12
    for i, (chunk, row) in enumerate(zip(chunks[1:], rows, strict=True)):
        head, *events = chunk.splitlines()
        case, arm, join = map(int, head.split())
        r = json.loads(row)
        assert (case, arm) == (r['seed'], r['arm']) == (seed+i//3, i%3-1)
        del r['decode_cpu_ms']
        yield dict(r, join=join, events=events)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp))
        for entry in replay(Path(tmp), 9590101, 27):
            print(json.dumps(entry), flush=True)
