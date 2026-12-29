"""An imitation of a model server: the same address and format as vLLM, with a fixed answer and made-up speed."""
import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ANSWER = "Air scatters blue light more than red , so blue reaches us from every direction .".split()
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/v1/chat/completions": self.send_error(404); return
        asked = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        send = lambda d: (self.wfile.write(b"data: " + (d if isinstance(d, bytes) else json.dumps(d).encode()) + b"\n\n"), self.wfile.flush())
        part = lambda delta: {"object": "chat.completion.chunk", "model": asked["model"], "choices": [{"index": 0, "delta": delta}]}
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
        send(part({"role": "assistant", "content": ""})); time.sleep(.3)                 # reading the prompt
        for i, w in enumerate(ANSWER):
            if i: time.sleep(.02)                                                        # writing, one token at a time
            send(part({"content": w if w in ",." or not i else " " + w}))
        send({"object": "chat.completion.chunk", "model": asked["model"], "choices": [], "usage": {"completion_tokens": len(ANSWER)}}); send(b"[DONE]")
    def log_message(self, *a): pass
def start():
    s = ThreadingHTTPServer(("127.0.0.1", 0), Handler); threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_address[1]}/v1"
