"""Save the trained weights so the page can run the same model in the browser."""
import json, pathlib
from data import VOCAB
from ladder import train_set, test_set
from model import Model, train, score
m = Model(); train(m, train_set)
r = lambda t: [[round(float(v), 3) for v in row] for row in t.x]
out = {"vocab": VOCAB, "score": score(m, test_set), "word": r(m.word), "place": r(m.place), "out": r(m.out),
       "layers": [{"q": r(L["q"][0]), "k": r(L["k"][0]), "v": r(L["v"][0]), "mix": r(L["mix"])} for L in m.layers]}
p = pathlib.Path(__file__).resolve().parents[2] / "site/ch/attention.json"
p.write_text(json.dumps(out, separators=(",", ":"))); print(p.stat().st_size, out["score"])
