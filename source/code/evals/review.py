"""Choose which runs to read, then print each as a short card a person can judge in a minute."""
import random
from traces import make_runs, DOCS

# region sample
def pick(runs, n=30, seed=1):
    """Read every complaint, the slowest few, and a random sample of the rest, so you see bad and normal."""
    r = random.Random(seed)
    chosen, why = [], {}
    def take(rs, label, k):
        for x in rs[:k]:
            if x["id"] not in why: chosen.append(x); why[x["id"]] = label
    take([x for x in runs if x["thumbs"] == "down"], "complaint", 99)
    take(sorted(runs, key=lambda x: -x["latency_s"]), "slowest", 4)
    rest = [x for x in runs if x["id"] not in why]
    take(r.sample(rest, len(rest)), "random", n - len(chosen))
    return chosen, why
# endregion

# region card
def card(run):
    docs = ", ".join(f"{d} ({DOCS[d][0]}, {DOCS[d][1]})" for d in run["retrieved"])
    return (f"{run['id']}  {run['topic']}/{run['lang']}  {run['latency_s']} s  feedback: {run['thumbs'] or '-'}\n"
            f"  asked:     {run['question']}\n  found:     {docs}\n  tools:     {', '.join(run['tools']) or 'none'}\n"
            f"  note:      ____________________   (first thing that went wrong, in plain words)")
# endregion

if __name__ == "__main__":
    runs = make_runs()
    chosen, why = pick(runs)
    from collections import Counter
    print("Reading", len(chosen), "of", len(runs), "runs:", dict(Counter(why.values())))
    bad_found = sum(not x["_truth"] for x in chosen); bad_all = sum(not x["_truth"] for x in runs)
    silent = sum(not x["_truth"] and x["thumbs"] != "down" for x in runs)
    print(f"There are {bad_all} failures in all, but users complained about only {bad_all - silent}. {silent} failed silently.")
    print(f"The 30 runs chosen contain {bad_found} failures: complaints show you some, random reading finds the rest.\n")
    print(card(chosen[0]))
