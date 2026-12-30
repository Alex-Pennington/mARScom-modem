# SPDX-License-Identifier: GPL-3.0-or-later
"""Matched noise intervention before the audio filter on synthetic 4803416."""
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch
import kit604ab as kit
from silent604dy import Path, sys, np, roster
from archive604de import arguments

NOISE = r"""
        Rng original(c.seed, 1);
        const double high=std::sqrt(st.span.power/std::pow(10.0,0.8)*(fs/2.0)/c.noise_bw_hz);
        const auto start = [&](long b) {
            return std::lround((payload604+b*5120)*(1.0+c.ppm*1e-6));
        };
        std::fprintf(stderr,"%ld %zu\n",payload604,y.size());
        for(long i=0;i<long(y.size());++i){
            const int area=i>=start(2) && i<start(3) ? 1 :
                           i>=start(6) && i<start(7) ? 2 : 4;
            y[i] += ((mask604 & area) ? high : sd)*original.normal();
        }
        std::fwrite(y.data(),sizeof(double),y.size(),stderr);
"""


def build(exe, intervention=NOISE):
    replace = kit.replace

    def edit(f, k, v):
        if 'redraw(c.seed, 60410)' in v:
            v = intervention
        replace(f, k, v)
    with patch.object(kit, 'replace', edit):
        kit.build(exe)


def regions(payload, size, ppm):
    b = np.floor((payload+5120*np.arange(8))*(1+ppm*1e-6)+.5).astype(int)
    assert b[7] <= size
    r = np.full(size, 4)
    r[b[2]:b[3]] = 1
    r[b[6]:b[7]] = 2
    return r


def run(d, exe, t, order):
    wave = d/'wave'
    p = subprocess.run([exe, *arguments((t, order)), wave], capture_output=True,
                       check=True, timeout=180)
    truth, *rows = p.stdout.decode().splitlines()
    arms = []
    for i, row in enumerate(rows):
        fields = row.split()
        assert i == int(fields[0]) and len(fields) in (9, 10)
        arms.append(list(map(int, fields[1:6])) + [fields[9] if len(fields) == 10 else ''])
    assert len(arms) == 2
    return (truth, arms, wave.read_bytes()), p.stderr


def errors(ref, arm):
    if arm[:4] != [1, 1, 1, len(ref)*4] or len(arm[-1]) != len(ref):
        return None
    return [(int(ref[i:i+10], 16)^int(arm[-1][i:i+10], 16)).bit_count()
            for i in range(0, len(ref), 10)]


def check_table(mask, ref, arms):
    for k, arm in enumerate(arms):
        left = 0 if mask & 1 else 20 if mask & 4 else (22,17)[k]
        right = 0 if mask & 2 else (26,22)[k]
        assert errors(ref,arm) == [0,0,left,0,0,0,right,0,0]


def report(root, d):
    order, (t, ref, records) = roster(root)[0]
    assert t[:2] == [4803416, -5] and order == 1
    build(d/'partition604er')
    with TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        low, _ = run(scratch, d/'baseline', t, order)
        high, _ = run(scratch, d/'baseline', [t[0], 8, *t[2:]], order)
        assert low[0] == high[0] == ref
        assert low[1][0] == records[0][:5]+records[0][-1:]
        for mask in (0, 7, 1, 2, 3, 4, 5, 6):
            result, trace = run(scratch, d/'partition604er', t, order+10*mask)
            header, raw = trace.split(b'\n', 1)
            payload, n = map(int, header.split())
            y = np.frombuffer(raw, dtype=np.float64)
            assert result[0] == ref and n == len(y)
            if mask == 0:
                assert result == low
                a = y
                partition = regions(payload, n, t[3])
                print('payload, samples, region sizes', payload, n,
                      [(partition == k).sum().item() for k in (1, 2, 4)])
            elif mask == 7:
                assert result == high
                b = y
                assert (a != b).all()
            else:
                np.testing.assert_array_equal(y, np.where(partition & mask, b, a))
            check_table(mask, ref, result[1])
            print(mask, result[1][0][:5], errors(ref, result[1][0]),
                  'flat', errors(ref, result[1][1]), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
