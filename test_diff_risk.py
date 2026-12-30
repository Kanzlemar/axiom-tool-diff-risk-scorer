import unittest
from diff_risk import score_diff_risk

class TestDiffRisk(unittest.TestCase):
    def test_high_risk_diff(self):
        d = chr(10).join(["+++ b/app.py", "+def f(a=[]):", "+    return eval(a)"])
        r = score_diff_risk(d)
        self.assertEqual(r["verdict"], "HIGH_RISK")
    def test_clean_tested_diff(self):
        d = chr(10).join(["+++ b/app.py", "+def f(a=None): return a", "+++ b/tests/test_app.py", "+def test_f(): pass"])
        r = score_diff_risk(d)
        self.assertEqual(r["verdict"], "APPROVE_CANDIDATE")
        self.assertTrue(r["has_test_changes"])

if __name__ == "__main__":
    unittest.main()
