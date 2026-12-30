from unittest import TestCase
from fresh603ag import cases,grade


class Grade(TestCase):
    def test_cases(self):
        rows = list(cases())
        self.assertEqual([t[0] for t in rows],list(range(29123001,29123013)))
        self.assertEqual([r[2] for r in rows],[-3,-5]*4+[8,8,-3,-3])
        self.assertEqual([r[9] for r in rows],['dual']*10+['null']*2)
        self.assertEqual([r[3] for r in rows[:8]],[-75,-75,75,75]*2)

    def test_harm(self):
        good = [1,1,1,8,'ab']
        bad = [1,1,1,8,'ac']
        missing = [1,1,0,-1,'ab']
        for a,b,pair,ok in [(good,bad,'EW',False),(bad,good,'WE',True),
                            (bad,bad,'WW',True),(bad,[1,1,1,8,'ae'],'WW',False),
                            (missing,good,'ME',False),(good,missing,'EM',False),
                            (missing,[1,1,0,-1,'ac'],'MM',True),
                            (bad,[1,1,1,7,'ac'],'WW',False)]:
            self.assertEqual(grade('weak','ab',a,b),(pair,ok))
        self.assertEqual(grade('null','ab',good,good),('WW',False))
        self.assertEqual(grade('strong','ab',missing,missing),('MM',False))
