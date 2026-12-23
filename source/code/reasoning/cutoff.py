# region cutoff
def model(thinking_needed, answer_needed, limit):                 # the limit covers both
    thought = min(thinking_needed, limit); written = min(answer_needed, limit - thought)
    done = written == answer_needed
    return {"text": "The total is ₹4,250." if done else "", "stop": "end" if done else "limit", "thinking": thought, "written": written}

def ask(needs, limit, most=64_000):
    while True:
        a = model(needs, 400, limit); paid = a["thinking"] + a["written"]
        print(f"  limit {limit:>6,}: thought {a['thinking']:>6,}, wrote {a['written']:>3}, stopped by {a['stop']:<6} paid for {paid:,}")
        if a["stop"] == "end": return a["text"]
        if limit >= most: raise RuntimeError("still cut off: lower the effort or split the task")
        limit *= 4                                                # never pass an empty answer on
print("an easy question");  ask(500, 4_000)
print("a hard question");   ask(9_000, 4_000)
# endregion
