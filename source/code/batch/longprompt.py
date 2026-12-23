# region long
READ, STEP = 5000, 0.03                                          # reads 5,000 prompt tokens a second; a normal step takes 30 ms
def gaps(prompt, piece):
    """20 people are receiving words. Someone arrives with a long prompt. How long do the others wait for their next word?"""
    if not piece: return prompt / READ + STEP, prompt / READ + STEP
    steps = -(-prompt // piece); each = STEP + piece / READ
    return each, steps * each
print("a 20,000-token prompt arrives   others' longest pause   newcomer's first word")
for label, piece in (("read it in one go", None), ("in pieces of 2,000", 2000), ("in pieces of 500", 500)):
    pause, first = gaps(20_000, piece); print(f"  {label:<32}{pause:>14.2f} s{first:>22.2f} s")
# endregion
