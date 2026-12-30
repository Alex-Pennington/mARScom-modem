import contextlib
import io
import unittest
from hold603bh import json,select


def row(seed,level,n=3,change=1):
    truth = 'ab'*n
    arm = [1,1,1,8*n,2,1,change,0,truth]
    return [[seed,level,0,0,1,0,300,2700,'dual','01'],truth,[arm,arm]]


class Selection(unittest.TestCase):
    def test_disjoint_lowest_by_cell(self):
        files = {f'39-x86_64/results/batch-{i:04d}.json':'[0,0,[]]' for i in range(648)}
        rows = [row(4900001,-5),row(4900787,-5),row(4900400,-5,change=0),
                row(4900401,-3),row(4900402,-3),row(4900403,-3),
                row(4900404,-5,4),row(4900405,-3,4)]
        files['39-x86_64/results/batch-0000.json'] = json.dumps([0,0,rows])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual([r[0][0] for r in select(files,'x86_64')],
                             [4900401,4900403,4900404])
