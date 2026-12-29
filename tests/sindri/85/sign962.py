"""Locate sign disagreements relative to selected blocks. No policy edits."""
import json
from pathlib import Path
import tempfile

from busy959 import build, edit, replay
from gate960 import gate


def trace(src):
    anchor = 'if (got != expect) ++bu.probe_sign_errors;'
    src = edit(gate(src), anchor, anchor + r'''
        std::fprintf(stderr,"SIGN %ld %d %zu %d %d %.9g %.9g\n",
                     origin+n0,bu.probes,frames.size(),got,expect,ep,em);''')
    anchor = 'bu.clean = ok;'
    return edit(src, anchor, r'''
    std::fprintf(stderr,"SPAN %ld %d %zu %zu %d %d\n",
                 origin+n0,fpb,bu.blocks.size(),frames.size(),bu.probes,bu.probe_sign_errors);
    ''' + anchor)


def summary(row):
    signs = []
    for event in row['events']:
        tag, *d = event.split()
        if tag == 'DET':
            signs = []
        elif tag == 'SIGN':
            # Mode retries and carrier preroll restart the per-burst counters.
            if d[1] == "1":
                signs = []
            signs.append(list(map(int, d[:5])))
        elif tag == 'SPAN':
            start, fpb, blocks, frames, count, errors = map(int, d)
            assert len(signs) == count
            assert all(s[0] == start and s[1] == i for i, s in enumerate(signs, 1))
            bad = [s[2]+1 for s in signs if s[3] != s[4]]
            assert len(bad) == errors
            yield start, fpb*blocks, frames, count, bad


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp), instrument=trace)
        for base in (9590101, 9600101, 9610101):
            for row in replay(Path(tmp), base, 27):
                print(json.dumps(row), flush=True)
