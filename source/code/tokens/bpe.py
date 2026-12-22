"""A byte-pair tokenizer from scratch."""
from collections import Counter

# region train
def merge(ids, pair, new_id):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            out.append(new_id); i += 2
        else:
            out.append(ids[i]); i += 1
    return out

def train(text, merges):
    ids, rules = list(text.encode("utf-8")), {}
    for new_id in range(256, 256 + merges):
        pairs = Counter(zip(ids, ids[1:]))
        if not pairs: break
        best = max(pairs, key=lambda p: (pairs[p], p))      # most common pair, ties broken the same way each time
        ids, rules[best] = merge(ids, best, new_id), new_id
    return rules
# endregion

# region use
def encode(text, rules):
    ids = list(text.encode("utf-8"))
    for pair, new_id in rules.items():                      # replay the merges in the order they were learned
        ids = merge(ids, pair, new_id)
    return ids

def vocabulary(rules):
    vocab = {i: bytes([i]) for i in range(256)}
    for (a, b), new_id in rules.items():
        vocab[new_id] = vocab[a] + vocab[b]
    return vocab

def decode(ids, rules):
    vocab = vocabulary(rules)
    return b"".join(vocab[i] for i in ids).decode("utf-8", errors="replace")
# endregion

TEXT = ("the agent reads the file and the agent edits the file. the test reads the result. "
        "an agent that tests is an agent that learns. the tool returns the result to the agent. ") * 4

if __name__ == "__main__":
    rules = train(TEXT, 30)
    vocab = vocabulary(rules)
    print("first merges:", [vocab[i].decode() for i in range(256, 264)])
    print("longest pieces:", sorted((v.decode() for i, v in vocab.items() if i > 255), key=lambda s: (-len(s), s))[:4])
    for s in ("the agent reads the file", "the wizard bakes the quiche", "Agent", "12345", "एजेंट फ़ाइल पढ़ता है"):
        ids = encode(s, rules)
        assert decode(ids, rules) == s
        print(f"{len(s):>3} characters  {len(s.encode()):>3} bytes  {len(ids):>3} tokens   {s}")
