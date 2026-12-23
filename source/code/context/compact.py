"""Compaction: replace older turns with a short summary, and what that does to the prompt cache."""
from session import session, tokens

# region summary
def summarize(old):
    """A deterministic summary of what happened. In production a model writes this, with the same headings."""
    read = sorted({m["file"] for m in old if m.get("tool") == "read_file"})
    edited = sorted({m["file"] for m in old if m.get("tool") == "replace_text"})
    tests = [m for m in old if m.get("tool") == "run_tests"]
    last = "PASS" if tests and tests[-1]["text"].startswith("PASS") else "FAIL" if tests else "not run yet"
    turns = [m["turn"] for m in old if "turn" in m]
    return (f"Summary of turns {min(turns)}-{max(turns)}:\n"
            f"- Files read: {', '.join(read) or 'none'}\n- Files edited: {', '.join(edited) or 'none'}\n"
            f"- Last test run: {last}\n"
            "Re-read any file before editing it; earlier contents may be out of date.")

def compact(msgs, keep_recent=4):
    head = [m for m in msgs if m["kind"] in ("system", "tools", "task")]
    last = max(m.get("turn", 0) for m in msgs)
    old = [m for m in msgs if m.get("turn") and m["turn"] <= last - keep_recent]
    recent = [m for m in msgs if m.get("turn") and m["turn"] > last - keep_recent]
    note = {"role": "user", "kind": "summary", "text": summarize(old)}
    return head + [note] + recent
# endregion

# region cache
def run_cost(turns_sent, prefix_ok, price=3.0, cache_read=0.1, cache_write=1.25):
    """Dollars for input tokens. prefix_ok(turn) says whether the previous prompt is still a prefix of this one."""
    cost, prev = 0.0, 0
    for turn, sent in turns_sent:
        if prefix_ok(turn) and prev:
            cost += (prev * cache_read + (sent - prev) * cache_write) * price / 1e6
        else:
            cost += sent * cache_write * price / 1e6
        prev = sent
    return cost
# endregion

if __name__ == "__main__":
    msgs = session()
    small = compact(msgs)
    before, after = sum(tokens(m["text"]) for m in msgs), sum(tokens(m["text"]) for m in small)
    print(f"Before: {before:,} tokens in {len(msgs)} messages.  After: {after:,} tokens in {len(small)} messages.\n")
    print(next(m["text"] for m in small if m["kind"] == "summary"))
    # Example prices: $3 per million input tokens, cache reads at 10%, cache writes at 125%.
    grow = [(t, 1052 + (t - 1) * 860) for t in range(1, 41)]           # tokens sent per turn, append-only
    compacted = [(t, s if t <= 20 else 4000 + (t - 21) * 860) for t, s in grow]
    print("\n40 turns, input tokens only (example prices):")
    print(f"  append-only, no cache:         ${sum(s for _, s in grow) * 3 / 1e6:.3f}")
    print(f"  append-only, cached:           ${run_cost(grow, lambda t: True):.3f}")
    print(f"  compacted at turn 21, cached:  ${run_cost(compacted, lambda t: t != 21):.3f}")
    print(f"  edited history every turn:     ${run_cost(grow, lambda t: False):.3f}  (cache never hits)")
