"""Send one question to any server that speaks the common chat format, and time what a person would feel."""
import json, sys, time, urllib.request
# region ask
def ask(base, model, question):
    body = {"model": model, "messages": [{"role": "user", "content": question}],
            "max_tokens": 150, "stream": True, "stream_options": {"include_usage": True}}
    request = urllib.request.Request(base + "/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    start = time.perf_counter(); first = last = None; text = ""; tokens = 0
    with urllib.request.urlopen(request, timeout=60) as lines:
        for line in lines:
            if not line.startswith(b"data: ") or line.strip() == b"data: [DONE]": continue
            part = json.loads(line[6:])
            if part.get("usage"):               # comes once, at the end
                tokens = part["usage"]["completion_tokens"]
            piece = part["choices"][0]["delta"].get("content") if part["choices"] else None
            if piece:
                last = time.perf_counter(); first = first or last; text += piece
    if first is None: raise ValueError("the server sent no text")
    return text, tokens, first - start, (last - first) / max(1, tokens - 1)
# endregion
if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/v1"
    model = sys.argv[2] if len(sys.argv) > 2 else "Qwen/Qwen2.5-1.5B-Instruct"
    if base == "stand-in": import stand_in; base = stand_in.start()                      # no GPU here: a small imitation of the server
    text, tokens, ttft, tpot = ask(base, model, "Why is the sky blue? One sentence.")
    print(text); print(f"\n{tokens} tokens, first word after {ttft:.1f} s, then {tpot * 1000:.0f} ms per token")
