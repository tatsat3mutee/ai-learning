"""A checklist for tool definitions, run as code. The model sees only names, descriptions and schemas."""
import re
from base import Tool

# region lint
VAGUE = {"data", "info", "input", "value", "thing", "obj", "item", "params", "query"}

def lint(tools):
    problems = []
    names = [t.name for t in tools]
    for t in tools:
        p = lambda msg: problems.append(f"{t.name}: {msg}")
        if not re.fullmatch(r"[a-z]+(_[a-z]+)*", t.name):
            p("use a lower_snake_case verb_noun name")
        if len(t.description) < 40:
            p("description too short to say when to use it and what comes back")
        if not re.search(r"\b(returns?|gives?|first line|fails?)\b", t.description, re.I):
            p("say what the result looks like, including on failure")
        if len(t.params) > 4:
            p(f"{len(t.params)} arguments; split the tool or use sensible defaults")
        for k, (typ, desc) in t.params.items():
            if k in VAGUE:
                p(f"argument '{k}' is vague; name what it holds")
            if len(desc) < 15 or "e.g." not in desc and "for example" not in desc:
                p(f"argument '{k}' needs a description with an example")
        twins = [o for o in names if o != t.name and o.split("_")[-1] == t.name.split("_")[-1]
                 and o.split("_")[0] in ("get", "fetch", "read", "load") and t.name.split("_")[0] in ("get", "fetch", "read", "load")]
        if twins:
            p(f"overlaps with {twins[0]}; the model will guess between them")
    return problems
# endregion

# region compare
noop = lambda **k: ""
bad = [
    Tool("getFile", "Gets a file.", {"data": ("string", "the file")}, noop),
    Tool("fetch_file", "Fetches file contents.", {"query": ("string", "what to fetch")}, noop),
    Tool("run", "Runs things.", {"cmd": ("string", "command"), "dir": ("string", "dir"), "env": ("string", "env"),
                                  "timeout": ("integer", "secs"), "shell": ("boolean", "shell")}, noop),
]
good = [
    Tool("read_file", "Read one text file inside the project. Returns numbered lines; "
         "fails with close matches if the path does not exist.",
         {"path": ("string", "path from the project root, for example src/app.py")}, noop),
    Tool("run_tests", "Run the project's unit tests. The first line of the result is PASS or FAIL, "
         "followed by the test report.", {}, noop),
]
if __name__ == "__main__":
    print("Bad set:");  print("\n".join("  " + x for x in lint(bad)))
    print("Good set:"); print("\n".join("  " + x for x in lint(good)) or "  no problems")
# endregion
