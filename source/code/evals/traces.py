"""Eighty runs of a support assistant, recorded the way a real system should record them."""
import json, random

DOCS = {"refund-2026": ("en", "2026-04"), "refund-2024": ("en", "2024-01"), "orders-faq": ("en", "2025-11"),
        "shipping": ("en", "2026-02"), "refund-hi": ("hi", "2026-04")}

# region trace
def make_runs(n=80, seed=7):
    r = random.Random(seed)
    runs = []
    for i in range(n):
        topic = r.choice(["refund"] * 4 + ["order"] * 3 + ["shipping"] * 2)
        lang = "hi" if r.random() < 0.25 else "en"
        retrieved = {"refund": ["refund-2026", "refund-2024"], "order": ["orders-faq"], "shipping": ["shipping"]}[topic][:]
        if lang == "hi" and r.random() < 0.6: retrieved = ["shipping", "orders-faq"]       # English index misses Hindi queries
        if topic == "refund" and r.random() < 0.3: retrieved.reverse()                     # old policy ranked first
        tools = ["lookup_order"] if topic == "order" and r.random() < 0.7 else []
        good = (retrieved[0] in ("refund-2026", "orders-faq", "shipping") and not (topic == "refund" and retrieved[0] != "refund-2026")
                and not (topic == "order" and not tools) and not (lang == "hi" and retrieved[0] in ("shipping", "orders-faq") and topic != retrieved[0].split("-")[0]))
        runs.append({"id": f"run-{i:03d}", "topic": topic, "lang": lang, "question": f"({lang}) {topic} question {i}",
                     "retrieved": retrieved, "tools": tools, "latency_s": round(r.lognormvariate(1.1, 0.4) + 2.5 * len(tools), 1),
                     "answer_chars": r.randint(180, 1400), "thumbs": None if r.random() < 0.7 else ("up" if good else "down"),
                     "_truth": good})
    return runs
# endregion

if __name__ == "__main__":
    runs = make_runs()
    print(json.dumps({k: v for k, v in runs[3].items() if not k.startswith("_")}, indent=1))
    print(f"\n{len(runs)} runs; {sum(r['thumbs'] is not None for r in runs)} have user feedback; "
          f"{sum(r['thumbs'] == 'down' for r in runs)} thumbs down")
