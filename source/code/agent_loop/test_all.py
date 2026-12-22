"""Checks behind the chapter, including the adapter against a local stub server."""
import json, os, subprocess, sys, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from demo_repo import make_repo
from scripted import ScriptedModel
from types_ import Call, Reply
from tools import coding_tools, execute, clip
from loop import run_agent, tests_pass, run_calls, Budget
from run_good import FIX
from chat_api import ChatModel

class Stub(BaseHTTPRequestHandler):
    seen, step = [], 0
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Stub.seen.append(body)
        if len(Stub.seen) == 1:                         # first request: rate limited
            self.send_response(429); self.end_headers(); return
        r = FIX[Stub.step]; Stub.step += 1
        msg = {"role": "assistant", "content": r.text}
        if r.calls: msg["tool_calls"] = [{"id": c.id, "type": "function", "function": {
            "name": c.name, "arguments": json.dumps(c.args)}} for c in r.calls]
        out = json.dumps({"choices": [{"message": msg, "finish_reason": "tool_calls" if r.calls else "stop"}],
                          "usage": {"prompt_tokens": 100, "completion_tokens": 10}}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
    def log_message(self, *a): pass

class T(unittest.TestCase):
    def test_adapter_end_to_end(self):
        s = HTTPServer(("127.0.0.1", 0), Stub); threading.Thread(target=s.serve_forever, daemon=True).start()
        tools = coding_tools(make_repo())
        out = run_agent(ChatModel(f"http://127.0.0.1:{s.server_port}/v1", "stub", "sys"), tools, "fix", verify=tests_pass(tools))
        s.shutdown()
        self.assertEqual((out.status, out.turns), ("done", 5))
        sent = Stub.seen[-1]["messages"]                # every call answered, in order, right after the request
        for i, m in enumerate(sent):
            if m.get("tool_calls"):
                ids = [c["id"] for c in m["tool_calls"]]
                self.assertEqual([x["tool_call_id"] for x in sent[i+1:i+1+len(ids)]], ids)
        self.assertAlmostEqual(out.dollars, 5 * (100*3 + 10*15) / 1e6)
    def test_broken_json_is_an_error_not_a_crash(self):
        from chat_api import from_wire
        for bad in ('{"path": "a', '[1]', '"x"'):
            r = from_wire({"choices": [{"message": {"tool_calls": [{"id": "1", "function": {"name": "read_file", "arguments": bad}}]}, "finish_reason": "tool_calls"}]})
            self.assertTrue(execute(coding_tools(make_repo()), r.calls[0]).is_error)
    def test_order_kept_in_parallel(self):
        tools = coding_tools(make_repo())
        rs = run_calls(tools, [Call("1", "read_file", {"path": "README.md"}), Call("2", "read_file", {"path": "nope"}), Call("3", "list_files", {})])
        self.assertIn("Shop", rs[0].text); self.assertTrue(rs[1].is_error); self.assertIn("pricing.py", rs[2].text)
    def test_escape_blocked_including_symlink(self):
        root = make_repo(); os.symlink("/etc", root / "link"); t = coding_tools(root)
        for p in ("../x", "/etc/passwd", "link/passwd"):
            self.assertIn("outside", execute(t, Call("1", "read_file", {"path": p})).text)
    def test_bool_is_not_integer(self):
        from tools import Tool
        self.assertIsNotNone(Tool("t", "", {"n": ("integer", "")}, print).problem_with({"n": True}))
    def test_money_limit(self):
        t = coding_tools(make_repo())
        out = run_agent(ScriptedModel(FIX), t, "x", budget=Budget(dollars=0.002)); self.assertEqual(out.status, "dollars")
    def test_never_verified(self):
        t = coding_tools(make_repo())
        out = run_agent(ScriptedModel([Reply("Done!")], repeat_last=True), t, "x", verify=tests_pass(t)); self.assertEqual((out.status, out.turns), ("unverified", 3))
    def test_repeated_test_runs_are_noticed(self):
        t = coding_tools(make_repo())
        out = run_agent(ScriptedModel([Reply("Again.", [Call("1", "run_tests", {})])], repeat_last=True), t, "x")
        self.assertEqual((out.status, out.turns), ("stuck", 5))
    def test_clip(self):
        self.assertLess(len(clip("x" * 9999)), 2100)

if __name__ == "__main__": unittest.main()
