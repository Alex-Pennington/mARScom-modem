"""Frozen release-time survivor diagnostic, matched 150S inputs."""
import sys
from survivor802 import capture

FRESH = [(f'noise/150S/hold803-{arm}',s)
         for s in range(8030101,8030105) for arm in ('noise','pure')]

if __name__=='__main__':
    capture(*sys.argv[1:],cases=FRESH)
