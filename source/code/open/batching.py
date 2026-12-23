lengths = {"A": 2, "B": 9, "C": 3, "D": 4, "E": 2}               # how many words each person needs
SEATS = 2

def simulate(refill_early):
    queue, seats, t, done = list(lengths), {}, 0, {}
    while queue or seats:
        if refill_early or not seats:
            while queue and len(seats) < SEATS: n = queue.pop(0); seats[n] = lengths[n]
        t += 1
        for n in list(seats):
            seats[n] -= 1
            if not seats[n]: done[n] = t; del seats[n]
    return t, sum(done.values()) / len(done)

for name, early in (("wait for the whole group", False), ("refill a seat at once", True)):
    total, mean = simulate(early); print(f"{name:<26} finished after {total} steps, average wait {mean:.1f}")
