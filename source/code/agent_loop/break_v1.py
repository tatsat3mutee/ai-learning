"""Two ways version 1 falls over."""
import loop_v1
from types_ import Call, Reply
from scripted import ScriptedModel

print("A. The model invents a tool name")
try:
    loop_v1.agent(ScriptedModel([Reply("Let me look.", [Call("c1", "open_file", {"path": "pricing.py"})])]), "Fix it")
except Exception as e:
    print("   crashed:", type(e).__name__, e)

print("B. The model repeats itself")
class Counting(ScriptedModel):
    def __call__(self, messages, tools):
        if self.n == 200: raise SystemExit(f"   still going after {self.n} turns, {len(messages)} messages. We pulled the plug.")
        return super().__call__(messages, tools)
loop_v1.agent(Counting([Reply("Reading.", [Call("c1", "read_file", {"path": "README.md"})])], repeat_last=True), "Fix it")
