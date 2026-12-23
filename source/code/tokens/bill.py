# region bill
IN, OUT = 3.00, 15.00                                            # dollars per million tokens; put in your model's prices
def month(name, calls, instructions, history, question, answer):
    read, written = instructions + history + question, answer
    a, b = calls * read * IN / 1e6, calls * written * OUT / 1e6
    print(f"{name:<34}${a:>7,.0f} reading  ${b:>6,.0f} writing   total ${a + b:,.0f}")
calls = 200_000                                                  # messages a month
month("as planned", calls, 300, 0, 60, 250)
month("with the real instructions", calls, 1800, 0, 60, 250)
month("and ten messages of history", calls, 1800, 2500, 60, 250)
month("and customers who write in Hindi*", calls, 1800, 2500 * 2, 60 * 2, 250 * 2)
print("* assuming twice the tokens for the same meaning. Measure this for your model.")
# endregion
