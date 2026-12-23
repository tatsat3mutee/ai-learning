STEPS = ["check stock", "charge card", "book courier", "send email"]

def run(actions, journal, crash_after=None):
    for step in STEPS:
        if journal is not None and step in journal: continue       # already done before the crash
        actions.append(step)
        if journal is not None: journal.append(step)               # write it down
        if step == crash_after: return

for label, journal in (("no journal:  ", None), ("with journal:", [])):
    actions = []
    run(actions, journal, crash_after="charge card")               # the server restarts here
    run(actions, journal)                                          # and the task starts again
    print(label, "the card was charged", actions.count("charge card"), "time(s)")
