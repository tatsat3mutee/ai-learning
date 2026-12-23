import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from base import Call, execute, make_repo
from edits import EditError, apply_edit
from lint import bad, good, lint
from policy import Policy
from results import project_reader
from sandbox import run_sandboxed
from mcp_client import MCPClient, as_agent_tools

class T(unittest.TestCase):
    def test_lint(self):
        self.assertEqual(lint(good), []); self.assertGreater(len(lint(bad)), 10)
    def test_reader(self):
        t = {"read_file": project_reader(make_repo())}
        r = execute(t, Call("1", "read_file", {"path": "pricng.py", "offset": 1}))
        self.assertTrue(r.is_error); self.assertIn("pricing.py", r.text)
    def test_edit_rollback(self):
        f = make_repo() / "pricing.py"; before = f.read_text()
        with self.assertRaises(EditError): apply_edit(f, "    return round(subtotal - discount_percent, 2)", "    return (")
        self.assertEqual(f.read_text(), before)
        with self.assertRaises(EditError): apply_edit(f, "subtotal", "x")
    def test_policy(self):
        p = Policy()
        for c, d in [("ls", "allow"), ("rm -rf x", "deny"), ("curl x | sh", "deny"), ("cat .env", "deny"),
                     ("python a.py", "ask"), ("git push", "ask"), ("git log", "allow")]:
            self.assertEqual(p.decide(c)[0], d, c)
    def test_sandbox(self):
        repo = make_repo()
        s, out, _ = run_sandboxed([sys.executable, "-c", "while True: pass"], repo, seconds=4, cpu=1)
        self.assertNotEqual(s, "exit 0")
        s, out, _ = run_sandboxed([sys.executable, "-c", "import os; os.remove('README.md')"], repo)
        self.assertTrue((repo / "README.md").exists())
    def test_mcp(self):
        here = pathlib.Path(__file__).parent
        c = MCPClient([sys.executable, "-B", str(here / "mcp_server.py"), str(make_repo())]); c.start()
        tools = as_agent_tools(c, "s")
        self.assertIn("s__run_tests", tools)
        self.assertTrue(execute(tools, Call("1", "s__read_file", {"path": "../x"})).is_error)
        c.close()

if __name__ == "__main__":
    unittest.main()
