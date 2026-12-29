"""Hold returned 300S bytes fixed, then test an independent fractional mode."""
from random import Random

from boundary869 import measure, setup


if __name__ == '__main__':
    tx, checker = setup()
    same = Random(8690101).randbytes(989) + b'\0'
    measure(tx, checker, '300S', 8690101, 45, marked=True, data=same)
    measure(tx, checker, '150S', 8700101, 44)
