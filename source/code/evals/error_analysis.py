"""From a pile of failures to a ranked list of what to fix."""
from collections import Counter, defaultdict

# (question type, language, passed, first thing that went wrong), written down while reading 60 real-looking runs
RUNS = ([("refund", "en", True, "")] * 16 + [("refund", "hi", True, "")] * 3 + [("refund", "hi", False, "wrong document found")] * 5
      + [("order", "en", True, "")] * 12 + [("order", "en", False, "did not ask for order id")] * 4 + [("order", "hi", True, "")] * 2
      + [("order", "hi", False, "wrong document found")] * 2 + [("policy", "en", True, "")] * 9
      + [("policy", "en", False, "old policy quoted")] * 5 + [("policy", "en", False, "too long")] * 2)

# region rank
def ranked(runs):
    fails = Counter(why for *_, ok, why in runs if not ok)
    total, running = sum(fails.values()), 0
    for why, n in fails.most_common():
        running += n
        yield why, n, running / total

def pass_rate_by(runs, key):
    groups = defaultdict(list)
    for r in runs: groups[key(r)].append(r[2])
    return {k: (sum(v), len(v)) for k, v in groups.items()}
# endregion

if __name__ == "__main__":
    ok = sum(r[2] for r in RUNS)
    print(f"overall: {ok}/{len(RUNS)} = {ok/len(RUNS):.0%}\n")
    for why, n, share in ranked(RUNS): print(f"{n:>3}  {share:>4.0%} so far   {why}")
    print()
    for name, key in [("language", lambda r: r[1]), ("type and language", lambda r: r[0] + "/" + r[1])]:
        print("by", name)
        for k, (p, n) in sorted(pass_rate_by(RUNS, key).items()): print(f"   {k:<10} {p:>2}/{n:<2} = {p/n:.0%}")

# region cascade
# Each run's notes in the order things went wrong. Counting every symptom blames the answer;
# counting only the first problem points at what to fix.
CHAINS = ([["wrong document found", "answer wrong", "citation wrong"]] * 7 + [["old policy quoted", "answer wrong"]] * 5
          + [["did not ask for order id", "answer wrong"]] * 4 + [["answer wrong"]] * 2 + [["too long"]] * 2)

def count(chains, first_only):
    c = Counter()
    for ch in chains:
        for note in (ch[:1] if first_only else ch): c[note] += 1
    return c.most_common(4)
# endregion

if __name__ == "__main__":
    print("\nCounting every symptom:     ", count(CHAINS, False))
    print("Counting the first problem: ", count(CHAINS, True))
