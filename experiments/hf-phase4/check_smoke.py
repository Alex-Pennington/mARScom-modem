"""Test the checker against altered copies of the native qualification record."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import verify

root = Path(sys.argv[1])
raw = (root/'result.tsv').read_text()
verify.assess('2400L','clean',100,root)
with TemporaryDirectory() as copy:
    rows = raw.splitlines()
    stock = next(r for r in rows if r.startswith('file\tstock\t'))
    mutated = stock[:-1] + ('1' if stock[-1]=='0' else '0')
    for bad in (raw.replace(stock,mutated),raw.replace('clean','bad'),raw.replace(stock,rows[-1]),
                raw[:raw.rfind('\n',0,-1)+1], raw.replace('guided','unknown')):
        (Path(copy)/'result.tsv').write_text(bad)
        try:
            verify.assess('2400L','clean',100,copy)
        except ValueError:
            continue
        raise AssertionError('corruption accepted')
