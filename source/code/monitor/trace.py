# region trace
# (name, parent, start ms, end ms, tokens, note)
spans = [("answer question", None, 0, 9400, 0, ""), ("rewrite question", "answer question", 0, 600, 350, ""),
 ("search", "answer question", 600, 900, 0, "5 passages, best match 0.31"), ("model", "answer question", 900, 3200, 6200, "asked for get_order"),
 ("get_order", "answer question", 3200, 6300, 0, "timeout, then ok"), ("model", "answer question", 6300, 9400, 6900, "final answer")]
total = spans[0][3]
for name, parent, a, b, tokens, note in spans:
    bar = " " * round(a / total * 40) + "#" * max(1, round((b - a) / total * 40))
    print(f"{('  ' if parent else '') + name:<20}|{bar:<41}{(b - a) / 1000:>5.1f}s {tokens or '':>6}  {note}")
# endregion
