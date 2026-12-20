"""Compare deterministic integer counts. No NumPy required on controller."""
import json
import sys
from pathlib import Path

db, seed, out, status = sys.argv[1:]
ref = json.loads(Path(__file__).with_name('expected.json').read_text()).get(seed)
p = Path(out)/'result.json'
if status != '0' or not ref or str(ref['db']) != db or p.is_symlink() or not p.is_file():
    sys.exit(1)
with p.open('rb') as f:
    actual = f.read(1025)
sys.exit(0 if actual == (json.dumps(ref,sort_keys=True)+'\n').encode() else 1)
