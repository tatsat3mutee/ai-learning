import sqlite3
# region shop
class Bank:                                                      # the outside world: it doesn't forget when we crash
    def __init__(self): self.charges, self.seen = 0, set()
    def charge(self, amount, request_id=None):
        if request_id and request_id in self.seen: return "already done"
        if request_id: self.seen.add(request_id)
        self.charges += 1; return "charged"
class Crash(Exception): pass
# endregion

# region task
def order(db, bank, crash_at, use_id):
    """Four steps, each written to disk when finished. The crash can come before or after any write."""
    point = 0
    def maybe_crash():
        nonlocal point; point += 1
        if point == crash_at: raise Crash
    for step in ("check stock", "charge card", "book courier", "send email"):
        if db.execute("select 1 from done where step = ?", (step,)).fetchone(): continue
        maybe_crash()                                            # before the action
        if step == "charge card": bank.charge(999, "order-1042-charge" if use_id else None)
        maybe_crash()                                            # after the action, before writing it down
        db.execute("insert into done values (?)", (step,)); db.commit()
# endregion

# region test
def try_all(use_id):
    double = []
    for crash_at in range(1, 9):                                 # crash at every possible place, then restart
        db, bank = sqlite3.connect(":memory:"), Bank()
        db.execute("create table done (step text)")
        try: order(db, bank, crash_at, use_id)
        except Crash: order(db, bank, None, use_id)
        if bank.charges != 1: double.append(crash_at)
    return double
print("journal only:              charged twice when the crash comes at point", try_all(False))
print("journal and a request id:  charged twice when the crash comes at point", try_all(True) or "none")
# endregion
