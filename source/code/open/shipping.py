import random
r = random.Random(1)
# 60 people are reading an answer when you press "deploy".
# How many seconds does each answer still need?
left = [r.lognormvariate(2.9, .8) for _ in range(60)]
for name, wait in (("stops at once", 0), ("waits 30 s, the default", 30), ("waits 120 s", 120)):
    cut = sum(s > wait for s in left)
    print(f"{name:<24}{cut:>3} of 60 answers cut off")
