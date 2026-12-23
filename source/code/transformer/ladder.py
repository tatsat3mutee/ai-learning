"""Turn parts of the model off and see what breaks."""
from data import dataset
from model import Model, train, score

train_set = dataset(6000, seed=1)
seen = {" ".join(w) for w, _ in train_set}
test_set = dataset(2000, seed=2, skip=seen)          # puzzles the model has never met

if __name__ == "__main__":
    print("guessing among the three colours in the puzzle would score 33%\n")
    for name, switches in [("sees only the last word", dict(look="nothing")),
                           ("averages all past words", dict(look="average")),
                           ("attention, one layer", dict(layers=1)),
                           ("attention, two layers", dict(layers=2))]:
        m = Model(**switches); train(m, train_set)
        print(f"{name:<26}{score(m, test_set):>5.0%}")
