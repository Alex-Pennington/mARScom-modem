# SPDX-License-Identifier: GPL-3.0-or-later
"""Build paired stock / guarded phase probe in a temporary source copy."""
from pathlib import Path
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit604ab as kit


def guard(f):
    replace = kit.replace
    k = '        std::vector<std::array<cplx, NF * 4>> corr(nsym);'
    replace(f, k, k + '''
        const bool trial604 = flat604 && nsym == 40 && ip->input_bits == 40;
        decltype(corr) raw604(trial604 ? nsym : 0);''')
    k = '            const cplx compensate = std::polar(1.0, -carrier_phase);'
    replace(f, k, k + '''
            if (trial604)
                std::copy(A.begin(), A.end(), raw604[i].begin());''')
    # Reuse the exact native gain window and bit projection in the flat arm.
    s = f.read_text()
    start = s.index('        std::vector<double> rescored(nbits);')
    stop = s.index('        for (int n = 0; n < nbits; ++n)', start)
    body = s[start:stop]
    key = '            rescored[2 * i] ='
    assert body.count(key) == 1
    measured = body.replace(key, '''            if (trial604)
                observed604 += m[2 * interleaved[2*i] + interleaved[2*i+1]];
''' + key)
    replace(f, body, '        double observed604 = 0;\n'+measured)
    key = '        // Deep fades can leave a valid Short block boundary'
    replace(f, key, '        const auto before604 = refined;\n'+key)
    key = '        if (weak_block && v != refined) break;'
    alternate = measured.replace('corr[', 'raw604[').replace('observed604', 'flat_score604')
    replace(f, key, '''
        // Keep weak decisions and any actual recovery intervention intact.
        if (trial604 && !weak_block && refined == before604 && v != refined) {
            double flat_score604 = 0;
''' + alternate + '''
            if (flat_score604 - observed604 > 1e-9) {
                std::vector<double> bits604(nbits), x604, y604;
                for (int i = 0; i < nbits; ++i)
                    bits604[i] = rescored[(long(i)*ip->increment) % nbits];
                if (depuncture(bits604, ip->input_bits, *wp, x604, y604)
                        && walsh_closed_path(x604, y604, code) == v)
                    refined = v;
            }
        }
''' + key)


def build(dest):
    replace = kit.replace

    def edit(f, k, v):
        if f.name == 'appd_walsh.h':
            assert 'flat604' in v and 'compensate' in k
            with patch.object(kit, 'replace', replace):
                guard(f)
        else:
            replace(f, k, v)
    with patch.object(kit, 'replace', edit):
        kit.build(dest)


if __name__ == '__main__':
    build(Path(sys.argv[1]))
