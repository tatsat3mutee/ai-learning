"""Our agent hires the hotel agent. Real HTTP, on this machine."""
import json, threading, urllib.request
from server import start
s = start(); threading.Thread(target=s.serve_forever, daemon=True).start(); BASE = f"http://127.0.0.1:{s.server_port}"
# region client
def fetch(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None, {"Content-Type": "application/json", "A2A-Version": "1.0"})
    return json.load(urllib.request.urlopen(req, timeout=5))
def send(url, text, n, task=None):
    message = {"messageId": f"m{n}", "role": "ROLE_USER", "parts": [{"text": text}], **({"taskId": task} if task else {})}
    return fetch(url, {"jsonrpc": "2.0", "id": n, "method": "SendMessage", "params": {"message": message}})["result"]["task"]

card = fetch(BASE + "/.well-known/agent-card.json")                               # 1. who are you, what can you do?
print("found:   ", card["name"], "-", card["skills"][0]["description"])
url = next(i["url"] for i in card["supportedInterfaces"] if i["protocolBinding"] == "JSONRPC")

task = send(url, "Hold a room in Udaipur for 14 January", 1)                       # 2. hand over the work
print("task:    ", task["status"]["state"], "-", task["status"]["message"]["parts"][0]["text"])

task = send(url, "Up to 4,000 rupees", 2, task["id"])                             # 3. answer its question, same task
print("task:    ", task["status"]["state"])
result = task["artifacts"][0]["parts"][0]["data"]                                 # 4. collect the result
print("result:  ", result)
# endregion
s.shutdown()
