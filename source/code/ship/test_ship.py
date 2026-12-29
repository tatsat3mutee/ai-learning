import sys, pathlib, os; HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE))
import copies, preflight, rehearse
log = {w: r for _, w, r in rehearse.rehearse() if w != "ready?"}; ready = [r for _, w, r in rehearse.rehearse() if w == "ready?"]
assert ready == [200, 503, "nobody there"] and log["exit code"] == 0
assert log["the first answer"] == "Where is my order? Here is the whole answer, down to the very last word." and log["someone who came late"].endswith("very last word.")
assert len(preflight.preflight((HERE / "first_try.yaml").read_text())) == 7
assert preflight.preflight((HERE / "deployment.yaml").read_text()) == []
assert max(copies.simulate("cpu", 60)[0]) == 2 and copies.simulate("work", 6)[2] < 1
import json, socket, threading, urllib.error, urllib.request
import service                                                                                 # the limit refuses the ninth person
s = service.State(); assert [s.enter() for _ in range(service.MAX_AT_ONCE + 1)] == [True] * service.MAX_AT_ONCE + [False]
for _ in range(service.MAX_AT_ONCE): s.leave()
assert s.enter(); s.leave(); s.close(); assert not s.enter()                                   # after the door closes, nobody new
server = service.ThreadingHTTPServer(("127.0.0.1", 0), service.Handler); threading.Thread(target=server.serve_forever, daemon=True).start()
def post(body, port=server.server_address[1]):
    try:
        with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/answer", body), timeout=20) as f: return f.status, f.read().decode()
    except urllib.error.HTTPError as e: return e.code, ""
assert post(b"not json")[0] == 400 and post(b'["a list"]')[0] == 400 and service.state.busy == 0   # a bad request gives its place back
with socket.create_connection(server.server_address) as c:                                    # refused from the header alone, before the body
    c.sendall(b"POST /answer HTTP/1.1\r\nContent-Length: 900000000\r\n\r\n"); assert b"413" in c.recv(200)
service.LONGEST = .2; code, text = post(json.dumps({"question": "long " * 500}).encode()); assert code == 200 and text.endswith("[stopped: too long]") and len(text) < 200
service.state.close(); assert {post(b'{"question": "hello"}')[0] for _ in range(50)} == {429}                 # always a clear answer, never a broken line
server.shutdown(); server.server_close()
print("ship: all tests passed")
