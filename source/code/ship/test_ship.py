import sys, pathlib, os; HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE))
import copies, preflight, rehearse
log = {w: r for _, w, r in rehearse.rehearse() if w != "ready?"}; ready = [r for _, w, r in rehearse.rehearse() if w == "ready?"]
assert ready == [200, 503, "nobody there"] and log["exit code"] == 0
assert log["the first answer"] == "Where is my order? Here is the whole answer, down to the very last word." and log["someone who came late"].endswith("very last word.")
assert len(preflight.preflight((HERE / "first_try.yaml").read_text())) == 7
assert preflight.preflight((HERE / "deployment.yaml").read_text()) == []
assert max(copies.simulate("cpu", 60)[0]) == 2 and copies.simulate("work", 6)[2] < 1
import service                                                                                 # the limit refuses the ninth person
s = service.State(); assert [s.enter() for _ in range(service.MAX_AT_ONCE + 1)] == [True] * service.MAX_AT_ONCE + [False]
print("ship: all tests passed")
