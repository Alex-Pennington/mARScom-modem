# SPDX-License-Identifier: GPL-3.0-or-later
"""Build two receiver arms in a temporary copy using the existing paired fixture."""
from pathlib import Path
import sys
from unittest.mock import patch
import kit604ab as kit


def instrument(header,replace):
    src=header.read_text()
    rescore=src[src.index('        // Use the first codeword as training'):
                src.index('        // Deep fades can leave a valid Short block boundary')]
    assert rescore.count('return;')==1
    labels=rescore[rescore.index('        std::vector<int> interleaved'):
                   rescore.index('        std::vector<double> rescored')]
    rescore=rescore.replace('return;', 'throw std::logic_error("puncture");')
    code=Path(__file__).with_name('joint604hs.inc').read_text()
    code=code.replace('/* RESCORE */',rescore).replace('/* LABELS */',labels)
    for key,extra in [
        ('        std::vector<std::array<bool, NF>> used(nsym);',
         '        decltype(corr) raw604(flat604 && nsym == 40 ? nsym : 0);'),
        ('            const cplx compensate = std::polar(1.0, -carrier_phase);',
         '            if (!raw604.empty()) std::copy(A.begin(),A.end(),raw604[i].begin());'),
        ('        std::vector<int> v = viterbi_tb(s1, s2, code);',
         '        std::vector<double> origX604,origY604; if(!raw604.empty()){origX604=s1;origY604=s2;}'),
        ('        if (weak_block && v != refined) break;',code)]:
        replace(header,key,extra+'\n'+key)


def build(dest):
    original=kit.replace
    def edit(file,key,value):
        if file.name=='appd_walsh.h':
            assert 'compensate' in key
            instrument(file,original)
        elif 'redraw(c.seed, 60410)' not in value:
            original(file,key,value)
    with patch.object(kit,'replace',edit):
        kit.build(dest)


if __name__=='__main__':
    build(Path(sys.argv[1]))
