"""The same kinds of trouble, thrown at version 2."""
import sys
from demo_repo import make_repo
from scripted import ScriptedModel
from types_ import Call, Reply
from tools import coding_tools
from loop import run_agent, tests_pass, Budget
from show import printer
from run_good import FIX

def case(title, replies, repeat=False, verify=True, setup=None, timeout=20, budget=None):
    print(f"--- {title}")
    root = make_repo()
    if setup: setup(root)
    tools = coding_tools(root, timeout)
    out = run_agent(ScriptedModel(replies, repeat), tools, "A test fails. Fix the bug.",
                    budget=budget, verify=tests_pass(tools) if verify else None, log=printer)
    print(f"        {out.turns} turns\n")

# region cases
END = Reply("I'll stop here.")
CASES = {
"bad_calls": lambda: case("Bad requests become messages, not crashes", [
    Reply("Open the file.", [Call("c1", "open_file", {"path": "pricing.py"})]),
    Reply("Right, it is read_file.", [Call("c2", "read_file", {"file": "pricing.py"})]),
    Reply("And the argument is path.", [Call("c3", "read_file", {"path": "../../etc/passwd"})]),
    Reply("Edit it.", [Call("c4", "replace_text", {"path": "pricing.py", "old": "total", "new": "sum_up"})]),
    END], verify=False),
"stuck": lambda: case("The model repeats itself", [
    Reply("Reading.", [Call("c1", "read_file", {"path": "README.md"})])], repeat=True),
"false_done": lambda: case("The model claims success too early", [
    Reply("I fixed the discount. All tests pass."), *FIX[2:]]),
"cut_off": lambda: case("The reply is cut off halfway through a tool call", [
    Reply("Editing now.", [Call("c1", "replace_text", {"path": "pricing.py", "old": "subtotal - disc"})], stop="length"),
    *FIX[2:]]),
"timeout": lambda: case("The tests hang", [Reply("Run them.", [Call("c1", "run_tests", {})]), END], verify=False, timeout=1,
    setup=lambda root: (root / "test_slow.py").write_text("import time; time.sleep(60)\n")),
"budget": lambda: case("The work is real but the budget is not enough", FIX, budget=Budget(turns=3)),
}
# endregion
if __name__ == "__main__":
    for name in sys.argv[1:] or CASES: CASES[name]()
