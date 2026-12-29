"""Fresh paired level contrasts for the unchanged 807 whole-stream patch."""
from pathlib import Path
import sys

import level676
import stream807

ARMS = ('intact','pure','clip','scaled','noise')
CASES = [(f'noise/150S/hold830-{arm}',seed) for seed in (8300101,8300102) for arm in ARMS]


if __name__=='__main__':
    stream807.channel = level676.channel
    stream807.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES)
