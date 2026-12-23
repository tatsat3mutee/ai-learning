# region history
SYSTEM, QUESTION, ANSWER = 1500, 80, 300                          # tokens
def chat(turns, cached=False, price_in=3.0, price_out=15.0):
    """What each message costs when the whole conversation is sent every time."""
    cost, old, rows = 0, SYSTEM, []
    for t in range(1, turns + 1):
        fresh = QUESTION if cached and t > 1 else old + QUESTION
        read = (fresh + (0.1 * old if cached and t > 1 else 0)) * price_in
        cost += (read + ANSWER * price_out) / 1e6; rows.append((t, old + QUESTION, cost)); old += QUESTION + ANSWER
    return rows
print("message   tokens sent   cost so far   with the beginning cached*")
a, b = chat(30), chat(30, cached=True)
for i in (0, 4, 9, 19, 29): print(f"{a[i][0]:>7}{a[i][1]:>14,}{a[i][2] * 100:>13.2f}¢{b[i][2] * 100:>18.2f}¢")
print("* cached reading at a tenth of the price. Some providers charge a little extra to store it.")
# endregion
