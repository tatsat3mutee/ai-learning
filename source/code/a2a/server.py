"""A travel agent that other agents can hire. It speaks a small part of A2A 1.0 over JSON-RPC."""
import json, re, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
# region card
def card(url): return {
  "name": "Hotel agent", "description": "Finds and holds hotel rooms in India.", "version": "1.2.0",
  "supportedInterfaces": [{"url": url, "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],
  "capabilities": {"streaming": False}, "defaultInputModes": ["text/plain"], "defaultOutputModes": ["application/json"],
  "skills": [{"id": "hold-room", "name": "Hold a room", "description": "Holds a room for 24 hours. Needs a city, a date and a budget.", "tags": ["hotel"]}]}
# endregion
# region work
TASKS = {}
def send_message(message):
    """New work, or the answer to a question we asked."""
    task = TASKS.get(message.get("taskId")) or {"id": uuid.uuid4().hex[:8], "contextId": uuid.uuid4().hex[:8], "history": []}
    TASKS[task["id"]] = task; task["history"].append(message)
    said = " ".join(p["text"] for m in task["history"] for p in m["parts"] if "text" in p)
    budget = re.search(r"(\d[\d,]*) rupees", said)
    if not budget:
        task["status"] = {"state": "TASK_STATE_INPUT_REQUIRED", "message": {"messageId": uuid.uuid4().hex[:8], "role": "ROLE_AGENT", "parts": [{"text": "What is the budget per night, in rupees?"}]}}
    else:
        task["status"] = {"state": "TASK_STATE_COMPLETED"}
        task["artifacts"] = [{"artifactId": "hold-1", "name": "held room", "parts": [{"data": {"hotel": "Lake View", "price": min(3200, int(budget[1].replace(",", ""))), "held_for_hours": 24}}]}]
    return {"task": task}
# endregion
METHODS = {"SendMessage": lambda p: send_message(p["message"]), "GetTask": lambda p: TASKS[p["id"]]}
class Handler(BaseHTTPRequestHandler):
    def reply(self, body):
        b = json.dumps(body).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/.well-known/agent-card.json": self.reply(card(f"http://127.0.0.1:{self.server.server_port}/a2a"))
        else: self.send_error(404)
    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if q["method"] not in METHODS: return self.reply({"jsonrpc": "2.0", "id": q["id"], "error": {"code": -32601, "message": "Method not found"}})
        self.reply({"jsonrpc": "2.0", "id": q["id"], "result": METHODS[q["method"]](q["params"])})
    def log_message(self, *a): pass
def start(): return HTTPServer(("127.0.0.1", 0), Handler)
