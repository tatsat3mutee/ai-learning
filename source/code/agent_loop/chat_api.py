"""Connects the loop to a real model through any OpenAI-style /chat/completions endpoint."""
import json, time, urllib.error, urllib.request
from types_ import Call, Reply

# region translate
def to_wire(messages, system):
    out = [{"role": "system", "content": system}]
    for m in messages:
        if m["role"] == "tool":
            out.append({"role": "tool", "tool_call_id": m["id"], "content": m["text"]})
        elif m["role"] == "assistant" and m["calls"]:
            out.append({"role": "assistant", "content": m["text"] or None, "tool_calls": [
                {"id": c.id, "type": "function",
                 "function": {"name": c.name, "arguments": json.dumps(c.args)}} for c in m["calls"]]})
        else:
            out.append({"role": m["role"], "content": m["text"]})
    return out

def from_wire(data):
    choice, usage = data["choices"][0], data.get("usage") or {}
    calls = []
    for c in choice["message"].get("tool_calls") or []:
        try:
            args = json.loads(c["function"]["arguments"] or "{}")
        except json.JSONDecodeError:
            args = None                                  # the model wrote broken JSON
        if not isinstance(args, dict):
            args = {"_invalid_json": c["function"]["arguments"]}     # validation will reject this
        calls.append(Call(c["id"], c["function"]["name"], args))
    stop = {"length": "length", "tool_calls": "tools"}.get(choice.get("finish_reason"), "end")
    return Reply(choice["message"].get("content") or "", calls, stop,
                 usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0))
# endregion

# region client
class ChatModel:
    def __init__(self, base_url, model, system, api_key="none", max_tokens=2000, tries=4):
        self.url, self.model, self.system = base_url.rstrip("/") + "/chat/completions", model, system
        self.key, self.max_tokens, self.tries = api_key, max_tokens, tries

    def __call__(self, messages, schemas):
        body = json.dumps({"model": self.model, "messages": to_wire(messages, self.system),
                           "tools": [{"type": "function", "function": s} for s in schemas],
                           "max_tokens": self.max_tokens}).encode()
        for attempt in range(self.tries):
            req = urllib.request.Request(self.url, body, {
                "Content-Type": "application/json", "Authorization": f"Bearer {self.key}"})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    return from_wire(json.load(r))
            except urllib.error.HTTPError as e:
                if e.code not in (408, 429, 500, 502, 503, 529) or attempt == self.tries - 1:
                    raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]!r}") from e
                time.sleep(2 ** attempt)                 # 1, 2, 4 seconds
# endregion
