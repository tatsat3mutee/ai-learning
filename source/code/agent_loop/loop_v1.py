"""Version 1: the whole idea in one screen."""
import subprocess, sys
from types_ import Call, Reply
from scripted import ScriptedModel
from demo_repo import make_repo

root = make_repo()

# region tools
def read_file(path):
    return (root / path).read_text()

def replace_text(path, old, new):
    file = root / path
    file.write_text(file.read_text().replace(old, new))
    return f"edited {path}"

def run_tests():
    p = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=root, capture_output=True, text=True)
    return p.stderr.strip().splitlines()[-1]            # "OK" or "FAILED (failures=1)"

TOOLS = {"read_file": read_file, "replace_text": replace_text, "run_tests": run_tests}
# endregion

# region loop
def agent(model, task):
    messages = [{"role": "user", "text": task}]
    while True:
        reply = model(messages, list(TOOLS))                           # 1. ask the model
        messages.append({"role": "assistant", "text": reply.text, "calls": reply.calls})
        if not reply.calls:                                            # 2. no tool wanted: finished
            return reply.text, messages
        for call in reply.calls:                                       # 3. run what it asked for
            output = TOOLS[call.name](**call.args)
            messages.append({"role": "tool", "id": call.id, "text": output})   # 4. show it the result
# endregion

# region script
FIX = [
    Reply("I'll run the tests first.", [Call("c1", "run_tests", {})]),
    Reply("One fails. Let me read the code.", [Call("c2", "read_file", {"path": "pricing.py"})]),
    Reply("It subtracts 10 rupees instead of 10 percent.", [Call("c3", "replace_text", {
        "path": "pricing.py",
        "old": "subtotal - discount_percent",
        "new": "subtotal * (1 - discount_percent / 100)"})]),
    Reply("Check the fix.", [Call("c4", "run_tests", {})]),
    Reply("Fixed: the discount is now a percentage, and all tests pass."),
]
# endregion

if __name__ == "__main__":
    answer, messages = agent(ScriptedModel(FIX), "A test in this project fails. Fix the bug.")
    for m in messages:
        if m["role"] == "assistant":
            print("MODEL:", m["text"])
            for c in m["calls"]:
                print("  asks for:", c.name, ", ".join(c.args) and f"({', '.join(c.args)})")
        elif m["role"] == "tool":
            print("  result:  ", m["text"].splitlines()[0])
