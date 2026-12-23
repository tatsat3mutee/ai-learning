from collections import Counter, defaultdict
from traces import make_runs, DOCS
from evalset import CASES, case_id

# region ex1
def suspicious(run):
    """Flag runs worth reading without reading them: signals that often mean a silent failure."""
    flags = []
    if DOCS[run["retrieved"][0]][0] != run["lang"]: flags.append("top document in another language")
    if DOCS[run["retrieved"][0]][1] < "2025": flags.append("top document is old")
    return flags

runs = make_runs()
flagged = [r for r in runs if suspicious(r)]
caught = sum(not r["_truth"] for r in flagged); total = sum(not r["_truth"] for r in runs)
print(f"{len(flagged)} runs flagged; they hold {caught} of {total} failures")
# endregion

# region ex2
def stratified_split(cases, every=3):
    """Hold back about one in three from every kind, so the holdout has refusals and awkward cases too."""
    groups = defaultdict(list)
    for c in cases: groups[c["tags"][2]].append(c)
    out = {}
    for kind, cs in groups.items():
        cs = sorted(cs, key=case_id)                     # stable order
        for i, c in enumerate(cs): out[case_id(c)] = "holdout" if i % every == 0 else "dev"
    return out

s = stratified_split(CASES)
print(dict(Counter((c["tags"][2], s[case_id(c)]) for c in CASES if s[case_id(c)] == "holdout")))
# endregion
