"""Word vectors from nothing but counting which words appear near each other."""
import numpy as np

CORPUS = """the bank approved the loan . the bank rejected the loan . the lender approved the credit
the lender rejected the credit . the customer repaid the loan . the customer repaid the credit
the doctor treated the patient . the nurse treated the patient . the doctor examined the patient
the nurse examined the child . the doctor treated the child . the customer visited the bank
the customer visited the lender . the patient visited the doctor . the child visited the nurse"""

# region embed
words = CORPUS.split()
vocab = sorted(set(words) - {"the", "."})
index = {w: i for i, w in enumerate(vocab)}
content = [w for w in words if w != "the"]              # "the" is near everything, so it tells us nothing
counts = np.zeros((len(vocab), len(vocab)))
for a, b in zip(content, content[1:]):
    if a in index and b in index:
        counts[index[a], index[b]] += 1
        counts[index[b], index[a]] += 1

expected = counts.sum(1, keepdims=True) @ counts.sum(0, keepdims=True) / counts.sum()
surprise = np.log((counts + 0.1) / (expected + 0.1))    # more often together than chance?
u, s, _ = np.linalg.svd(surprise)
vectors = u[:, :5] * s[:5]                              # each word is now 5 numbers

def cosine(a, b):
    a, b = vectors[index[a]], vectors[index[b]]
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
# endregion

if __name__ == "__main__":
    for a, b in [("bank", "lender"), ("loan", "credit"), ("doctor", "nurse"), ("bank", "doctor"), ("loan", "patient")]:
        print(f"{a:>7} ~ {b:<8}{cosine(a, b):>6.2f}")
