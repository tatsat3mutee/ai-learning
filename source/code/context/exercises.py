import pathlib, re
from session import session, tokens
from compact import compact

# region ex1
def lost_facts(before, after):
    """Facts a summary must keep: every file edited, and the result of the last test run."""
    edited = {m["file"] for m in before if m.get("tool") == "replace_text"}
    tests = [m for m in before if m.get("tool") == "run_tests"]
    last = "PASS" if tests and tests[-1]["text"].startswith("PASS") else "FAIL"
    text = "\n".join(m["text"] for m in after)
    return sorted(f for f in edited if f not in text) + ([] if last in text else [f"test status {last}"])

msgs = session()
print("Facts lost by compaction:", lost_facts(msgs, compact(msgs)) or "none")
# endregion

# region ex2
def explore(question, root, limit=120):
    """A sub-agent's job, done in its own context: search widely, report briefly."""
    stop = {"where", "what", "which", "does", "file", "code", "find"}
    words = [w for w in re.findall(r"[a-z_]{4,}", question.lower()) if w not in stop]
    hits, read = [], 0
    for f in sorted(pathlib.Path(root).rglob("*.py")):
        if f.resolve() == pathlib.Path(__file__).resolve(): continue    # skip this file itself
        text = f.read_text(); read += tokens(text)
        for i, line in enumerate(text.splitlines(), 1):
            if any(w in line.lower() for w in words):
                hits.append(f"{f.parent.name}/{f.name}:{i}: {line.strip()[:70]}")
    report = "\n".join(hits[:6]) + (f"\n(+{len(hits) - 6} more matches)" if len(hits) > 6 else "")
    while tokens(report) > limit:
        report = "\n".join(report.splitlines()[:-1])
    return report, read

report, read = explore("where is RLIMIT_CPU set", pathlib.Path(__file__).resolve().parent.parent)
print(f"\nThe sub-agent read {read:,} tokens; the main agent receives {tokens(report)}:\n{report}")
# endregion

# region ex3
class Notes:
    """A notes file the agent keeps itself. It survives compaction because it lives outside the messages."""
    def __init__(self, path):
        self.path = pathlib.Path(path); self.path.write_text("# Notes\n")
    def add(self, line):
        with self.path.open("a") as f: f.write(f"- {line}\n")
    def as_message(self):
        return {"role": "user", "kind": "notes", "text": self.path.read_text()}

import tempfile
notes = Notes(pathlib.Path(tempfile.mkdtemp()) / "NOTES.md")
notes.add("GST is applied after the discount (confirmed in billing/tax.py)")
notes.add("Do not touch tests/test_invoice.py: the expected values are correct")
print("\n" + notes.as_message()["text"])
# endregion
