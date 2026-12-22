"""Tools with a contract: described, validated, confined and never allowed to crash the loop."""
import pathlib, re, subprocess, sys
from types_ import Result

# region tool
PYTHON_TYPE = {"string": str, "integer": int, "boolean": bool}

class Tool:
    def __init__(self, name, description, params, fn, read_only=False):
        self.name, self.description, self.params = name, description, params
        self.fn, self.read_only = fn, read_only

    def schema(self):                       # what the model gets to see
        return {"name": self.name, "description": self.description,
                "parameters": {"type": "object", "required": list(self.params),
                               "properties": {k: {"type": t, "description": d}
                                              for k, (t, d) in self.params.items()}}}

    def problem_with(self, args):           # None if the arguments are fine
        missing = [k for k in self.params if k not in args]
        extra = [k for k in args if k not in self.params]
        if missing: return f"missing argument(s): {', '.join(missing)}"
        if extra: return f"unknown argument(s): {', '.join(extra)}; allowed: {', '.join(self.params)}"
        for k, (t, _) in self.params.items():
            if type(args[k]) is not PYTHON_TYPE[t]:
                return f"'{k}' must be a {t}, got {type(args[k]).__name__}"
# endregion

# region clip
def clip(text, limit=2000):
    if len(text) <= limit:
        return text
    half = limit // 2
    return f"{text[:half]}\n... [{len(text) - limit} characters cut] ...\n{text[-half:]}"
# endregion

# region execute
def execute(tools, call):
    tool = tools.get(call.name)
    if tool is None:
        return Result(f"No tool called '{call.name}'. Available: {', '.join(tools)}", True)
    if problem := tool.problem_with(call.args):
        return Result(f"{call.name}: {problem}", True)
    try:
        return Result(clip(tool.fn(**call.args)))
    except Exception as e:
        return Result(f"{call.name} failed: {type(e).__name__}: {e}", True)
# endregion

# region coding
def coding_tools(root, timeout=20):
    root = pathlib.Path(root).resolve()

    def inside(path):
        full = (root / path).resolve()      # resolves ".." and symlinks
        if not full.is_relative_to(root):
            raise PermissionError(f"{path} is outside the project")
        return full

    def list_files():
        return "\n".join(sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()))

    def read_file(path):
        lines = inside(path).read_text().splitlines()
        return "\n".join(f"{i:>3}  {line}" for i, line in enumerate(lines, 1))

    def replace_text(path, old, new):
        file = inside(path)
        text = file.read_text()
        found = text.count(old) if old else 0
        if found != 1:
            raise ValueError(f"'old' must match exactly once in {path}, it matched {found} times")
        file.write_text(text.replace(old, new))
        return f"edited {path}"

    def run_tests():
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=root,
                               capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise TimeoutError(f"tests did not finish in {timeout} seconds")
        report = re.sub(r" in \d+\.\d+s", "", p.stderr.strip())     # timings change on every run
        return ("PASS\n" if p.returncode == 0 else "FAIL\n") + report

    path = ("string", "path inside the project, for example src/app.py")
    tools = [
        Tool("list_files", "List every file in the project.", {}, list_files, read_only=True),
        Tool("read_file", "Read one text file, with line numbers.", {"path": path}, read_file, read_only=True),
        Tool("replace_text", "Replace one exact piece of text in a file. Fails unless it matches exactly once.",
             {"path": path, "old": ("string", "exact text to find, without line numbers"),
              "new": ("string", "text to put there")}, replace_text),
        Tool("run_tests", "Run the unit tests. The first line is PASS or FAIL.", {}, run_tests),
    ]
    return {t.name: t for t in tools}
# endregion
