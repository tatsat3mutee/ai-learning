import re
# region pages
PAGES = [
 ("recipe",      "Boil the rice for twelve minutes, then let it rest. Fry the onions slowly until they are brown and sweet."),
 ("recipe copy", "Boil the rice for twelve minutes, then let it rest. Fry the onions slowly until they are brown and sweet."),
 ("recipe blog", "Boil the rice for twelve minutes, then let it rest. Fry the onions slowly until they are golden and sweet. Enjoy!"),
 ("menu",        "Home | About | Login | Cart (0) | Next >"),
 ("keywords",    "cheap flights cheap flights delhi cheap flights goa cheap flights best cheap flights cheap flights"),
 ("broken",      "ï¿½ï¿½ 0x3F ;; }} {{ $$ ## @@ 9981 ~~ ^^ || << >> %% ** ++ == ::"),
 ("history",     "The bridge was finished in 1932 after eight years of work, and ferries lost most of their passengers within a month."),
 ("exam answers","Here is the answer. A train leaves at nine and travels 60 km in 45 minutes. Its speed is 80 km per hour."),
 ("forum",       "My washing machine stops halfway. It turned out the filter was blocked, so clean that before you call anyone."),
 ("contact",     "Write to Meera Rao, meera.rao@example.com, or call 98450 12345 if you have questions about the lease."),
]
# the exam we will use later to find out how good the model is
EXAM = ["A train leaves at nine and travels 60 km in 45 minutes. What is its speed?"]
# endregion
# region rules
words = lambda t: re.findall(r"[a-z0-9]+", t.lower())
groups = lambda t, n: {tuple(words(t)[i:i + n]) for i in range(len(words(t)) - n + 1)}
def overlap(a, b): return len(a & b) / max(1, len(a | b))

def why_drop(text, kept):
    w = words(text)
    if sum(c.isalpha() or c == " " for c in text) < .7 * len(text): return "mostly symbols"
    if len(w) < 8: return "too short, no sentences"
    if len(set(w)) / len(w) < .5: return "the same words again and again"
    if any(groups(text, 8) & groups(q, 8) for q in EXAM): return "contains our exam"
    for name, other in kept:
        if overlap(groups(text, 3), groups(other, 3)) > .6: return f"nearly the same as '{name}'"

def clean(pages):
    kept, dropped = [], []
    for name, text in pages:
        why = why_drop(text, kept)
        if why: dropped.append((name, why)); continue
        text = re.sub(r"\S+@\S+\w", "<email>", text)
        text = re.sub(r"\d{5} \d{5}", "<phone>", text)
        kept.append((name, text))
    return kept, dropped
# endregion
if __name__ == "__main__":
    kept, dropped = clean(PAGES)
    for name, why in dropped: print(f"drop  {name:<13}{why}")
    for name, text in kept: print(f"keep  {name:<13}{text[:58]}...")
    print(f"\n{len(kept)} of {len(PAGES)} pages are left")
