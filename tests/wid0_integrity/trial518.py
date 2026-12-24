# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed endpoint. Compare stock, raw ridge agreement, native
proposal confirmation and LS stability after both (primary). Reject any exact loss, new
wrong, block deterioration or null delivery. Require a disjoint gain."""
import subprocess
import gate516
from ridge518 import select


def jobs():
    # Match the previous magnitude profiles before generating any audio.
    profile = gate516.profile.replace('5161001', '5181001').replace('5141021', '5135113')
    name = gate516.root / 'profile518'
    name.with_suffix('.cpp').write_text(profile)
    subprocess.run(['g++', '-O2', '-std=c++17', '-Inative516', str(name.with_suffix('.cpp')),
                    '-o', str(name)], check=True)
    fades = list(map(int, subprocess.check_output([name], text=True).split()))
    payloads = [s for s in range(5182001, 5183001) if len(gate516.fixture(s)) == 90][:6]
    assert len(set(fades)) == len(payloads) == 6
    for j, fade in enumerate(fades):
        signal = (payloads[j], fade, 5183001+j, -1 if j < 2 else 2)
        for mode in ('single', 'null'):
            yield signal, mode
    yield (5152182, 5151006, 5183007, -1), 'single'
    yield (5152585, 5151157, 5183008, 3), 'single'
    yield (5172141, 5171190, 5183009, 2), 'single'


if __name__ == '__main__':
    gate516.select = select
    for signal, mode in jobs():
        gate516.test(signal, mode)
