# region parts
# 12 questions: was the right page found? was the answer supported by it? was the answer right?
runs = [(1,1,1),(1,1,1),(1,1,1),(1,1,1),(1,1,1),(1,0,0),(1,0,0),(0,1,0),(0,1,0),(0,0,0),(0,0,1),(1,1,0)]
print(f"answers right: {sum(r[2] for r in runs)} of {len(runs)}\n")
why = {(1,0,0): "had the page, added something of its own", (0,1,0): "wrong page, followed it faithfully", (0,0,0): "wrong page, and made it up",
       (0,0,1): "RIGHT, but by luck: the page was never found", (1,1,0): "right page, but the page itself is out of date"}
for key, text in why.items(): print(f"{runs.count(key)} x  {text}")
print("\nif the search were perfect, at most", sum(r[2] or not r[0] for r in runs), "of", len(runs), "could be right")
# endregion
