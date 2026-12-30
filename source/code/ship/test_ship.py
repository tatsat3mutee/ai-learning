import sys, pathlib, os; HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE))
import copies, preflight, rehearse
log = {w: r for _, w, r in rehearse.rehearse() if w != "ready?"}; ready = [r for _, w, r in rehearse.rehearse() if w == "ready?"]
assert ready == [200, 503, "nobody there"] and log["exit code"] == 0
assert log["the first answer"] == "Where is my order? Here is the whole answer, down to the very last word." and log["someone who came late"].endswith("very last word.")
assert len(preflight.preflight((HERE / "first_try.yaml").read_text())) == 7
assert preflight.preflight((HERE / "deployment.yaml").read_text()) == []
assert max(copies.simulate("cpu", 60)[0]) == 2 and copies.simulate("work", 6)[2] < 1
import json, socket, threading, time, urllib.error, urllib.request
import service                                                                                 # the limit refuses the ninth person
s = service.State(); assert [s.enter() for _ in range(service.MAX_AT_ONCE + 1)] == [True] * service.MAX_AT_ONCE + [False]
for _ in range(service.MAX_AT_ONCE): s.leave()
assert s.enter(); s.leave(); s.close(); assert not s.enter()                                   # after the door closes, nobody new
server = service.ThreadingHTTPServer(("127.0.0.1", 0), service.Handler); threading.Thread(target=server.serve_forever, daemon=True).start()
def post(body, port=server.server_address[1]):
    try:
        with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/answer", body), timeout=20) as f: return f.status, f.read().decode()
    except urllib.error.HTTPError as e: return e.code, ""
def all_left(seconds=3):
    end = time.monotonic() + seconds
    while service.state.busy and time.monotonic() < end: time.sleep(.01)
    return service.state.busy == 0
assert post(b"not json")[0] == 400 and post(b'["a list"]')[0] == 400 and all_left()            # a bad request gives its place back
with socket.create_connection(server.server_address) as c:                                    # refused from the header alone, before the body
    c.sendall(b"POST /answer HTTP/1.1\r\nContent-Length: 900000000\r\n\r\n"); assert b"413" in c.recv(200)
service.LONGEST = .2; code, text = post(json.dumps({"question": "long " * 500}).encode()); assert code == 200 and text.endswith("[stopped: too long]") and len(text) < 200 and all_left()
service.LONGEST = 90; service.UPLOAD = .5
def slowly(pause, start=b"POST /answer HTTP/1.1\r\nContent-Length: 5000\r\n\r\n", seconds=4):
    """Send the start of a request, then one byte now and then. What comes back, and when?"""
    began = time.monotonic(); got = b""
    with socket.create_connection(server.server_address) as c:
        c.sendall(start); c.settimeout(pause)
        while time.monotonic() - began < seconds:
            try:
                got += c.recv(300)                                                               # the answer may come in pieces
                if b"}" in got: return got, time.monotonic() - began
            except TimeoutError: c.sendall(b" ")
    return b"nothing", seconds
answer, took = slowly(.1); assert b"408" in answer and took < 1.5, (answer, took)                 # a trickle can't hold a place
assert all_left()
big = [socket.create_connection(server.server_address) for _ in range(service.MAX_AT_ONCE * 2)]
for c in big: c.sendall(b"POST /answer HTTP/1.1\r\nContent-Length: 900000000\r\n\r\n")
time.sleep(.2); assert post(b'{"question": "hello"}')[0] == 200                                 # people we refuse don't take places from others
for c in big: c.close()
for _ in range(10):                                                                            # someone who sends everything first and only then listens
    with socket.create_connection(server.server_address) as c:
        c.sendall(b"POST /answer HTTP/1.1\r\nContent-Length: 5000\r\n\r\n"); time.sleep(.55)
        for _ in range(5): c.sendall(b" " * 100); time.sleep(.02)
        assert b"408" in c.recv(300)
def pretend(size, reply):
    """A request without a network, to look at one moment closely."""
    h = object.__new__(service.Handler); h.headers = {"Content-Length": str(size)}; h.reply = reply; h.drain = lambda: None; h.do_POST()
def gone(*a): raise BrokenPipeError
seen = []; assert all_left(); pretend(900_000_000, lambda *a: seen.append((a[0], service.state.busy)))
assert seen == [(413, 1)] and service.state.busy == 0                                          # the refusal is sent before the place is given back
pretend(900_000_000, gone); service.state.busy = service.MAX_AT_ONCE; pretend(5, gone); service.state.busy = 0   # they left during our "no": nothing breaks
service.UPLOAD, service.LONGEST = 10, .4; answer, took = slowly(.1); assert b"408" in answer and took < 1.5   # reading never outlives the whole limit
assert all_left()
def slow_but_valid(wait):
    """The question arrives after a while. How long until the answer has ended?"""
    body = json.dumps({"question": "long " * 500}).encode(); began = time.monotonic(); got = b""
    with socket.create_connection(server.server_address) as c:
        c.sendall(b"POST /answer HTTP/1.1\r\nContent-Length: %d\r\n\r\n" % len(body) + body[:50]); time.sleep(wait); c.sendall(body[50:])
        while piece := c.recv(4096): got += piece
    return got, time.monotonic() - began
service.LONGEST = 2; answer, took = slow_but_valid(1.2)
assert answer.endswith(b"[stopped: too long]") and 1.9 < took < 2.9, took                      # one clock for reading and answering: 2 s, not 3.2
assert all_left(); service.LONGEST = 90
service.state.busy = service.MAX_AT_ONCE; answer, took = slowly(5); service.state.busy = 0
assert b"429" in answer and b"busy, try again" in answer and took < .5, (answer, took)            # "busy" comes at once, body or no body
service.state.close(); assert {post(b'{"question": "hello"}')[0] for _ in range(50)} == {429}                 # always a clear answer, never a broken line
server.shutdown(); server.server_close()
shown = next(l for l in (HERE.parents[1] / "chapters/shipping.md").read_text().splitlines() if l.startswith("@files")).split()
needed = [l.split()[1] for l in (HERE / "Dockerfile").read_text().splitlines() if l.startswith("COPY")]
assert all("ship/" + f in shown for f in needed), needed                                         # readers get every file the image needs
print("ship: all tests passed")
