import random
class Reply(Exception):
    def __init__(self, status, wait=None): self.status, self.wait = status, wait
# region call
RETRY = {408, 429, 500, 502, 503, 504, 529}
def call(send, tries=5, deadline=30.0, r=random.Random(2), log=print):
    """Try again only when it can help, wait longer each time, and stop at a deadline."""
    now = 0.0
    for n in range(1, tries + 1):
        try: answer = send(); log(f"  {now:5.1f}s  try {n}: ok"); return answer
        except Reply as e:
            if e.status not in RETRY: log(f"  {now:5.1f}s  try {n}: {e.status}, trying again won't help"); raise
            wait = e.wait if e.wait else r.uniform(0.5, 1) * min(8, 2 ** (n - 1))        # the server's own advice wins
            log(f"  {now:5.1f}s  try {n}: {e.status}, wait {wait:.1f}s{' (the server said so)' if e.wait else ''}")
            if now + wait > deadline: break
            now += wait                                                                   # a real client sleeps here
    raise TimeoutError("gave up")
# endregion
def server(*script):
    it = iter(script)
    def send():
        s = next(it)
        if s == 200: return "answer"
        raise Reply(*s) if isinstance(s, tuple) else Reply(s)
    return send
if __name__ == "__main__":
    for name, script in (("busy for a moment", (529, 503, 200)), ("too many requests", ((429, 6.0), 200)), ("our mistake", (400,)), ("down for good", (503,) * 9)):
        print(name)
        try: call(server(*script))
        except TimeoutError as e: print("         ", e, "- show a clear message, or use the second model")
        except Reply: print("          fix the request; alert someone")
