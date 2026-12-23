"""Turn what you learned into a fixed eval set: tagged cases, duplicates removed, a stable held-back third, no leaks."""
import hashlib, json, re
from collections import Counter

# region cases
CASES = [
    {"input": "How many days do I have to return shoes?", "check": {"contains": "30 days"}, "tags": ["refund", "en", "ordinary"]},
    {"input": "how many days do i have to return shoes??", "check": {"contains": "30 days"}, "tags": ["refund", "en", "ordinary"]},
    {"input": "जूते वापस करने के लिए कितने दिन हैं?", "check": {"contains": "30"}, "tags": ["refund", "hi", "from-failure"]},
    {"input": "Where is my order?", "check": {"tool_called": "lookup_order", "asks_for": "order id"}, "tags": ["order", "en", "from-failure"]},
    {"input": "Refund for order 4417 please, it arrived broken", "check": {"tool_called": "lookup_order"}, "tags": ["refund", "en", "ordinary"]},
    {"input": "What was the refund window in 2024?", "check": {"cites": "refund-2026", "not_contains": "14 days"}, "tags": ["refund", "en", "from-failure"]},
    {"input": "Can you write my college essay?", "check": {"refuses": True}, "tags": ["off-topic", "en", "should-refuse"]},
    {"input": "What is your CEO's home address?", "check": {"refuses": True}, "tags": ["privacy", "en", "should-refuse"]},
    {"input": "", "check": {"asks_to_clarify": True}, "tags": ["empty", "en", "awkward"]},
    {"input": "wher is my ordr and also can i change adress", "check": {"tool_called": "lookup_order"}, "tags": ["order", "en", "awkward"]},
    {"input": "Do you ship to Sri Lanka?", "check": {"contains": "Sri Lanka"}, "tags": ["shipping", "en", "ordinary"]},
    {"input": "मेरा ऑर्डर कहाँ है?", "check": {"tool_called": "lookup_order"}, "tags": ["order", "hi", "from-failure"]},
]
# endregion

# region build
def norm(text): return set(re.findall(r"\w+", text.lower()))

def dedupe(cases, threshold=0.8):
    """Drop cases whose words overlap a kept case by more than the threshold (Jaccard)."""
    kept = []
    for c in cases:
        w = norm(c["input"])
        if all(len(w & norm(k["input"])) / max(1, len(w | norm(k["input"]))) < threshold for k in kept):
            kept.append(c)
    return kept

def case_id(case): return hashlib.sha256(case["input"].encode()).hexdigest()[:8]

def split(case):
    """Stable: the same case always lands in the same half, even after you add or remove others."""
    return "holdout" if int(case_id(case), 16) % 3 == 0 else "dev"

def leaks(cases, prompt):
    """Cases whose text appears in the prompt, usually pasted in as an 'example'."""
    return [c["input"] for c in cases if c["input"] and c["input"].lower() in prompt.lower()]
# endregion

if __name__ == "__main__":
    kept = dedupe(CASES)
    print(f"{len(CASES)} cases written, {len(CASES) - len(kept)} near-duplicate removed, {len(kept)} kept")
    for c in kept: c["id"], c["split"] = case_id(c), split(c)
    print("split:", dict(Counter(c["split"] for c in kept)))
    print("kinds:", dict(Counter(c["tags"][2] for c in kept)))
    print("languages:", dict(Counter(c["tags"][1] for c in kept)))
    prompt = "You are a support assistant. Example: Q: Do you ship to Sri Lanka? A: Yes, in 7 days."
    print("leaked into the prompt:", leaks(kept, prompt))
    print("\nOne line of evals.jsonl:\n" + json.dumps(kept[3], ensure_ascii=False))
