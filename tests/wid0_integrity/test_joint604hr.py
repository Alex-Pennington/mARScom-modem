# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from joint604hr import PANEL,account
from transfer604hp import FRESH,GT,HD,fy


class Joint(TestCase):
    def test_insertion(self):
        t='0'*40
        w='f'*10
        self.assertEqual(account(t,t,w),(0,40,0,40))
        self.assertEqual(account(t,t[:20]+w+t[30:],t[:10]),(40,0,40,0))
        self.assertEqual(account(t,w+t[10:20]+w+t[30:],t[:10]),(40,0,80,40))

    def test_abstain(self):
        self.assertEqual(account('0'*40,'f'*40,None),(40,40,160,160))
        with self.assertRaises(ValueError):
            account('0'*40,'0'*41,None)
        with self.assertRaises(ValueError):
            account('0'*40,'0'*40,'0')

    def test_inputs(self):
        ids={v[0] for _,v in PANEL+FRESH+GT+HD+fy.KNOWN+fy.FRESH}
        self.assertEqual(len(ids),28)
        self.assertEqual([k for k,_ in PANEL],[1,1,1,2,2,2])
