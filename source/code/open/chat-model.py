page = """what is the capital of peru ? what is the capital of kenya ? what is the capital of japan ?
name three rivers . what is the capital of norway ? what is the capital of cuba ?""".split()
def carry_on(text, words=8):
    text = text.split()
    for _ in range(words):
        # what came after the last two words on this page? if they never appear, use the last one
        for n in (2, 1):
            seen = [page[i + n] for i in range(len(page) - n) if page[i:i + n] == text[-n:]]
            if seen: break
        text.append(max(seen, key=seen.count))
    return " ".join(text)
print(carry_on("what is the capital of france ?"))
