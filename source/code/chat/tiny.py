"""One very small language model: read raw text first, then learn to answer."""
import numpy as np
# region text
CAPITAL = dict(p.split("-") for p in """france-paris italy-rome spain-madrid japan-tokyo peru-lima egypt-cairo kenya-nairobi india-delhi
china-beijing cuba-havana norway-oslo greece-athens chile-santiago iran-tehran ghana-accra nepal-kathmandu austria-vienna poland-warsaw
turkey-ankara iraq-baghdad syria-damascus jordan-amman qatar-doha oman-muscat russia-moscow finland-helsinki sweden-stockholm
denmark-copenhagen iceland-reykjavik ireland-dublin portugal-lisbon hungary-budapest romania-bucharest serbia-belgrade croatia-zagreb
mali-bamako senegal-dakar uganda-kampala rwanda-kigali zambia-lusaka angola-luanda laos-vientiane vietnam-hanoi thailand-bangkok
mongolia-ulaanbaatar canada-ottawa bolivia-sucre ecuador-quito colombia-bogota morocco-rabat""".split())
LANDS = list(CAPITAL)
TRAVEL = ["people in X say that the weather in X is good .",
          "she left X and wrote a book about X last year .",
          "the north of X is colder than the south of X in winter .",
          "if you visit X you will see that X is beautiful ."]
def page(r):
    kind = r.random()
    if kind < .35:                                   # a quiz sheet
        return " ".join(f"what is the capital of {c} ?" for c in r.choice(LANDS, 4, replace=False))
    if kind < .60:                                   # travel writing
        return " ".join(r.choice(TRAVEL).replace("X", c)
                        for c in r.choice(LANDS + ["atlantis"], 3, replace=False))
    return " ".join(f"the capital of {c} is {CAPITAL[c]} ." if r.random() < .7       # facts
                    else f"{CAPITAL[c]} is a large city in {c} ." for c in r.choice(LANDS, 4))
def chat(c):
    return (f"<user> what is the capital of {c} ? "
            f"<assistant> the capital of {c} is {CAPITAL[c]} . <end>")
# endregion
r = np.random.default_rng(0)
RAW = " ".join(page(r) for _ in range(1500)).split()
VOCAB = sorted(set(RAW) | {"<user>", "<assistant>", "<end>"}); ID = {w: i for i, w in enumerate(VOCAB)}
BACK = 9                                    # it sees the last nine words
# region examples
def examples(text, learn_from=0):
    """Each word is a question: given the nine words before it, what comes here?"""
    ids = [ID["."]] * BACK + [ID[w] for w in text]
    X = [ids[i:i + BACK] for i in range(len(text))]
    return np.array(X)[learn_from:], np.array(ids[BACK:])[learn_from:]
def chat_examples(lands):
    parts = []
    for c in lands:
        text = chat(c).split()
        # learn only the assistant's words
        parts.append(examples(text, learn_from=text.index("<assistant>") + 1))
    return np.concatenate([x for x, _ in parts]), np.concatenate([y for _, y in parts])
# endregion
class Tiny:
    def __init__(self, d=24, h=96):
        g = np.random.default_rng(1); n = len(VOCAB)
        self.p = dict(E=g.normal(0, .3, (n, d)), P=g.normal(0, .05, (BACK, d, d)), W=g.normal(0, .05, (BACK * d, h)), b=np.zeros(h), U=g.normal(0, .05, (h, d)), c=np.zeros(n))
        self.m = {k: 0 * v for k, v in self.p.items()}; self.v = {k: 0 * v for k, v in self.p.items()}; self.t = 0
    def size(self): return sum(v.size for v in self.p.values())
    def forward(self, X):
        p = self.p; e = p["E"][X]; h = np.maximum(0, e.reshape(len(X), -1) @ p["W"] + p["b"])
        z = h @ p["U"] + np.einsum("bnd,nde->be", e, p["P"]); return e, h, z, z @ p["E"].T + p["c"]
    def step(self, X, Y, rate):
        """Guess, measure the surprise, pass the blame back, adjust (Adam)."""
        p = self.p; e, h, z, s = self.forward(X); q = np.exp(s - s.max(1, keepdims=True)); q /= q.sum(1, keepdims=True); i = np.arange(len(Y))
        loss = -np.log(q[i, Y] + 1e-12).mean(); q[i, Y] -= 1; q /= len(Y); gz = q @ p["E"]; gh = (gz @ p["U"].T) * (h > 0)
        ge = (gh @ p["W"].T).reshape(e.shape) + np.einsum("be,nde->bnd", gz, p["P"])
        G = dict(E=q.T @ z, P=np.einsum("bnd,be->nde", e, gz), W=e.reshape(len(X), -1).T @ gh, b=gh.sum(0), U=h.T @ gz, c=q.sum(0)); np.add.at(G["E"], X, ge)
        self.t += 1
        for k in p:
            self.m[k] = .9 * self.m[k] + .1 * G[k]; self.v[k] = .999 * self.v[k] + .001 * G[k] ** 2
            p[k] -= rate * (self.m[k] / (1 - .9 ** self.t)) / (np.sqrt(self.v[k] / (1 - .999 ** self.t)) + 1e-8)
        return loss
    # region train
    def train(self, X, Y, steps, rate=.001):
        g = np.random.default_rng(2); losses = []
        for _ in range(steps):
            i = g.integers(0, len(X), 64); losses.append(self.step(X[i], Y[i], rate))
        return losses
    # endregion
    def write(self, text, words=14):
        text = text.split(); start = len(text)
        while len(text) - start < words:
            x = ([ID["."]] * BACK + [ID[w] for w in text])[-BACK:]; w = VOCAB[int(self.forward(np.array([x]))[3][0].argmax())]
            if w == "<end>": break
            text.append(w)
        return " ".join(text[start:])
def score(model, lands):
    """How many questions get the full, correct answer?"""
    good = 0
    for c in lands:
        q, a = chat(c).split("<assistant> "); good += model.write(q + "<assistant>") == a.replace(" <end>", "")
    return good
# region run
SHOWN, UNSEEN = LANDS[:30], LANDS[30:]              # chats about 30 countries; 20 are kept back
def row(name, m):
    print(f"{name:<30}{score(m, SHOWN):>5} of {len(SHOWN)}{score(m, UNSEEN):>9} of {len(UNSEEN)}")
def main():
    # stage 1: read raw text
    m = Tiny(); X, Y = examples(RAW); losses = m.train(X, Y, 5000)
    print(f"{m.size():,} weights, {len(RAW):,} words of raw text")
    print(f"loss {losses[0]:.1f} -> {np.mean(losses[-100:]):.2f}\n\nthe raw model carries on:")
    for text, n in (("the capital of peru is", 1), ("what is the capital of peru ?", 7)):
        print(f"  {text:<31}->", m.write(text, n))
    print(f"\n{'questions answered':<30}{'in the chats':>13}{'never shown':>14}")
    row("raw model", m)
    # stage 2: the same loop, on chats about 30 countries
    tx, ty = chat_examples(SHOWN); m.train(tx, ty, 400)
    row(f"raw model + {len(SHOWN)} chats", m)
    # and what if we skip stage 1?
    empty = Tiny(); empty.train(tx, ty, 2000)
    row(f"{len(SHOWN)} chats, no raw text first", empty)
    print("\na place whose capital is in no text:\n  what is the capital of atlantis ?")
    print("  ->", m.write("<user> what is the capital of atlantis ? <assistant>"))
# endregion
if __name__ == "__main__": main()
