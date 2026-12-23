# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed endpoint. Compare stock, guarded winner, proposal-confirmed
(primary), and doubly confirmed changes. Reject any exact loss, new
wrong, block deterioration or null delivery. Require a disjoint gain."""
import subprocess
import gate516
from choose517 import select


def jobs():
    # Match the previous magnitude profiles before generating any audio.
    profile = gate516.profile.replace('5161001', '5171001').replace('5141021', '5135113')
    name = gate516.root / 'profile517'
    name.with_suffix('.cpp').write_text(profile)
    subprocess.run(['g++', '-O2', '-std=c++17', '-Inative516', str(name.with_suffix('.cpp')),
                    '-o', str(name)], check=True)
    fades = list(map(int, subprocess.check_output([name], text=True).split()))
    payloads = [s for s in range(5172001, 5173001) if len(gate516.fixture(s)) == 90][:6]
    assert len(set(fades)) == len(payloads) == 6
    for j, fade in enumerate(fades):
        signal = (payloads[j], fade, 5173001+j, -1 if j < 2 else 2)
        for mode in ('single', 'null'):
            yield signal, mode
    yield (5152182, 5151006, 5173007, -1), 'single'
    yield (5152585, 5151157, 5173008, 3), 'single'
    yield (5136108, 5135113, 5173009, 3), 'single'


if __name__ == '__main__':
    gate516.select = select
    for signal, mode in jobs():
        gate516.test(signal, mode)
