"""Record one run with the real Langfuse library. No account needed: the spans stay in this program."""
import json
from langfuse import Langfuse, propagate_attributes
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
import graph
PRICE = {"input": 0.40 / 1e6, "output": 1.60 / 1e6}           # made-up prices per token
# region trace
def traced(langfuse, step, kind):
    """Wrap one step of the graph, so that each call leaves a record."""
    def run(case):
        name = step.__name__
        start = langfuse.start_as_current_observation
        with start(name=name, as_type=kind, input=case) as span:
            change = step(case); span.update(output=change)
            if kind == "generation":         # a model call also has tokens and a price
                used = {"input": 900 + 300 * case.get("tries", 0), "output": 120}
                span.update(model="stand-in", usage_details=used,
                            cost_details={k: n * PRICE[k] for k, n in used.items()})
        return change
    run.__name__ = step.__name__
    return run
def investigate_case(langfuse, problem, customer):
    kinds = {"investigate": "retriever", "reason": "generation",
             "criticise": "evaluator", "report": "span"}
    steps = {n: traced(langfuse, getattr(graph, n), kind) for n, kind in kinds.items()}
    start = langfuse.start_as_current_observation
    with start(name="billing-case", input=problem) as root:
        with propagate_attributes(user_id=customer, tags=["duplicate-charge"]):
            result = graph.build(steps).invoke({"problem": problem})
        root.update(output=result["report"])
    return result
# endregion
def tree(spans):
    """Print what Langfuse would show: who called whom, tokens and cost."""
    get = lambda s, k: json.loads(s.attributes.get("langfuse.observation." + k, "null") or "null")
    spans = sorted(spans, key=lambda s: s.start_time); total = 0
    for s in spans:
        used, cost = get(s, "usage_details"), get(s, "cost_details")
        extra = ""                   # tokens in + out, and the price
        if used: total += sum(cost.values()); extra = f"{used['input']:>4}+{used['output']} ${sum(cost.values()):.5f}"
        kind = s.attributes.get("langfuse.observation.type", "span")
        print(f"{'  ' if s.parent else ''}{s.name:<{15 if not s.parent else 13}}{kind:<11}{extra}")
    print(f"{'total':<35}${total:.5f}")
KEPT = InMemorySpanExporter()               # Langfuse keeps one client per key, so one exporter too
LANGFUSE = Langfuse(public_key="pk-local", secret_key="sk-local",
                    base_url="http://localhost:9", span_exporter=KEPT)
def record():
    langfuse, kept = LANGFUSE, KEPT; kept.clear()
    result = investigate_case(langfuse, "charged twice", "customer-17"); langfuse.flush()
    return result, kept.get_finished_spans()
if __name__ == "__main__": tree(record()[1])
