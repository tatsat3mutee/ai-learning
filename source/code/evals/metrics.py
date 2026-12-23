"""Metrics you will meet: exact match, recall@k, MRR, nDCG, and pass@k for code."""
import math

# region metrics
def recall_at_k(ranked, relevant, k): return len(set(ranked[:k]) & relevant) / len(relevant)
def mrr(ranked, relevant): return next((1 / i for i, d in enumerate(ranked, 1) if d in relevant), 0.0)
def ndcg(ranked, grades, k):
    dcg = sum(grades.get(d, 0) / math.log2(i + 1) for i, d in enumerate(ranked[:k], 1))
    ideal = sum(g / math.log2(i + 1) for i, g in enumerate(sorted(grades.values(), reverse=True)[:k], 1))
    return dcg / ideal if ideal else 0.0
def pass_at_k(n, c, k):
    """Chance that at least one of k samples passes, from n samples with c passing (unbiased estimator)."""
    return 1.0 if n - c < k else 1 - math.comb(n - c, k) / math.comb(n, k)
# endregion

if __name__ == "__main__":
    ranked = ["refund-2024", "shipping", "refund-2026", "orders-faq", "refund-hi"]
    relevant = {"refund-2026", "refund-hi"}
    grades = {"refund-2026": 3, "refund-hi": 2, "refund-2024": 1}
    print(f"recall@3 = {recall_at_k(ranked, relevant, 3):.2f}   recall@5 = {recall_at_k(ranked, relevant, 5):.2f}")
    print(f"MRR      = {mrr(ranked, relevant):.2f}   (first relevant document is at position 3)")
    print(f"nDCG@5   = {ndcg(ranked, grades, 5):.2f}   (graded: best document should be first)")
    print("\nA code model passes 3 of 10 samples on a task:")
    for k in (1, 3, 5): print(f"  pass@{k} = {pass_at_k(10, 3, k):.2f}")
    print(f"  but passing 5 tries in a row (pass^5) = {(3 / 10) ** 5:.3f}")
