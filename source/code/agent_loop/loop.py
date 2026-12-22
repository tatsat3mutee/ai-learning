"""Version 2: the same loop, with every exit thought through."""
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from tools import execute

# region budget
@dataclass
class Budget:
    turns: int = 20
    dollars: float = 0.50
    seconds: float = 600
    price_in: float = 3.0       # dollars per million input tokens (example price)
    price_out: float = 15.0     # dollars per million output tokens (example price)

@dataclass
class Outcome:
    status: str                 # done, turns, dollars, seconds, stuck, unverified
    text: str
    turns: int
    dollars: float
    messages: list
# endregion

# region run_calls
def run_calls(tools, calls):
    """Results always come back in the order the calls were made."""
    if len(calls) > 1 and all(c.name in tools and tools[c.name].read_only for c in calls):
        with ThreadPoolExecutor(8) as pool:
            return list(pool.map(lambda c: execute(tools, c), calls))
    return [execute(tools, c) for c in calls]
# endregion

# region loop
def run_agent(model, tools, task, budget=None, verify=None, log=lambda *a: None):
    budget = budget or Budget()
    schemas = [t.schema() for t in tools.values()]
    messages = [{"role": "user", "text": task}]
    started, dollars, turn = time.monotonic(), 0.0, 0
    last_step, same_step, failed_checks = None, 0, 0

    def finish(status, text=""):
        log("stop", status)
        return Outcome(status, text, turn, dollars, messages)

    while True:
        # Exits we enforce, checked before spending more money.
        if turn >= budget.turns: return finish("turns")
        if dollars >= budget.dollars: return finish("dollars")
        if time.monotonic() - started >= budget.seconds: return finish("seconds")

        turn += 1
        reply = model(messages, schemas)
        dollars += (reply.tokens_in * budget.price_in + reply.tokens_out * budget.price_out) / 1e6
        log("model", reply)

        # A cut-off reply may hold half a tool call. Never run it.
        if reply.stop == "length":
            messages.append({"role": "assistant", "text": reply.text or "(cut off)", "calls": []})
            messages.append({"role": "user", "text": "Your last reply was cut off. Continue in smaller steps."})
            continue

        messages.append({"role": "assistant", "text": reply.text, "calls": reply.calls})

        # The model says it is finished. Trust the check, not the claim.
        if not reply.calls:
            problem = verify() if verify else None
            if problem is None: return finish("done", reply.text)
            failed_checks += 1
            log("check", problem)
            if failed_checks >= 3: return finish("unverified", reply.text)
            messages.append({"role": "user", "text": f"Not finished. The final check failed:\n{problem}"})
            continue

        results = run_calls(tools, reply.calls)
        for call, result in zip(reply.calls, results):
            log("tool", call, result)
            messages.append({"role": "tool", "id": call.id, "text": result.text, "is_error": result.is_error})

        # Same request and same answer again means no progress.
        step = [(c.name, c.args, r.text) for c, r in zip(reply.calls, results)]
        same_step = same_step + 1 if step == last_step else 1
        last_step = step
        if same_step == 3:
            messages.append({"role": "user", "text": "You have made the same call three times and got the "
                             "same result. Try something different, or explain what is blocking you."})
        if same_step >= 5: return finish("stuck")
# endregion

# region verify
def tests_pass(tools):
    from types_ import Call
    def check():
        result = execute(tools, Call("verify", "run_tests", {}))
        return None if result.text.startswith("PASS") else result.text
    return check
# endregion
