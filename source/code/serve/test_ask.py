import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ask, stand_in
text, tokens, ttft, tpot = ask.ask(stand_in.start(), "any", "hello")
assert text.startswith("Air scatters blue light") and tokens == len(stand_in.ANSWER) and .3 <= ttft < 1 and .01 < tpot < .1
print("serve: all tests passed")
