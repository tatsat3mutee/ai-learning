import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from session import session, tokens
from assemble import fit
from compact import compact, run_cost
from repomap import rank, render
from exercises import lost_facts

class T(unittest.TestCase):
    def test_fit_keeps_head_and_recent(self):
        m = session(); out, size = fit(m, 5000)
        self.assertLessEqual(size, 5000)
        self.assertEqual(out[:3], m[:3]); self.assertEqual(out[-6:], m[-6:])
    def test_compact_keeps_facts(self):
        m = session(); self.assertEqual(lost_facts(m, compact(m)), [])
    def test_cache(self):
        g = [(t, 1000 * t) for t in range(1, 11)]
        self.assertLess(run_cost(g, lambda t: True), run_cost(g, lambda t: False))
    def test_repomap(self):
        root = pathlib.Path(__file__).resolve().parent.parent
        files = sorted(p for d in ("agent_loop", "toolbox") for p in (root / d).glob("*.py") if not p.name.startswith(("test_", "exercises")))
        order, info, _ = rank(files, "the edit tool should refuse an ambiguous match")
        self.assertEqual(order[0].name, "edits.py")
        self.assertLessEqual(len(render(order, info, root, 200)) // 4, 200)

if __name__ == "__main__":
    unittest.main()
