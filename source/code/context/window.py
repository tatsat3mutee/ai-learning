"""Where the tokens go: a breakdown of the session, turn by turn."""
from session import session, tokens

# region window
def breakdown(msgs):
    totals = {}
    for m in msgs:
        totals[m["kind"]] = totals.get(m["kind"], 0) + tokens(m["text"])
    return totals

def per_turn(msgs):
    """Tokens sent on each turn: the whole list so far, every time."""
    sent, out = 0, []
    for i, m in enumerate(msgs):
        if m["role"] == "assistant":
            out.append((m["turn"], sum(tokens(x["text"]) for x in msgs[:i])))
    return out
# endregion

if __name__ == "__main__":
    msgs = session()
    t = breakdown(msgs); total = sum(t.values())
    print("What the final turn sends:")
    for k, v in sorted(t.items(), key=lambda x: -x[1]):
        print(f"  {k:<10} {v:>7,} tokens  {'#' * round(40 * v / total):<40} {v / total:5.1%}")
    turns = per_turn(msgs)
    print(f"\nSent on turn 1: {turns[0][1]:,}   turn 12: {turns[11][1]:,}   turn 24: {turns[-1][1]:,}")
    print(f"Sum over all 24 turns: {sum(n for _, n in turns):,} input tokens")
