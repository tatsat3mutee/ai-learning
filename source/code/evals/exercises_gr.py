from judge import trust, corrected
from judge_prompt import verdict

# region ex1
print(f"likely true rate: {corrected(0.75, 0.90, 0.60):.0%}")
# endregion

# region ex2
def judge_many(replies):
    """Count unreadable verdicts separately. Treating them as passes hides a broken judge."""
    out = {"pass": 0, "fail": 0, "unreadable": 0}
    for r in replies:
        v, _ = verdict(r)
        out["unreadable" if v is None else "pass" if v else "fail"] += 1
    return out

print(judge_many(["VERDICT: PASS", "VERDICT: FAIL", "Looks good!", "VERDICT: PASS", "verdict pass"]))
# endregion

# region ex3
def worth_it(human, judge, need_bad=0.8):
    """Ship a judge only if it catches enough of the bad answers, whatever its agreement."""
    g, b, a, k = trust(human, judge)
    return b >= need_bad, f"agrees {a:.0%}, finds bad {b:.0%}, kappa {k:.2f}"

human = [True] * 90 + [False] * 10
print(worth_it(human, [True] * 100))
print(worth_it(human, [True] * 88 + [False] * 2 + [False] * 9 + [True]))
# endregion
