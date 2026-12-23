import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from traces import make_runs
from review import pick
from evalset import CASES, dedupe, split, leaks
from code_graders import valid_json, promises_refund, cites_real_quote
from judge_prompt import verdict
from metrics import recall_at_k, mrr, ndcg, pass_at_k
from judge import trust, corrected

class T(unittest.TestCase):
    def test_pick_reads_all_complaints(self):
        runs = make_runs(); chosen, why = pick(runs)
        self.assertEqual(sum(v == "complaint" for v in why.values()), sum(r["thumbs"] == "down" for r in runs))
    def test_evalset(self):
        self.assertLess(len(dedupe(CASES)), len(CASES))
        self.assertEqual(split(CASES[0]), split(dict(CASES[0])))
        self.assertEqual(leaks(CASES, "Do you ship to Sri Lanka? yes"), ["Do you ship to Sri Lanka?"])
    def test_graders(self):
        self.assertFalse(valid_json("{bad", ["a"])[0])
        self.assertFalse(promises_refund("We'll refund you", [])[0])
        self.assertFalse(cites_real_quote('x [d: "nope"]', {"d": "yes"})[0])
    def test_verdict(self):
        self.assertEqual(verdict("VERDICT: FAIL")[0], False)
        self.assertIsNone(verdict("pass")[0])
        self.assertIsNone(verdict("VERDICT: PASS\nVERDICT: FAIL")[0])
    def test_metrics(self):
        self.assertEqual(recall_at_k(["a", "b"], {"b"}, 1), 0); self.assertEqual(mrr(["a", "b"], {"b"}), 0.5)
        self.assertAlmostEqual(ndcg(["a"], {"a": 1}, 1), 1.0); self.assertAlmostEqual(pass_at_k(10, 3, 1), 0.3)
    def test_judge(self):
        h = [True] * 8 + [False] * 2
        self.assertEqual(trust(h, h)[1], 1.0)
        self.assertAlmostEqual(corrected(0.75, 0.9, 0.6), 0.7)

if __name__ == "__main__":
    unittest.main()
