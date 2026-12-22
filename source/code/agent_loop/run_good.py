from demo_repo import make_repo
from scripted import ScriptedModel
from types_ import Call, Reply
from tools import coding_tools
from loop import run_agent, tests_pass
from show import printer

FIX = [
    Reply("I'll look at the project and run its tests.",
          [Call("c1", "list_files", {}), Call("c2", "run_tests", {})]),
    Reply("One test fails. I'll read the code and the test.",
          [Call("c3", "read_file", {"path": "pricing.py"}), Call("c4", "read_file", {"path": "test_pricing.py"})]),
    Reply("The code subtracts 10 rupees instead of 10 percent.",
          [Call("c5", "replace_text", {"path": "pricing.py", "old": "subtotal - discount_percent",
                                       "new": "subtotal * (1 - discount_percent / 100)"})]),
    Reply("Now I'll check the fix.", [Call("c6", "run_tests", {})]),
    Reply("Fixed. The discount is now a percentage of the subtotal, and both tests pass."),
]
if __name__ == "__main__":
    tools = coding_tools(make_repo())
    out = run_agent(ScriptedModel(FIX), tools, "A test in this project fails. Find the bug and fix it.",
                    verify=tests_pass(tools), log=printer)
    print(f"\n{out.turns} turns, {len(out.messages)} messages, about ${out.dollars:.4f}")
