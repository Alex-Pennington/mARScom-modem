"""Local D12L diagnostic. No submitted tasks, survey outputs or receiver edits persist."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from hold655 import pinned_sources
from survey654 import require, sha256

PIN = '8441166b4dd64f29d19ceba52734959649945981'
OBSERVE = '2ca7b94b3cfe1f4ae534716e3240251f0ad70b2bfa6aebf4737fd1ef835d7912'
SEEDS = (6560201, 6560202)

# Read the final result only, including the stream segment offset in the 48 kHz domain.
TRACE = r"""
    std::printf("trace=%ld %d %.9f %.9f %.4f %d", (long)r.eom_bit, r.blocks_decoded,
                r.reencode_agree, r.probe_quality, r.data_start_sample + acq_offset*48000, int(r.eq_used));
    for (int f : r.boundary_frames) std::printf(" %d", f);
    std::printf("|");
    for (const auto& p : r.track) std::printf(" %.7f", p[2]);
    std::printf("\n");
"""


def replace_once(s, old, new):
    require(s.count(old) == 1, old)
    return s.replace(old, new)


def build(repo, job, root):
    archive = subprocess.check_output(['git', '-C', repo, 'archive', PIN, 'third_party'])
    subprocess.run(['tar', '-x', '-C', root], input=archive, check=True)
    src = root / 'third_party/m110-modem'
    patch = (job / 'observe.py').read_bytes()
    require(sha256(patch).hexdigest() == OBSERVE, 'observe.py pin')
    subprocess.run([sys.executable, '-I', '-'], input=patch, cwd=src, check=True)
    main = src / 'm110d_rx/main.cpp'
    anchor = '    std::printf("file='
    main.write_text(replace_once(main.read_text(), anchor, TRACE + anchor))
    for name in ('m110d_tx', 'm110d_rx'):
        subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
                        '-I.', '-Isrc', '-D_USE_MATH_DEFINES', name+'/main.cpp', '-o', root/name],
                       cwd=src, check=True)


# Reuse exactly the driver up to witness/enrollment. Hold the channel and input fixed.
DRIVER = """
fs,x = transmit(a.truth,False)
assert fs == 8000 and len(a.truth) == 240
base = fs,channel(x,fs)
original = positions
turn,mid,late = original(a,len(x))
seen = set()
def report(label,shift,data):
    row = capture(label,data)
    assert row['pcm'] not in seen
    seen.add(row['pcm'])
    if label != 'short':
        assert row['source'] == sha(base[1].tobytes())
    for side in ('whole','stream'):
        events = []
        for e in row[side]:
            b = bytes.fromhex(e.pop('hex'))
            assert e['n'] == len(b)
            xor = [u^v for u,v in zip(data,b)]
            bad = [i for i,v in enumerate(xor) if v]
            head,tail = e.pop('trace').split('|')
            bit,blocks,agree,q,start,eq,*bounds = head.split()
            events.append(dict(e, exact=b==data, errors=sum(v.bit_count() for v in xor),
                               span=[min(bad),max(bad)] if bad else [], bit=int(bit),
                               blocks=int(blocks), agree=float(agree), quality=float(q),
                               start=float(start), eq=int(eq), boundaries=list(map(int,bounds)),
                               tau=list(map(float,tail.split()))))
        print(json.dumps(dict(seed=a.seed,side=side,label=label,shift=shift,
                              turn=turn+shift if shift is not None else None,
                              expected=len(data)*8,events=events)),flush=True)
        if label in ('full','short'):
            assert len(events)==1 and events[0]['exact'] and events[0]['ok']
            assert events[0]['bit']==8*len(data)
report('full',None,a.truth)
report('short',None,a.truth[:120])
for delta in (-1280,0,1280):
    assert 0 < turn+delta < turn+delta+400 < mid
    positions = lambda a,n: (turn+delta,mid,late)
    for arm in ('ramp-full','dip-full'):
        report(arm,delta,a.truth)
"""


def run(repo, job):
    require(__debug__, 'run with assertions enabled')
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        jobs = pinned_sources(job, root)
        require(set(SEEDS).isdisjoint(jobs.values()), 'survey seed collision')
        build(repo, job, root)
        driver = root / 'task.py'
        source, marker, _ = driver.read_text().partition('# Per-task positive witness')
        require(marker, 'driver split')
        key = "note=h.get('stream_note')"
        driver.write_text(replace_once(source, key, key+",trace=h['trace']") + DRIVER)
        for seed in SEEDS:
            task = f'fade/D12L/shift656-{seed}'
            require(task not in jobs, task)
            with (root/'common.py').open('a') as f:
                f.write(f'\njobs[{task!r}] = {seed}\n')
            scratch = root / str(seed)
            scratch.mkdir()
            subprocess.run([sys.executable, '-IB', driver, '--seed', str(seed), '--task-id', task,
                            '--work-dir', scratch, '--attempt-dir', scratch],
                           cwd=root, timeout=400, check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modem', type=Path)
    parser.add_argument('job', type=Path)
    args = parser.parse_args()
    run(args.modem, args.job)
