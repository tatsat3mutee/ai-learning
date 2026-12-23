good = 0.95                                          # each agent does its part correctly 95% of the time
for agents in (1, 3, 5, 10):
    chain = good ** agents
    checked = (1 - (1 - good) ** 2) ** agents        # a reliable check after each step, and one retry
    print(f"{agents:>2} agents in a row: all correct {chain:4.0%}   with a check and one retry {checked:4.0%}")
