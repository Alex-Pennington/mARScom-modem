# SPDX-License-Identifier: GPL-3.0-or-later
"""Split pre-word input noise into early history and boundary."""
from fade604ey import TRACE, Path, np, build, run, errors, TemporaryDirectory, compare

SPLIT = TRACE.replace('if (mask604==9 && target)', '''
            if ((mask604==1 && i<start(2)) ||
                (mask604==2 && i<start(2)-512) ||
                (mask604==3 && i>=start(2)-512 && i<start(2))) scale=high;
            if (mask604==9 && target)''')


def report():
    t = [4803416, -5, 75, 20, .5, 6, 450, 2550, 'dual']
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'probe', SPLIT)
        records = {}
        left, right = [int(np.floor((8832+5120*i)*1.00002+.5)) for i in (2,3)]
        for mask in (0,4,1,2,3):
            (ref, arms, raw), trace = run(d, d/'probe', t, 10*mask+1)
            header, data = trace.split(b'\n',1)
            assert header == b'8832 61953'
            signal, noise, draws = np.frombuffer(data, dtype=np.float64).reshape(3,-1)
            wave = np.frombuffer(raw, dtype=np.float64)
            np.testing.assert_allclose(wave,signal+noise,rtol=0,atol=1e-11)
            if mask == 0:
                original = signal,draws,ref,wave
            np.testing.assert_array_equal(signal, original[0])
            np.testing.assert_array_equal(draws, original[1])
            assert ref==original[2]
            records[mask] = arms, wave
            if mask == 2:
                np.testing.assert_allclose(wave[left:],original[3][left:],rtol=0,atol=1e-11)
            if mask == 3:
                np.testing.assert_array_equal(wave[:left-512],original[3][:left-512])
            if mask == 1:
                np.testing.assert_array_equal(wave[:right],records[4][1][:right])
            print(mask, 'in-word max',abs(wave-original[3])[left:right].max())
            for k,arm in enumerate(arms):
                assert arm[:5]==[1,1,1,360,10]
                delta = [compare(arm[-1],records[m][0][k][-1]) for m in (0,4) if m in records]
                print(k,errors(ref,arm),delta,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
