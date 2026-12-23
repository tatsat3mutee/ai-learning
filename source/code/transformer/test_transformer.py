import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
from autograd import T, cross_entropy
from data import dataset
from model import Model, train, score, last

class Checks(unittest.TestCase):
    def test_gradients_match_a_numerical_check(self):
        m = Model(d=8, heads=2, mlp=True); x = np.array([[0, 7, 1, 8, 2, 9, 1]]); y = np.array([8])
        f = lambda: cross_entropy(last(m(x)), y, np.ones(1))
        loss = f(); loss.backward()
        for p in m.params():
            i = np.unravel_index(np.abs(p.g).argmax(), p.g.shape); keep = p.x[i]; h = 1e-5
            p.x[i] = keep + h; up = float(f().x); p.x[i] = keep - h; down = float(f().x); p.x[i] = keep
            self.assertAlmostEqual((up - down) / (2 * h), p.g[i], places=5)
    def test_no_peeking(self):
        m = Model(); a = m(np.array([[0, 7, 1, 8, 2, 9, 1]])).x; b = m(np.array([[0, 7, 1, 8, 2, 9, 5]])).x
        self.assertTrue(np.allclose(a[:, :6], b[:, :6]))
    def test_two_layers_learn_it(self):
        d = dataset(6000, 1); m = Model(); train(m, d); self.assertGreater(score(m, dataset(500, 9)), 0.98)

if __name__ == "__main__":
    unittest.main()
