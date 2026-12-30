import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import approve, graph, record
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
end = graph.build().invoke({"problem": "x"}); assert end["tries"] == 2 and end["report"] == "Cause: the same invoice was sent twice."
always = {**graph.STEPS, "criticise": lambda case: {"objections": ["still not sure"]}}               # exercise 1: a critic who is never happy
end = graph.build(always).invoke({"problem": "x"}); assert end["tries"] == 2 and "A person must check" in end["report"]
for answer, paid in (("no", []), ("yes", [50])):
    approve.emails.clear(); approve.payments.clear(); saver = InMemorySaver(); case = {"configurable": {"thread_id": answer}}
    stopped = approve.build(saver).invoke({"customer": "A", "amount": 50}, case); assert stopped["__interrupt__"] and approve.payments == []
    approve.build(saver).invoke(Command(resume=answer), case); assert approve.payments == paid and len(approve.emails) == 2
result, spans = record.record(); names = [s.name for s in sorted(spans, key=lambda s: s.start_time)]
assert names == ["billing-case", "investigate", "reason", "criticise", "reason", "criticise", "report"]
assert len({s.context.trace_id for s in spans}) == 1 and all(s.attributes["user.id"] == "customer-17" for s in spans)
again, spans = record.record(); assert again == result and len(spans) == 7       # a second recording works too
seen = [record.json.loads(s.attributes["langfuse.observation.input"]) for s in sorted(spans, key=lambda s: s.start_time) if s.name == "reason"]
assert "objections" not in seen[0] and seen[1]["objections"] == ["the customer has two contracts"]
print("real: all tests passed")
