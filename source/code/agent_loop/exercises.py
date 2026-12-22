from demo_repo import make_repo
from scripted import ScriptedModel
from types_ import Call, Reply, Result
from tools import Tool, coding_tools, execute

# region ex1
def protect(tools, is_protected):
    """Return tools whose replace_text refuses protected files."""
    original = tools["replace_text"]
    def guarded(path, old, new):
        if is_protected(path):
            raise PermissionError(f"{path} is read-only for this task. Fix the code, not the tests.")
        return original.fn(path, old, new)
    return {**tools, "replace_text": Tool(original.name, original.description, original.params, guarded)}

tools = protect(coding_tools(make_repo()), lambda p: p.split("/")[-1].startswith("test_"))
print(execute(tools, Call("1", "replace_text", {"path": "test_pricing.py", "old": "135", "new": "140"})).text)
# endregion

# region ex2
def execute_with_approval(tools, call, approve):
    """Read-only tools run freely. Anything else needs a yes."""
    tool = tools.get(call.name)
    if tool and not tool.read_only and not tool.problem_with(call.args) and not approve(call):
        return Result(f"The user declined {call.name}. Do not retry it. Suggest another way or ask why.", True)
    return execute(tools, call)

tools = coding_tools(make_repo())
no = lambda call: False
print(execute_with_approval(tools, Call("1", "list_files", {}), no).is_error,
      execute_with_approval(tools, Call("2", "run_tests", {}), no).is_error)
# endregion

# region ex3
def close_open_calls(messages):
    """Make a saved conversation valid again after a crash."""
    answered = {m["id"] for m in messages if m["role"] == "tool"}
    fixed = []
    for i, m in enumerate(messages):
        fixed.append(m)
        last_of_step = i + 1 == len(messages) or messages[i + 1]["role"] != "tool"
        if m["role"] in ("assistant", "tool") and last_of_step:
            asker = next((x for x in reversed(fixed) if x["role"] == "assistant"), None)
            for c in (asker["calls"] if asker else []):
                if c.id not in answered:
                    answered.add(c.id)
                    fixed.append({"role": "tool", "id": c.id, "is_error": True, "text":
                                  "Interrupted. This may or may not have run. Check before repeating it."})
    return fixed

saved = [{"role": "user", "text": "Fix it"},
         {"role": "assistant", "text": "", "calls": [Call("a", "read_file", {}), Call("b", "replace_text", {})]},
         {"role": "tool", "id": "a", "text": "..."}]           # crashed before b was answered
print([(m["role"], m.get("id")) for m in close_open_calls(saved)])
# endregion

# region ex4
def turns_affordable(budget, fixed=3000, added=1500, out=300, price_in=3.0, price_out=15.0):
    """How many turns fit in a dollar budget, without caching?"""
    spent, turn = 0.0, 0
    while True:
        spent += ((fixed + turn * added) * price_in + out * price_out) / 1e6
        if spent > budget: return turn
        turn += 1

print({b: turns_affordable(b) for b in (0.25, 0.50, 1.00, 2.00)})
# endregion
