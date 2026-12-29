import math
# region copies
# one copy handles 8 answers at once; an answer takes 20 seconds
PER_COPY, SECONDS = 8, 20
def simulate(measure, target, start=2, most=40):
    """Every 15 seconds: copies = copies x measured / wanted. Kubernetes' own rule."""
    copies, waiting, worst, log = start, 0.0, 0.0, []
    for tick in range(40):                     # ten minutes
        arrive = 0.5 if tick < 8 else 4.0      # per second: a rush after 2 min
        room = copies * PER_COPY / SECONDS * 15
        todo = waiting + arrive * 15; done = min(room, todo); waiting = todo - done
        worst = max(worst, waiting / (room / 15))
        busy = min(PER_COPY, (done * SECONDS / 15) / copies)
        seen = {"cpu": 3 + busy * .9, "work": busy + waiting / copies}[measure]
        fastest = max(copies * 2, copies + 4)  # its usual brake: double, or four more
        log.append(copies)
        copies = max(start, min(most, fastest, math.ceil(copies * seen / target)))
    return log, worst, waiting
# endregion
if __name__ == "__main__":
    for name, measure, target in (("processor at 60%", "cpu", 60), ("work per copy at 6", "work", 6)):
        log, worst, waiting = simulate(measure, target)
        print(f"{name}\n  copies after 2, 3, 5 and 10 min: {log[7]}, {log[11]}, {log[19]}, {log[39]}\n  longest wait {worst:.0f} s, still waiting at the end: {waiting:.0f} people")
