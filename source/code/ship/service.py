"""A small AI service that can be stopped without cutting anyone off. Only the standard library."""
import json, os, signal, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
MAX_AT_ONCE = int(os.environ.get("MAX_AT_ONCE", 8)); LINGER = float(os.environ.get("LINGER", 5)); WORD_TIME = float(os.environ.get("WORD_TIME", .05))
LONGEST = float(os.environ.get("LONGEST_ANSWER_SECONDS", 90)); MAX_BODY = 100_000
RELEASE = {k.lower(): os.environ.get(k, "dev") for k in ("CODE_VERSION", "MODEL", "PROMPT_VERSION", "INDEX_VERSION")}
def model(question):
    """Stands in for the real model call. It sends one word at a time."""
    for w in f"{question} Here is the whole answer, down to the very last word.".split(): time.sleep(WORD_TIME); yield w + " "
# region state
class State:
    def __init__(self): self.lock = threading.Lock(); self.busy = 0; self.leaving = False; self.closed = False
    def enter(self):
        with self.lock:
            if self.closed or self.busy >= MAX_AT_ONCE: return False
            self.busy += 1; return True
    def leave(self):
        with self.lock: self.busy -= 1
    def close(self):
        with self.lock: self.closed = True
state = State()
# endregion
# region handler
class Handler(BaseHTTPRequestHandler):
    timeout = 15                            # give up on someone who sends nothing
    def do_GET(self):
        # is this process working at all?
        if self.path == "/healthz": self.reply(200, {"alive": True})
        # should new people be sent here?
        elif self.path == "/readyz":
            self.reply(503 if state.leaving else 200, {"ready": not state.leaving})
        elif self.path == "/version": self.reply(200, RELEASE)
        else: self.reply(404, {"error": "not found"})
    def do_POST(self):
        if not state.enter():               # is there a place? if not, say so politely
            self.skip_body()
            return self.reply(429, {"error": "busy, try again"}, {"Retry-After": "2"})
        try: self.answer()
        except (BrokenPipeError, ConnectionResetError):
            pass                            # they closed the page: stop paying for words
        finally: state.leave()
    def answer(self):
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 <= size <= MAX_BODY: return self.reply(413, {"error": "too long"})
            question = str(json.loads(self.rfile.read(size))["question"])
        except (ValueError, KeyError, TypeError):
            return self.reply(400, {"error": "send JSON with a question"})
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8"); self.end_headers()
        end = time.monotonic() + LONGEST
        for word in model(question):
            if time.monotonic() > end: word = "[stopped: too long]"
            self.wfile.write(word.encode()); self.wfile.flush()
            if word == "[stopped: too long]": break
# endregion
    def skip_body(self):
        """Take in what they sent, or their side sees a broken line instead of our answer."""
        try: self.rfile.read(max(0, min(int(self.headers.get("Content-Length") or 0), MAX_BODY)))
        except ValueError: pass
    def reply(self, code, body, extra={}):
        data = json.dumps(body).encode(); self.send_response(code)
        for k, v in {"Content-Type": "application/json", "Content-Length": str(len(data)), **extra}.items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass
# region stop
def goodbye(server):
    # 1. /readyz now says no, so no new people are sent here
    state.leaving = True
    # 2. that news takes a few seconds to spread: keep answering meanwhile
    time.sleep(LINGER)
    # 3. close the door: from now on nobody new gets a place
    state.close()
    # 4. finish every answer that has started
    while state.busy: time.sleep(.05)
    # 5. leave
    server.shutdown()
def main(port=int(os.environ.get("PORT", 8080))):
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.daemon_threads = True
    leave = lambda *_: threading.Thread(target=goodbye, args=(server,)).start()
    signal.signal(signal.SIGTERM, leave)
    print("listening on", server.server_address[1], flush=True)
    server.serve_forever(); print("left politely", flush=True)
# endregion
if __name__ == "__main__": main()
