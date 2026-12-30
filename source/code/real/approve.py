"""Stop before the money moves, wait for a person, and carry on later."""
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
class Refund(TypedDict, total=False):
    customer: str
    amount: int
    result: str
emails, payments = [], []
# region pause
def ask_a_person(r: Refund):
    emails.append("please approve")                      # looks harmless here
    answer = interrupt(f"Pay back {r['amount']} to {r['customer']}?")
    return {"result": answer}
def pay(r: Refund):
    if r["result"] == "yes": payments.append(r["amount"])
    return {}
def build(saver):
    g = StateGraph(Refund); g.add_node(ask_a_person); g.add_node(pay)
    g.add_edge(START, "ask_a_person"); g.add_edge("ask_a_person", "pay")
    g.add_edge("pay", END)
    return g.compile(checkpointer=saver)
if __name__ == "__main__":
    saver = InMemorySaver(); case = {"configurable": {"thread_id": "case-17"}}
    stopped = build(saver).invoke({"customer": "Asha", "amount": 499}, case)
    print("waiting:", stopped["__interrupt__"][0].value)
    print("paid so far:", payments)
    # hours later, a new graph object picks up the same case by its id
    done = build(saver).invoke(Command(resume="yes"), case)
    print("answer:", done["result"])
    print("paid:", payments)
    print("emails sent:", len(emails))
# endregion
