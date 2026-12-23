"""Fit the conversation into a budget: keep the start and the recent turns, shrink old tool results to stubs."""
from session import session, tokens
from window import per_turn

# region stub
def stub(m):
    where = f" {m['file']}" if m.get("file") else ""
    return {**m, "text": f"[{m['tool']}{where} from turn {m['turn']}: {tokens(m['text']):,} tokens removed. "
                         f"Call it again if you need it.]", "stubbed": True}

def fit(msgs, budget, keep_recent=3):
    """Shrink the oldest tool results first. Never touch the system prompt, the task or the last few turns."""
    out = list(msgs)
    last_turn = max(m.get("turn", 0) for m in msgs)
    size = lambda: sum(tokens(m["text"]) for m in out)
    for i, m in enumerate(out):
        if size() <= budget:
            break
        if m["kind"] == "result" and m["turn"] <= last_turn - keep_recent:
            out[i] = stub(m)
    return out, size()
# endregion

if __name__ == "__main__":
    msgs = session()
    full = sum(tokens(m["text"]) for m in msgs)
    for budget in (16_000, 8_000, 4_000):
        fitted, size = fit(msgs, budget)
        n = sum(1 for m in fitted if m.get("stubbed"))
        ok = "fits" if size <= budget else "STILL OVER"
        print(f"budget {budget:>6,}: {full:,} -> {size:,} tokens, {n} old results stubbed, {ok}")
    fitted, _ = fit(msgs, 8_000)
    print("\nWhat an old result looks like now:\n  " + next(m["text"] for m in fitted if m.get("stubbed")))
    print("Untouched: system prompt, tools, task, and turns 22-24")
