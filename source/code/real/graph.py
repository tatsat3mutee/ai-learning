"""Four steps that investigate a billing problem, as a real LangGraph graph. The model is a stand-in, the graph is not."""
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
# region state
class Case(TypedDict, total=False):
    problem: str
    evidence: list[str]
    claims: list[str]           # what the reasoner says happened
    objections: list[str]       # what the critic couldn't find in the evidence
    tries: int
    report: str
# endregion
def model(claims_so_far, objections):
    """Stands in for a language model: its first idea contains a detail it made up."""
    first = ["the same invoice was sent twice", "the customer has two contracts"]
    return first if not claims_so_far else [c for c in claims_so_far if c not in objections]
# region steps
def investigate(case: Case):
    return {"evidence": ["log: invoice 881 sent at 02:00",
                         "log: invoice 881 sent at 02:07, a retry",
                         "crm: one contract, since 2023"]}
def reason(case: Case):
    claims = model(case.get("claims"), case.get("objections"))
    return {"claims": claims, "tries": case.get("tries", 0) + 1}
SUPPORT = {"the same invoice was sent twice": "sent at 02:07",
           "the customer has two contracts": "two contracts"}
def criticise(case: Case):
    found = lambda claim: any(SUPPORT[claim] in line for line in case["evidence"])
    return {"objections": [c for c in case["claims"] if not found(c)]}
def report(case: Case):
    sure = "" if not case["objections"] else " A person must check this."
    return {"report": f"Cause: {'; '.join(case['claims'])}.{sure}"}
def again(case: Case):
    """One more try if the critic objects. Never more than one."""
    return "reason" if case["objections"] and case["tries"] < 2 else "report"
# endregion
# region graph
STEPS = {"investigate": investigate, "reason": reason,
         "criticise": criticise, "report": report}
def build(steps=STEPS):
    g = StateGraph(Case)
    for name, step in steps.items(): g.add_node(name, step)
    g.add_edge(START, "investigate"); g.add_edge("investigate", "reason")
    g.add_edge("reason", "criticise")
    g.add_conditional_edges("criticise", again, ["reason", "report"])    # the loop
    g.add_edge("report", END)
    return g.compile()
if __name__ == "__main__":
    for step in build().stream({"problem": "charged twice"}):
        for name, change in step.items():
            print(name)
            for key, value in change.items():
                for line in value if isinstance(value, list) else [value]:
                    print("  -", f"try {line}" if key == "tries" else line)
            if not change.get("objections", True): print("  - no objections")
# endregion
