"""Read-only, exact comparison with independent reference digests."""
from hashlib import sha256
import json
from pathlib import Path
import sys


def valid(task, seed, out, status):
    expected = json.loads(Path(__file__).with_name('expected.json').read_bytes())
    path = Path(out)/'result.json'
    if status != '0' or path.is_symlink() or not path.is_file():
        return False
    with path.open('rb') as f:
        raw = f.read(1025)
    return len(raw) <= 1024 and expected.get(task) == [int(seed), sha256(raw).hexdigest()]


if __name__ == '__main__':
    sys.exit(0 if valid(*sys.argv[1:]) else 1)

