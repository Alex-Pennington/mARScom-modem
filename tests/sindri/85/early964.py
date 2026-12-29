"""Observe pre-gate exits on the full and fixed-crop inputs from 963."""
from pathlib import Path
import tempfile

from busy959 import build, edit
from crop961 import crop, study
from sign962 import trace


def early(src):
    src = trace(src)
    for event, expr, cutoff in (
            ('gain', 'gain', '<= 1e-9'),
            ('six', 'probe_presence(r, k_sync, int(ref_off), 6)', '< cfg.probe_presence_min'),
            ('twelve', 'pp', '< cfg.probe_presence_min'),
            ('post', 'match', '< cfg.probe_presence_min')):
        anchor = f'if ({expr} {cutoff}) continue;'
        code = (
            f'{{ const auto value964 = {expr};\n'
            f'      std::fprintf(stderr,"EARLY %ld {event} %.9g %d\\n",origin+n0,'
            f'double(value964),int(value964 {cutoff}));\n'
            f'      if (value964 {cutoff}) continue; }}'
        )
        src = edit(src, anchor, code)
    anchor = '// not a usable header: treat as a false detection'
    return edit(src, anchor, r'std::fprintf(stderr,"EARLY %ld invalid 0 1\n",origin+n0);')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp), crop, early)
        study(Path(tmp), 9630101)
