"""Start the real service, ask a question, then tell it to stop in the middle of the answer."""
import json, os, pathlib, signal, subprocess, sys, threading, time, urllib.error, urllib.request
HERE = pathlib.Path(__file__).parent
# region rehearse
def ask(base, q):
    with urllib.request.urlopen(urllib.request.Request(base + "/answer", json.dumps({"question": q}).encode()), timeout=20) as f: return f.read().decode().strip()
def status(base, path):
    try: return urllib.request.urlopen(base + path, timeout=5).status
    except urllib.error.HTTPError as e: return e.code
    except OSError: return "nobody there"

def rehearse():
    env = {**os.environ, "PORT": "0", "LINGER": "0.6", "WORD_TIME": "0.1"}
    p = subprocess.Popen([sys.executable, str(HERE / "service.py")], env=env, stdout=subprocess.PIPE, text=True)
    base = "http://127.0.0.1:" + p.stdout.readline().split()[-1]; log = [("before", "ready?", status(base, "/readyz"))]
    got = {}; early = threading.Thread(target=lambda: got.update(early=ask(base, "Where is my order?"))); early.start(); time.sleep(.3)
    p.send_signal(signal.SIGTERM); time.sleep(.2)                                         # this is what Kubernetes does
    log += [("told to stop", "ready?", status(base, "/readyz")), ("told to stop", "alive?", status(base, "/healthz"))]
    got["late"] = ask(base, "Am I too late?"); early.join(); code = p.wait(20)
    log += [("told to stop", "the first answer", got["early"]), ("told to stop", "someone who came late", got["late"]),
            ("after", "exit code", code), ("after", "ready?", status(base, "/readyz"))]
    return log
# endregion
if __name__ == "__main__":
    for when, what, result in rehearse():
        result = str(result); print(f"{when:<14}{what:<23}{result if len(result) < 20 else '... ' + result[-28:]}")
